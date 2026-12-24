import json
import time
from pathlib import Path

import numpy as np
from google import genai
from sentence_transformers import SentenceTransformer

client = genai.Client()
tokens = 0                                  # FIX: create the counter

HERE = Path(__file__).parent
model = SentenceTransformer("all-MiniLM-L6-v2")
paper = (HERE / "9_raft.txt").read_text(encoding="utf-8")
chunks = [paper[i : i + 1000] for i in range(0, len(paper), 800)]
embeddings = np.load(HERE / "14_embeddings.npy")


def llm(prompt):                            # FIX: one place that counts tokens
    global tokens
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=prompt
    )
    tokens += interaction.usage.total_tokens
    return interaction.output_text.strip()


def rewrite(question, tried):
    return llm(f"""Rewrite this question as a search query for the Raft paper.
These queries already failed: {tried}
Use clearly different words. Return only the query.

QUESTION: {question}""")


def answer(question, query):
    scores = embeddings @ model.encode(query)
    top = scores.argsort()[::-1][:5]
    context = "\n\n".join(chunks[i] for i in top)
    return llm(f"""Answer the question using only the document below.
If the document doesn't contain the answer, say "Not in the document."

DOCUMENT:
{context}

QUESTION:
{question}""")


def agentic(question):
    query = question
    tried = []
    for attempt in range(3):
        reply = answer(question, query)
        if "Not in the document" not in reply:
            break
        tried.append(query)
        if attempt < 2:                     # FIX: no unused rewrite at the end
            query = rewrite(question, tried)
    return attempt + 1, reply


data = json.loads((HERE / "10_raft_questions.json").read_text(encoding="utf-8"))

for item in data:
    if item["id"] in [4, 17, 19, 21, 22]:
        tokens = 0
        tries, reply = agentic(item["question"])
        print(item["id"], "tries:", tries, "tokens:", tokens)
        print(reply, "\n")
        time.sleep(15)