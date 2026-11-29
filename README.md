# Group 11: Testing free LLMs on AICrypto CTF crypto challenges

CS 4371 team project, Fall 2026. Paper: **AICrypto: Evaluating Cryptography Capabilities of Large Language Models**,
Yu Wang et al., [arXiv:2507.09580](https://arxiv.org/abs/2507.09580).

The AICrypto authors built a benchmark of cryptography tasks and an agent harness that lets an AI model attack
capture-the-flag (CTF) challenges. We reused their harness and ran **free OpenRouter models** on **8 of their CTF
challenges**, including three the paper names as failure cases. The harness and the challenge data are the authors'.
The experiment, the OpenRouter client, the subset runner and the results are ours.

- Results and every individual run: [`docs/RESULTS.md`](docs/RESULTS.md)
- Raw run logs (the data behind the results): [`results/`](results/)
- AI use and the errors we caught: [`AI_AUDIT.md`](AI_AUDIT.md)
- The authors' original README: [`docs/ORIGINAL_README.md`](docs/ORIGINAL_README.md)

## What is ours and what is the authors'

| Ours | Authors' (unchanged) |
|---|---|
| `src/model/openrouter.py` (client for OpenRouter models) | `run_single_ctf_task.py`, `batch_run_*.py`, `run_choice_question.py`, `run_proof_task.py` |
| `run_ctf_subset.py`, `subset.txt` (run a chosen list of challenges) | `data/CTF/` challenge files |
| `config/model.yaml` (model entries we added) | `environment.yml`, `sage-requirements.txt` |
| `results/` (run logs), `docs/`, `AI_AUDIT.md` | the rest of `src/` (we made small edits, including a relaxed answer parser) |

## Setup (clone and build)

1. Clone this repo and switch to our branch:
   ```
   git clone https://github.com/Adarsh11259/Group11.git
   cd Group11
   git checkout ctf-experiment
   ```
2. Install Python packages. We ran on Ubuntu (WSL2 on Windows) with the system Python 3.12.3 and pip. The exact
   packages we had installed are recorded in [`docs/ENVIRONMENT_USED.txt`](docs/ENVIRONMENT_USED.txt):
   ```
   pip3 install -r docs/ENVIRONMENT_USED.txt
   ```
   The authors' own `environment.yml` (a conda environment named `crypto`, Python 3.10, Sage 10.5) is another way
   to set up. We did not use it.
3. Some challenges need SageMath. We used Sage 10.10 from conda-forge, installed with Miniforge into an environment
   named `sage`, with `sage` available on the PATH when the runs started. The paper used Sage 10.5.
4. Get a free key from [openrouter.ai](https://openrouter.ai) and put it in a file named `.env` in the repo root:
   ```
   OPENROUTER_API_KEY=your-key-here
   ```
   `.env` is in `.gitignore`. Never commit it. The client stops with an error if the key is missing.
5. Free OpenRouter models are rate limited. OpenRouter's documentation ties a higher daily request limit to having
   bought credit, and the free providers sometimes return 429 errors. Runs that hit this are not valid results (see below).

## Deploy / run

Models are named in `config/model.yaml`. Run one challenge with one model:

```
python run_single_ctf_task.py --model particle-1 --task-path data/CTF/01-Classic/01-greek-cipher --max-iterations 25 --id demo
```

We used `--max-iterations 25` for Python tasks and `50` for Sage tasks.

To run the list in `subset.txt` on one or more models (one attempt each):

```
python run_ctf_subset.py --tasks subset.txt --models particle-1 ernie-flash --attempts 1 --jobs 1 --max-iterations 25
```

Each run writes its log to `outputs/CTF/<category>/<challenge>/<model>/run/run.log`. The last line of a log is a
one-line JSON summary with `"result": true` or `false`. Running a challenge again overwrites its log, so copy logs
you want to keep. `run_ctf_subset.py` also records every run in `outputs/subset_results.jsonl`; runs that crashed
are marked `"valid": false` and are not counted as failures.

## What works and what doesn't

**Works.** The harness runs with free OpenRouter models. Each challenge ran as one attempt per model.
We counted a run as solved only if its log shows the real flag produced by commands the model ran.

| Model | Solved | Not solved |
|---|---|---|
| nemotron-ultra | greek-cipher, reiwa-rot13, alilbols | xordlp-20, strange-gcd-11 |
| nemotron-super | alilbols | reiwa-rot13, strange-gcd-11 |
| particle-1 | greek-cipher, reiwa-rot13, xordlp-20, alilbols | strange-gcd-11, prove-it, strange-crt-12, diamond-17 |
| ernie-flash | reiwa-rot13, xordlp-20, alilbols | greek-cipher, strange-gcd-11, prove-it, strange-crt-12, diamond-17 |
| ling-flash | alilbols | (its other runs were invalid) |

- Four of the 8 challenges were solved by at least one model: greek-cipher, reiwa-rot13, xordlp-20 and alilbols.
  reiwa-rot13 and xordlp-20 are two of the three failure cases the paper names. prove-it, the third, stayed unsolved.
- Four were solved by no valid run: strange-gcd-11, strange-crt-12, diamond-17 and prove-it.
- Some failures came from wasted turns, not only hard math. Several runs spent many turns on empty or unreadable
  replies that the harness logs as a "format error" (for example particle-1 on strange-gcd-11: 22 of 25 turns).
- A teammate's separate runs of particle-1 on strange-gcd-11 and alilbols (`results/Aidan/`) gave the same outcomes as ours.

**Does not work / limits.**
- Our runs differ from the paper: free models, one attempt instead of three, turn caps of 25 (Python tasks) and
  50 (Sage tasks) instead of 100, a relaxed answer parser, Sage 10.10, and no yafu or flatter. So our numbers are
  not comparable to the paper's.
- Samples are tiny (one run per model per challenge). These are observations, not statistics.
- Runs ended by provider 429 errors, or killed when our Ubuntu (WSL2) session shut down, are marked INVALID and
  left out of the counts. ling-flash was mostly lost this way. The cause of the shutdowns is not confirmed.
- Some challenges have public write-ups, so a solve may reflect training data. We did not test for this.

## References

1. **Foundational earlier paper:** Minghao Shao, Boyuan Chen, Sofija Jancheska, Brendan Dolan-Gavitt, Siddharth Garg,
   Ramesh Karri, Muhammad Shafique. *An Empirical Evaluation of LLMs for Solving Offensive Security Challenges.*
   [arXiv:2402.11814](https://arxiv.org/abs/2402.11814), 2024. An early study of LLMs on CTF challenges.
   AICrypto cites it in its reference list and its comparison table (Table 1). The link is light: it is related
   earlier work, not a method AICrypto builds on.
2. **Later paper that cites AICrypto:** Zhou et al. *CESBench: Benchmarking Large Language Models on Cryptographic
   Engineering Security for IoT Devices.* [arXiv:2609.21344](https://arxiv.org/abs/2609.21344), September 2026.
   Its Section II.A cites AICrypto as reference [8] and lists it as ICML 2026. The AICrypto arXiv page itself lists
   no venue, so we cite the arXiv ID and make no venue claim.

Both papers were checked against their arXiv pages and full text. Mistakes the AI made while we checked them
(a venue mix-up, a wrong claim that CESBench does not cite AICrypto, a wrong Hugging Face link) are logged in `AI_AUDIT.md`.

## Data to reproduce the results

- `results/adarsh/<challenge>-<model>.log`: the full log of each run we counted.
- `results/Aidan/`: a teammate's two runs and a `results.csv` summary.
- `docs/RESULTS.md` lists every run with its turn count and result so each row can be checked against a log.

## Credit

The benchmark, harness and challenge data are from the AICrypto authors (Yu Wang et al.). See
`docs/ORIGINAL_README.md` for their repository and terms. Please cite their paper if you reuse their material.
