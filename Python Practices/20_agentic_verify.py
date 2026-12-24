import json
import time
from pathlib import Path

import numpy as np
from google import genai
from sentence_transformers import SentenceTransformer

client = genai.Client()
tokens = 0
HERE = Path(__file__).parent
model = SentenceTransformer("all-MiniLM-L6-v2")
paper = (HERE/"9_raft.txt").read_text(encoding="utf-8")
chunks = [paper[i:i+1000] for i in range(0,len(paper),800)]
embeddings = np.load(HERE/"14_embeddings.npy")

def llm(prompt):
    global tokens
    interaction = client.interactions.create(model="gemini-3.5-flash-lite", input=prompt)
    tokens += interaction.usage.total_tokens
    return interaction.output_text.strip()

def get_context(query):
    scores = embeddings @ model.encode(query)
    top = scores.argsort()[::-1][:5]
    return "\n\n".join(chunks[i] for i in top)

def answer(question, context):
    return llm(f"""Answer the question using only the document below.
If the document doesn't contain the answer, say "Not in the document."

DOCUMENT:
{context}

QUESTION:
{question}""")

def verify(question, context, reply):
    return llm(f"""You are checking an answer. Do not answer the Question yourself.
    1. Is every claim in the ANSWER supported by the CONTEXT?
    2. Does the ANSWER cover every part of the QUESTION?
    If both are yes, return only: PASS
    Otherwise return: FAIL:<What is missing>
    
    CONTEXT:{context}
    QUESTION:{question}
    ANSWER:{reply}""")

def rewrite(question, tried, feedback):
    return llm(f"""Rewrite this question as a search query for the Raft paper.
These queries already failed: {tried}
A checker said: {feedback}
Search for the missing part. Return only the query.

QUESTION: {question}""")

def verified(question):
    query = question
    tried = []
    for attempt in range(3):
        context = get_context(query)
        reply = answer(question, context)
        if "Not in the document" in reply:
            feedback = "no answer was found"
        else:
            feedback = verify(question, context, reply)
        if feedback.startswith("PASS"):
            break
        tried.append(query)
        if attempt < 2:
            query = rewrite(question, tried, feedback)
    return attempt + 1, reply

data = json.loads((HERE / "10_raft_questions.json").read_text(encoding="utf-8"))
out_file = HERE / "20_verify_results.json"
results = json.loads(out_file.read_text(encoding="utf-8")) if out_file.exists() else []
done = {r["id"] for r in results}

for item in data:
    if item["id"] in done:
        continue
    tokens, start = 0, time.perf_counter()
    tries, reply = verified(item["question"])
    results.append({"id": item["id"], "model_answer": reply, "tries": tries,
                    "seconds": round(time.perf_counter() - start, 2),
                    "total_tokens": tokens})
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(item["id"], "tries:", tries)
    time.sleep(15)