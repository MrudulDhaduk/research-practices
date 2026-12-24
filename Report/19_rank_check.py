"""Where did the right chunk rank for each question the RAG system failed?

No API calls, so it is free to run. Rank 1 is the best match. RAG only sends
the top 5 chunks, so a rank above 5 means the model never saw that text.
"""
from pathlib import Path

import json

import numpy as np
from sentence_transformers import SentenceTransformer

DATA = Path(__file__).parent.parent / "Python Practices"

model = SentenceTransformer("all-MiniLM-L6-v2")
paper = (DATA / "9_raft.txt").read_text(encoding="utf-8")
chunks = [paper[i : i + 1000] for i in range(0, len(paper), 800)]
embeddings = np.load(DATA / "14_embeddings.npy")

# question id -> phrases that only appear in a chunk holding (part of) the answer
evidence = {
    4: ["new corner cases appeared"],
    17: ["can still be overwritten by a future leader"],
    18: ["decrements nextindex"],
    19: ["commit a blank no-op"],
    21: ["servers disregard requestvote"],
    22: ["exceptionally difficult to understand", "second problem with paxos"],
}


def clean(text):
    # the PDF text splits words over lines and uses joined letters (ligatures)
    text = text.replace("-\n", "").replace("ﬁ", "fi").replace("ﬂ", "fl")
    return " ".join(text.split()).lower()


questions = json.loads((DATA / "10_raft_questions.json").read_text(encoding="utf-8"))

for q in questions:
    if q["id"] not in evidence:
        continue
    scores = embeddings @ model.encode(q["question"])
    order = list(scores.argsort()[::-1])
    print("\nQuestion", q["id"], "-", q["question"])
    for phrase in evidence[q["id"]]:
        ranks = [order.index(i) + 1 for i, c in enumerate(chunks) if phrase in clean(c)]
        print(f"  '{phrase}': rank {min(ranks) if ranks else 'not found'}")
