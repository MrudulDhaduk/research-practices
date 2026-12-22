import json  # noqa: I001
from google import genai


client = genai.Client()

with open("2_questions.json", "r", encoding="utf-8") as f:
    data = json.load(f)


def ask(question: str) -> str:
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite", input=question
    )
    return interaction.output_text


results = []
for i, q in enumerate(data, start=1):
    # enumerate counts for you
    results.append(
        {
            "id": i,  # no variable named id
            "question": q["question"],
            "expected": q["answer"],
            "model_answer": ask(q["question"]),
        }
    )

with open("8_result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
