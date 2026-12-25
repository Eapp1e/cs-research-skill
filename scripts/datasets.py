#!/usr/bin/env python3
"""
CS Dataset Engineering, Forensics, Leakage-Proof Splitting, IAA & Croissant Engine (v2.0).

Comprehensive zero-dependency toolkit covering the full CS dataset lifecycle:
  1. 60+ Curated CS Benchmarks (all 10 subfields + Chinese/VLM/Agent/Time-Series/Media)
     + Live HuggingFace Hub Search + Mirror-Ready Download Script Generator (`--catalog` / `--search` / `--download-script`)
  2. Deep Dataset Forensics & Leakage Auditor (`--audit`):
     - Tabular / Text (.csv, .tsv, .jsonl, .json):
       * Exact & normalized cross-split leakage (`[DATA-LEAKAGE-EXACT]`, `[DATA-LEAKAGE-NORMALIZED]`)
       * k-gram substring contamination (`[NGRAM-CONTAMINATION]`, LLM benchmark decontamination)
       * Entity / Patient / Subject / Repo ID leakage (`[ID-LEAKAGE]`)
       * Temporal future-leakage (`[TEMPORAL-LEAKAGE]`)
       * Contradictory label noise (`[LABEL-CONFLICT]`)
       * Direct feature-to-target leakage (`[TARGET-LEAKAGE-SUSPECT]`, |r|>=0.98 or 1-to-1 map)
       * Train-vs-Test label/length covariate shift (`[LABEL-SHIFT]`, `[LENGTH-SHIFT]`)
       * NaN/Inf, missing values, schema drift, outliers (>5 SD), mojibake/encoding, PII & class imbalance
     - Unstructured Media / Code Folders (train/<class>/*.png|jpg|wav|mp4|py|c|txt|pdf):
       * Binary SHA-256 cross-split duplicate leakage (`[MEDIA-LEAKAGE-EXACT]`)
       * Zero-byte / corrupted files & PNG/JPEG binary header validation + resolution profile
  3. Non-Destructive Leakage-Removal & Data Cleaner (`--clean`):
     - Deduplicates, drops NaN/Inf, removes cross-split leaks (`drop-from-train` default to preserve canonical test),
       writes auditable `cleaning_manifest.json` with before/after SHA-256 checksums.
  4. Leakage-Proof Scientific Splitter (`--split`):
     - Dedup-first `stratified`, `group` (`--id-col`), `temporal` (`--time-col`), or `random` splits,
       followed by automatic zero-leakage re-verification.
  5. Inter-Annotator Agreement Calculator (`--iaa`):
     - Exact Cohen's kappa (2 raters), Fleiss' kappa (>=2 raters), and Krippendorff's alpha
       (nominal & ordinal, supports missing entries) for L7 Benchmark / HCI / Security annotation studies.
  6. Publication Provenance Exports:
     - Datasheet Markdown (`--card-out experiments/dataset_card.md`)
     - MLCommons Croissant 1.0 JSON-LD (`--croissant-out experiments/croissant.json`, NeurIPS D&B standard)

Zero external dependencies (Python 3.8+ stdlib only).
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import re
import struct
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

UA = "CSResearchSkillDatasets/2.0 (https://github.com/Eapp1e/cs-research-skill)"

# ==============================================================================
# 1. Curated 60+ Canonical CS Benchmarks Across All 10 Subfields
# ==============================================================================
CURATED_BENCHMARKS: List[Dict[str, str]] = [
    # AI (LLM / Reasoning / Agents / VLM / CV / Audio / Time-Series / RL / Chinese)
    {"name": "MMLU / MMLU-Pro", "subfield": "AI", "task": "General LLM Reasoning", "metrics": "Accuracy (5-shot / CoT)", "scale": "14k / 12k Qs", "license": "MIT / Apache-2.0", "source": "HuggingFace: cais/mmlu, TIGER-Lab/MMLU-Pro", "notes": "Run contamination checks; prefer MMLU-Pro for stronger discrimination."},
    {"name": "GSM8K / MATH-500 / AIME", "subfield": "AI", "task": "Math Reasoning", "metrics": "Exact Match / Pass@k", "scale": "1.3k / 500 Qs", "license": "MIT", "source": "HuggingFace: openai/gsm8k, HuggingFaceH4/MATH-500", "notes": "Use symbolic equivalence grader; report multi-seed Pass@1 variance."},
    {"name": "GPQA Diamond / ARC-Challenge / BBH", "subfield": "AI", "task": "Graduate-Level Reasoning", "metrics": "Accuracy (0-shot / CoT)", "scale": "198 / 2.5k / 6.5k", "license": "CC-BY-4.0 / MIT", "source": "HuggingFace: Idavidrein/gpqa, allenai/ai2_arc", "notes": "Never leak GPQA plaintext onto public web repos (canary string rule!)."},
    {"name": "LongBench v2 / RULER / InfiniteBench", "subfield": "AI", "task": "Long-Context LLM / KV Cache", "metrics": "Accuracy / Recall@CtxLen", "scale": "4k-128k+ tokens", "license": "Apache-2.0 / MIT", "source": "HuggingFace: THUDM/LongBench-v2, GitHub: NVIDIA/RULER", "notes": "Report context length, KV memory (GB), TTFT, and TPOT latency."},
    {"name": "GAIA / TAU-bench / WebArena", "subfield": "AI", "task": "Autonomous Tool & Web Agents", "metrics": "Task Success / Pass^k / Cost ($)", "scale": "466 / 165 / 812 tasks", "license": "MIT / Apache-2.0", "source": "HuggingFace: gaia-benchmark/GAIA, GitHub: sierra-research/tau-bench", "notes": "Report Pass^k consistency across trials + API token/USD cost."},
    {"name": "MMMU / MathVista / Video-MME", "subfield": "AI", "task": "Multimodal VLM & Video Understanding", "metrics": "Accuracy (w/ & w/o subs)", "scale": "11.5k / 6.1k / 900 vids", "license": "Apache-2.0 / CC-BY", "source": "HuggingFace: MMMU/MMMU, AI4Math/MathVista, lmms-lab/Video-MME", "notes": "Specify frame sampling FPS, input resolution, and vision-token budget."},
    {"name": "C-Eval / CMMLU / CLUE", "subfield": "AI", "task": "Chinese LLM & NLP Evaluation", "metrics": "Accuracy / Macro-F1", "scale": "13.9k / 11.5k Qs", "license": "CC-BY-NC / MIT", "source": "HuggingFace: ceval/ceval-exam, haonan-li/cmmlu (ModelScope mirror)", "notes": "Essential for Chinese Tier ZH & bilingual LLM evaluations."},
    {"name": "ImageNet-1K / ImageNet-C / COCO 2017", "subfield": "AI", "task": "CV Classification, OOD & Detection", "metrics": "Top-1 Acc / mCE / mAP@[.5:.95]", "scale": "1.28M / 118k imgs", "license": "Research / CC-BY-4.0", "source": "image-net.org, cocodataset.org, zenodo (ImageNet-C)", "notes": "Keep augmentation, input size, EMA, and training epochs strictly matched."},
    {"name": "BEIR / MTEB / C-MTEB", "subfield": "AI", "task": "Dense Retrieval & Embeddings", "metrics": "NDCG@10 / MRR@10", "scale": "18+ / 56+ datasets", "license": "Apache-2.0", "source": "HuggingFace: mteb, GitHub: beir-cellar/beir", "notes": "Check zero-shot OOD splits; audit pretraining overlap."},
    {"name": "LibriSpeech / CommonVoice / AudioSet", "subfield": "AI", "task": "Speech ASR & Audio Understanding", "metrics": "WER / CER / mAP", "scale": "960h / 20k+h / 2M clips", "license": "CC-BY-4.0 / CC0", "source": "openslr.org/12, commonvoice.mozilla.org, research.google.com/audioset", "notes": "Split strictly by speaker ID (zero speaker leakage across train/test!)."},
    {"name": "ETT / Weather / GIFT-Eval / Monash", "subfield": "AI", "task": "Time-Series Forecasting", "metrics": "MSE, MAE, CRPS, MASE", "scale": "Multi-horizon series", "license": "MIT / CC-BY", "source": "HuggingFace: Salesforce/GiftEval, forecastingdata.org", "notes": "MUST use strict chronological rolling-origin splits + train-only scalers!"},
    {"name": "RLBench / LIBERO / Open X-Embodiment / D4RL", "subfield": "AI", "task": "Robotics, Embodied AI & Offline RL", "metrics": "Success Rate (>=20 rollouts) / Norm Score", "scale": "100+ tasks / 1M+ traj", "license": "MIT / Apache-2.0", "source": "HuggingFace: openvla, GitHub: stepjam/RLBench, Farama-Foundation/D4RL", "notes": "Report >=5 seeds for RL and real-hardware rollouts for CoRL/RSS."},
    {"name": "nuScenes / KITTI / Waymo Open", "subfield": "AI", "task": "Autonomous Driving & 3D Perception", "metrics": "NDS, mAP, ADE/FDE, IoU", "scale": "1k-2k multi-sensor scenes", "license": "Non-Commercial Research", "source": "nuscenes.org, cvlibs.net/datasets/kitti, waymo.com/open", "notes": "Never split frames from the same driving sequence across train and test!"},

    # SYS (Systems / Architecture / Distributed / Storage / LLM Serving)
    {"name": "ShareGPT / BurstGPT / Azure LLM Trace", "subfield": "SYS", "task": "LLM Inference Serving", "metrics": "TTFT, TPOT, P95/P99 Latency, Goodput", "scale": "Real serving traces", "license": "Research / MIT", "source": "GitHub: HPMLL/BurstGPT, Azure/AzurePublicDataset", "notes": "Always report tail latency (P95/P99) and SLO attainment, not mean alone."},
    {"name": "SPEC CPU 2017 / GAPBS / Parsec", "subfield": "SYS", "task": "CPU Arch, Simulators & Graph Kernels", "metrics": "IPC, Speedup, MPKI, Energy (J)", "scale": "43 benchmarks / graphs", "license": "SPEC / BSD-3", "source": "spec.org/cpu2017, GitHub: sbeamer/gapbs", "notes": "Document compiler flags, gem5/hardware counters, and warmup instructions."},
    {"name": "YCSB / Filebench / MSR Cambridge / Twitter Cache", "subfield": "SYS", "task": "KV Stores, Caches & Storage", "metrics": "KOPS, P99 Latency, Write Amp (WA), Miss Ratio", "scale": "A-F workloads / block traces", "license": "Apache-2.0 / Research", "source": "GitHub: brianfrankcooper/YCSB, twitter/cache-trace, SNIA IOTTA", "notes": "Measure steady-state after warmup; include write amplification & crash recovery."},
    {"name": "DeathStarBench / Alibaba / Google Borg Trace", "subfield": "SYS", "task": "Microservices & Cluster Scheduling", "metrics": "P99 E2E Latency, GPU/CPU Util, SLO Viol%", "scale": "Multi-day production traces", "license": "GPL-2.0 / CC-BY", "source": "GitHub: delimitrou/DeathStarBench, alibaba/clusterdata, google/cluster-data", "notes": "Test bursty spikes, stragglers, and fault recovery."},
    {"name": "MLPerf Training & Inference", "subfield": "SYS", "task": "AI Systems & Hardware Benchmarking", "metrics": "Time-to-Accuracy, Samples/s, Perf/Watt", "scale": "Standardized ML workloads", "license": "Apache-2.0", "source": "mlcommons.org / GitHub: mlcommons/inference", "notes": "Follow closed vs open division rules strictly when claiming MLPerf comparability."},

    # NET (Networking / Traffic / Congestion / Wireless)
    {"name": "CAIDA Anonymized Internet Traces", "subfield": "NET", "task": "Packet Sketching & Classification", "metrics": "ARE, AAE, F1, Throughput (Mpps)", "scale": "100G backbone pcaps", "license": "Research DUA", "source": "caida.org/catalog/datasets/", "notes": "Institutional DUA required; report exact SRAM/DRAM footprint."},
    {"name": "Pantheon / Mahimahi / Pensieve FCC Traces", "subfield": "NET", "task": "Congestion Control & ABR Streaming", "metrics": "Throughput, 95th Delay, Jain Fairness, QoE", "scale": "Real LTE/5G/WiFi traces", "license": "MIT", "source": "GitHub: StanfordSNR/pantheon, ravinet/mahimahi", "notes": "Must verify TCP Cubic/BBR coexistence & multi-flow fairness."},
    {"name": "CIC-IDS2017 / UNSW-NB15 / MAWI / ISCX-VPN", "subfield": "NET", "task": "Encrypted Traffic & Intrusion Detection", "metrics": "Macro-F1, FPR@99%TPR, Inference us", "scale": "2.5M+ flows / daily pcaps", "license": "Research / Open", "source": "unb.ca/cic, research.unsw.edu.au, mawi.wide.ad.jp", "notes": "CRITICAL: split by day/session/flow-ID—random packet splitting causes massive leakage!"},

    # SEC (Security / Privacy / Adversarial / Vulnerability / Fuzzing)
    {"name": "AgentDojo / BIPIA / InjecAgent", "subfield": "SEC", "task": "LLM Agent Prompt Injection", "metrics": "Adaptive ASR, Benign Utility, Overhead", "scale": "97+ tasks / 1k+ cases", "license": "MIT / Apache-2.0", "source": "GitHub: ethz-spylab/agentdojo, microsoft/BIPIA", "notes": "MUST evaluate adaptive attacks + benign utility preservation."},
    {"name": "HarmBench / JailbreakBench / CyberSecEval", "subfield": "SEC", "task": "LLM Safety & Cyber Capability Audits", "metrics": "ASR, False Refusal Rate (FRR)", "scale": "400+ behaviors", "license": "MIT", "source": "GitHub: centerforaisafety/HarmBench, meta-llama/PurpleLlama", "notes": "Document judge model version, temperature, and adaptive attack budget."},
    {"name": "RobustBench / AutoAttack Suites", "subfield": "SEC", "task": "Adversarial Robustness (L_inf / L_2)", "metrics": "Clean Acc, AutoAttack Robust Acc", "scale": "CIFAR-10/100, ImageNet", "license": "MIT", "source": "robustbench.github.io", "notes": "Apply Carlini adaptive sanity checks to rule out gradient obfuscation."},
    {"name": "FuzzBench / Magma / OSS-Fuzz", "subfield": "SEC", "task": "Fuzzing & Bug Discovery", "metrics": "Edge Coverage, Time-to-Bug (n>=10-20)", "scale": "20+ real C/C++ targets", "license": "Apache-2.0", "source": "GitHub: google/fuzzbench, HexHive/magma", "notes": "Run >=10-20 trials (24h each) with Mann-Whitney U + Vargha-Delaney A12."},
    {"name": "PrimeVul / MegaVul / SVEN / Devign", "subfield": "SEC", "task": "Source-Code Vulnerability Detection", "metrics": "Pairwise Acc, Macro-F1, VD-S (FPR<=0.5%)", "scale": "235k+ C/C++ functions", "license": "MIT / CC-BY", "source": "GitHub: DLVulDet/PrimeVul, I2-Multimedia-Lab/MegaVul", "notes": "Avoid raw Big-Vul (severe label noise & cross-repo leakage); use PrimeVul temporal/repo split!"},

    # SEPL (Software Engineering & Programming Languages)
    {"name": "SWE-bench Verified / SWE-bench Multimodal", "subfield": "SEPL", "task": "Repository-Level Program Repair", "metrics": "% Resolved, Avg Cost ($), Wall Time", "scale": "500 real GitHub PRs", "license": "MIT", "source": "HuggingFace: princeton-nlp/SWE-bench_Verified", "notes": "Report exact Docker harness verification pass rate & model cutoff date."},
    {"name": "Defects4J v2.0 / HumanEval+ / LiveCodeBench", "subfield": "SEPL", "task": "APR & Contamination-Free Code Gen", "metrics": "Plausible/Correct Fixes, Pass@1", "scale": "835 bugs / rolling tasks", "license": "MIT / Apache-2.0", "source": "GitHub: rjust/defects4j, evalplus/evalplus, LiveCodeBench", "notes": "Filter LiveCodeBench strictly after model knowledge cutoff to prevent contamination."},
    {"name": "CodeXGLUE / BigCodeBench / CrossCodeEval", "subfield": "SEPL", "task": "Code Understanding, Completion & Translation", "metrics": "CodeBLEU, Exact Match, Pass@k", "scale": "14 tasks / multi-lang", "license": "MIT / Apache-2.0", "source": "HuggingFace: bigcode/bigcodebench, GitHub: microsoft/CodeXGLUE", "notes": "Check cross-repository deduplication when fine-tuning code models."},
    {"name": "DaCapo / SPECjvm / CoqGym / miniF2F", "subfield": "SEPL", "task": "Compilers, PL Runtime & Formal Proofs", "metrics": "Compile/Run Speedup, Proof Pass Rate", "scale": "22+ apps / 71k proofs", "license": "Apache-2.0 / MIT", "source": "dacapobench.org, GitHub: princeton-vl/CoqGym, openai/miniF2F", "notes": "Pair with 4-pillar Threats to Validity & ACM Artifact Evaluation package."},

    # DBDM (Databases / Data Mining / Information Retrieval / RecSys)
    {"name": "TPC-H / TPC-DS / TPC-C / JOB (IMDB)", "subfield": "DBDM", "task": "SQL OLAP/OLTP & Query Optimization", "metrics": "GeoMean & P99 Latency, TPS, Plan Cost", "scale": "SF10-SF100 / 113 joins", "license": "TPC EULA / Research", "source": "tpc.org, GitHub: gregrahn/join-order-benchmark", "notes": "Distinguish cold vs warm cache, buffer pool size, and planning vs execution time."},
    {"name": "ANN-Benchmarks / Big-ANN (SIFT/Deep1B/Cohere)", "subfield": "DBDM", "task": "Vector Indexing & ANN Search", "metrics": "Recall@10 vs QPS Pareto, Index RAM/Build", "scale": "1M - 1B vectors", "license": "MIT", "source": "ann-benchmarks.com, big-ann-benchmarks.com", "notes": "Report QPS-vs-Recall Pareto frontiers at fixed thread count & memory limit."},
    {"name": "LDBC SNB / OGB (ogbn-papers100M / ogbl)", "subfield": "DBDM", "task": "Graph DBs & Large-Scale Graph Mining", "metrics": "QPS / ROC-AUC / Hits@K / MRR", "scale": "100M+ nodes", "license": "Apache-2.0 / MIT", "source": "ldbcouncil.org, ogb.stanford.edu", "notes": "Strictly use official OGB scaffold/time splits—never random split!"},
    {"name": "MS MARCO / Amazon Reviews 2023 / MovieLens / KuaiRec", "subfield": "DBDM", "task": "IR Ranking & Recommender Systems", "metrics": "MRR@10, NDCG@10, Recall@20", "scale": "8.8M passages / 571M reviews", "license": "Research / CC-BY", "source": "microsoft.github.io/msmarco, amazon-reviews-2023.github.io", "notes": "Use full-corpus ranking (NOT 100-sampled negatives!) & strict chronological splits."},

    # THEORY (Algorithms / Complexity / Solvers / Verification)
    {"name": "DIMACS / SNAP / SuiteSparse Matrix", "subfield": "THEORY", "task": "Graph, Streaming & Numerical Algorithms", "metrics": "Approx Ratio, Space (bits), Runtime", "scale": "100 - 1B+ edges", "license": "Open Research", "source": "snap.stanford.edu, sparse.tamu.edu", "notes": "Always anchor empirical scaling to formal worst-case upper/lower bound theorems."},
    {"name": "SAT Competition / SMT-LIB / SV-COMP", "subfield": "THEORY", "task": "SAT/SMT Solvers & Verification (CAV)", "metrics": "PAR-2 Score, Solved Count, Cactus Plot", "scale": "400 - 10k+ instances", "license": "Open / CC-BY", "source": "satcompetition.github.io, smt-lib.org, sv-comp.sosy-lab.org", "notes": "Enforce BenchExec CPU/memory caps and present cactus plots over exact timeouts."},

    # GM (Graphics / 3D / Visualization / Multimedia)
    {"name": "Mip-NeRF 360 / Tanks & Temples / ScanNet / Objaverse-XL", "subfield": "GM", "task": "3D Reconstruction, NeRF & 3DGS", "metrics": "PSNR, SSIM, LPIPS, FPS, VRAM (GB)", "scale": "Real scenes / 10M+ 3D assets", "license": "CC-BY / ODC-By", "source": "jonbarron.info/mipnerf360, HuggingFace: allenai/objaverse-xl", "notes": "Provide zoom-in crops, error maps, and uncut supplementary video."},
    {"name": "DIV2K / Vimeo-90K / Kinetics-400 / Ego4D", "subfield": "GM", "task": "Video Coding, Restoration & Egocentric", "metrics": "BD-Rate, BD-PSNR, VMAF, Top-1 Acc", "scale": "1k-400k clips / 3,670h", "license": "Research DUA / CC-BY", "source": "data.vision.ee.ethz.ch/cvl/DIV2K, ego4d-data.org", "notes": "For video codecs report BD-Rate vs VTM/HEVC under identical GOP & QP configs."},

    # HCI (Human-Computer Interaction / GUI / Wearables)
    {"name": "Rico / Mind2Web / OSWorld / ScreenSpot", "subfield": "HCI", "task": "UI Understanding & Desktop/Mobile Agents", "metrics": "Step Success, Task Completion, SUS/NASA-TLX", "scale": "66k UIs / 2k+ / 369 tasks", "license": "MIT / Apache-2.0", "source": "HuggingFace: osunlp/Mind2Web, xlang-ai/OSWorld", "notes": "Pair automated metrics with IRB-approved human studies & thematic coding."},
    {"name": "UCI HAR / PAMAP2 / ExtraSensory / WESAD", "subfield": "HCI", "task": "Wearables & Affective Ubicomp (IMWUT)", "metrics": "LOSO Macro-F1, Latency, Battery/CPU", "scale": "9-60 subjects", "license": "CC-BY / Research", "source": "archive.ics.uci.edu", "notes": "MUST use Leave-One-Subject-Out (LOSO) via `--split --strategy group --id-col subject`!"},

    # CROSS (AI4Science / Medical / Bio / Materials / Quantum)
    {"name": "MIMIC-IV / MIMIC-CXR / CheXpert / BraTS", "subfield": "CROSS", "task": "Clinical AI & Medical Imaging", "metrics": "AUROC, AUPRC, Dice, Calibration (ECE)", "scale": "300k+ stays / 377k CXRs", "license": "CITI Credentialed DUA", "source": "physionet.org, stanfordmlgroup.github.io/competitions/chexpert", "notes": "STRICT patient-level group splitting (`--id-col patient_id`) + external hospital validation!"},
    {"name": "ProteinGym / MoleculeNet / Matbench / QM9 / OpenCatalyst", "subfield": "CROSS", "task": "AI4Science (Bio / Chem / Materials)", "metrics": "Spearman rho, MAE, Scaffold ROC-AUC", "scale": "217 assays / 134k-100M", "license": "MIT / CC-BY", "source": "proteingym.org, moleculenet.org, matbench.materialsproject.org", "notes": "Use Bemis-Murcko scaffold or sequence-homology splits—NEVER random splits!"},
    {"name": "CMedQA / Chinese-Medical-Benchmark / MedQA", "subfield": "CROSS", "task": "Bilingual Clinical NLP & QA", "metrics": "Accuracy, Macro-F1, Safety Audit", "scale": "10k-100k+ QAs", "license": "MIT / Research", "source": "HuggingFace: bigbio/med_qa, ModelScope mirrors", "notes": "Audit for clinical hallucinations, patient PII, and temporal guideline shifts."},
]

MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none", "nil", "?", "-", "--"}
NAN_INF_TOKENS = {"nan", "+nan", "-nan", "inf", "+inf", "-inf", "infinity", "-infinity"}
PII_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("Email", re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("US-SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("CN-Mobile", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("CN-IDCard", re.compile(r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)")),
    ("Private-IP", re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b")),
]
MOJIBAKE_RE = re.compile(r"(?:\ufffd|Ã[©¨ª«¬­®¯±²³´µ¶·¸¹º»¼½¾¿]|â€[™œ“”–—])")
TABULAR_EXTS = {".csv", ".tsv", ".jsonl", ".json"}
MEDIA_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif",
    ".wav", ".mp3", ".flac", ".ogg", ".mp4", ".avi", ".mov", ".mkv",
    ".c", ".cpp", ".h", ".py", ".java", ".rs", ".go", ".js", ".ts", ".txt", ".pdf",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1B. Catalog Query, Live HuggingFace Search & Mirror Download Script Generator
# ==============================================================================
def query_curated_benchmarks(subfield: str = "", keyword: str = "") -> List[Dict[str, str]]:
    sf = subfield.upper().strip()
    kw = keyword.lower().strip()
    out = []
    for b in CURATED_BENCHMARKS:
        if sf and b["subfield"] != sf:
            continue
        if kw and kw not in " ".join(b.values()).lower():
            continue
        out.append(b)
    return out


def search_huggingface_datasets(query: str, limit: int = 12, timeout: int = 12) -> Tuple[List[Dict[str, Any]], str]:
    params = urllib.parse.urlencode({"search": query, "sort": "downloads", "direction": "-1", "limit": str(min(limit, 30))})
    url = f"https://huggingface.co/api/datasets?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            items = json.loads(r.read().decode("utf-8", errors="replace"))
        results = []
        for it in items:
            tags = it.get("tags") or []
            lic = next((t.split(":", 1)[1] for t in tags if t.startswith("license:")), "check repo")
            tasks = [t.split(":", 1)[1] for t in tags if t.startswith("task_categories:")][:3]
            results.append({
                "id": it.get("id", ""),
                "downloads": int(it.get("downloads") or 0),
                "likes": int(it.get("likes") or 0),
                "license": lic,
                "tasks": tasks,
                "last_modified": (it.get("lastModified") or "")[:10],
                "load_snippet": f'from datasets import load_dataset; ds = load_dataset("{it.get("id", "")}")',
            })
        return results, ""
    except Exception as e:
        return [], f"HuggingFace API unavailable ({e}); showing curated offline catalog."


def generate_download_script(dataset_id: str, out_script: Path, mirror: bool = True) -> Path:
    """Generate a reproducible, crash-safe Python dataset download + SHA-256 verification script."""
    script_body = f'''#!/usr/bin/env python3
"""Auto-generated reproducible dataset downloader with mirror fallback & SHA-256 manifest."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

