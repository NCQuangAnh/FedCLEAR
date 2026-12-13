# Clothing1M: FedCLEAR on real web label noise

Written 2026-12-13, before any Clothing1M run. Criteria below are fixed now.

## Why

The supervisor asked for real noise and named Clothing1M. CIFAR-100N (stage 1 done, 2026-12-09) showed
FedCLEAR inactive on human noise: client scores were all below the threshold. Clothing1M is a second real
noise source of a different kind (labels taken from the text around web images) with only 14 classes,
so the CLIP referee is expected to be more confident than on 100 classes.

## Data and protocol

- **Images:** the official Clothing1M archives (access by Google Drive, 2026-12-08). Licence forbids
  redistribution: the subset is a PRIVATE Kaggle dataset only.
- **Subset** (`tools/extract_clothing1m.py`), 49,476 images, 1.1 GB:
  - train = the 24,637 clean-train images that also carry a noisy label; 38.3% of their noisy labels are wrong;
  - val = official clean val (14,313); test = official clean test (10,526).
  - The 1M noisy-only images are not used: they have no true label, so flags could not be checked.
- **Loader:** `flcore/datasets/clothing1m.py`. Folders hold the clean labels; `human_labels.json` holds the noisy
  label. `--noise_type human` gives a noisy client the noisy label of each of its images, as on CIFAR-100N, so
  few-shot and Dirichlet splits pair seed by seed with the clean run.
- **Everything else** is the paper's 8-shot setup: RN50, 10 clients, Dirichlet 0.1, 50 rounds, `--log_metrics true`.
  8 shots x 14 classes = 112 training images in total (about 11 per client).
- **Prompt:** "a photo of a {class}, a type of clothing." Class names: t-shirt, shirt, knitwear, chiffon, sweater,
  hoodie, windbreaker, jacket, down coat, suit, shawl, dress, vest, underwear.

## Stage 1: screen (Kaggle notebook `c1m_1`)

Same arms as CIFAR-100N stage 1: S_clean_zs1, C_clean_s0_pfl, H_all_s0_pfl, H_all_s0_gatef, H_all_s14_gatef,
H_all_s14_pfl. Accuracy = mean top-1 over the last 10 rounds.

**Decision rule (stage 1 only):**
- **GO** to stage 2 if PromptFL clean (seed 0) - zero-shot >= 3.0 points.
- **NO GO** otherwise (prompt learning has no room over zero-shot; reported as a limitation).

**Reported, not part of the rule:** FedCLEAR - PromptFL on H_all (5 seeds, paired), realized client noise,
client scores against the threshold, flag precision/recall and relabel precision against the clean labels.

## Stage 2 (only if GO)

Decided together with CIFAR-100N stage 2: H_all and H_s30 for PromptFL, FedCLEAR and the baselines.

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
