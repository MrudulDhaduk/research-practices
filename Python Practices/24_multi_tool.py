from google import genai

client = genai.Client()


def add(a, b):
    return a + b


def count_words(text):
    return len(text.split())


TOOLS = {"add": add, "count_words": count_words}

add_tool = {
    "type": "function",
    "name": "add",
    "description": "Add two numbers",
    "parameters": {
        "type": "object",
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
        "required": ["a", "b"],
    },
}
count_tool = {
    "type": "function",
    "name": "count_words",
    "description": "Count the words in a text.",
    "parameters": {
        "type": "object",
        "properties": {
            "text": {"type": "string"},
        },
        "required": ["text"],
    },
}

question = "How many words are in 'raft is a consensus algorithm', plus 10?"

interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input=f"Use the tools for all counting and adding.\n\n{question}",
    tools=[add_tool, count_tool],
)
for turn in range(5):
    calls = [s for s in interaction.steps if s.type == "function_call"]
    if not calls:
        break

    results = []
    for call in calls:
        output = TOOLS[call.name](**call.arguments)
        print(call.name, call.arguments, "->", output)
        results.append({
            "type": "function_result",
            "name": call.name,
            "call_id": call.id,
            "result": [{"type": "text", "text": str(output)}],
        })

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=results,
        tools=[add_tool, count_tool],
        previous_interaction_id=interaction.id,
    )

print("ANSWER:", interaction.output_text)
