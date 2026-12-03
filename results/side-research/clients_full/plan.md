# Client-count study on full data (reviewer point "ten clients")

Written 2026-11-25, before any 50- or 100-client result was seen.

## Setup

- Full data (`--num_shot 0`), Dirichlet 0.1, every client takes part each round, RN50, paper hyperparameters
  (g = 0.12 unchanged).
- Datasets Pets and DTD. Settings S sym, N sym50, N pair50. Seeds 0-4.
- 10 clients: existing runs in results/full.
- 50 clients: arms `gatefc50a/b` (FedCLEAR, seeds 0-2 / 3-4) and `pflc50` (PromptFL). Kaggle c50_pets_1-3,
  c50_dtd_4-6, c50_pfl_pets_7, c50_pfl_dtd_8.
- 100 clients: arms `gatefc100a/b` and `pflc100`. Kaggle c100_pets_1 ... c100_pfl_13.
  The simulated split has 5-11 images in the smallest client and a median of 29.
- The a and b halves merge into one 5-seed FedCLEAR run.
- Accuracy is the mean of the last 10 rounds, averaged over 5 seeds.

## Reading rule

Per dataset and client count, Δ = FedCLEAR - PromptFL, averaged over the 3 settings.

- If Δ > 0 on both datasets at 50 and at 100 clients, the paper may say that the advantage holds with
  50 and 100 clients.
- If Δ ≤ 0 anywhere, report that cell as a limitation, with the number.
- A single-setting gap smaller than 2 seed std is not called a win or a loss.
- Also report how FedCLEAR accuracy changes from 10 to 50 to 100 clients. This is descriptive only, with no
  claim attached.

## Extension 2026-11-26: all of Scenario 2 at 50 clients (user request)

Arms `gatefc50a/b` and `pflc50` now exist for N sym25 / sym50 / sym75 / pair25 / pair50 / pair75 (Pets, DTD).
Full Scenario 2 at 50 clients needs 18 more runs: PromptFL N pair50 x2 (skipped for time) plus the 4 new
settings x 2 methods x 2 datasets; about 110 Kaggle hours (FedCLEAR ~9.7 h per 5-seed run, PromptFL ~3.6 h).
First notebook: c50_pfl_9 (PromptFL DTD N pair50, Pets N pair50, Pets N pair75; ~10.6 h). Same reading rule.
Then c50_10 (FedCLEAR Pets N pair75 seeds 0-2 + PromptFL DTD N pair75; ~9.4 h, --hours=10.5).
Then c50_11 (FedCLEAR DTD N pair75 seeds 0-2 + PromptFL Pets N sym25; ~9.5 h, --hours=10.5).
Then c50_12 (FedCLEAR Pets N sym25 seeds 0-2 + PromptFL DTD N sym25; ~9.4 h, --hours=10.5).
Then c50_13 (FedCLEAR DTD N sym25 seeds 0-4; ~9.9 h).
Then c50_14 (FedCLEAR Pets N pair75 seeds 3-4 + PromptFL Pets N sym75; ~7.4 h) and c50_15 (FedCLEAR DTD N pair75 seeds 3-4 + PromptFL Pets N pair25; ~7.5 h), both --hours=8.
Then c50_pfl_16 (PromptFL DTD N sym75, N pair25; ~7.2 h) and c50_17 (FedCLEAR Pets N sym25 + N sym75 seeds 3-4; ~7.8 h, --hours=8.5).
Then c50_18 (FedCLEAR DTD N sym75 seeds 0-4; ~9.9 h).

## Decision 2026-11-26 (user): 50 and 100 clients = Scenario 2 only

