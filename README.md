# Ecosystem Platform MVP

Startup ecosystem: Startups & Investors (CRUD), Events, AI Startup Evaluation, Pitch Deck Analysis, Founder Networking.

## Setup

1. **Activate venv** (PowerShell):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **API key** — Create `.env` from `.env.example` and add:
   - `GROQ_API_KEY=...` (get from https://console.groq.com/)

3. **Run the app**:
   ```powershell
   streamlit run app.py
   ```
   Opens in browser (e.g. http://localhost:8501).

## What's included

- **Startups** — CRUD (list, add, edit, delete)
- **Investors** — CRUD
- **Events** — List + add
- **AI Evaluation** — Select/paste startup description → AI score + feedback (saved to DB)
- **Pitch Deck Analysis** — Paste pitch text → AI score, section scores, improvement suggestions (saved)
- **Networking** — Suggest investors for a startup (AI match)

DB: SQLite (`ecosystem.db`), created on first run.
