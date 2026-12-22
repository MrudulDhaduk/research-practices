import json

with open("2_questions.json") as f:
    data: list = json.load(f)  # fix 1: it's a list, not a dict

for q in data:  # fix 3: q = one question, clearer than i
    q["model_answer"] = "not run yet"
    print(f"Q{q['id']}: {q['question']}")  # tip: f-string

with open("2_results.json", "w") as f:  # fix 2: new output file, input stays safe
    json.dump(data, f, indent=2)  # tip: indent=2 makes it readable
