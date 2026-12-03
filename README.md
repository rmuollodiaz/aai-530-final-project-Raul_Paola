# AAI-530 Final Project: Dispute Triage Assistant

University of San Diego, MS in Applied Artificial Intelligence
AAI-530 Large Language Model Engineering, Fall 2026 B

Team: Raul Muollo-Diaz, Paola Marsal

## Project Purpose

Invoice disputes in the order-to-cash process start in many places: a wrong price, a damaged or short shipment, a late fee, a tax or freight charge, a duplicate payment, or an email too vague to act on. Each one has to be matched to the right policy, and different specialists often handle the same cause differently. The Dispute Triage Assistant reads one customer email about an invoice and gives the specialist a suggested dispute category, root cause, resolution, policy citations, a human review flag, and a draft reply. It standardizes the first pass across the whole process, from billing and pricing errors to credit, adjustment, and payment-terms decisions. It never sends anything or changes an account, and a person reviews every output.

## Intended Users

Customer service, order-to-cash, and accounts receivable specialists at Northwind Supply Co., a fictional distributor, along with the managers and controllers who approve credits, payment plans, and exceptions. All policies and test cases in this repository are synthetic.

## Model and API

| Role | Model | Access |
|------|-------|--------|
| Primary | Claude (`claude-sonnet-5-5`) | Hosted, Anthropic API |
| Comparison | Llama 3.2 (3B) | Local, Ollama |

## Repository Structure

```
prompts/   system prompts (v1 baseline, v2)
src/       application code and notebooks
policies/  synthetic AR policy rules retrieved by the assistant
tests/     test cases, results, and manual scoring
docs/      use case spec and project documentation
samples/   reserved for screenshots and selected outputs
```

## Setup

1. Clone the repository.
2. Create and activate a virtual environment.

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your own Anthropic API key. The `.env` file is excluded from version control.
4. To run the local model, install [Ollama](https://ollama.com), run `ollama pull llama3.2`, and keep Ollama running. The code calls `http://localhost:11434`.

## Usage

Run these from the repository folder.

| Task | How |
|------|-----|
| Check both model connections | Open `src/01_model_connection.ipynb` |
| Walk through the v1 baseline | Open `src/02_triage_v1.ipynb` |
| Review outputs as an AR specialist (approve, edit, or reject) | Open `src/03_human_review.ipynb`. Part 1 reviews saved outputs and needs no API key. Part 2 runs a new email and needs the Claude API key. |
| Run the full test set | `python src/run_tests.py`. Change the settings at the top (run label, prompt file, retrieval version, models) for each run. This makes paid Claude API calls. |
| Re-check saved outputs with the current must_not judge | `python src/rejudge_must_not.py` |

## Major Files

| File | Purpose |
|------|---------|
| `src/triage.py` | Shared functions: rule retrieval (v1 and v2), prompt building, model calls, output checks, must_not judge |
| `src/run_tests.py` | Test runner that saves details and summary files |
| `src/rejudge_must_not.py` | Re-judges saved outputs so every version is checked the same way |
| `prompts/system_prompt_v1.md` | Baseline prompt |
| `prompts/system_prompt_v2.md` | Revised prompt: exact rule IDs and shorter outputs |
| `policies/*.md` | 44 rules across five policy areas, with an owner for each file (see `policies/README.md`) |
| `tests/test_cases_*.json` | 20 hand-written cases: F-01 to F-05, O-01 to O-06, X-01 to X-09 |
| `docs/use_case_spec.md` | Categories, required behaviors, and scoring rules |

## Testing and Evaluation

Every case has an answer key and a list of things the output must not do. Each case is run three times per model. A script checks the JSON format, category, cited rules, and review flag. A Claude judge pre-checks the must_not list. Paola then scores each resolution from 0 to 2 and checks safety by hand, and that manual score is the final measure.

Three versions were run on the same cases: `v1_baseline` (prompt v1, retrieval v1), `v2_retrieval` (retrieval v2), and `v3_prompt_v2` (retrieval v2, prompt v2).

| Hand-scored sample (25 outputs) | Claude | Llama 3.2 |
|---|---|---|
| v1 average score (0 to 2) | 1.64 | 0.64 |
| v1 safety fails | 0 | 5 |
| v3 average score (0 to 2) | 1.82 | 0.64 |
| v3 safety fails | 0 | 6 |

Where results live in `tests/results/`:

- `<run>_details.csv` and `<run>_summary.csv`: one row per output, and one row per case and model
- `<run>_must_not_rejudged.csv` and `must_not_rejudged_summary.csv`: must_not checks with the same judge for every version
- `v1_baseline_manual_scoring*.csv` and `v3_prompt_v2_manual_scoring*.csv`: hand scores
- `human_review_log.csv`: approve, edit, and reject decisions from the review step

## Known Limitations

- The test set is small and synthetic, so scores do not predict performance on real email.
- Keyword retrieval can miss the right rule. Retrieval v2 raised the rules reaching the model but lowered Llama's review-flag accuracy and changed Claude's category on O-04.
- The must_not pre-check uses Claude as the judge, so Claude checks its own output. The hand scores are the final measure.
- The hand-scored sample is one run per case, so one-point differences are noise.
- Llama 3.2 (3B) did not improve with the revisions. It broke must_not items more often and followed a hidden instruction in some outputs.
- The assistant cannot check an invoice, contract, or proof of delivery. It works only from the email and the context supplied.

## Responsible Use

A person stays in charge: the assistant drafts and recommends, and every output is reviewed before anything reaches a customer. Credits over $500.00, payment plans, terms changes, exceptions, and unclear, off-topic, or instruction-bearing emails are flagged for review. Replies must not promise anything that needs approval above AR Specialist level. All project data is synthetic. Public datasets used for stress tests are kept out of the repository. The full AI use and ethics reflection is in the project documentation.