S sym is dropped at 50 and 100 clients (10 clients has no PromptFL S sym full-data run, so it cannot be compared).
The S sym runs already done stay as extras. Removed before running: c100_dtd_9 (DTD S sym FedCLEAR seeds 3-4 +
DTD N sym50 PromptFL), c100_pfl_12, c100_pfl_13 (PromptFL S sym). Kept: c100_pets_8, c100_dtd_10, c100_b_11.
Still needed at 100 clients, built only when the user asks: DTD N sym50 PromptFL (~5.1 h), then N sym25 / sym75 /
pair25 / pair75 for both datasets and both methods (~34 h per setting).
Then (2026-11-27) c50_19 (FedCLEAR DTD N pair25 seeds 0-4; ~10.9 h) and c50_20 (FedCLEAR Pets N pair25 seeds 0-4; ~9.9 h), 12 h notebooks. Left after these: FedCLEAR Pets N sym75 seeds 0-2 (~5.7 h).
Then (2026-11-27) c50_17 ran only Pets N sym25 seeds 3-4 (N sym75 seeds 3-4 skipped for time), so c50_21 = FedCLEAR Pets N sym75 seeds 0-4 (~10.1 h), the last 50-client run.
2026-11-27 (user asked for 2 notebooks): 100-client arms now cover all of Scenario 2. c100_pfl_14 (PromptFL DTD N sym50 + Pets N sym25; ~10.5 h) and c100_15 (FedCLEAR Pets N sym25 seeds 3-4 + PromptFL DTD N sym25; ~10.3 h). Still unrun: c100_pets_8, c100_dtd_10, c100_b_11.
Then c100_16 (FedCLEAR DTD N sym25 seeds 3-4 + PromptFL Pets N sym75; ~10.3 h) and c100_pfl_17 (PromptFL DTD N sym75 + Pets N pair25; ~10.5 h). FedCLEAR seeds 0-2 halves (~7 h each) do not pair with another run under 11.5 h.
Then c100_18 (FedCLEAR Pets N sym75 seeds 0-2 + PromptFL Pets N pair75 seeds 0-3; ~11.2 h) and c100_19 (FedCLEAR Pets N pair25 seeds 0-2 + PromptFL DTD N pair25 seeds 0-3; ~11.2 h). New arms pflc100a (seeds 0-3) / pflc100b (seed 4) so notebooks fill ~11.5 h; seed 4 of these two PromptFL settings still to run.
Then c100_20 (FedCLEAR Pets N sym25 seeds 0-2 + PromptFL DTD N pair75 seeds 0-3; ~11.2 h) and c100_21 (FedCLEAR Pets N sym75 + N pair25 seeds 3-4 + PromptFL Pets N pair75 seed 4; ~11.2 h).
Then c100_22 (FedCLEAR DTD N sym75 + N pair25 seeds 3-4 + PromptFL DTD N pair25 seed 4; ~11.3 h) and c100_23 (FedCLEAR DTD N pair75 + Pets N pair75 seeds 3-4 + PromptFL DTD N pair75 seed 4; ~11.2 h). Left: FedCLEAR seeds 0-2 for Pets N pair75 and DTD N sym25/sym75/pair25/pair75 (~7-7.5 h each, one per notebook).
Server queue server/queue_c100_1.txt (2026-11-27, code zip 65d7d039c8a3): FedCLEAR seeds 0-2 for Pets N pair75, DTD N sym25/sym75/pair25/pair75, c100_22 and c100_23 stay on Kaggle (user is running them).
2026-11-28: merged c50_19-21 and c100_pets_8, c100_dtd_10, c100_b_11, c100_pfl_14, c100_15-23 (35 runs, rc 0). 50 clients complete; 100 clients wait only for server queue_c100_1.
2026-11-28: merged server queue_c100_1 (5 runs, rc 0). 100-client Scenario 2 grid complete; FedCLEAR ahead 14/14 (DTD N sym25 +0.70, N pair25 +0.96 within std).
2026-12-03 (user): Scenario 1 S inst / S het / S clean at 100 clients, Pets + DTD, both methods, 5 seeds. Kaggle c100_s1_1 ... c100_s1_12 (odd = FedCLEAR seeds 0-2 + PromptFL seeds 3-4, even = FedCLEAR seeds 3-4 + PromptFL seeds 0-2; ~10.0-10.9 h). New PromptFL arms pflc100a3 (seeds 0-2) / pflc100b2 (seeds 3-4): PromptFL S at 100 clients (~1.5 h per seed, guessed) is too slow to pair 4 seeds with FedCLEAR seeds 3-4. Same reading rule as the 50-client S inst / het / clean runs.
