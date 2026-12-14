# CIFAR-100N, stage 1 (notebook c100n_1, merged 2026-12-09)

Plan and pre-registered rule: `results/side-research/cifar100n/plan.md`.
8-shot, RN50, 10 clients, Dirichlet 0.1, 50 rounds. Accuracy = mean top-1 over the last 10 rounds.
All 6 runs rc 0, code 90d70daf84c5, Tesla T4.

## Decision rule

| | Accuracy |
|---|---|
| Zero-shot CLIP (S_clean_zs1) | 42.05 |
| PromptFL clean, seed 0 (C_clean_s0_pfl) | 48.50 |
| Difference | +6.45 |

The difference is at least 3.0, so the verdict is **GO** to stage 2.

## H_all (every client human-labelled), per seed

| Seed | PromptFL | FedCLEAR | FedCLEAR - PromptFL |
|---|---|---|---|
| 0 | 43.59 | 43.59 | 0.00 |
| 1 | 43.35 | 43.40 | +0.05 |
| 2 | 42.49 | 42.49 | 0.00 |
| 3 | 44.27 | 44.27 | 0.00 |
| 4 | 43.91 | 43.91 | 0.00 |
| Mean | 43.52 | 43.53 | +0.01 |

- Real noise costs PromptFL 4.9 points on seed 0 (clean 48.50, noisy 43.59).
- Realized noise per client: 26-53% (seed 0: 27-53%, 326/800 labels, 40.8%).

## What FedCLEAR did

FedCLEAR stayed inactive: in 250 client-rounds (5 seeds x 50 rounds) it flagged 1 client, once.
That flag was seed 1, client 3, round 0: score 0.082, 38 suspects (19 truly noisy), 2 relabelled (1 fixed), 36 dropped.
Seeds 0, 2, 3 and 4 match PromptFL exactly.

- Client scores were negative in every seed: median -0.35 to -0.44, maximum -0.08 to +0.08, flag threshold 0.05.
  With synthetic noise, noisy clients scored about +1 to +3.
- The referee gate saw 0 suspects in rounds 1-5, so it stayed closed (CLEAR-FPL mode).
- Flag precision and recall, and relabel precision, cannot be estimated: almost nothing was flagged.

Reading (not tested yet): human errors are labels the referee also finds plausible. 34% of them stay
inside the superclass, and the look-alike merge absorbs nearest-class confusions. On top of that, a
100-class referee at 42% zero-shot is underconfident, which shrinks the score scale (the same
mechanism as on MNIST / EuroSAT). So real noise is close to invisible to the surprise score.

## Run cost (T4, per round)

FedCLEAR 54.6-55.3 s; PromptFL 37.1-38.5 s; zero-shot about 1 minute in total.

# Scenario 2 with real noise, HR25/50/75 (notebooks c100n_hr_1, c100n_hr_2, c1m_hr_1; merged 2026-12-14)

`--noise_type human_rate`: every client noisy; per client, round(rate * n) training labels carry a real
CIFAR-100N wrong label (own real-wrong images first, the rest swapped for unused same-class images).
Realized noise 24.9-25.1%, 49.9-50.2%, 74.9-75.1%. Same setup as stage 1, 5 seeds, code 99bfec50fde8, T4, all rc 0.

| Rate | PromptFL | FedCLEAR | Diff | FedCLEAR wins | Per-seed diffs |
|---|---|---|---|---|---|
| 25% | 46.90 | 46.90 | 0.00 | 0/5 | identical |
| 50% | 44.32 | 44.40 | +0.08 | 2/5 | 0.00, -0.20, +0.55, +0.03, 0.00 |
| 75% | 42.33 | 42.74 | +0.41 | 4/5 | -0.60, +0.74, +1.40, +0.14, +0.36 |

What FedCLEAR did (summed over flagged client-rounds, 5 seeds x 51 rounds x 10 clients = 2,550):

| Rate | Flagged | Suspect precision (base rate) | Relabels fixed / broke |
|---|---|---|---|
| 25% | 0 (0%) | - | - |
| 50% | 224 (9%) | 71.2% (50%) | 680 / 121 |
| 75% | 1,603 (63%) | 90.6% (75%) | 8,782 / 447 |

- At 25% FedCLEAR never fires (same as H_all, ~40% realized but spread unevenly): identical to PromptFL.
- At 50% and 75% it fires, and here its picks are real: suspect precision is 21 and 16 points above the
  base rate, and relabelling fixes far more labels than it breaks. Accuracy gain stays small (+0.41 at 75%).
