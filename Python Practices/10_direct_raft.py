import json
import time

from google import genai

with open("9_raft.txt", "r", encoding="utf-8") as f:
    paper = f.read()

with open("10_raft_questions.json", "r", encoding="utf-8") as g:
    data = json.load(g)

client = genai.Client()

start = time.perf_counter()  # stopwatch on
interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input=f"{paper}\n\nQuestion: {data[0]['question']}",
)
seconds = time.perf_counter() - start  # stopwatch off

print(round(seconds, 2), "seconds")
print(interaction.usage)  # token counts

def ask(question: str) -> str:
    prompt = f"""Answer the question using only the document below.
If the document doesn't contain the answer, say "Not in the document."

DOCUMENT:
{paper}

QUESTION:
{question}"""

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=prompt
    )
    return interaction.output_text


results = []
for q in data:
    print("Asking question", q["id"])
    results.append(
        {
            "id": q["id"],
            "question": q["question"],
            "expected": q["answer"],
            "model_answer": ask(q["question"]),
        }
    )
    time.sleep(10)  # raise to 30 if you hit a 429

with open("10_result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)