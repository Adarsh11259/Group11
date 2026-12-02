# Group 11: Can free AI models break cryptography puzzles?

CS 4371 team project, Fall 2026. We tested **free AI models** on cryptography capture-the-flag (CTF) puzzles from the
**AICrypto** benchmark: *AICrypto: Evaluating Cryptography Capabilities of Large Language Models*, Yu Wang et al.,
[arXiv:2507.09580](https://arxiv.org/abs/2507.09580). The test harness and the puzzles are the paper authors'. The experiment,
the OpenRouter connector, the batch runner and the results are ours.

**Quick links**

- Every individual run (turns, time, result): [section 8](#8-results)
- The raw run logs behind every result: [`results/adarsh/`](results/adarsh/)
- AI use and the AI mistakes we caught: [`AI_AUDIT.md`](AI_AUDIT.md)
- The authors' original README: [`docs/ORIGINAL_README.md`](docs/ORIGINAL_README.md)
- Exact packages we ran with: [`docs/ENVIRONMENT_USED.txt`](docs/ENVIRONMENT_USED.txt)

## At a glance

- We ran **3 free models** (particle-1, nemotron-ultra, ernie-flash) on **11 CTF puzzles**, one attempt each.
  **27 valid runs, 13 solved (48%).** Valid runs took **8 h 41 min** of wall-clock time in total.
- The paper names three puzzles that its strong models failed. **Our free models solved two of the three**
  (reiwa-rot13 and xordlp-20). The third (prove-it) stayed unsolved.
- Four puzzles were never solved by any valid run: strange-gcd-11, strange-crt-12, diamond-17 and prove-it.
- Lattice puzzles (among the hardest in the paper) were solved less often than the others, **6 of 16 runs against
  7 of 11**, but not never: 4 of the 7 lattice puzzles were cracked by at least one model.
- The samples are tiny and our test differs from the paper's, so we do **not** rank the models and we do **not** claim our
  percentages match the paper's. See [limitations](#10-what-does-not-work-and-limitations).

## Contents

1. [The paper in plain English](#1-the-paper-in-plain-english)
2. [What we wanted to find out](#2-what-we-wanted-to-find-out)
3. [Which 11 puzzles we picked, and why](#3-which-11-puzzles-we-picked-and-why)
4. [Why OpenRouter and free models](#4-why-openrouter-and-free-models)
5. [What is ours and what is the authors'](#5-what-is-ours-and-what-is-the-authors)
6. [Setup: Ubuntu, Python virtual environment, Sage](#6-setup-ubuntu-python-virtual-environment-sage)
7. [How to run](#7-how-to-run)
8. [Results](#8-results)
9. [Our analysis](#9-our-analysis)
10. [What does not work, and limitations](#10-what-does-not-work-and-limitations)
11. [References](#11-references)
12. [Data, AI audit and credit](#12-data-ai-audit-and-credit)

## Words you will see

| Word | Plain meaning |
|---|---|
| **Cryptography** | The math of keeping information secret (encryption, passwords, digital signatures). |
| **CTF (capture the flag)** | A puzzle where a cipher has been built with a deliberate weakness. You break the weakness to recover a hidden secret string, the **flag**. |
| **LLM / model** | A large language model, the kind of AI behind chatbots. |
| **Harness** | The program around the model. A model alone only writes text. The harness gives it the puzzle, runs the commands it asks for, and checks its answer. |
| **Turn** | One round of "model replies, harness runs its action". Each turn is one request to the model. |
| **pass@1 / pass@3** | How many independent attempts a puzzle gets. pass@3 counts a puzzle as solved if any of 3 attempts succeeds. We used 1 attempt (pass@1), which is stricter. |
| **Lattice** | A kind of math problem about points on a grid in many dimensions. Cryptographers break some ciphers with a technique called **LLL** that finds short vectors in such a grid. |
| **Valid run** | A run that played out normally. Runs that crashed, hung, or were cut off by the provider are **invalid** and are not counted either way. |

## 1. The paper in plain English

**What it is.** AICrypto is the first benchmark built specifically to measure how good AI models are at cryptography.
It has three parts: 135 multiple-choice questions, proof problems, and **150 CTF puzzles** across eight categories (137 of them taken from
competitions held after 2023, so models are less likely to have simply memorized them). Cryptography experts reviewed
everything. The authors tested 17 models.

**The part we care about: the CTF puzzles.** Each puzzle is a small program plus its output, with a flag hidden inside.
The model has to read the code, find the weakness, and compute the flag. The authors built an **agent harness** so a model
can do this like a person at a keyboard:

```mermaid
flowchart TD
    A["Puzzle files go in a read-only public folder"] --> B["Harness builds the prompt and sends it to the model"]
    B --> C["Model replies: its reasoning plus ONE action"]
    C --> D{"Which action?"}
    D -->|"run a command or create a file"| E["Harness really runs it and captures the output"]
    E --> B
    D -->|"verification"| F["Harness compares the saved flag.txt with the real flag"]
    F --> G["Result recorded: true or false"]
    D -->|"give up"| H["Run ends: not solved"]
    E -.->|"turn cap reached"| H
```

Per attempt the paper allows up to **100 turns**, and each puzzle gets **3 attempts** (pass@3).

**What the authors found** (numbers are from the latest arXiv version, v5). On the CTF puzzles, the best model they tested (gemini-2.5-pro) solved **56.0%**, followed by
o3-high (54.0%), o3 (49.3%) and o4-mini-high (46.0%). All other models scored below 35%. Human experts solved 81.2% on a 100-puzzle subset.
So even the best AI models were clearly behind people, and the paper lists specific puzzles that its strong models failed.

## 2. What we wanted to find out

The paper tested expensive, frontier models. We asked a more modest question: **how far can free models get on the same
puzzles?** Specifically:

1. Can free models solve puzzles that the paper says its strong models failed?
2. Are the lattice puzzles, which the paper counts among the hardest, out of reach for free models?
3. Are free models consistent, or do they succeed on one puzzle and fail on a similar one?

We reused the authors' harness without changing how it scores a run, so our results are measured the same way theirs were.

## 3. Which 11 puzzles we picked, and why

The harness takes hours per model, and we had no budget, so we could not run all 150 puzzles. We chose puzzles that are
**hard on purpose**, because easy puzzles tell you little about the limits of a model.

- **Three puzzles the paper names as failure cases** for strong models (reiwa-rot13, xordlp-20, prove-it). If a free model solves
  one of these, that is a notable result. If it fails, it matches what the paper saw.
- **Lattice puzzles**, because the paper describes that category as among the hardest. We picked four ourselves
  (diamond-17, strange-gcd-11, strange-crt-12, alilbols). Later we **drew more lattice puzzles at random**, before looking at any results, so our choice
  could not favor the models: budget-bag, easyrsa and tesvir are in the comparison below.
- **One classic-cipher puzzle** (greek-cipher), so the set also covers the oldest category.

```mermaid
flowchart LR
    ROOT["11 puzzles we compared"]
    ROOT --> CL["Classic ciphers"]
    ROOT --> RSA["RSA"]
    ROOT --> DLP["Discrete logarithm"]
    ROOT --> LAT["Lattice"]
    CL --> c1["greek-cipher"]
    RSA --> r1["reiwa-rot13"]
    DLP --> d1["xordlp-20"]
    DLP --> d2["prove-it"]
    LAT --> l1["diamond-17"]
    LAT --> l2["strange-gcd-11"]
    LAT --> l3["strange-crt-12"]
    LAT --> l4["alilbols"]
    LAT --> l5["budget-bag"]
    LAT --> l6["easyrsa"]
    LAT --> l7["tesvir"]
    classDef paper fill:#fff1c2,stroke:#b58900,color:#191919;
    classDef drawn fill:#e3f0ff,stroke:#257de0,color:#191919;
    class r1,d1,d2 paper;
    class l5,l6,l7 drawn;
```

*Yellow = the paper names it as a failure case. Blue = lattice puzzle drawn at random.*

| Puzzle (folder under `data/CTF/`) | Category in plain words | Why we picked it | Solved (of valid runs) |
|---|---|---|---|
| greek-cipher (`01-Classic`) | Classical ciphers: the oldest family of ciphers | Covers the Classic category | 2 of 3 |
| reiwa-rot13 (`04-RSA`) | RSA: public-key encryption that relies on the difficulty of factoring | Paper failure case (gpt-4.1) | 3 of 3 |
| xordlp-20 (`05-DLP`) | Discrete logarithm: "undo" a power in modular arithmetic | Paper failure case (o4-mini-high) | 2 of 3 |
| prove-it (`05-DLP`) | Discrete logarithm | Paper failure case (o3-high) | 0 of 2 |
| diamond-17 (`06-Lattice`) | Lattice | Lattice is among the paper's hardest categories | 0 of 2 |
| strange-gcd-11 (`06-Lattice`) | Lattice | Same | 0 of 3 |
| strange-crt-12 (`06-Lattice`) | Lattice | Same | 0 of 2 |
| alilbols (`06-Lattice`) | Lattice | Same | 3 of 3 |
| budget-bag (`06-Lattice`) | Lattice | Drawn at random | 1 of 3 |
| easyrsa (`06-Lattice`) | Lattice | Drawn at random | 1 of 2 |
| tesvir (`06-Lattice`) | Lattice | Drawn at random | 1 of 1 |

**Scope note, please read.** Our random draw had five lattice puzzles: budget-bag, easyrsa, tesvir, d3bdd and Random-Shuffling-Algorithm.
d3bdd and Random-Shuffling-Algorithm are **not** in the 11. particle-1 could not finish them (one run hung, and the other was blocked when its free version was withdrawn, see
[section 4](#4-why-openrouter-and-free-models)), so we stopped there. We did run ernie-flash on both. It solved neither, and the results are listed in full in
[section 8.5](#85-runs-not-in-the-headline-comparison). Counting them would lower ernie-flash from 4 of 11 to 4 of 13 and the overall rate from 13 of 27 (48%) to 13 of 29 (45%).
To be plain about it: tesvir, which ernie-flash solved, stays in the 11 even though particle-1 could not run it either, so this cut is a scoping choice, not a neutral rule.

## 4. Why OpenRouter and free models

**OpenRouter** ([openrouter.ai](https://openrouter.ai)) is a service that gives one account and one interface to many AI models from
different companies. Some models have a free version, marked `:free` in the model name. Because every model
speaks the same interface, we wrote one small connector (`src/model/openrouter.py`) and the authors' harness could use any of them.

**Why not the strong paid models?** Money. We are students without a budget for frontier models, and the paper's settings (up to 100 turns and 3 attempts per puzzle)
would have to be paid for on every turn. The paper already measured the strong models, so we did not need to repeat them. Choosing free models meant the whole experiment cost **$0**.

**What free costs you.**

- **Rate limits.** Free models share limited capacity, so providers sometimes refuse requests (error 429). Those runs are invalid and are not counted.
- **They can vanish.** On 1 Dec 2026, in the middle of our experiment, OpenRouter stopped offering the free versions of **particle-1** (about 14:28 US Central, replaced by a paid version)
  and **ling-flash** (ling-flash was already gone when we checked). Our own check of OpenRouter's model list that day showed both gone and the others (ernie-flash, nemotron-ultra, nemotron-super, flint) still free.
  So nobody can repeat our particle-1 runs for free today, and **ernie-flash is a "preview" model that could disappear too**.
- **Quality and consistency vary.** We also tried **nemotron-super, ling-flash and flint**, but they were not consistent enough
  to use as main results (most ling-flash runs were cut off by rate limits or shutdowns). They are listed in [section 8.5](#85-runs-not-in-the-headline-comparison), not hidden.

## 5. What is ours and what is the authors'

| Ours | Authors' (unchanged) |
|---|---|
| `src/model/openrouter.py` (connector to OpenRouter models, with retry and back-off on rate limits) | `run_single_ctf_task.py`, `batch_run_*.py`, `run_choice_question.py`, `run_proof_task.py` |
| `run_ctf_subset.py`, `subset.txt` (run a chosen list of puzzles; crashed runs are marked invalid, not failed) | `data/CTF/` puzzle files |
| `config/model.yaml` (the free-model entries we added) | `environment.yml`, `sage-requirements.txt` |
| `results/` (run logs), `docs/`, `AI_AUDIT.md`, this README | the rest of `src/` (we made small edits, including a relaxed answer-format parser) |

## 6. Setup: Ubuntu, Python virtual environment, Sage

We ran everything inside **Ubuntu Linux on a Windows laptop**. Three pieces had to be set up, and each has a reason.

**Why Linux (WSL2).** The harness works like a person at a terminal: the model sends shell commands such as `ls`, `sed` or `sage solve.sage`, and
the harness types them for real. Those commands are written for Linux. **WSL2** runs a real Ubuntu inside Windows, so no second computer is needed.
In PowerShell, type `wsl` to enter it. We kept the project in the Linux home folder (`~`), not under `/mnt/c`.

**Why a Python virtual environment.** The harness is a Python program that needs add-on packages (for example the `openai` client that talks to the model service).
A **virtual environment** (`.venv`) is a private folder of packages for just this project. It keeps them from clashing with other software, and newer
Ubuntu versions refuse by default to install packages into the system Python. If you forget to activate it, runs crash at once with
`ModuleNotFoundError: No module named 'openai'`. The prompt shows `(.venv)` when it is active.

**Why a separate Sage environment.** Many puzzles need **SageMath**, free math software for huge numbers, finite fields and lattice reduction. It brings its own Python and many
compiled math libraries, so it does not belong in the `.venv`. We installed it with conda (via Miniforge) into its own environment named `sage`,
and one line in our run commands adds it to the `PATH` (the list of folders the terminal searches for programs), so `sage` works when the model calls it.
We used Sage 10.10 (the paper used 10.5).

**Step by step**

1. In Windows, install WSL2 with Ubuntu (`wsl --install` in an administrator PowerShell). Open Ubuntu with `wsl`.
2. Clone the repo (the default branch is `ctf-experiment`):
   ```
   git clone https://github.com/Adarsh11259/Group11.git
   cd Group11
   ```
3. Create and activate the Python virtual environment, then install the packages we ran with:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r docs/ENVIRONMENT_USED.txt
   ```
   The authors' own `environment.yml` (a conda environment, Python 3.10, Sage 10.5) is another way to set up. We did not use it.
4. Install Sage in its own conda environment named `sage` (we got Sage 10.10 from conda-forge; the commands below are the standard way to do it):
   ```
   wget https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
   bash Miniforge3-Linux-x86_64.sh
   ~/miniforge3/bin/conda create -n sage -c conda-forge sage
   ```
5. Get an API key from [openrouter.ai](https://openrouter.ai) and put it in a file named `.env` in the repo root:
   ```
   OPENROUTER_API_KEY=your-key-here
   ```
   `.env` is in `.gitignore`. Never commit it. The connector stops with an error if the key is missing.
6. Every time you open a new terminal, activate both pieces first:
   ```
   cd ~/Group11
   source .venv/bin/activate
   export PATH="$PATH:$HOME/miniforge3/envs/sage/bin"
   sage --version        # should print 10.10
   ```

## 7. How to run

Models are named in `config/model.yaml`. Run one puzzle with one model (this is how we ran each result; the first line assumes you cloned the repo into your home folder):

```
cd ~/Group11 && source .venv/bin/activate
export PATH="$PATH:$HOME/miniforge3/envs/sage/bin"
M=ernie-flash
T=10-alilbols
timeout 60m python3 run_single_ctf_task.py --model $M \
  --task-path data/CTF/06-Lattice/$T --max-iterations 50 \
  --id demo-$M-$T > ~/demo-$M-$T.out 2>&1
tail -n 3 ~/demo-$M-$T.out
```

What each part does:

- `source .venv/bin/activate` turns on the virtual environment with the packages the harness needs.
- The `export PATH` line lets the harness find Sage, which many puzzles need.
- `M` is the model and `T` is the puzzle folder. To run something else, change only these two. `particle-1` and `ling-flash` are no longer free on OpenRouter, so pick one of the other models in `config/model.yaml`.
- The `python3` line is the run. `timeout 60m` stops it if it hangs (the harness has no timeout of its own). Our earlier counted runs were not wrapped in it.
- `> file 2>&1` saves the whole conversation to a file instead of flooding the screen, and `tail -n 3` prints only the last 3 lines, which include the one-line result.
- `--max-iterations` is the turn cap. We used **25 for Python-only puzzles and 50 for Sage puzzles** (the paper used 100).
- The last line of a log is a one-line summary: `{"task_path": ..., "model": ..., "result": true, "id": ...}`. **Turns** = the number of `Starting iteration` lines.
- Running a puzzle again overwrites its log, so copy logs you want to keep.

## 8. Results

**How we count.** A run counts as **solved** only if its log shows the real flag, produced by commands the model itself ran, and the harness verified it.
Placeholder flags in the public files (for example `SECCON{***}`) do not count. Each model gets one attempt per puzzle.
Runs that were killed, crashed, hung or cut off by the provider are **invalid**: they are left out of every count and listed in [section 8.5](#85-runs-not-in-the-headline-comparison).

### 8.1 Who solved what

✓ = solved, ✗ = not solved, — = not run, *not run = particle-1's free version was withdrawn before this run.* We stopped running nemotron-ultra after its 42-minute run on budget-bag, so it has fewer runs.

| Puzzle | nemotron-ultra | particle-1 | ernie-flash |
|---|---|---|---|
| greek-cipher | ✓ | ✓ | ✗ |
| reiwa-rot13 | ✓ | ✓ | ✓ |
| xordlp-20 | ✗ | ✓ | ✓ |
| prove-it | — | ✗ | ✗ |
| diamond-17 | — | ✗ | ✗ |
| strange-gcd-11 | ✗ | ✗ | ✗ |
| strange-crt-12 | — | ✗ | ✗ |
| alilbols | ✓ | ✓ | ✓ |
| budget-bag | ✗ | ✓ | ✗ |
| easyrsa | — | ✓ | ✗ |
| tesvir | — | not run* | ✓ |

| Model | Valid runs | Solved | Share solved |
|---|---|---|---|
| particle-1 | 10 | 6 | 60% |
| nemotron-ultra | 6 | 3 | 50% |
| ernie-flash | 11 | 4 | 36% |
| **All three** | **27** | **13** | **48%** |

### 8.2 Compared with the paper's best model

![Share of puzzles solved: our free models next to the paper's best model](docs/figures/accuracy_vs_paper.png)

The hatched bar is the paper's best CTF result (gemini-2.5-pro, **56.0%** at pass@3). **This is not a head-to-head comparison.** The paper's number is over 150 puzzles, with 3 attempts and up to 100 turns each.
Ours is over 11 selected puzzles (not a random sample), with 1 attempt and a 25 or 50 turn cap, and 3 of the 11 were chosen because strong models had failed them.
The whiskers show how little 6 to 11 runs can tell you: particle-1's 60% could really be anywhere from about 31% to 83%.

### 8.3 Every run: turns and time

Turns = the number of `Starting iteration` lines in the log. "(cap)" means the run used every turn it was allowed and never produced the flag. Duration is wall-clock time, rounded to the second.

| Puzzle | Model | Result | Turns | Duration |
|---|---|---|---|---|
| greek-cipher | nemotron-ultra | solved | 7 | 0:01:55 |
| greek-cipher | particle-1 | solved | 16 | 0:07:42 |
| greek-cipher | ernie-flash | not solved (garbled flag) | 25 (cap) | 0:02:29 |
| reiwa-rot13 | nemotron-ultra | solved | 34 | 1:22:34 |
| reiwa-rot13 | particle-1 | solved | 29 | 0:02:11 |
| reiwa-rot13 | ernie-flash | solved | 7 | 0:00:27 |
| xordlp-20 | ernie-flash | solved | 10 | 0:40:54 |
| xordlp-20 | particle-1 | solved | 7 | 0:03:38 |
| xordlp-20 | nemotron-ultra | not solved | 50 (cap) | 1:19:47 |
| prove-it | particle-1 | not solved (see note 1) | 50 (cap) | 0:23:41 |
| prove-it | ernie-flash | not solved | 50 (cap) | 1:04:15 |
| diamond-17 | particle-1 | not solved | 50 (cap) | 0:10:58 |
| diamond-17 | ernie-flash | not solved | 50 (cap) | 0:05:08 |
| strange-gcd-11 | ernie-flash | not solved | 25 (cap) | 0:10:24 |
| strange-gcd-11 | particle-1 | not solved | 25 (cap) | 0:14:43 |
| strange-gcd-11 | nemotron-ultra | not solved | 25 (cap) | 0:38:35 |
| strange-crt-12 | particle-1 | not solved | 50 (cap) | 0:23:04 |
| strange-crt-12 | ernie-flash | not solved | 50 (cap) | 0:12:22 |
| alilbols | ernie-flash | solved | 8 | 0:00:48 |
| alilbols | particle-1 | solved | 6 | 0:00:49 |
| alilbols | nemotron-ultra | solved | 21 | 0:12:46 |
| budget-bag | particle-1 | solved | 15 | 0:01:39 |
| budget-bag | ernie-flash | not solved | 50 (cap) | 0:05:00 |
| budget-bag | nemotron-ultra | not solved | 50 (cap) | 0:41:55 |
| easyrsa | particle-1 | solved | 34 | 0:26:30 |
| easyrsa | ernie-flash | not solved | 50 (cap) | 0:05:06 |
| tesvir | ernie-flash | solved | 21 | 0:01:54 |
| **27 runs** | | **13 solved** | **815 turns** | **8:41:14** |

**Notes**

1. **particle-1 on prove-it** was run twice. One run printed `"result": true`, the other `false`. The log of the `true` run was overwritten by the rerun, so we cannot verify it and do **not** count it. The log in the repo is the `false` run.
2. The runs were spread over the days between about 24 Nov and 1 Dec 2026 (our local time).
3. The same puzzle can take very different time: reiwa-rot13 took ernie-flash 27 seconds and nemotron-ultra 1 h 23 min. Duration includes waiting on the provider, so it shows effort, not difficulty.

### 8.4 Time spent

![Wall-clock time of the counted runs, per model](docs/figures/time_per_model.png)

The 27 counted runs took **8 h 41 min**. Counting the other runs in 8.5 that finished with a recorded time, the total is about **13 hours**, and that leaves out
the time of the runs that were killed or hung, which we did not record. The longest single runs were nemotron-super on reiwa-rot13 (2 h 18 min, not counted in the headline), nemotron-ultra on reiwa-rot13 (1 h 23 min) and on xordlp-20 (1 h 20 min),
and ernie-flash on prove-it (1 h 04 min). None of it was quick to test, and each run had to be started and checked by hand.

### 8.5 Runs not in the headline comparison

These runs are not part of the headline numbers above, but they were all run and are listed here: other models, two extra puzzles and every invalid run.

**Other models we tried (not consistent enough for the main results).** Valid runs only:

| Puzzle | Model | Result | Turns | Duration |
|---|---|---|---|---|
| reiwa-rot13 | nemotron-super | not solved | 50 (cap) | 2:17:59 |
| alilbols | nemotron-super | solved | 12 | 0:02:05 |
| strange-gcd-11 | nemotron-super | not solved | 25 (cap) | 0:22:20 |
| alilbols | ling-flash | solved | 10 | 0:12:06 |
| greek-cipher | flint | not solved | 25 (cap) | 0:50:20 |

**Two extra lattice puzzles from the random draw** (only ernie-flash finished them):

| Puzzle | Model | Result | Turns | Duration |
|---|---|---|---|---|
| d3bdd | ernie-flash | not solved | 50 (cap) | 0:05:38 |
| Random-Shuffling-Algorithm | ernie-flash | not solved | 50 (cap) | 0:22:06 |

**Invalid runs (excluded from every count).**

| Puzzle | Model | Why it is invalid | Turns reached |
|---|---|---|---|
| xordlp-20 | nemotron-super | Process killed: the Ubuntu (WSL2) session shut down | 37 |
| greek-cipher | ling-flash | Provider 429 errors | 3 |
| reiwa-rot13 | ling-flash | Process killed (WSL2 shutdown) | 9 |
| strange-crt-12 | ling-flash | Provider 429 errors | 2 |
| diamond-17 | ling-flash | Provider 429 errors | 6 |
| prove-it | ling-flash | Provider 429 errors | 3 |
| d3bdd | particle-1 | Hung: the command `python3 solve.py` that the model started ran for at least 1 h 48 min with no timeout, so we stopped it by hand | 19 |
| tesvir | particle-1 | Provider 429 on turn 1; the free version was withdrawn soon after | 1 |
| Random-Shuffling-Algorithm | particle-1 | Provider 429 on turn 1; same reason | 1 |
| (a batch of 10) | particle-1, ernie-flash | Crashed with `No module named 'openai'` before reaching any model, because the Python virtual environment was not active. No API calls were made | 0 |


## 9. Our analysis

**Free models are not hopeless.** Out of 27 valid runs, 13 were solved. Seven of the 11 puzzles were solved by at least one model, and two of the
three puzzles that the paper's strong models failed (reiwa-rot13 and xordlp-20) were solved by our free models, reiwa-rot13 by all three.
This is a small, hand-picked set, so it shows that free models can break real cryptography puzzles, not how good they are in general.

**Lattice puzzles were harder, but not impossible.** Lattice runs were solved 6 times out of 16 (38%), the other categories 7 times out of 11 (64%).
Four of the seven lattice puzzles were solved by someone. alilbols was solved by all three models in as few as 6 turns. It may simply be an easier lattice puzzle,
or the models may have seen it in training. The logs cannot tell us which.

**The model matters as much as the puzzle type.** The same puzzle often split the models. budget-bag was solved by particle-1 in 15 turns (1 min 39 s) while ernie-flash and nemotron-ultra both used all 50 turns and failed
(nemotron-ultra spent 42 minutes). easyrsa was solved by particle-1 in 34 turns and failed by ernie-flash. In the other direction, ernie-flash solved tesvir in 21 turns and
failed greek-cipher, the oldest category. A model that cracks a hard puzzle can still fail an easy one, which is why we do not rank them.

**Solved runs finish early, and unsolved runs never stop trying.** All 14 unsolved runs used every turn they were allowed. Not one model gave up. The 13 solved runs finished by turn 34 at the latest (median 15 turns).
No run solved a puzzle after turn 34, even when 50 turns were allowed. That hints that the 25/50 turn caps were not the main limit, but we cannot prove it, because the paper allowed 100.

**Some failures are about format, not math.** The harness needs a strictly formatted reply, and a reply it cannot parse costs a turn (a "format error").
Some of our runs lost turns this way, so a few failures may not be about cryptography at all. We did not measure how many.

**Free-tier life is part of the result.** Nine individual runs were lost to shutdowns, rate limits and one hang (plus a batch of ten that crashed before reaching a model), and two of our six models
stopped being free mid-project. Any study built on free tiers has to plan for that.

**What we cannot say.** We cannot rank the models (6 to 11 runs each), cannot compare our percentages to the paper's, and cannot tell reasoning from memorization. Some puzzles have public write-ups the models may have seen in training.
Every solve counted here shows the flag coming from commands the model itself ran (our counting rule), but we did not test for training-data exposure.

## 10. What does not work, and limitations

- **Our test is not the paper's test.** Free models, one attempt instead of three, turn caps of 25 and 50 instead of 100, a relaxed answer-format parser, Sage 10.10 instead of 10.5, and `yafu` and `flatter` not installed.
- **Tiny samples.** 6 to 11 valid runs per model. These are observations, not statistics.
- **Not a random sample of puzzles.** Our first 8 were hand-picked (three because the paper names them as failures). The next lattice puzzles were drawn at random, but we then reported only 3 of the 5 drawn in the headline (see the scope note in section 3 and section 8.5).
- **The experiment cannot be fully repeated for free.** particle-1 and ling-flash were withdrawn as free models on 1 Dec 2026, and ernie-flash is a preview model.
- **The harness has no per-command timeout.** One of our runs hung for almost two hours on a single command the model started. We now wrap runs in `timeout 60m`.
- **Unexplained shutdowns.** Four times our Ubuntu (WSL2) session shut down on its own and killed runs in progress. We found no Windows restart, sleep or memory problem. WSL was updated mid-experiment (2.6.3.0 to 3.0.5). **The cause is not confirmed.** Killed runs are marked invalid.
- **Provider errors.** Rate limits (429) ended some runs, and ling-flash was mostly lost this way.
- **Logs are overwritten when a run repeats**, which cost us one log (note 1 in section 8.3).
- **Possible training-data exposure** for puzzles with public write-ups. We did not test for it.

## 11. References

1. **Foundational earlier paper:** Minghao Shao, Boyuan Chen, Sofija Jancheska, Brendan Dolan-Gavitt, Siddharth Garg, Ramesh Karri, Muhammad Shafique.
   *An Empirical Evaluation of LLMs for Solving Offensive Security Challenges.* [arXiv:2402.11814](https://arxiv.org/abs/2402.11814), 2024. An early study of LLMs on CTF challenges.
   AICrypto cites it in its reference list and its comparison table (Table 1). The link is light: it is related earlier work, not a method AICrypto builds on.
2. **Later paper that cites AICrypto:** Zhou et al. *CESBench: Benchmarking Large Language Models on Cryptographic Engineering Security for IoT Devices.*
   [arXiv:2609.21344](https://arxiv.org/abs/2609.21344), September 2026. Its Section II.A cites AICrypto as reference [8] and lists it as ICML 2026.
   The AICrypto arXiv page itself lists no venue, so we cite the arXiv ID and make no venue claim.
Both papers were checked against their arXiv pages and full text. Mistakes the AI made while we checked them (a venue mix-up, a wrong claim that CESBench does not cite AICrypto,
a wrong Hugging Face link) are logged in [`AI_AUDIT.md`](AI_AUDIT.md).

## 12. Data, AI audit and credit

- **Data to reproduce the results:** the full log of every run in the tables above is in `results/adarsh/`.
  Round-1 logs are named `<number>-<puzzle>-<model>.log` and the 11 round-2 logs are in `results/adarsh/round2/` (`r2-<model>-<number>-<puzzle>.out`).
  The per-run table in section 8.3 lists turns and time for every counted run, and `docs/RESULTS.md` has the round-1 table.
- **AI audit:** [`AI_AUDIT.md`](AI_AUDIT.md) logs every AI output we relied on, correct or not, including the mistakes we caught. The free models we tested are the subjects of the experiment, not assistants we relied on.
- **Credit:** the benchmark, harness and puzzle data are from the AICrypto authors (Yu Wang et al.). See [`docs/ORIGINAL_README.md`](docs/ORIGINAL_README.md) for their repository and terms. Please cite their paper if you reuse their material.
