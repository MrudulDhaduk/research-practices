import json
import time
from pathlib import Path

import numpy as np
from google import genai
from sentence_transformers import SentenceTransformer

client = genai.Client()
HERE = Path(__file__).parent
model = SentenceTransformer("all-MiniLM-L6-v2")
paper = (HERE / "9_raft.txt").read_text(encoding="utf-8")
chunks = [paper[i : i + 1000] for i in range(0, len(paper), 800)]
embeddings = np.load(HERE / "14_embeddings.npy")

MAX_CALLS = 5
IDS = []  # later: [] means all 30

search_tool = {
    "type": "function",
    "name": "search_paper",
    "description": "Search the Raft paper and return the most relevant passages.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "What to search for"}
        },
        "required": ["query"],
    },
}


def search_paper(query):
    scores = embeddings @ model.encode(query)
    top = scores.argsort()[::-1][:5]
    return "\n\n".join(chunks[i] for i in top)


def ask(question):
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=f"""Answer using only what search_paper returns.
Search again with different words if something is missing.
If the paper doesn't contain the answer, say "Not in the document."

QUESTION: {question}""",
        tools=[search_tool],
    )
    tokens = interaction.usage.total_tokens
    calls = 0

    while calls < MAX_CALLS:
        requests = [s for s in interaction.steps if s.type == "function_call"]
        if not requests:
            break  # the model gave its final answer

        results = []
        for call in requests:
            calls += 1
            print("   search:", call.arguments["query"])
            results.append(
                {
                    "type": "function_result",
                    "name": call.name,
                    "call_id": call.id,
                    "result": [
                        {"type": "text", "text": search_paper(call.arguments["query"])}
                    ],
                }
            )

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=results,
            tools=[search_tool] if calls < MAX_CALLS else [],  # cap reached: no tool
            previous_interaction_id=interaction.id,
        )
        tokens += interaction.usage.total_tokens

    return interaction.output_text, calls, tokens


data = json.loads((HERE / "10_raft_questions.json").read_text(encoding="utf-8"))
out_file = HERE / "22_tool_results.json"
results = json.loads(out_file.read_text(encoding="utf-8")) if out_file.exists() else []
done = {r["id"] for r in results}

for item in data:
    if item["id"] in done or (IDS and item["id"] not in IDS):
        continue
    print("Question", item["id"])
    start = time.perf_counter()
    reply, calls, tokens = ask(item["question"])
    results.append(
        {
            "id": item["id"],
            "model_answer": reply,
            "tool_calls": calls,
            "seconds": round(time.perf_counter() - start, 2),
            "total_tokens": tokens,
        }
    )
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(reply, "| calls:", calls, "| tokens:", tokens, "\n")
    time.sleep(15)
