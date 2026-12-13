# CIFAR-100N: FedCLEAR on real human label noise

Written 2026-12-08, before any CIFAR-100N run. Criteria below are fixed now.

## Why

The supervisor asked for real noise (Clothing1M named). CIFAR-100N comes first because:
- the noise is real: human annotators, 40.2% of fine labels wrong;
- every image also has its CIFAR-100 label, so each flag can be checked against the truth;
- it downloads freely.

Clothing1M access arrived on 2026-12-08 and comes second.

## Data and protocol

- **Images:** official CIFAR-100 (torchvision).
  - test = official 10k test set (clean labels);
  - val = 10% of the training set, seed 0;
  - train = the remaining 45k.
- **Human labels:** `splits/cifar100n_labels.json`.
  - Converted from UCSC-REAL/cifar-10-100n `data/CIFAR-100_human.pt`, sha256 bd2d8040…4394. It was read with a restricted unpickler that only allows numpy arrays.
  - The clean labels there match the torchvision training order; `flcore/datasets/cifar100n.py` asserts this.
- **Loader:** `flcore/datasets/cifar100n.py`. Folders hold the clean labels.
- **Noise:** `--noise_type human` gives a noisy client the annotator label of each of its images (`flcore/datasets/noise.py`).
  - The few-shot split (8 images per class, 800 in total) and the Dirichlet split (alpha 0.1, 10 clients) are exactly those of the clean run with the same seed, so runs pair seed by seed. This is the same protocol as the paper's synthetic noise: sample by the true class, then corrupt.
  - The realized noise rate per client is logged in NOISE_REPORT.
- **Everything else** is the paper's 8-shot setup: RN50, 50 rounds, `--log_metrics true`.
- **Prompt:** zero-shot and FedCLEAR's reference use "a photo of a {class}." Class names are the CIFAR names with '_' replaced by ' '.

Facts from the label file, computed before any run:
- 20,100 of 50,000 training labels are wrong (40.2%).
- 34.3% of the wrong labels stay inside the true class's CIFAR superclass. Chance would be 4/99 = 4%.
- Per-class noise ranges from 8% (class 82) to 87% (class 4); the median is 37%.

## Stage 1: screen (Kaggle notebook `c100n_1`)

| Arm | What | Seeds |
|---|---|---|
| S_clean_zs1 | zero-shot CLIP | 1 run (deterministic) |
| C_clean_s0_pfl | PromptFL, clean labels | 0 |
| H_all_s0_pfl | PromptFL, every client human-labelled | 0 |
| H_all_s0_gatef | FedCLEAR, every client human-labelled | 0 |
| H_all_s14_gatef | FedCLEAR, every client human-labelled | 1-4 |
| H_all_s14_pfl | PromptFL, every client human-labelled | 1-4 |

The seed-0 arms run first, so the go/no-go is known before the notebook ends. s0 + s14 merge into one 5-seed run.

Accuracy = mean top-1 over the last 10 rounds, as in the paper tables.

**Decision rule (stage 1 only):**
- **GO** to stage 2 if PromptFL clean (seed 0) − zero-shot ≥ 3.0 points.
- **NO GO** otherwise. Learning a prompt then has no room over zero-shot on this dataset (the Food-101N case), and CIFAR-100N goes into the limitations instead of the main tables.

**Reported, not part of the rule:**
- FedCLEAR − PromptFL on H_all, mean of 5 seeds, with the paired per-seed differences;
- the realized noise rate;
- FedCLEAR's flag precision and recall against the true labels;
- the relabel precision.

## Stage 2 (only if GO)

- Arms H_all and H_s30, 5 seeds, for PromptFL, FedCLEAR, FedCorr, NLPrompt and FedRG.
- H_s30 = 30% of clients human-labelled, the rest clean.
- The baseline arms get added to `tools/make_notebook.py` then.

## Stage 3 analysis (no extra runs)

- How many of FedCLEAR's look-alike pairs fall inside a CIFAR superclass, against chance.
- Per-client realized noise rate (the supervisor's "different noise per client").
- Flags and relabels split by whether the wrong label is in the same superclass.

## Stage 2, part 1 (decided 2026-12-14, before any stage-2 run)

The user chose to run FedCLEAR and PromptFL first; the baselines (FedCorr, FedRG, NLPrompt) come later.
Part 1 adds H_s30 (30% of clients with the real noisy labels, 5 seeds) for both methods. H_all for both
methods is already done in stage 1 (seed 0 + seeds 1-4). Notebooks: `c100n_2` (CIFAR-100N), `c1m_2` (Clothing1M),
code zip 68c380d59d68 (unchanged since stage 1).

Reported (no pass/fail rule; descriptive, like stage 1): FedCLEAR - PromptFL per seed and mean on H_s30;
whether FedCLEAR flags the noisy clients (flag rate on noisy vs clean clients, client score vs realized noise);
suspect, relabel and drop precision against the clean labels.

Extended the same day (user: fill each notebook to about 11 h), FedCLEAR + PromptFL only, 5 seeds each:
H_s50 and H_s70 (50% / 70% of clients with real noisy labels; PromptFL with --log_signals as on H_s30),
C_clean FedCLEAR (no-harm check on clean labels) and C_clean PromptFL seeds 1-4 (seed 0 is in stage 1).
CIFAR-100N: `c100n_2` (H_s30 + clean PromptFL s1-4), `c100n_3` (H_s50 + clean FedCLEAR s2-4),
`c100n_4` (H_s70 + clean FedCLEAR s0-1). Clothing1M: all of it in `c1m_2`.

## Scenario 2 on these images (added 2026-12-14, user)

The paper's Scenario 2 exactly, on the clean labels of these images: every client noisy, synthetic sym / pair
noise at 25 / 50 / 75%, arms N_<x>_gatefcn8 (FedCLEAR) and N_<x>_pflcn8 (PromptFL), 5 seeds. This is synthetic
noise, reported apart from the real-noise (H_) results. Notebooks c100n_s2_1-4 (CIFAR-100N), c1m_s2_1-2
(Clothing1M; each also carries one CIFAR-100N 75% PromptFL arm).
