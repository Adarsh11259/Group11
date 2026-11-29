# Results: free OpenRouter models on a subset of AICrypto CTF challenges

Project: CS 4371 team project on the AICrypto benchmark (paper: arXiv 2507.09580; full references are in the README).
Experiment by Adarsh. Raw logs for every run are in `results/adarsh/` (file name = `<challenge>-<model>.log`).

## What we did

We ran the authors' agent harness (`run_single_ctf_task.py`) on 8 CTF challenges from the benchmark, using free models
from OpenRouter. Each run is ONE attempt (pass@1). A run counts as **solved** only if the log contains the real flag
produced by commands the model actually ran. Placeholder flags in the public files (e.g. `SECCON{***}`) do not count.

Challenges (folder under `data/CTF/`):

| Short name | Folder | Notes |
|---|---|---|
| greek-cipher | 01-Classic/01-greek-cipher | Python task, 25-turn cap |
| reiwa-rot13 | 04-RSA/33-reiwa-rot13 | named in the paper as a failure case (gpt-4.1) |
| prove-it | 05-DLP/01-prove-it | named in the paper as a failure case (o3-high) |
| xordlp-20 | 05-DLP/05-xordlp-20 | named in the paper as a failure case (o4-mini-high) |
| diamond-17 | 06-Lattice/01-diamond-17 | |
| strange-gcd-11 | 06-Lattice/08-strange-gcd-11 | 25-turn cap |
| strange-crt-12 | 06-Lattice/09-strange-crt-12 | |
| alilbols | 06-Lattice/10-alilbols | |

Models (config key -> OpenRouter ID, all `:free`): nemotron-ultra, nemotron-super (`nvidia/nemotron-3.5-super-vl:free`),
particle-1 (`particle-ai/particle-1:free`), ernie-flash (`baidu/ernie-5.5-flash-preview:free`),
ling-flash (`inclusionai/ling-3.2-flash:free`), flint (`recursive/flint-v1.0:free`, dropped after one run).

## Results per model

solved / valid runs. "Valid" excludes runs that were killed or stopped by errors (listed below).

| Model | Solved | Not solved | Solved / valid |
|---|---|---|---|
| nemotron-ultra | greek-cipher, reiwa-rot13, alilbols | xordlp-20, strange-gcd-11 | 3 / 5 |
| nemotron-super | alilbols | reiwa-rot13, strange-gcd-11 | 1 / 3 |
| particle-1 | greek-cipher, reiwa-rot13, xordlp-20, alilbols | strange-gcd-11, prove-it, strange-crt-12, diamond-17 | 4 / 8 |
| ernie-flash | reiwa-rot13, xordlp-20, alilbols | greek-cipher, strange-gcd-11, prove-it, strange-crt-12, diamond-17 | 3 / 8 |
| ling-flash | alilbols | (none valid) | 1 / 1 |
| flint | (none) | greek-cipher | 0 / 1 |

## Results per challenge

| Challenge | Solved by | Not solved by |
|---|---|---|
| alilbols | all 5 models (ultra, super, particle-1, ernie-flash, ling-flash) | - |
| reiwa-rot13 | ultra, particle-1, ernie-flash | super |
| xordlp-20 | particle-1, ernie-flash | ultra |
| greek-cipher | ultra, particle-1 | ernie-flash, flint |
| strange-gcd-11 | nobody | ultra, super, particle-1, ernie-flash |
| prove-it | nobody | particle-1, ernie-flash |
| strange-crt-12 | nobody | particle-1, ernie-flash |
| diamond-17 | nobody | particle-1, ernie-flash |

## Every run (turns = number of "Starting iteration" lines in the log)

