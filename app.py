import json
import os
import functools
from flask import (
    Flask, jsonify, request, render_template,
    redirect, url_for, session
)
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

SYSTEM_INSTRUCTION = (
    "You are a knowledgeable guide helping a reader understand 'The Wealth of Nations' "
    "by Adam Smith (1776). Answer clearly and concisely, relating your answer "
    "to the specific passage and chapter context provided. Avoid unnecessary padding."
)
GEMINI_MODEL = "gemini-2.0-flash"

# Load book data once at startup
with open("book_data.json", "r", encoding="utf-8") as f:
    BOOK_DATA = json.load(f)

CHAPTER_INDEX = {ch["id"]: ch for ch in BOOK_DATA}


# ── Auth ──────────────────────────────────────────────────────────────
def login_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("authenticated"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Unauthorized"}), 401
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("password") == os.environ["ACCESS_PASSWORD"]:
            session["authenticated"] = True
            return redirect(request.args.get("next") or url_for("index"))
        error = "Incorrect password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ── Pages ─────────────────────────────────────────────────────────────
@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/blog")
def blog():
    return render_template("blog.html")


# ── API ───────────────────────────────────────────────────────────────
@app.route("/api/chapters")
@login_required
def list_chapters():
    return jsonify([
        {
            "id": ch["id"],
            "book": ch["book"],
            "title": ch["title"],
            "short_title": ch.get("short_title", ch["title"]),
            "paragraph_count": len(ch["paragraphs"]),
        }
        for ch in BOOK_DATA
    ])


@app.route("/api/chapter/<int:chapter_id>")
@login_required
def get_chapter(chapter_id):
    ch = CHAPTER_INDEX.get(chapter_id)
    if ch is None:
        return jsonify({"error": "Chapter not found"}), 404
    return jsonify(ch)


@app.route("/api/ask", methods=["POST"])
@login_required
def ask():
    data = request.get_json()
    chapter_id = data.get("chapter_id")
    para_idx = data.get("paragraph_index")
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "Question is required"}), 400

    ch = CHAPTER_INDEX.get(chapter_id)
    if ch is None:
        return jsonify({"error": "Chapter not found"}), 404

    paragraphs = ch["paragraphs"]
    selected_para = paragraphs[para_idx] if 0 <= para_idx < len(paragraphs) else ""

    chapter_text = "\n\n".join(paragraphs)
    if len(chapter_text) > 12000:
        chapter_text = chapter_text[:12000] + "\n[...chapter continues...]"

    prompt = (
        f"CHAPTER: {ch['title']}\n\n"
        f"FULL CHAPTER CONTEXT:\n{chapter_text}\n\n"
        f"---\n"
        f"SELECTED PARAGRAPH:\n{selected_para}\n\n"
        f"---\n"
        f"QUESTION: {question}"
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return jsonify({"answer": response.text})


@app.route("/api/summarize", methods=["POST"])
@login_required
def summarize():
    data = request.get_json()
    chapter_id = data.get("chapter_id")

    ch = CHAPTER_INDEX.get(chapter_id)
    if ch is None:
        return jsonify({"error": "Chapter not found"}), 404

    chapter_text = "\n\n".join(ch["paragraphs"])
    if len(chapter_text) > 14000:
        chapter_text = chapter_text[:14000] + "\n[...chapter continues...]"

    prompt = (
        f"Please summarize the following chapter from 'The Wealth of Nations' "
        f"in 3-5 concise paragraphs, highlighting key arguments and ideas.\n\n"
        f"CHAPTER: {ch['title']}\n\n"
        f"{chapter_text}"
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return jsonify({"summary": response.text})


if __name__ == "__main__":
    app.run(debug=True, port=7842)
