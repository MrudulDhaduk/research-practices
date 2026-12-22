# Research Practices: question answering over the Raft paper

This project compares ways of getting an LLM to answer questions about one research paper, [In Search of an Understandable Consensus Algorithm (Raft)](https://raft.github.io/raft.pdf).

| # | Architecture | Status |
|---|---|---|
| 1 | Direct prompting: send the whole paper with each question | Done |
| 2 | RAG: split the paper, search it, send only the matching pieces | Planned |
| 3 | Agentic, first version | Planned |
| 4 | Agentic, second version | Planned |

## Baseline: direct prompting

Model: `gemini-3.5-flash-lite`. One run over 30 questions, 4 of which the paper does not answer.

| Measure | Result |
|---|---|
| Score | 30/30 |
| Average time per question | 6.12 seconds |
| Total tokens | 684,652 |

An answer passes when it contains the expected keywords. This is a simple check, not a full judgement of correctness. Since this setup passed every question, later architectures can be compared with it on time and tokens, or on a harder question set.

## Running it

Run these from the `Python Practices` folder, with the `GEMINI_API_KEY` environment variable set.

1. `pip install -r ../requirements.txt`
2. Download the [paper](https://raft.github.io/raft.pdf) and save it as `9_Raft.pdf`.
3. `python 9_pdf_read.py` writes `9_raft.txt`.
4. `python 12_direct_full.py` asks the questions and saves `12_results.json`. It skips questions already in that file, so delete it to start a fresh run.
5. `python 13_score.py` prints the score.

Files `1_` to `8_` are Python practice exercises done before the experiment. `10_direct_raft.py` and `11_score.py` are the first 5-question version.
