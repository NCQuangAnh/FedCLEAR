# Clothing1M, stage 1 (notebook c1m_1, merged 2026-12-14)

Plan and pre-registered rule: `results/side-research/clothing1m/plan.md`.
8-shot, RN50, 10 clients, Dirichlet 0.1, 50 rounds. Accuracy = mean top-1 over the last 10 rounds.
All 6 runs rc 0, code 68c380d59d68, Tesla T4. Test set = official clean test, 10,526 images.

## Decision rule

| | Accuracy |
|---|---|
| Zero-shot CLIP (S_clean_zs1) | 37.39 |
| PromptFL clean, seed 0 (C_clean_s0_pfl) | 48.17 |
| Difference | +10.78 |

The difference is at least 3.0, so the verdict is **GO** to stage 2.

## H_all (every client web-labelled), per seed

| Seed | PromptFL | FedCLEAR | FedCLEAR - PromptFL |
|---|---|---|---|
| 0 | 38.74 | 39.10 | +0.36 |
| 1 | 42.71 | 40.17 | -2.54 |
| 2 | 39.50 | 41.51 | +2.01 |
| 3 | 36.66 | 40.52 | +3.86 |
| 4 | 43.81 | 43.18 | -0.63 |
| Mean | 40.28 | 40.90 | +0.61 |

- FedCLEAR wins 3 of 5 seeds; the mean gain is smaller than the seed spread (PromptFL 36.7-43.8).
- FedCLEAR is steadier across seeds: range 39.1-43.2 against 36.7-43.8.
- Real noise costs PromptFL 9.4 points on seed 0 (clean 48.17, noisy 38.74).
- Realized noise per client: 8-83% (mean 41.7%); seed 0: 45/112 labels wrong (40.2%).

## What FedCLEAR did

Unlike CIFAR-100N, FedCLEAR was active: it flagged 1,476 of 2,550 client-rounds (58%), in every round of every seed.
Counts below are summed over client-rounds (a client flagged in many rounds counts each time).

| Seed | Flags / 510 | Suspects (truly noisy) | Relabelled: fixed / broke | Dropped (truly noisy) |
|---|---|---|---|---|
| 0 | 294 | 956 (346) | 617: 202 / 400 | 339 (129) |
| 1 | 247 | 1038 (387) | 517: 210 / 252 | 521 (122) |
| 2 | 180 | 818 (452) | 527: 183 / 240 | 291 (165) |
| 3 | 424 | 1969 (863) | 1054: 388 / 414 | 915 (223) |
| 4 | 331 | 1190 (499) | 500: 201 / 198 | 690 (197) |
| All | 1476 | 5971 (2547) | 3215: 1184 / 1504 | 2756 (836) |

- Suspect precision 42.7%, about the base noise rate (41.7%): the image-level pick is near chance.
- Relabel precision 36.8%; relabelling broke more clean labels (1,504) than it fixed (1,184).
- Dropped images were truly noisy 30.3% of the time, below the base rate.
- The client score does not follow real client noise: Spearman 0.05 (round-0 score vs realized noise, 50 clients),
  0.10 for the flag rate. Flag rate is 68% for clients with noise >= 40% and 54% for clients with noise < 30%.
  Examples: seed 0 clients 5 and 8 (noise 18% and 17%) were flagged in all 51 rounds; client 6 (54%) never.

Reading (not tested yet): with 14 classes the referee is confident enough to give positive scores (median
round-0 score +0.14 to +0.35, against -0.35 to -0.44 on CIFAR-100N), so the gate opens. But what it reacts to
is disagreement between CLIP and the label, and on Clothing1M much of that disagreement is CLIP's own error
(zero-shot is only 37.4%: shirt vs t-shirt, sweater vs knitwear, chiffon vs dress). So the flags do not track
real noise, and the small mean gain is not clearly from cleaning. A plausible alternative is that dropping and
relabelling act as a regulariser on 11 images per client, which would also explain the lower seed spread.

## Run cost (T4, per round)

FedCLEAR 12.6-13.3 s; PromptFL 9.3-10.3 s; zero-shot 254 s in total.

# Scenario 2 with real noise, HR25/50/75 (notebook c1m_hr_1, merged 2026-12-14)

`--noise_type human_rate`: every client noisy; per client, round(rate * n) training labels carry a real
Clothing1M wrong label (own real-wrong images first, the rest swapped for unused same-class images).
Realized noise 24.1-25.9%, 48.2-50.9%, 74.1-75.9%. Same setup as stage 1, 5 seeds, code 99bfec50fde8, T4, all rc 0.

| Rate | PromptFL | FedCLEAR | Diff | FedCLEAR wins | Per-seed diffs |
|---|---|---|---|---|---|
| 25% | 48.35 | 48.52 | +0.17 | 3/5 | +4.42, -3.92, +0.72, -2.38, +2.01 |
| 50% | 39.80 | 40.42 | +0.63 | 2/5 | -0.12, -0.18, +1.12, +3.48, -1.17 |
| 75% | 34.38 | 37.31 | +2.93 | 3/5 | -0.87, +5.65, +2.22, +7.77, -0.11 |

What FedCLEAR did (summed over flagged client-rounds, 2,550 client-rounds per rate):

| Rate | Flagged | Suspect precision (base rate) | Relabels fixed / broke |
|---|---|---|---|
| 25% | 1,300 (51%) | 27.5% (25%) | 573 / 1,716 |
| 50% | 1,901 (75%) | 54.0% (50%) | 1,734 / 1,525 |
| 75% | 1,842 (72%) | 78.3% (75%) | 2,744 / 648 |

- Seed-to-seed spread is large (PromptFL at 75%: 31.0-36.9), so only the 75% gain (+2.93) stands out.
- Suspect precision is only 3-4 points above the base rate at every rate: the image-level pick is near chance,
  as in stage 1. At 25% relabelling breaks three times more labels than it fixes.
- The 75% gain comes with near-chance picks, so it is more likely from dropping/regularising
  (PromptFL collapses at 75%) than from real cleaning. Untested.
