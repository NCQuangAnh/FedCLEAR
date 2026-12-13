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

## Scenario 2 with the real noisy labels (2026-12-14, user; replaces a synthetic-noise version withdrawn the same day)

The paper's Scenario 2 (every client noisy at 25 / 50 / 75%), but the wrong labels are the dataset's own real
ones. `--noise_type human_rate` (flcore/datasets/noise.py): each client keeps its class make-up; round(rate * n)
of its images carry a real wrong label, its own real-wrong images first, the rest swapped for unused images of
the same clean class whose real label is wrong (or, for right slots, right). Only the rate is set; which wrong
class appears is the annotators' / web's own. Checked offline: realized rate = round(rate * n) on every client
(CIFAR-100N 800 images: 104-294 swapped; Clothing1M 112 images: 14-45 swapped). Arms HR<r>_gatef (FedCLEAR),
HR<r>_pfl (PromptFL), 5 seeds. Notebooks c100n_hr_1-2, c1m_hr_1 (also carries CIFAR-100N HR75 PromptFL).
Code zip 99bfec50fde8. Images differ from the clean run in the swapped slots, so pairing with the clean / H_all
runs is only partial.

Withdrawn 2026-12-14 before any run (user): the H_s30/H_s50/H_s70 + clean notebooks (c100n_2-4, c1m_2). Only the Scenario 2 real-noise notebooks (HR) run.
