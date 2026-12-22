import json

with open("10_raft_questions.json", "r", encoding="utf-8") as f:
    questions = json.load(f)

with open("10_result.json", "r", encoding="utf-8") as f:
    results = json.load(f)

score = 0

for q, r in zip(questions, results):
    answer = r["model_answer"].lower()
    passed = True
    for word in q["keywords"]:
        if word.lower() not in answer:
            passed = False
    if passed:
        score += 1
        print(q["id"], "PASS")
    else:
        print(q["id"], "FAIL")

print(f"Score: {score}/{len(results)}")
