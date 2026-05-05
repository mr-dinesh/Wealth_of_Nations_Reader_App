# Wealth of Nations Reader

**A password-protected LLM reader for Adam Smith's Wealth of Nations — click any paragraph, ask Gemini questions about it in full chapter context.**

Part of the [Vibe Coding series](https://mrdee.in/vibecoding/vibecoding-012-wealth-of-nations-reader/)

---

## Run locally

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in GOOGLE_API_KEY, SECRET_KEY, ACCESS_PASSWORD
python app.py          # http://localhost:7842
```

## Deploy (Render.com)

`render.yaml` is pre-configured — uses `gunicorn app:app`. Set `GOOGLE_API_KEY` and `ACCESS_PASSWORD` as env vars in the Render dashboard.

## Architecture

- `app.py` — Flask app, password-protected, serves chapter navigation and LLM Q&A
- `book_data.json` — pre-parsed structured book data (do not regenerate unless source text changes)
- `parse_book.py` — one-time script to regenerate `book_data.json` from raw text

## API routes

| Route | Description |
|---|---|
| `GET /api/chapters` | List all chapters |
| `GET /api/chapter/<id>` | Get chapter content |
| `POST /api/ask` | Ask a question about a paragraph (Gemini) |
| `POST /api/summarize` | Summarise a chapter (Gemini) |

## Stack

- Python 3 + Flask
- Google Gemini (`gemini-2.0-flash`)
