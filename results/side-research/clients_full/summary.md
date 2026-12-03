# Client-count study on full data: results (2026-11-28 Scenario 2 grid complete; 2026-12-02 Scenario 1 S sym + S pair added; 2026-12-03 S inst / S het / S clean at 50 and 100 clients)

Plan and reading rule: plan.md (written before any result). Runs: `results/clients50/<Dataset>/<Method>`,
`results/clients100/<Dataset>/<Method>`; 10 clients = `results/full`. Accuracy = mean of the last 10 rounds,
averaged over seeds (`analyze_s16.last10`); ± = std over seeds of FedCLEAR; (n) = seeds in. Gate = seeds in
which the referee gate opens. All runs rc 0.

## Pets

| Setting | 10: PromptFL | 10: FedCLEAR | Δ10 | 50: PromptFL | 50: FedCLEAR | Δ50 | 100: PromptFL | 100: FedCLEAR | Δ100 |
|---|---|---|---|---|---|---|---|---|---|
| S sym | — | 88.00 ±0.36 | — | 87.66 | 89.55 ±0.25 | +1.88 | 87.41 | 89.40 ±0.40 | +1.98 |
| S pair | — | — | — | 86.20 | 89.46 ±0.19 | +3.27 | 86.28 | 89.41 ±0.40 | +3.12 |
| S inst | — | — | — | 87.69 | 89.50 ±0.18 | +1.81 | 87.84 | 89.34 ±0.48 | +1.49 |
| S het | — | — | — | 86.33 | 89.53 ±0.31 | +3.20 | 86.10 | 88.99 ±0.14 | +2.89 |
| S clean | — | — | — | 89.66 | 89.54 ±0.38 | -0.12 | 89.46 | 89.51 ±0.27 | +0.06 |
| N sym25 | 80.06 | 88.42 ±0.32 | +8.37 | 85.82 | 89.56 ±0.42 | +3.74 | 85.46 | 89.06 ±0.39 | +3.60 |
| N sym50 | 73.66 | 87.18 ±1.00 | +13.52 | 81.22 | 88.74 ±0.27 | +7.52 | 79.24 | 88.11 ±0.69 | +8.87 |
| N sym75 | 48.98 | 84.40 ±1.14 | +35.42 | 57.29 | 87.13 ±0.84 | +29.84 | 61.04 | 86.73 ±1.13 | +25.69 |
| N pair25 | 67.38 | 88.23 ±0.60 | +20.85 | 78.18 | 89.57 ±0.41 | +11.39 | 81.50 | 89.08 ±0.40 | +7.58 |
| N pair50 | 40.75 | 86.72 ±0.85 | +45.97 | 50.09 | 88.23 ±0.60 | +38.14 | 59.07 | 88.49 ±0.36 | +29.42 |
| N pair75 | 14.69 | 80.26 ±2.55 | +65.57 | 18.78 | 84.52 ±1.46 | +65.74 | 24.31 | 85.85 ±1.01 | +61.54 |

## DTD

| Setting | 10: PromptFL | 10: FedCLEAR | Δ10 | 50: PromptFL | 50: FedCLEAR | Δ50 | 100: PromptFL | 100: FedCLEAR | Δ100 |
|---|---|---|---|---|---|---|---|---|---|
| S sym | — | 61.50 ±0.92 | — | 59.48 | 60.76 ±1.15 | +1.29 | 55.96 | 57.50 ±2.10 | +1.54 |
| S pair | — | — | — | 58.33 | 60.69 ±0.85 | +2.36 | 56.04 | 57.36 ±2.54 | +1.32 |
| S inst | — | — | — | 59.22 | 60.87 ±0.80 | +1.65 | 56.06 | 57.23 ±2.12 | +1.16 |
| S het | — | — | — | 56.41 | 60.26 ±2.01 | +3.84 | 53.86 | 56.46 ±1.74 | +2.60 |
| S clean | — | — | — | 62.35 | 61.86 ±1.22 | -0.49 | 58.79 | 58.34 ±2.35 | -0.44 |
| N sym25 | 57.11 | 61.61 ±1.11 | +4.50 | 57.09 | 58.18 ±1.07 | +1.08 | 54.24 | 54.94 ±1.72 | +0.70 |
| N sym50 | 52.74 | 57.30 ±0.52 | +4.56 | 50.93 | 54.17 ±1.26 | +3.23 | 47.11 | 51.58 ±1.31 | +4.47 |
| N sym75 | 37.73 | 50.23 ±1.21 | +12.50 | 37.56 | 47.38 ±1.47 | +9.82 | 34.40 | 45.93 ±0.30 | +11.53 |
| N pair25 | 50.63 | 61.22 ±0.93 | +10.60 | 53.79 | 58.30 ±1.31 | +4.51 | 54.00 | 54.96 ±2.20 | +0.96 |
| N pair50 | 31.88 | 54.93 ±0.86 | +23.04 | 36.34 | 52.81 ±1.25 | +16.46 | 39.18 | 50.43 ±1.46 | +11.25 |
| N pair75 | 10.27 | 45.64 ±0.52 | +35.37 | 12.53 | 44.12 ±0.58 | +31.59 | 17.61 | 44.53 ±1.38 | +26.92 |

