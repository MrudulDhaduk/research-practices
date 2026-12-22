import os  # noqa: I001
print("1. starting, key found:", os.environ.get("GEMINI_API_KEY") is not None)

from google import genai  # noqa: I001
print("2. imported genai")

client = genai.Client()
print("3. client made, sending request...")

interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input="Explain what RAG is in one sentence.",
)
print("4. got response")
print(interaction.output_text)