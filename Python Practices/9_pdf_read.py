from pypdf import PdfReader

reader = PdfReader("9_Raft.pdf")

text = ""

for page in reader.pages:
    text += (page.extract_text()) + "\n"

with open("9_raft.txt", "w", encoding="utf-8") as f:
    f.write(text)

print(len(reader.pages), "pages")
print(len(text), "characters")