DATASET_ID = {json.dumps(dataset_id)}
OUT_DIR = Path("./data/raw") / DATASET_ID.replace("/", "__")
USE_MIRROR = {repr(mirror)}

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if USE_MIRROR and not env.get("HF_ENDPOINT"):
        env["HF_ENDPOINT"] = "https://hf-mirror.com"
        print(f"[Info] Using HuggingFace mirror: {{env['HF_ENDPOINT']}}")
    cmd = ["huggingface-cli", "download", "--repo-type", "dataset", "--resume-download", DATASET_ID, "--local-dir", str(OUT_DIR)]
    print("[Run]", " ".join(cmd))
    p = subprocess.run(cmd, env=env)
    if p.returncode != 0:
        print("[Fallback] Trying Python `datasets` library...", file=sys.stderr)
        from datasets import load_dataset
        ds = load_dataset(DATASET_ID)
        for split_name, split_ds in ds.items():
            split_ds.to_json(OUT_DIR / f"{{split_name}}.jsonl", force_ascii=False)
    manifest = {{}}
    for fp in sorted(OUT_DIR.rglob("*")):
        if fp.is_file() and fp.name != "sha256_manifest.json":
            h = hashlib.sha256()
            with fp.open("rb") as f:
                for ch in iter(lambda: f.read(65536), b""):
                    h.update(ch)
            manifest[fp.relative_to(OUT_DIR).as_posix()] = {{"bytes": fp.stat().st_size, "sha256": h.hexdigest()}}
    (OUT_DIR / "sha256_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[Done] Downloaded {{len(manifest)}} file(s) -> {{OUT_DIR}} (next: run scripts/datasets.py --audit {{OUT_DIR}})")