Gate: open in every Scenario 2 + S sym/pair FedCLEAR run at 50 clients (80/80 seeds) and at 100 clients (80/80 seeds).
S inst / S het at 50 clients: open 20/20 seeds. S clean at 50 clients: open 9/10 seeds (Pets 5/5 on very few
suspects, 4-39 relabelled out of 5-58; DTD 4/5 with lower bounds 0.126-0.162, closed at 0.107).
S inst / S het at 100 clients: open 20/20 seeds. S clean at 100 clients: open 9/10 seeds (Pets 5/5 on very few
suspects, 33-53 relabelled out of 50-84; DTD 4/5 with lower bounds 0.134-0.155, closed at 0.109).

## What is missing

- 50 clients: complete (Scenario 2, both datasets, both methods, 5 seeds).
- 100 clients: complete (server queue `queue_c100_1` merged 2026-11-28).
- Scenario 1 at 50 and 100 clients: S sym and S pair only, both datasets, both methods, 5 seeds (server queue
  `queue_c_s1`, 19 runs, all rc 0, merged 2026-12-02). S inst, S het, S clean at 50 clients: Kaggle
  c50_s1_1 ... c50_s1_9 (24 runs, all rc 0, merged 2026-12-03). S inst, S het, S clean at 100 clients: Kaggle
  c100_s1_1 ... c100_s1_12 (24 runs, all rc 0, merged 2026-12-03). Scenario 1 now complete at 50 and 100 clients.

## Notes (descriptive, no claim yet)

- FedCLEAR is ahead in every Scenario 2 cell at 50 clients (14/14) and at 100 clients (14/14).
- Scenario 1 (S sym, S pair): FedCLEAR ahead in 8/8 cells, +1.3 to +3.3. At 100 clients on DTD the gaps
  (+1.54, +1.32) are inside the seed std of either method (FedCLEAR 2.10 / 2.54, PromptFL 2.57 / 2.68), so not wins under the plan's rule;
  the Pets gaps (+1.98, +3.12) are about 5-8 FedCLEAR std.
- Scenario 1 at 50 clients, S inst / S het: FedCLEAR ahead 4/4 (+1.65 to +3.84). S clean: FedCLEAR slightly
  behind (Pets -0.12, DTD -0.49), inside the seed std of either method (Pets 0.38 / 0.12, DTD 1.22 / 0.88).
  The gate opens on clean data at 50 clients (9/10 seeds) though there is no label noise; the cost is under 0.5.
- Scenario 1 at 100 clients, S inst / S het: FedCLEAR ahead 4/4 (+1.16 to +2.89). Pets gaps (+1.49, +2.89) are
  3-20 FedCLEAR std; DTD S inst +1.16 is inside the seed std of either method (FedCLEAR 2.12, PromptFL 2.63), so not a
  win under the plan's rule; DTD S het +2.60 is above both stds (1.74 / 2.30). S clean: Pets +0.06, DTD -0.44, both
  inside the seed std (Pets 0.27 / 0.34, DTD 2.35 / 1.97). Gate again opens on clean data (9/10 seeds).
- Small gaps: DTD N sym25 +1.08 at 50 clients (about 1 std); at 100 clients DTD N sym25 +0.70 and N pair25 +0.96,
  both inside the seed std of either method (FedCLEAR 1.72 / 2.20, PromptFL 2.49 / 2.50). These are not called wins under the plan's rule.
- Pets FedCLEAR barely moves with more clients (85-90 at 50 and 100). DTD FedCLEAR drops with more clients in
  every setting (N sym25 61.61 / 58.18 / 54.94; N pair25 61.22 / 58.30 / 54.96).
- PromptFL gains from more clients at pair noise (Pets N pair50 40.75 / 50.09 / 59.07), so Δ shrinks there, but
  at 75% noise Δ stays large (Pets N pair75 +61.54 at 100 clients).
- Kaggle hours: 50 clients FedCLEAR 5.3-6.3 (3 seeds), 3.5-4.4 (2 seeds), PromptFL S 4.5-5.2 (4 seeds), 1.1-1.2 (1 seed); 100 clients FedCLEAR 6.8-6.9
  (3 seeds), 4.5-4.9 (2 seeds), PromptFL 4.8-5.3 (5 seeds), 3.9-4.1 (4 seeds), 0.95 (1 seed).
- Kaggle c100_s1 (Scenario 1 S inst/het/clean, 100 clients): FedCLEAR 6.7-7.4 (3 seeds), 4.0-4.8 (2 seeds);
  PromptFL 4.6-5.0 (3 seeds), 3.0-3.4 (2 seeds).
- Server (RTX 3060, --per-gpu 2) at 100 clients: FedCLEAR seeds 0-2 6.0-6.2 h per run (3.8 h for the last run, alone on the GPU).
- Server queue_c_s1 (RTX 3060, --per-gpu 2): FedCLEAR 100 clients 3 seeds 6.1-6.3 h, 2 seeds 4.0-4.2 h; 50 clients 5.7 h / 3.8 h;
  PromptFL 100 clients 4 seeds 5.3-5.4 h, 1 seed 1.3 h; 50 clients 5 seeds 5.2-5.6 h.
