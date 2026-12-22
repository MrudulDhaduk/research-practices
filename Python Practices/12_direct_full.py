import json
import time
from pathlib import Path

from google import genai

with open("9_raft.txt", "r", encoding="utf-8") as f:
    paper = f.read()

with open("10_raft_questions.json", "r", encoding="utf-8") as f:
    data = json.load(f)

client = genai.Client()
out_file = Path("12_results.json")


def ask(question: str) -> dict:
    prompt = f"""Answer the question using only the document below.
If the document doesn't contain the answer, say "Not in the document."

DOCUMENT:
{paper}

QUESTION:
{question}"""

    start = time.perf_counter()
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=prompt
    )
    seconds = time.perf_counter() - start

    return {
        "model_answer": interaction.output_text,
        "seconds": round(seconds, 2),
        "input_tokens": interaction.usage.total_input_tokens,
        "total_tokens": interaction.usage.total_tokens,
    }


# If an earlier run stopped halfway, keep what it saved.
results = []
if out_file.exists():
    results = json.loads(out_file.read_text(encoding="utf-8"))
done = {r["id"] for r in results}

for q in data:
    if q["id"] in done:
        continue  # already answered, don't spend another call
    print("Asking question", q["id"])
    results.append(
        {
            "id": q["id"],
            "question": q["question"],
            "expected": q["answer"],
            **ask(q["question"]),
        }
    )
    # save after every question, so an error loses nothing
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    time.sleep(15)  # stay under the free tier rate limit

print("Done:", len(results), "answers in", out_file)