if __name__ == "__main__":
    main()
'''
    out_script.parent.mkdir(parents=True, exist_ok=True)
    out_script.write_text(script_body, encoding="utf-8")
    return out_script


def format_datasets_md(curated: List[Dict[str, str]], hf_results: List[Dict[str, Any]], hf_err: str, subfield: str, query: str) -> str:
    lines = [
        f"# CS Benchmark & Dataset Discovery (`subfield={subfield or 'ALL'}` · `query={query or '*'}`)",
        "",
        "> **Download Acceleration Tip**: Set `HF_ENDPOINT=https://hf-mirror.com` (`export HF_ENDPOINT=...` or PowerShell `$env:HF_ENDPOINT='https://hf-mirror.com'`) with `huggingface-cli download --resume-download`, or use ModelScope (`modelscope download --dataset ...`). Generate a ready-to-run script via `--download-script download_ds.py --dataset-id <HF_ID>`.",
        "",
    ]
    if curated:
        lines.extend([
            f"## 1. Curated Reviewer-Accepted CS Benchmarks ({len(curated)} matched)",
            "| Benchmark | Subfield | Task | Standard Metrics | Scale | License | Official Source & Pitfalls |",
            "| :--- | :---: | :--- | :--- | :--- | :--- | :--- |",
        ])
        for b in curated:
            lines.append(
                f"| **{b['name']}** | `{b['subfield']}` | {b['task']} | {b['metrics']} | {b['scale']} | `{b['license']}` | {b['source']} — _{b['notes']}_ |"
            )
        lines.append("")
    if hf_results:
        lines.extend([
            f"## 2. Live HuggingFace Hub Matches ({len(hf_results)} sorted by downloads)",
            "| Dataset ID | Downloads | Likes | License | Tasks | Updated |",
            "| :--- | :---: | :---: | :--- | :--- | :---: |",
        ])
        for h in hf_results:
            lines.append(
                f"| `{h['id']}` | {h['downloads']:,} | {h['likes']:,} | `{h['license']}` | {', '.join(h['tasks']) or '-'} | {h['last_modified']} |"
            )
        lines.extend(["", "```python", hf_results[0]["load_snippet"], "```", ""])
    elif hf_err:
        lines.extend([f"> Note: {hf_err}", ""])
    return "\n".join(lines)


# ==============================================================================
# 2. Tabular / Text Loader & Deep Forensics (Leakage, N-gram, Drift, Target Leak)
# ==============================================================================
def _load_tabular_records(path: Path, max_rows: int = 100000) -> Tuple[List[str], List[Dict[str, str]], List[str]]:
    warns: List[str] = []
    suf = path.suffix.lower()
    rows: List[Dict[str, str]] = []
    cols: List[str] = []

    if suf in (".csv", ".tsv"):
        delim = "\t" if suf == ".tsv" else ","
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            reader = csv.DictReader(f, delimiter=delim)
            cols = [c.strip() for c in (reader.fieldnames or []) if c is not None]
            for idx, r in enumerate(reader, 1):
                if idx > max_rows:
                    warns.append(f"[ROW-CAP] '{path.name}' capped at {max_rows} rows for fast audit.")
                    break
                if None in r:
                    warns.append(f"[MALFORMED-ROW] '{path.name}' row {idx} has extra unaligned columns.")
                rows.append({(k.strip() if k else ""): ("" if v is None else str(v)) for k, v in r.items() if k is not None})
        return cols, rows, warns

    if suf == ".jsonl":
        col_set: List[str] = []
        seen_c: Set[str] = set()
        with path.open("r", encoding="utf-8-sig", errors="replace") as f:
            for idx, ln in enumerate(f, 1):
                if idx > max_rows:
                    warns.append(f"[ROW-CAP] '{path.name}' capped at {max_rows} rows.")
                    break
                s = ln.strip()
                if not s:
                    continue
                try:
                    obj = json.loads(s)
                except json.JSONDecodeError:
                    warns.append(f"[MALFORMED-JSONL] '{path.name}' line {idx} failed JSON parsing.")
                    continue
                if isinstance(obj, dict):
                    rec = {str(k): ("" if v is None else (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v))) for k, v in obj.items()}
                    for k in rec:
                        if k not in seen_c:
                            seen_c.add(k)
                            col_set.append(k)
                    rows.append(rec)
        return col_set, rows, warns

    if suf == ".json":
        obj = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
        if isinstance(obj, dict):
            for k in ("data", "records", "rows", "items", "examples"):
                if isinstance(obj.get(k), list):
                    obj = obj[k]
                    break
        if not isinstance(obj, list):
            raise ValueError(f"JSON file '{path.name}' must contain a list of record objects.")
        col_set = []
        seen_c = set()
        for item in obj[:max_rows]:
            if isinstance(item, dict):
                rec = {str(k): ("" if v is None else (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v))) for k, v in item.items()}
                for k in rec:
                    if k not in seen_c:
                        seen_c.add(k)
                        col_set.append(k)
                rows.append(rec)
        return col_set, rows, warns

    raise ValueError(f"Unsupported tabular format '{suf}' (supported: .csv, .tsv, .jsonl, .json).")


def _write_tabular_records(path: Path, cols: List[str], rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    suf = path.suffix.lower()
    if suf in (".csv", ".tsv"):
        delim = "\t" if suf == ".tsv" else ","
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter=delim, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in cols})
    elif suf == ".jsonl":
        with path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps({c: r.get(c, "") for c in cols}, ensure_ascii=False) + "\n")
    else:
        path.write_text(json.dumps([{c: r.get(c, "") for c in cols} for r in rows], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", (s or "").lower()).strip()


def _extract_ngrams(text: str, n: int = 8) -> Set[str]:
    toks = _norm_text(text).split()
    if len(toks) < n:
        return set()
    return {" ".join(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def _parse_sortable_time(val: str) -> Optional[str]:
    v = (val or "").strip()
    if not v:
        return None
    m = re.match(r"^(\d{4}-\d{2}-\d{2}(?:[T\s]\d{2}:\d{2}(?::\d{2})?)?)", v)
    if m:
        return m.group(1).replace(" ", "T")
    if re.fullmatch(r"\d{4}", v):
        return v + "-01-01"
    try:
        num = float(v)
        if not math.isnan(num) and not math.isinf(num):
            return f"{num:020.6f}"
    except ValueError:
        pass
    return None


def _try_float(val: str) -> Optional[float]:
    v = (val or "").strip()
    if not v or v.lower() in MISSING_TOKENS:
        return None
    try:
        x = float(v)
        return None if (math.isnan(x) or math.isinf(x)) else x
    except ValueError:
        return None


def _pearson_r(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    n = min(len(xs), len(ys))
    if n < 6:
        return None
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    dx = [x - mx for x in xs[:n]]
    dy = [y - my for y in ys[:n]]
    sx = math.sqrt(sum(v * v for v in dx))
    sy = math.sqrt(sum(v * v for v in dy))
    if sx == 0.0 or sy == 0.0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / (sx * sy)


def _inspect_image_header(fp: Path) -> Tuple[Optional[Tuple[int, int]], Optional[str]]:
    """Zero-dep binary header check for PNG (IHDR) and JPEG (SOF0/SOF2)."""
    raw = fp.read_bytes()
    if not raw:
        return None, "0-byte empty file"
    suf = fp.suffix.lower()
    if suf == ".png":
        if len(raw) < 24 or raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[12:16] != b"IHDR":
            return None, "corrupted PNG header"
        w, h = struct.unpack(">II", raw[16:24])
        return (w, h), None
    if suf in (".jpg", ".jpeg"):
        if len(raw) < 4 or raw[:2] != b"\xff\xd8":
            return None, "corrupted JPEG header"
        i = 2
        while i + 9 < len(raw):
            if raw[i] != 0xFF:
                i += 1
                continue
            marker = raw[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", raw[i + 5 : i + 9])
                return (w, h), None
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
            else:
                seg_len = struct.unpack(">H", raw[i + 2 : i + 4])[0]
                i += 2 + max(2, seg_len)
        return None, None
    return None, None


def audit_media_dataset(root: Path, card_out: Optional[Path] = None) -> Dict[str, Any]:
    """Audit unstructured media/code dataset directories (e.g. ImageFolder train/<cls>/*, test/<cls>/*)."""
    split_dirs: Dict[str, Path] = {}
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        low = d.name.lower()
        if "train" in low and "train" not in split_dirs:
            split_dirs["train"] = d
        elif ("val" in low or "dev" in low or "valid" in low) and "val" not in split_dirs:
            split_dirs["val"] = d
        elif ("test" in low or "eval" in low) and "test" not in split_dirs:
            split_dirs["test"] = d
    if not split_dirs:
        split_dirs["full"] = root

    errors: List[str] = []
    warnings: List[str] = []
    split_stats: Dict[str, Any] = {}
    split_hashes: Dict[str, Dict[str, str]] = {}

    for sname, sdir in split_dirs.items():
        files = sorted(f for f in sdir.rglob("*") if f.is_file() and f.suffix.lower() in MEDIA_EXTS)
        if not files:
            errors.append(f"[EMPTY-SPLIT] Media split '{sname}' ({sdir.name}/) has 0 supported files.")
            continue
        hashes: Dict[str, str] = {}
        within_dups = 0
        class_counts: Counter = Counter()
        resolutions: Counter = Counter()
        ext_counts: Counter = Counter()

        for fp in files:
            ext = fp.suffix.lower()
            ext_counts[ext] += 1
            rel = fp.relative_to(sdir)
            if len(rel.parts) >= 2:
                class_counts[rel.parts[0]] += 1
            sz = fp.stat().st_size
            if sz == 0:
                errors.append(f"[CORRUPTED-FILE] '{sname}/{rel.as_posix()}' is 0 bytes!")
                continue
            if ext in (".png", ".jpg", ".jpeg"):
                dims, hdr_err = _inspect_image_header(fp)
                if hdr_err:
                    errors.append(f"[INVALID-IMAGE-HEADER] '{sname}/{rel.as_posix()}': {hdr_err}!")
                elif dims:
                    resolutions[f"{dims[0]}x{dims[1]}"] += 1
            digest = sha256_file(fp)
            if digest in hashes:
                within_dups += 1
            else:
                hashes[digest] = rel.as_posix()

        split_hashes[sname] = hashes
        if within_dups > 0:
            warnings.append(f"[WITHIN-SPLIT-DUP] Media split '{sname}' has {within_dups} binary-identical duplicate file(s).")
        imbalance_ratio = 1.0
        if len(class_counts) >= 2:
            mc = class_counts.most_common()
            imbalance_ratio = round(mc[0][1] / max(1, mc[-1][1]), 2)
            if imbalance_ratio >= 5.0:
                warnings.append(f"[CLASS-IMBALANCE] Media split '{sname}' class folders have {imbalance_ratio}:1 skew ({dict(mc[:4])}).")

        split_stats[sname] = {
            "file": f"{sdir.name}/",
            "rows": len(files),
            "columns": sorted(ext_counts.keys()),
            "missing_pct": 0.0,
            "within_split_duplicates": within_dups,
            "imbalance_ratio": imbalance_ratio,
            "label_distribution": dict(class_counts.most_common(12)),
            "top_resolutions": dict(resolutions.most_common(5)),
            "sha256": hashlib.sha256("".join(sorted(hashes.keys())).encode("utf-8")).hexdigest(),
        }

    leakage: Dict[str, Any] = {}
    for sa, sb in (("train", "test"), ("val", "test"), ("train", "val")):
        if sa not in split_hashes or sb not in split_hashes:
            continue
        ov = set(split_hashes[sa].keys()) & set(split_hashes[sb].keys())
        leakage[f"{sa}_vs_{sb}"] = {"exact_feature_overlap": len(ov), "normalized_text_overlap": 0, "id_overlap": 0, "ngram_overlap": 0}
        if ov:
            sample_ex = [f"{split_hashes[sa][h]} == {split_hashes[sb][h]}" for h in list(ov)[:3]]
            errors.append(f"[MEDIA-LEAKAGE-EXACT] {len(ov)} binary-identical file(s) leak across '{sa}' and '{sb}' (e.g., {sample_ex})!")

    res = {
        "mode": "media_folder",
        "passed": len(errors) == 0,
        "splits_audited": len(split_stats),
        "splits": split_stats,
        "leakage": leakage,
        "errors": errors,
        "warnings": warnings,
    }
    if card_out:
        card_out.parent.mkdir(parents=True, exist_ok=True)
        card_out.write_text(render_dataset_card_md(res), encoding="utf-8")
        res["dataset_card"] = str(card_out)
    return res


def audit_dataset(
    data_target: Optional[Path] = None,
    train_path: Optional[Path] = None,
    val_path: Optional[Path] = None,
    test_path: Optional[Path] = None,
    label_col: str = "",
    text_col: str = "",
    id_col: str = "",
    time_col: str = "",
    ngram_n: int = 8,
    card_out: Optional[Path] = None,
    croissant_out: Optional[Path] = None,
    dataset_name: str = "",
) -> Dict[str, Any]:
    """Deep forensic audit across tabular/text splits OR unstructured media/code folders."""
    splits: Dict[str, Path] = {}
    if train_path:
        splits["train"] = train_path
    if val_path:
        splits["val"] = val_path
    if test_path:
        splits["test"] = test_path

    if data_target and not splits:
        p = data_target.resolve()
        if p.is_file():
            splits["full"] = p
        elif p.is_dir():
            files = sorted([f for f in p.iterdir() if f.is_file() and f.suffix.lower() in TABULAR_EXTS])
            for f in files:
                low = f.stem.lower()
                if "train" in low and "train" not in splits:
                    splits["train"] = f
                elif ("val" in low or "dev" in low or "valid" in low) and "val" not in splits:
                    splits["val"] = f
                elif ("test" in low or "eval" in low) and "test" not in splits:
                    splits["test"] = f
            if not splits and files:
                for f in files[:4]:
                    splits[f.stem] = f
            if not splits:
                # Auto-detect unstructured image / audio / code folder datasets!
                media_hits = [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in MEDIA_EXTS]
                if media_hits:
                    res_m = audit_media_dataset(p, card_out=card_out)
                    if croissant_out:
                        export_croissant_jsonld(res_m, croissant_out, dataset_name=dataset_name or p.name)
                        res_m["croissant_json"] = str(croissant_out)
                    return res_m

    errors: List[str] = []
    warnings: List[str] = []
    if not splits:
        errors.append("[NO-DATA-FILES] No supported tabular (.csv/.tsv/.jsonl/.json) or media/code dataset files found.")
        return {"passed": False, "errors": errors, "warnings": warnings, "splits": {}}

    split_stats: Dict[str, Dict[str, Any]] = {}
    split_rows_cache: Dict[str, Tuple[List[str], List[Dict[str, str]]]] = {}
    base_cols: Optional[Set[str]] = None
    eff_label = label_col

    for sname, spath in splits.items():
        if not spath.exists():
            errors.append(f"[MISSING-SPLIT] Split '{sname}' file not found: {spath}")
            continue
        cols, rows, load_warns = _load_tabular_records(spath)
        warnings.extend(load_warns)
        split_rows_cache[sname] = (cols, rows)

        if not rows:
            errors.append(f"[EMPTY-SPLIT] Split '{sname}' ({spath.name}) contains 0 rows!")
            continue

        if base_cols is None:
            base_cols = set(cols)
        elif set(cols) != base_cols:
            diff = sorted(set(cols) ^ base_cols)
            errors.append(f"[SPLIT-SCHEMA-DRIFT] Split '{sname}' columns differ from primary split: {diff[:8]}")

        if not eff_label:
            for cand in ("label", "target", "class", "y", "category", "is_vuln", "answer"):
                if cand in cols:
                    eff_label = cand
                    break

        missing_by_col: Counter = Counter()
        nan_inf_cells = 0
        mojibake_hits = 0
        col_unique: Dict[str, Set[str]] = {c: set() for c in cols}
        numeric_cols: Dict[str, List[float]] = defaultdict(list)
        label_counts: Counter = Counter()
        pii_hits: Counter = Counter()
        exact_hashes: Counter = Counter()
        feat_to_labels: Dict[str, Set[str]] = defaultdict(set)
        feat_cols = [c for c in cols if c != eff_label]

        for idx, r in enumerate(rows):
            row_sig = json.dumps([r.get(c, "") for c in cols], ensure_ascii=False)
            exact_hashes[hashlib.sha1(row_sig.encode("utf-8")).hexdigest()] += 1
            if eff_label and eff_label in r:
                lbl_val = r[eff_label].strip() or "<EMPTY>"
                label_counts[lbl_val] += 1
                f_sig = hashlib.sha1(json.dumps([r.get(c, "") for c in feat_cols], ensure_ascii=False).encode("utf-8")).hexdigest()
                feat_to_labels[f_sig].add(lbl_val)
            for c in cols:
                val = r.get(c, "").strip()
                low = val.lower()
                if low in MISSING_TOKENS:
                    missing_by_col[c] += 1
                if low in NAN_INF_TOKENS:
                    nan_inf_cells += 1
                if MOJIBAKE_RE.search(val):
                    mojibake_hits += 1
                if len(col_unique[c]) <= 6:
                    col_unique[c].add(val)
                if idx < 5000:
                    fv = _try_float(val)
                    if fv is not None:
                        numeric_cols[c].append(fv)
                if idx < 2000 and val:
                    for pii_lbl, pii_re in PII_PATTERNS:
                        if pii_re.search(val):
                            pii_hits[pii_lbl] += 1

        total_cells = max(1, len(rows) * max(1, len(cols)))
        total_missing = sum(missing_by_col.values())
        miss_pct = round(100.0 * total_missing / total_cells, 2)
        if nan_inf_cells > 0:
            errors.append(f"[NAN-INF-VALUES] Split '{sname}' contains {nan_inf_cells} explicit NaN/Inf cell(s) — clean before training!")
        if total_missing > 0:
            warnings.append(f"[MISSING-VALUES] Split '{sname}' has {total_missing} missing/null cells ({miss_pct}%), top cols: {dict(missing_by_col.most_common(4))}")
        if mojibake_hits > 0:
            warnings.append(f"[ENCODING-MOJIBAKE] Split '{sname}' has {mojibake_hits} garbled/replacement character cell(s) — verify UTF-8 vs GBK decoding!")

        # Contradictory label noise (identical features mapped to >=2 different labels!)
        conflicting = sum(1 for lbls in feat_to_labels.values() if len(lbls) >= 2)
        if conflicting > 0:
            errors.append(f"[LABEL-CONFLICT] Split '{sname}' has {conflicting} identical feature sample(s) assigned contradictory labels!")

        # Direct feature-to-target leakage check (Pearson |r| >= 0.98 or deterministic 1-to-1 lookup!)
        if eff_label and len(rows) >= 8:
            y_floats = [_try_float(r.get(eff_label, "")) for r in rows[:5000]]
            valid_y = all(v is not None for v in y_floats)
            for fc in feat_cols:
                if fc in (id_col, time_col):
                    continue
                # 1. Numeric Pearson |r| >= 0.98
                if valid_y:
                    x_floats = [_try_float(r.get(fc, "")) for r in rows[:5000]]
                    pairs = [(x, y) for x, y in zip(x_floats, y_floats) if x is not None and y is not None]
                    if len(pairs) >= 8:
                        r_val = _pearson_r([p[0] for p in pairs], [p[1] for p in pairs])
                        if r_val is not None and abs(r_val) >= 0.95:
                            warnings.append(f"[TARGET-LEAKAGE-SUSPECT] Split '{sname}' feature '{fc}' has |r|={abs(r_val):.3f} with label '{eff_label}' — verify it does not leak target!")
                            continue
                # 2. Categorical near-perfect 1-to-1 proxy (low cardinality 2..10 mapping purely to single label)
                val_to_lbls: Dict[str, Set[str]] = defaultdict(set)
                for r in rows[:5000]:
                    fv = r.get(fc, "").strip()
                    lv = r.get(eff_label, "").strip()
                    if fv and lv:
                        val_to_lbls[fv].add(lv)
                if 2 <= len(val_to_lbls) <= min(10, len(label_counts) + 1) and len(label_counts) >= 2:
                    if all(len(ls) == 1 for ls in val_to_lbls.values()) and len({next(iter(ls)) for ls in val_to_lbls.values()}) >= 2:
                        warnings.append(f"[TARGET-LEAKAGE-SUSPECT] Split '{sname}' categorical column '{fc}' maps 1-to-1 deterministically to '{eff_label}' — check for target leakage!")

        # Extreme numeric outlier scan (>5 SD)
        for nc, vals in numeric_cols.items():
            if nc in (eff_label, id_col, time_col) or len(vals) < 12:
                continue
            mean_v = sum(vals) / len(vals)
            sd_v = math.sqrt(sum((x - mean_v) ** 2 for x in vals) / len(vals))
            if sd_v > 0:
                outliers = [x for x in vals if abs(x - mean_v) > 5.0 * sd_v]
                if outliers:
                    warnings.append(f"[NUMERIC-OUTLIERS] Split '{sname}' col '{nc}' has {len(outliers)} extreme outlier(s) >5 SD (max={max(outliers):.3g}).")

        const_cols = [c for c, u in col_unique.items() if len(u) <= 1 and len(rows) >= 5]
        if const_cols:
            warnings.append(f"[CONSTANT-COL] Split '{sname}' has zero-variance constant column(s): {const_cols[:6]}")

        within_dups = sum(cnt - 1 for cnt in exact_hashes.values() if cnt > 1)
        if within_dups > 0:
            warnings.append(f"[WITHIN-SPLIT-DUP] Split '{sname}' contains {within_dups} duplicate row(s).")

        imbalance_ratio = 1.0
        if len(label_counts) >= 2:
            mc = label_counts.most_common()
            imbalance_ratio = round(mc[0][1] / max(1, mc[-1][1]), 2)
            if imbalance_ratio >= 5.0:
                warnings.append(
                    f"[CLASS-IMBALANCE] Split '{sname}' label '{eff_label}' has {imbalance_ratio}:1 skew "
                    f"({mc[0][0]}={mc[0][1]} vs {mc[-1][0]}={mc[-1][1]}) — report Macro-F1 / AUROC / AUPRC, not Accuracy alone!"
                )

        if pii_hits:
            warnings.append(f"[PII-DETECTED] Split '{sname}' matched potential PII patterns: {dict(pii_hits)} — scrub before public release!")

        split_stats[sname] = {
            "file": str(spath.name),
            "bytes": spath.stat().st_size,
            "sha256": sha256_file(spath),
            "rows": len(rows),
            "columns": cols,
            "missing_cells": total_missing,
            "missing_pct": miss_pct,
            "nan_inf_cells": nan_inf_cells,
            "label_conflicts": conflicting,
            "within_split_duplicates": within_dups,
            "label_col": eff_label or None,
            "label_distribution": dict(label_counts.most_common(12)),
            "imbalance_ratio": imbalance_ratio,
        }

    # Cross-split Leakage, N-gram Contamination & Distribution Drift Checks
    leakage_summary: Dict[str, Any] = {}
    for sa, sb in (("train", "test"), ("val", "test"), ("train", "val")):
        if sa not in split_rows_cache or sb not in split_rows_cache:
            continue
        cols_a, rows_a = split_rows_cache[sa]
        cols_b, rows_b = split_rows_cache[sb]
        shared_cols = [c for c in cols_a if c in set(cols_b)]
        feat_cols = [c for c in shared_cols if c != eff_label]
        norm_cols = [text_col] if (text_col and text_col in shared_cols) else (feat_cols or shared_cols)

        exact_a = {hashlib.sha1(json.dumps([r.get(c, "") for c in feat_cols], ensure_ascii=False).encode("utf-8")).hexdigest() for r in rows_a}
        exact_b = {hashlib.sha1(json.dumps([r.get(c, "") for c in feat_cols], ensure_ascii=False).encode("utf-8")).hexdigest() for r in rows_b}
        exact_overlap = len(exact_a & exact_b)

        norm_a = {_norm_text(" ".join(r.get(c, "") for c in norm_cols)) for r in rows_a} - {""}
        norm_b = {_norm_text(" ".join(r.get(c, "") for c in norm_cols)) for r in rows_b} - {""}
        norm_overlap = len(norm_a & norm_b)

        # k-gram substring contamination check (catches test prompts embedded inside longer train docs!)
        ngram_hits = 0
        if ngram_n >= 4:
            train_grams: Set[str] = set()
            for r in rows_a[:15000]:
                train_grams.update(_extract_ngrams(" ".join(r.get(c, "") for c in norm_cols), n=ngram_n))
            if train_grams:
                for r in rows_b[:5000]:
                    t_str = _norm_text(" ".join(r.get(c, "") for c in norm_cols))
                    if t_str in norm_a:
                        continue  # already counted under exact/normalized
                    b_grams = _extract_ngrams(t_str, n=ngram_n)
                    if b_grams and (b_grams & train_grams):
                        ngram_hits += 1

        id_overlap = 0
        if id_col and id_col in shared_cols:
            ids_a = {r.get(id_col, "").strip() for r in rows_a if r.get(id_col, "").strip()}
            ids_b = {r.get(id_col, "").strip() for r in rows_b if r.get(id_col, "").strip()}
            id_overlap = len(ids_a & ids_b)

        leakage_summary[f"{sa}_vs_{sb}"] = {
            "exact_feature_overlap": exact_overlap,
            "normalized_text_overlap": norm_overlap,
            "ngram_overlap": ngram_hits,
            "id_overlap": id_overlap,
        }
        if exact_overlap > 0:
            errors.append(f"[DATA-LEAKAGE-EXACT] {exact_overlap} identical feature row(s) leak across '{sa}' and '{sb}'!")
        elif norm_overlap > 0:
            errors.append(f"[DATA-LEAKAGE-NORMALIZED] {norm_overlap} near-duplicate/normalized row(s) leak across '{sa}' and '{sb}'!")
        if ngram_hits > 0:
            warnings.append(f"[NGRAM-CONTAMINATION] {ngram_hits} '{sb}' example(s) share >={ngram_n}-gram spans with '{sa}' — audit for benchmark contamination!")
        if id_overlap > 0:
            errors.append(f"[ID-LEAKAGE] {id_overlap} entity ID(s) in '{id_col}' overlap across '{sa}' and '{sb}' (use group split)!")

        # Temporal Future-Leakage
        if time_col and time_col in shared_cols and sa == "train" and sb in ("val", "test"):
            ta = sorted(t for t in (_parse_sortable_time(r.get(time_col, "")) for r in rows_a) if t)
            tb = sorted(t for t in (_parse_sortable_time(r.get(time_col, "")) for r in rows_b) if t)
            if ta and tb and ta[-1] > tb[0]:
                errors.append(
                    f"[TEMPORAL-LEAKAGE] '{sa}' max `{time_col}` ({ta[-1]}) > '{sb}' min `{time_col}` ({tb[0]}) — future info leaks into training!"
                )

        # Train-vs-Test Label Prior & Text Length Distribution Shift
        if sa == "train" and sb == "test":
            dist_a = split_stats.get(sa, {}).get("label_distribution", {})
            dist_b = split_stats.get(sb, {}).get("label_distribution", {})
            if dist_a and dist_b:
                tot_a = max(1, sum(dist_a.values()))
                tot_b = max(1, sum(dist_b.values()))
                max_diff = max(abs(dist_a.get(k, 0) / tot_a - dist_b.get(k, 0) / tot_b) for k in set(dist_a) | set(dist_b))
                if max_diff >= 0.25:
                    warnings.append(f"[LABEL-SHIFT] Train vs Test label prior shifts by {round(max_diff * 100, 1)} pp — verify stratified vs OOD split intent.")
            if text_col and text_col in shared_cols:
                len_a = [len(r.get(text_col, "").split()) for r in rows_a[:5000] if r.get(text_col, "").strip()]
                len_b = [len(r.get(text_col, "").split()) for r in rows_b[:5000] if r.get(text_col, "").strip()]
                if len_a and len_b:
                    ma, mb = sum(len_a) / len(len_a), sum(len_b) / len(len_b)
                    ratio = max(ma, mb) / max(0.1, min(ma, mb))
                    if ratio >= 2.5:
                        warnings.append(f"[LENGTH-SHIFT] Mean `{text_col}` length shifts {ratio:.1f}x across train ({ma:.1f}w) vs test ({mb:.1f}w).")

    result: Dict[str, Any] = {
        "mode": "tabular",
        "passed": len(errors) == 0,
        "splits_audited": len(split_stats),
        "splits": split_stats,
        "leakage": leakage_summary,
        "errors": errors,
        "warnings": warnings,
    }

    if card_out:
        card_out.parent.mkdir(parents=True, exist_ok=True)
        card_out.write_text(render_dataset_card_md(result), encoding="utf-8")
        result["dataset_card"] = str(card_out)
    if croissant_out:
        dname = dataset_name or (data_target.name if data_target else "cs_research_dataset")
        export_croissant_jsonld(result, croissant_out, dataset_name=dname)
        result["croissant_json"] = str(croissant_out)
    return result


# ==============================================================================
# 3. Non-Destructive Cleaner (`--clean`) & Leakage-Proof Splitter (`--split`)
# ==============================================================================
def clean_dataset_splits(
    train_path: Path,
    test_path: Path,
    out_dir: Path,
    val_path: Optional[Path] = None,
    label_col: str = "",
    text_col: str = "",
    leak_policy: str = "drop-from-train",
) -> Dict[str, Any]:
    """Non-destructively deduplicate, drop NaN/Inf & eliminate train/val/test leakage with full manifest."""
    out_dir.mkdir(parents=True, exist_ok=True)
    splits_in = {"train": train_path, "test": test_path}
    if val_path:
        splits_in["val"] = val_path

    loaded: Dict[str, Tuple[List[str], List[Dict[str, str]]]] = {}
    for sname, sp in splits_in.items():
        cols, rows, _ = _load_tabular_records(sp)
        loaded[sname] = (cols, rows)

    cols = loaded["train"][0]
    feat_cols = [c for c in cols if c != label_col]
    key_cols = [text_col] if (text_col and text_col in cols) else feat_cols

    def row_fp(r: Dict[str, str]) -> str:
        return _norm_text(" ".join(r.get(c, "") for c in key_cols))

    def has_nan_inf(r: Dict[str, str]) -> bool:
        return any((r.get(c, "").strip().lower() in NAN_INF_TOKENS) for c in cols)

    manifest: Dict[str, Any] = {"policy": leak_policy, "splits": {}, "outputs": {}}
    cleaned: Dict[str, List[Dict[str, str]]] = {}

    # Step 1: Drop NaN/Inf + within-split dedup
    for sname, (_, rows) in loaded.items():
        seen: Set[str] = set()
        kept: List[Dict[str, str]] = []
        dropped_nan = 0
        dropped_dup = 0
        for r in rows:
            if has_nan_inf(r):
                dropped_nan += 1
                continue
            fp = row_fp(r)
            if fp and fp in seen:
                dropped_dup += 1
                continue
            if fp:
                seen.add(fp)
            kept.append(r)
        cleaned[sname] = kept
        manifest["splits"][sname] = {"raw_rows": len(rows), "dropped_nan_inf": dropped_nan, "dropped_within_dup": dropped_dup, "dropped_cross_leak": 0}

    # Step 2: Eliminate cross-split leakage (default preserves canonical test split!)
    test_fps = {row_fp(r) for r in cleaned["test"] if row_fp(r)}
    if leak_policy == "drop-from-train":
        for sname in [s for s in ("train", "val") if s in cleaned]:
            before = len(cleaned[sname])
            cleaned[sname] = [r for r in cleaned[sname] if row_fp(r) not in test_fps]
            manifest["splits"][sname]["dropped_cross_leak"] += before - len(cleaned[sname])
        if "val" in cleaned:
            val_fps = {row_fp(r) for r in cleaned["val"] if row_fp(r)}
            before = len(cleaned["train"])
            cleaned["train"] = [r for r in cleaned["train"] if row_fp(r) not in val_fps]
            manifest["splits"]["train"]["dropped_cross_leak"] += before - len(cleaned["train"])
    else:  # drop-from-test
        train_fps = {row_fp(r) for r in cleaned["train"] if row_fp(r)}
        for sname in [s for s in ("val", "test") if s in cleaned]:
            before = len(cleaned[sname])
            cleaned[sname] = [r for r in cleaned[sname] if row_fp(r) not in train_fps]
            manifest["splits"][sname]["dropped_cross_leak"] += before - len(cleaned[sname])

    # Step 3: Write cleaned files & SHA-256 manifest
    for sname, rows in cleaned.items():
        dst = out_dir / splits_in[sname].name
        _write_tabular_records(dst, cols, rows)
        manifest["splits"][sname]["clean_rows"] = len(rows)
        manifest["splits"][sname]["sha256"] = sha256_file(dst)
        manifest["outputs"][sname] = str(dst)

    man_p = out_dir / "cleaning_manifest.json"
    man_p.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest["manifest_path"] = str(man_p)
    manifest["passed"] = True
    return manifest


def split_dataset_leakage_proof(
    input_path: Path,
    out_dir: Path,
    strategy: str = "stratified",
    ratios: Tuple[float, float, float] = (0.8, 0.1, 0.1),
    label_col: str = "",
    id_col: str = "",
    time_col: str = "",
    seed: int = 42,
) -> Dict[str, Any]:
    """Dedup-first leakage-proof dataset splitter supporting stratified, group, temporal, and random modes."""
    cols, raw_rows, _ = _load_tabular_records(input_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    r_tr, r_va, r_te = ratios
    tot_r = r_tr + r_va + r_te
    r_tr, r_va, r_te = r_tr / tot_r, r_va / tot_r, r_te / tot_r

    # Mandatory dedup before splitting so identical rows can NEVER straddle train/test!
    seen: Set[str] = set()
    rows: List[Dict[str, str]] = []
    for r in raw_rows:
        sig = _norm_text(" ".join(r.get(c, "") for c in cols if c != label_col))
        if sig and sig in seen:
            continue
        if sig:
            seen.add(sig)
        rows.append(r)

    rng = random.Random(seed)
    tr_rows: List[Dict[str, str]] = []
    va_rows: List[Dict[str, str]] = []
    te_rows: List[Dict[str, str]] = []

    if strategy == "temporal":
        if not time_col or time_col not in cols:
            raise ValueError(f"--time-col is required for temporal split (available cols: {cols})")
        rows.sort(key=lambda r: _parse_sortable_time(r.get(time_col, "")) or "")
        n = len(rows)
        i1 = int(round(n * r_tr))
        i2 = int(round(n * (r_tr + r_va)))
        tr_rows, va_rows, te_rows = rows[:i1], rows[i1:i2], rows[i2:]

    elif strategy == "group":
        if not id_col or id_col not in cols:
            raise ValueError(f"--id-col is required for group split (available cols: {cols})")
        groups: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        for r in rows:
            groups[r.get(id_col, "").strip() or "_EMPTY_"].append(r)
        gkeys = list(groups.keys())
        rng.shuffle(gkeys)
        n = len(rows)
        t_tr, t_va = n * r_tr, n * r_va
        for gk in gkeys:
            g_items = groups[gk]
            if len(tr_rows) < t_tr or (not tr_rows):
                tr_rows.extend(g_items)
            elif r_va > 0 and len(va_rows) < t_va:
                va_rows.extend(g_items)
            else:
                te_rows.extend(g_items)

    elif strategy == "stratified":
        eff_lbl = label_col or next((c for c in ("label", "target", "class", "y") if c in cols), "")
        if not eff_lbl or eff_lbl not in cols:
            raise ValueError(f"--label-col is required for stratified split (available cols: {cols})")
        by_lbl: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        for r in rows:
            by_lbl[r.get(eff_lbl, "").strip()].append(r)
        for _, grp in sorted(by_lbl.items()):
            rng.shuffle(grp)
            ng = len(grp)
            n_te = max(1, int(round(ng * r_te))) if (r_te > 0 and ng >= 3) else 0
            n_va = max(1, int(round(ng * r_va))) if (r_va > 0 and ng - n_te >= 2) else 0
            n_tr = max(0, ng - n_te - n_va)
            tr_rows.extend(grp[:n_tr])
            va_rows.extend(grp[n_tr : n_tr + n_va])
            te_rows.extend(grp[n_tr + n_va :])
        rng.shuffle(tr_rows)
        rng.shuffle(va_rows)
        rng.shuffle(te_rows)

    else:  # random
        rng.shuffle(rows)
        n = len(rows)
        i1 = int(round(n * r_tr))
        i2 = int(round(n * (r_tr + r_va)))
        tr_rows, va_rows, te_rows = rows[:i1], rows[i1:i2], rows[i2:]

    ext = input_path.suffix.lower() if input_path.suffix.lower() in TABULAR_EXTS else ".csv"
    out_train = out_dir / f"train{ext}"
    out_test = out_dir / f"test{ext}"
    _write_tabular_records(out_train, cols, tr_rows)
    _write_tabular_records(out_test, cols, te_rows)
    out_val = None
    if va_rows:
        out_val = out_dir / f"val{ext}"
        _write_tabular_records(out_val, cols, va_rows)

    # Immediately self-verify 0 leakage!
    verify = audit_dataset(
        train_path=out_train, val_path=out_val, test_path=out_test,
        label_col=label_col, id_col=id_col, time_col=time_col,
        card_out=out_dir / "dataset_card.md",
    )
    return {
        "strategy": strategy,
        "seed": seed,
        "raw_rows": len(raw_rows),
        "deduped_rows": len(rows),
        "counts": {"train": len(tr_rows), "val": len(va_rows), "test": len(te_rows)},
        "outputs": {"train": str(out_train), "val": str(out_val) if out_val else None, "test": str(out_test)},
        "post_split_audit_passed": verify["passed"],
        "post_split_errors": verify["errors"],
        "passed": verify["passed"],
    }


# ==============================================================================
# 4. Inter-Annotator Agreement (Cohen's k, Fleiss' k, Krippendorff's alpha)
# ==============================================================================
def compute_iaa(csv_path: Path, rater_cols: Optional[List[str]] = None, ordinal: bool = False) -> Dict[str, Any]:
    """Compute exact Cohen's kappa, Fleiss' kappa & Krippendorff's alpha (nominal/ordinal) with 0 dependencies."""
    cols, rows, _ = _load_tabular_records(csv_path)
    if not rater_cols:
        skip = {"id", "item_id", "sample_id", "text", "prompt", "doc_id"}
        rater_cols = [c for c in cols if c.lower() not in skip]
    if len(rater_cols) < 2:
        raise ValueError(f"Need >=2 annotator columns for IAA (found {rater_cols}).")

    matrix: List[List[Optional[str]]] = []
    categories_set: Set[str] = set()
    for r in rows:
        vals: List[Optional[str]] = []
        for c in rater_cols:
            v = r.get(c, "").strip()
            if v.lower() in MISSING_TOKENS:
                vals.append(None)
            else:
                vals.append(v)
                categories_set.add(v)
        if sum(1 for v in vals if v is not None) >= 2:
            matrix.append(vals)

    if not matrix:
        raise ValueError("No items with >=2 non-missing annotations found.")

    cats = sorted(categories_set, key=lambda x: (0, float(x)) if _try_float(x) is not None else (1, x))
    cat_idx = {c: i for i, c in enumerate(cats)}
    k_cats = len(cats)
    n_items = len(matrix)

    # Raw pairwise percent agreement
    agree_pairs = 0
    total_pairs = 0
    for row in matrix:
        present = [v for v in row if v is not None]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                total_pairs += 1
                if present[i] == present[j]:
                    agree_pairs += 1
    pct_agree = round(agree_pairs / max(1, total_pairs), 4)

    # 1. Cohen's kappa (exact when exactly 2 raters)
    cohen_kappa: Optional[float] = None
    if len(rater_cols) == 2:
        complete = [(r[0], r[1]) for r in matrix if r[0] is not None and r[1] is not None]
        if complete:
            nc = len(complete)
            po = sum(1 for a, b in complete if a == b) / nc
            c1 = Counter(a for a, _ in complete)
            c2 = Counter(b for _, b in complete)
            pe = sum((c1[c] / nc) * (c2[c] / nc) for c in cats)
            cohen_kappa = round(1.0 if (1.0 - pe) == 0 else (po - pe) / (1.0 - pe), 4)

    # 2. Fleiss' kappa (complete rows across all m raters)
    fleiss_kappa: Optional[float] = None
    complete_rows = [r for r in matrix if all(v is not None for v in r)]
    if complete_rows and len(rater_cols) >= 2:
        N = len(complete_rows)
        m = len(rater_cols)
        p_j = [0.0] * k_cats
        P_i_sum = 0.0
        for r in complete_rows:
            cnt = Counter(r)
            for j, c in enumerate(cats):
                p_j[j] += cnt[c]
            P_i_sum += (sum(cnt[c] * (cnt[c] - 1) for c in cats)) / (m * (m - 1))
        p_bar = P_i_sum / N
        pe_f = sum((x / (N * m)) ** 2 for x in p_j)
        fleiss_kappa = round(1.0 if (1.0 - pe_f) == 0 else (p_bar - pe_f) / (1.0 - pe_f), 4)

    # 3. Krippendorff's alpha (handles missing annotations cleanly; nominal or ordinal)
    # Build symmetric coincidence matrix O[c][k]
    O = [[0.0] * k_cats for _ in range(k_cats)]
    for row in matrix:
        present = [v for v in row if v is not None]
        m_u = len(present)
        if m_u < 2:
            continue
        for i in range(m_u):
            for j in range(m_u):
                if i == j:
                    continue
                O[cat_idx[present[i]]][cat_idx[present[j]]] += 1.0 / (m_u - 1)
    n_c = [sum(O[i]) for i in range(k_cats)]
    n_tot = sum(n_c)

    def metric_dist_sq(i: int, j: int) -> float:
        if i == j:
            return 0.0
        if not ordinal:
            return 1.0
        lo, hi = (i, j) if i < j else (j, i)
        mid = sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[lo] + n_c[hi]) / 2.0
        return mid * mid

    Do = sum(O[i][j] * metric_dist_sq(i, j) for i in range(k_cats) for j in range(k_cats))
    De = sum(n_c[i] * n_c[j] * metric_dist_sq(i, j) for i in range(k_cats) for j in range(k_cats)) / max(1.0, n_tot - 1.0)
    krip_alpha = round(1.0 if De == 0.0 else 1.0 - (Do / De), 4)

    primary = cohen_kappa if cohen_kappa is not None else krip_alpha
    if primary >= 0.81:
        interp = "Almost Perfect (>=0.81)"
    elif primary >= 0.61:
        interp = "Substantial (0.61-0.80)"
    elif primary >= 0.41:
        interp = "Moderate (0.41-0.60)"
    elif primary >= 0.21:
        interp = "Fair (0.21-0.40)"
    else:
        interp = "Poor / Slight (<=0.20)"

    warnings = []
    if primary < 0.60:
        warnings.append(f"[LOW-IAA] Primary agreement={primary} ({interp}) < 0.60 — refine annotation guidelines & adjudicate disagreements before freezing benchmark!")

    return {
        "items_evaluated": n_items,
        "raters": rater_cols,
        "categories": cats,
        "pairwise_agreement_pct": round(pct_agree * 100.0, 2),
        "cohen_kappa": cohen_kappa,
        "fleiss_kappa": fleiss_kappa,
        "krippendorff_alpha": krip_alpha,
        "krippendorff_level": "ordinal" if ordinal else "nominal",
        "interpretation": interp,
        "warnings": warnings,
        "passed": primary >= 0.60,
    }


# ==============================================================================
# 5. Datasheet Markdown & MLCommons Croissant 1.0 JSON-LD Exporters
# ==============================================================================
def render_dataset_card_md(res: Dict[str, Any]) -> str:
    today = datetime.date.today().isoformat()
    lines = [
        "# Dataset Provenance Card & Forensic Audit (`Datasheet`)",
        "",
        f"- **Audited**: `{today}` · **Mode**: `{res.get('mode', 'tabular')}` · **Gate Verdict**: `{'PASS' if res['passed'] else 'BLOCKED'}` · **Errors**: `{len(res['errors'])}` · **Warnings**: `{len(res['warnings'])}`",
        "- **License & Ethics / IRB**: `[TODO: confirm license e.g. MIT/CC-BY/DUA & IRB approval if human data]`",
        "",
        "## 1. Split Provenance & Cryptographic Fingerprints",
        "| Split | Path | Rows/Files | Cols/Exts | Missing % | Dups | Imbalance | SHA-256 (first 16) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for sname, st in res.get("splits", {}).items():
        lines.append(
            f"| `{sname}` | `{st['file']}` | {st['rows']:,} | {len(st.get('columns', []))} | {st.get('missing_pct', 0.0)}% "
            f"| {st.get('within_split_duplicates', 0)} | {st.get('imbalance_ratio', 1.0)}:1 | `{st['sha256'][:16]}` |"
        )
    if res.get("leakage"):
        lines.extend([
            "",
            "## 2. Cross-Split Leakage & Contamination Verification",
            "| Pair | Exact Overlap | Normalized Overlap | N-gram Hits | ID Overlap | Status |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ])
        for pair, lk in res["leakage"].items():
            ok = lk["exact_feature_overlap"] == 0 and lk["normalized_text_overlap"] == 0 and lk["id_overlap"] == 0
            lines.append(
                f"| `{pair}` | {lk['exact_feature_overlap']} | {lk['normalized_text_overlap']} | {lk.get('ngram_overlap', 0)} | {lk['id_overlap']} | `{'CLEAN' if ok else 'LEAK'}` |"
            )
    if res["errors"] or res["warnings"]:
        lines.extend(["", "## 3. Forensic Audit Findings"])
        for e in res["errors"]:
            lines.append(f"- **ERROR**: {e}")
        for w in res["warnings"]:
            lines.append(f"- **WARN**: {w}")
    return "\n".join(lines) + "\n"


def export_croissant_jsonld(audit_res: Dict[str, Any], out_path: Path, dataset_name: str = "cs_research_dataset", license_url: str = "https://creativecommons.org/licenses/by/4.0/") -> Path:
    """Export MLCommons Croissant 1.0 JSON-LD metadata (NeurIPS Datasets & Benchmarks standard)."""
    dist = []
    record_sets = []
    for sname, st in audit_res.get("splits", {}).items():
        fid = f"file_{sname}"
        fname = st["file"]
        enc = "text/csv" if fname.endswith(".csv") else ("application/jsonl" if fname.endswith(".jsonl") else "application/octet-stream")
        dist.append({
            "@type": "cr:FileObject",
            "@id": fid,
            "name": fname,
            "contentUrl": fname,
            "encodingFormat": enc,
            "sha256": st["sha256"],
        })
        fields = [
            {
                "@type": "cr:Field",
                "@id": f"{sname}/{col}",
                "name": col,
                "dataType": "sc:Text",
                "source": {"fileObject": {"@id": fid}, "extract": {"column": col}},
            }
            for col in st.get("columns", [])[:40]
        ]
        record_sets.append({"@type": "cr:RecordSet", "@id": f"records_{sname}", "name": sname, "field": fields})

    croissant = {
        "@context": {
            "@language": "en",
            "@vocab": "https://schema.org/",
            "cr": "http://mlcommons.org/croissant/",
            "sc": "https://schema.org/",
            "conformsTo": "http://purl.org/dc/terms/conformsTo",
            "fileObject": "cr:fileObject",
            "recordSet": "cr:recordSet",
            "field": "cr:field",
            "source": "cr:source",
            "extract": "cr:extract",
            "column": "cr:column",
            "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
        },
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": dataset_name,
        "description": f"Audited CS research dataset (splits={audit_res.get('splits_audited', 0)}, leakage_audit_passed={audit_res.get('passed')}).",
        "datePublished": datetime.date.today().isoformat(),
        "license": license_url,
        "distribution": dist,
        "recordSet": record_sets,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(croissant, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="CS Dataset Discovery, Deep Leakage Forensics, Cleaning, Splitting, IAA & Croissant Exporter (v2.0).")
    parser.add_argument("--catalog", action="store_true", help="List curated 10-subfield CS benchmarks")
    parser.add_argument("--subfield", "-s", default="", help="Subfield filter (SYS/NET/SEC/SEPL/DBDM/THEORY/GM/AI/HCI/CROSS)")
    parser.add_argument("--search", default="", help="Keyword filter + live HuggingFace Hub dataset search")
    parser.add_argument("--offline", action="store_true", help="Skip live HuggingFace Hub query")
    parser.add_argument("--download-script", type=Path, default=None, help="Generate reproducible mirror-ready download script")
    parser.add_argument("--dataset-id", default="", help="HuggingFace dataset ID for --download-script")

    parser.add_argument("--audit", nargs="?", const="__FLAG__", default=None, help="Audit tabular split dir/file OR unstructured media/code folder (optional when --train/--test given)")
    parser.add_argument("--train", type=Path, default=None, help="Explicit train split file")
    parser.add_argument("--val", type=Path, default=None, help="Explicit val split file")
    parser.add_argument("--test", type=Path, default=None, help="Explicit test split file")
    parser.add_argument("--label-col", default="", help="Label/target column name")
    parser.add_argument("--text-col", default="", help="Text column name for normalized & n-gram contamination checks")
    parser.add_argument("--id-col", default="", help="Entity/patient/subject/repo ID column")
    parser.add_argument("--time-col", default="", help="Timestamp column for temporal leakage check or temporal split")
    parser.add_argument("--ngram", type=int, default=8, help="Word n-gram size for contamination detection (default: 8)")
    parser.add_argument("--card-out", type=Path, default=None, help="Output Datasheet markdown path")
    parser.add_argument("--croissant-out", type=Path, default=None, help="Output MLCommons Croissant 1.0 JSON-LD path")
    parser.add_argument("--dataset-name", default="", help="Dataset name for Croissant JSON-LD")

    parser.add_argument("--clean", action="store_true", help="Non-destructively remove NaN/Inf, dups & cross-split leaks into --out-dir")
    parser.add_argument("--leak-policy", default="drop-from-train", choices=["drop-from-train", "drop-from-test"], help="Cross-split leak removal policy")
    parser.add_argument("--split", type=Path, default=None, help="Dedup-first leakage-proof split of a raw dataset file into --out-dir")
    parser.add_argument("--strategy", default="stratified", choices=["stratified", "group", "temporal", "random"], help="Splitting strategy")
    parser.add_argument("--ratios", default="0.8,0.1,0.1", help="Train,Val,Test ratios (default: 0.8,0.1,0.1)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed for --split")
    parser.add_argument("--out-dir", "-o", type=Path, default=None, help="Output directory for --clean or --split")

    parser.add_argument("--iaa", type=Path, default=None, help="Compute Cohen's k, Fleiss' k & Krippendorff's alpha on annotations CSV")
    parser.add_argument("--raters", default="", help="Optional comma-separated annotator column names for --iaa")
    parser.add_argument("--ordinal", action="store_true", help="Use ordinal distance metric for Krippendorff's alpha")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.download_script:
        ds_id = args.dataset_id or args.search
        if not ds_id:
            print("ERROR: Provide --dataset-id <hf_org/dataset> with --download-script.", file=sys.stderr)
            return 2
        out_p = generate_download_script(ds_id, args.download_script)
        print(f"Generated mirror-ready dataset download script: {out_p}")
        return 0

    if args.catalog or (args.search and not args.audit and not args.clean and not args.split and not args.iaa):
        curated = query_curated_benchmarks(args.subfield, args.search)
        hf_res: List[Dict[str, Any]] = []
        hf_err = ""
        if args.search and not args.offline:
            hf_res, hf_err = search_huggingface_datasets(args.search)
        payload = {"curated": curated, "huggingface": hf_res, "hf_note": hf_err}
        print(json.dumps(payload, indent=2, ensure_ascii=False) if args.as_json else format_datasets_md(curated, hf_res, hf_err, args.subfield, args.search))
        return 0

    if args.clean:
        if not args.train or not args.test or not args.out_dir:
            print("ERROR: --clean requires --train, --test, and --out-dir.", file=sys.stderr)
            return 2
        res = clean_dataset_splits(args.train, args.test, args.out_dir, val_path=args.val, label_col=args.label_col, text_col=args.text_col, leak_policy=args.leak_policy)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.split:
        if not args.out_dir:
            print("ERROR: --split requires --out-dir.", file=sys.stderr)
            return 2
        parts = [float(x.strip()) for x in args.ratios.split(",")]
        if len(parts) != 3:
            print("ERROR: --ratios must have 3 comma-separated floats e.g. 0.8,0.1,0.1", file=sys.stderr)
            return 2
        res = split_dataset_leakage_proof(
            args.split, args.out_dir, strategy=args.strategy, ratios=(parts[0], parts[1], parts[2]),
            label_col=args.label_col, id_col=args.id_col, time_col=args.time_col, seed=args.seed,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.iaa:
        rcols = [x.strip() for x in args.raters.split(",") if x.strip()] if args.raters else None
        res = compute_iaa(args.iaa, rater_cols=rcols, ordinal=args.ordinal)
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"=== Inter-Annotator Agreement ({res['items_evaluated']} items, {len(res['raters'])} raters) ===")
            print(f"  Pairwise Agreement: {res['pairwise_agreement_pct']}%")
            if res["cohen_kappa"] is not None:
                print(f"  Cohen's kappa:      {res['cohen_kappa']}")
            if res["fleiss_kappa"] is not None:
                print(f"  Fleiss' kappa:      {res['fleiss_kappa']}")
            print(f"  Krippendorff alpha: {res['krippendorff_alpha']} ({res['krippendorff_level']}) -> {res['interpretation']}")
            for w in res["warnings"]:
                print(f"  WARN: {w}")
        return 0 if res["passed"] else 1

    if args.audit is not None or args.train or args.test:
        audit_target = None if (args.audit in (None, "__FLAG__")) else Path(args.audit)
        res = audit_dataset(
            data_target=audit_target, train_path=args.train, val_path=args.val, test_path=args.test,
            label_col=args.label_col, text_col=args.text_col, id_col=args.id_col, time_col=args.time_col,
            ngram_n=args.ngram, card_out=args.card_out, croissant_out=args.croissant_out, dataset_name=args.dataset_name,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False) if args.as_json else render_dataset_card_md(res))
        return 0 if res["passed"] else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
