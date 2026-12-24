"""RAG over the Raft paper.
Story: the answer missed what starts an election. The key chunk ("viable leader")
ranked 56 of 114. Asking "What makes a follower start an election?" moved it to 3."""
import os

import numpy as np
from google import genai
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
client = genai.Client()

# ---------- INDEXING (once) ----------
with open("9_raft.txt", "r", encoding="utf-8") as f:
    paper = f.read()

# 1000 characters each, stepping 800, so neighbours overlap by 200
chunks = [paper[i : i + 1000] for i in range(0, len(paper), 800)]

if os.path.exists("14_embeddings.npy"):
    embeddings = np.load("14_embeddings.npy")
else:
    embeddings = model.encode(chunks)
    np.save("14_embeddings.npy", embeddings)


# ---------- QUERYING (every question) ----------
def retrieve(question, k=5):
    """Return the positions of all chunks (best first) and the top k."""
    scores = embeddings @ model.encode(question)
    order = scores.argsort()[::-1]
    return order, order[:k]


def debug_rank(order, phrase):
    """Print where chunks containing a phrase ended up."""
    for rank, i in enumerate(order, 1):
        text = " ".join(chunks[i].replace("-\n", "").split())
        if phrase in text.lower():
            print(f"'{phrase}': chunk {i} is rank {rank}")


def ask(question):
    order, top = retrieve(question)
    context = "\n\n".join(chunks[i] for i in top)
    prompt = f"""Answer using only the context below.
If it isn't there, say "Not in the document."

CONTEXT:
{context}

QUESTION:
{question}"""
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=prompt
    )
    return interaction.output_text, interaction.usage.total_input_tokens


for question in [
    "how does raft elects leader ?",
    "What makes a follower start an election?",
]:
    print("\nQUESTION:", question)
    order, _ = retrieve(question)
    debug_rank(order, "viable leader")
    answer, tokens = ask(question)
    print(answer)
    print("input tokens:", tokens)