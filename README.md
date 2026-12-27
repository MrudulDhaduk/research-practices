# Research Practices: question answering over the Raft paper

This project compares ways of getting an LLM to answer questions about one research paper, [In Search of an Understandable Consensus Algorithm (Raft)](https://raft.github.io/raft.pdf).

## Architectures

1. **Direct prompting:** send the whole paper with each question.
2. **RAG:** split the paper into overlapping chunks, embed them with `all-MiniLM-L6-v2`, and send only the 5 closest chunks.
3. **Agentic (tool calling):** the model is given a `search_paper` tool. It chooses what to search for and whether to search again before answering.
4. **Agentic with verification:** built on the retry loop below, plus a second model call that checks the answer is supported and complete, and triggers another search if not.

**Extra variant, fixed retry loop:** RAG, and if the reply is "Not in the document", rewrite the search query and try again (up to 3 tries). Here the code controls the loop, not the model. Architecture 4 uses the same kind of loop.

## Results

Model: `gemini-3.5-flash-lite`. One run of each over 30 questions, 4 of which the paper does not answer.

| Architecture | Score | Total tokens | Average time per question |
|---|---|---|---|
| Direct prompting | 30/30 | 684,652 | 6.12 s |
| RAG | 24/30 | 38,244 | 6.60 s |
| Agentic (tool calling) | 28/30 | 106,428 | 16.58 s |
| Agentic with verification | 25/30 | 94,111 | 11.89 s |
| Extra variant: fixed retry loop | 25/30 | 62,013 | 11.08 s |

- RAG failed questions 4, 17, 18, 19, 21 and 22. Tool calling failed only 17 and 19. The retry loop and verification each fixed 18 and failed the other five.
- Verification used about 1.5 times the tokens of the retry loop without raising the score.
- An answer passes when it contains the expected keywords. This is a simple check, not a full judgement of correctness.
- Each architecture ran once, so a difference of one question is too small to rank them.

## Running it

Run these from the `Python Practices` folder, with the `GEMINI_API_KEY` environment variable set.

1. `pip install -r ../requirements.txt`
2. Download the [paper](https://raft.github.io/raft.pdf) and save it as `9_Raft.pdf`.
3. `python 9_pdf_read.py` writes `9_raft.txt`.

| Architecture | Ask the questions | Score |
|---|---|---|
| Direct prompting | `python 12_direct_full.py` | `python 13_score.py` |
| RAG | `python 15_rag_full.py` | included in the same script |
| Agentic (tool calling) | `python 22_tool_calling.py` | `python 23_tool_score.py` |
| Agentic with verification | `python 20_agentic_verify.py` | `python 21_verify_score.py` |
| Extra variant: fixed retry loop | `python 17_agentic_full.py` | `python 18_agentic_score.py` |

Run `15_rag_full.py` before the agentic scripts, because it creates the chunk embeddings they load. Each script that asks questions skips those already in its results file, so delete that file to start a fresh run.

`python ../Report/19_rank_check.py` shows where the chunk holding each answer ranked for the questions RAG failed. It makes no API calls.

## Other files

Files `1_` to `8_` are Python practice exercises done before the experiment. `10_direct_raft.py`, `11_score.py`, `14_RAG.py` and `16_agentic.py` are early small-scale versions.

`24_multi_tool.py` is a small separate exercise where the model chooses between two Python functions, `add` and `count_words`.
