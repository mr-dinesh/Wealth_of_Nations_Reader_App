"""
Parse The Wealth of Nations raw text into structured JSON.
Run once: python3 parse_book.py
"""
import re
import json

with open("wealth_of_nations_raw.txt", "r", encoding="utf-8", errors="replace") as f:
    raw = f.read()

# Content starts at second occurrence of "INTRODUCTION AND PLAN OF THE WORK"
intro_matches = [m.start() for m in re.finditer(r"INTRODUCTION AND PLAN OF THE WORK", raw)]
content = raw[intro_matches[1]:]

# Pattern: heading line (BOOK / CHAPTER / INTRODUCTION) optionally followed by subtitle line
# Heading = all-caps line ending with period
HEADING_RE = re.compile(
    r"(?m)^((?:INTRODUCTION AND PLAN OF THE WORK|BOOK [IVX]+|CHAPTER [IVX]+)\.?)\n"
    r"((?:[A-Z][A-Z ,\-']+\.)\n)?"   # optional subtitle like "OF THE DIVISION OF LABOUR."
)

matches = list(HEADING_RE.finditer(content))

chapters = []
current_book = "Introduction"
current_book_num = 0
chapter_id = 0

for i, match in enumerate(matches):
    line1 = match.group(1).strip()
    line2 = (match.group(2) or "").strip()
    full_heading = (line1 + (" — " + line2.rstrip(".") if line2 else ""))

    start = match.end()
    end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
    body = content[start:end].strip()

    if line1.startswith("BOOK"):
        current_book = line1
        current_book_num += 1
        continue

    # Split body into paragraphs
    raw_paras = re.split(r"\n\s*\n", body)
    paragraphs = []
    for p in raw_paras:
        p = re.sub(r"\s+", " ", p).strip()
        if len(p) > 80:
            paragraphs.append(p)

    if not paragraphs:
        continue

    chapters.append({
        "id": chapter_id,
        "book": current_book,
        "title": full_heading,
        "short_title": line2.rstrip(".") if line2 else line1,
        "paragraphs": paragraphs,
    })
    chapter_id += 1

print(f"Parsed {len(chapters)} chapters")
for ch in chapters:
    print(f"  [{ch['id']:02d}] {ch['book']} | {ch['title'][:70]} ({len(ch['paragraphs'])} para)")

with open("book_data.json", "w", encoding="utf-8") as f:
    json.dump(chapters, f, ensure_ascii=False, indent=2)

print("\nSaved book_data.json")