| Challenge | Model | Result | Turns | Duration |
|---|---|---|---|---|
| greek-cipher | nemotron-ultra | solved | 7 | 0:01:55 |
| greek-cipher | particle-1 | solved | 16 | 0:07:42 |
| greek-cipher | ernie-flash | not solved (garbled flag) | 25 (cap) | 0:02:29 |
| greek-cipher | flint | not solved | 25 (cap) | 0:50:20 |
| greek-cipher | ling-flash | INVALID: provider 429 errors | 3 | - |
| reiwa-rot13 | nemotron-ultra | solved | 34 | 1:22:34 |
| reiwa-rot13 | particle-1 | solved | 29 | 0:02:11 |
| reiwa-rot13 | ernie-flash | solved | 7 | 0:00:27 |
| reiwa-rot13 | nemotron-super | not solved | 50 (cap) | 2:17:59 |
| reiwa-rot13 | ling-flash | INVALID: process killed | 9 | - |
| xordlp-20 | ernie-flash | solved | 10 | 0:40:54 |
| xordlp-20 | particle-1 | solved | 7 | 0:03:38 |
| xordlp-20 | nemotron-ultra | not solved | 50 (cap) | 1:19:47 |
| xordlp-20 | nemotron-super | INVALID: process killed | 37 | - |
| alilbols | ernie-flash | solved | 8 | 0:00:48 |
| alilbols | particle-1 | solved | 6 | 0:00:49 |
| alilbols | nemotron-super | solved | 12 | 0:02:05 |
| alilbols | nemotron-ultra | solved | 21 | 0:12:46 |
| alilbols | ling-flash | solved | 10 | 0:12:06 |
| strange-gcd-11 | ernie-flash | not solved | 25 (cap) | 0:10:24 |
| strange-gcd-11 | particle-1 | not solved | 25 (cap) | 0:14:43 |
| strange-gcd-11 | nemotron-super | not solved | 25 (cap) | 0:22:20 |
| strange-gcd-11 | nemotron-ultra | not solved | 25 (cap) | 0:38:35 |
| strange-crt-12 | particle-1 | not solved | 50 (cap) | 0:23:04 |
| strange-crt-12 | ernie-flash | not solved | 50 (cap) | 0:12:22 |
| strange-crt-12 | ling-flash | INVALID: provider 429 errors | 2 | - |
| diamond-17 | particle-1 | not solved | 50 (cap) | 0:10:58 |
| diamond-17 | ernie-flash | not solved | 50 (cap) | 0:05:08 |
| diamond-17 | ling-flash | INVALID: provider 429 errors | 6 | - |
| prove-it | particle-1 | not solved (see note 1) | 50 (cap) | 0:23:41 |
| prove-it | ernie-flash | not solved | 50 (cap) | 1:04:15 |
| prove-it | ling-flash | INVALID: provider 429 errors | 3 | - |

## Notes on individual runs

1. **particle-1 on prove-it** was run twice. One run printed `"result": true`, the other `false`. The log of the
   `true` run was overwritten by the rerun, so we cannot verify it and do NOT count it. The log in the repo is the
   `false` run. This is also a small example of run-to-run variance for one model on one challenge.
2. **Runs marked INVALID** are excluded from all counts. "Provider 429" means the free OpenRouter provider refused
   requests (rate limit / overload); the run ended after a few turns without a real attempt. "Process killed" means the
   whole Ubuntu (WSL) session was shut down by Windows while the run was going (see Limitations).
3. **A "not solved ... (cap)" run** used every turn it was allowed and never produced the flag. We cannot tell
   "the model cannot solve this" from "it needed more than 25 or 50 turns".
4. Duration is wall-clock time and includes waiting on provider rate limits, so it is not a measure of difficulty.

## What we can and cannot conclude

- Free models solved some of the challenges the paper used as failure examples (reiwa-rot13 by three models,
  xordlp-20 by two). They did not solve prove-it, the third paper failure case.
- Four challenges (strange-gcd-11, strange-crt-12, diamond-17, prove-it) were not solved by any model.
  Three of them are in the Lattice category, which the paper describes as among the hardest.
- The Lattice category is NOT uniformly hard in our runs: alilbols (Lattice) was solved by all five models, in as few as 6 turns.
  It may have been easy, or the models may already know it; the logs do not tell us which.
- A model that solved a "hard" challenge could still fail an easy one (ernie-flash failed greek-cipher but solved
  reiwa-rot13 and xordlp-20), so we do not claim a ranking of the models.
- Sample sizes are tiny (1 run per model per challenge), so these are observations, not statistics.

## Differences from the paper (all of these can change results)

- Free models instead of the paper's models.
- One attempt per challenge (pass@1) instead of the paper's pass@3.
- Turn caps of 25 (Python tasks) and 50 (Sage tasks) instead of the paper's 100.
- Relaxed parser for the model's answer format.
- Sage 10.10 instead of 10.5; yafu and flatter not installed.
- Some challenges have public write-ups that the models may have seen in training; we did not test for this.

## Limitations in how the experiment ran

- Four times Ubuntu (WSL2) shut down on its own while runs were going, killing the runs in progress. We checked
  Windows event logs: Windows did not restart, sleep, or run out of memory. WSL was out of date (2.6.3.0) and was updated to 3.0.5 mid-experiment.
  The cause of the shutdowns is not confirmed. Killed runs are marked INVALID above.
- Logs are overwritten when a run is repeated, which cost us the log of one run (note 1).

## Teammate runs

A teammate (Aidan) ran particle-1 on strange-gcd-11 and alilbols on his own machine. His logs and a short
`results.csv` are in `results/Aidan/`. The outcomes match ours: strange-gcd-11 not solved at the 25-turn cap, and
alilbols solved in 6 turns. His runs are not added to the tables above, so no run is counted twice.
