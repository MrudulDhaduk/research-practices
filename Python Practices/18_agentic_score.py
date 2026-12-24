import json
from pathlib import Path

HERE = Path(__file__).parent

with open(HERE / "10_raft_questions.json", "r", encoding="utf-8") as f:
    questions = {q["id"]: q for q in json.load(f)}

with open(HERE / "17_agentic_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

score = 0
failures = []

for r in results:
    q = questions[r["id"]]
    answer = r["model_answer"].lower()

    passed = True
    for word in q["keywords"]:
        # "two|2" means either spelling is fine
        if not any(option in answer for option in word.lower().split("|")):
            passed = False

    if passed:
        score += 1
    else:
        failures.append(
            {
                "id": q["id"],
                "type": q["type"],
                "question": q["question"],
                "expected": q["answer"],
                "model_answer": r["model_answer"],
            }
        )

with open(HERE / "18_agentic_failures.json", "w", encoding="utf-8") as f:
    json.dump(failures, f, indent=2)

print(f"Score: {score}/{len(results)}")
print("Failed ids:", [x["id"] for x in failures])
print("Average seconds:", round(sum(r["seconds"] for r in results) / len(results), 2))
print("Total tokens:", sum(r["total_tokens"] for r in results))
