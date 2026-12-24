import json
import os
import time
from pathlib import Path

import numpy as np
from google import genai
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
client = genai.Client()

# ---------- INDEXING ----------
paper = Path("9_raft.txt").read_text(encoding="utf-8")
chunks = [paper[i : i + 1000] for i in range(0, len(paper), 800)]

if os.path.exists("14_embeddings.npy"):
    embeddings = np.load("14_embeddings.npy")
else:
    embeddings = model.encode(chunks)
    np.save("14_embeddings.npy", embeddings)

# ---------- QUERYING ----------
def ask(question):
    start = time.perf_counter()
    scores = embeddings @ model.encode(question)
    top = scores.argsort()[::-1][0:5]
    context = "\n\n".join(chunks[i] for i in top)
    prompt = f"""Answer the question using only the document below.
If the document doesn't contain the answer, say "Not in the document."
DOCUMENT:
{context}

QUESTION:
{question}"""
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=prompt
    )
    return {
        "model_answer": interaction.output_text,
        "seconds": round(time.perf_counter() - start, 2),
        "total_tokens": interaction.usage.total_tokens,
    }

data = json.loads(Path("10_raft_questions.json").read_text(encoding="utf-8"))
out_file = Path("15_rag_results.json")

results = []

if out_file.exists():
    results = json.loads(out_file.read_text(encoding="utf-8"))
done = {r["id"] for r in results}

for q in data:
    if q["id"] in done:
        continue
    print("Asking question", q["id"])
    results.append({"id": q["id"], **ask(q["question"])})
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    time.sleep(15)    

# ---------- SCORING ----------
def check(answer, keywords):
    for word in keywords:                             # "two|2" = either
        if not any(w in answer.lower() for w in word.lower().split("|")):
            return False
    return True

questions = {q["id"]: q for q in data}
failures = [r for r in results
            if not check(r["model_answer"], questions[r["id"]]["keywords"])]
Path("15_rag_failures.json").write_text(json.dumps(failures, indent=2), encoding="utf-8")

print(f"RAG score: {len(results) - len(failures)}/{len(results)}")
print("Failed ids:", [r["id"] for r in failures])
print("Average seconds:", round(sum(r["seconds"] for r in results) / len(results), 2))
print("Total tokens:", sum(r["total_tokens"] for r in results))