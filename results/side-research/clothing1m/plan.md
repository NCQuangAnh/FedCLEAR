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

## Scenario 2 on these images (added 2026-12-14, user)

The paper's Scenario 2 exactly, on the clean labels of these images: every client noisy, synthetic sym / pair
noise at 25 / 50 / 75%, arms N_<x>_gatefcn8 (FedCLEAR) and N_<x>_pflcn8 (PromptFL), 5 seeds. This is synthetic
noise, reported apart from the real-noise (H_) results. Notebooks c100n_s2_1-4 (CIFAR-100N), c1m_s2_1-2
(Clothing1M; each also carries one CIFAR-100N 75% PromptFL arm).
