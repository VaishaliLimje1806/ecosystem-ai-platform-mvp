# Fast Build: Stack + Dashboard + Accuracy & Performance

## Recommended approach (fastest with best accuracy & performance)

Use **one low-code stack** so the same app is both backend and dashboard. No separate BI tool needed.

---

## Option A – Streamlit + SQLite (recommended)

| Goal | Choice | Why |
|------|--------|-----|
| **Speed** | **Streamlit** | One Python app = UI + API + dashboard. Tables, charts, forms, file upload in one place. No frontend/backend split. |
| **Database** | **SQLite** | Zero config, file-based, fast for MVP. Judges can run with one command. |
| **Dashboard** | **Streamlit native** | `st.metric`, `st.dataframe`, `st.bar_chart` / `st.line_chart`, tabs for Startups / Investors / Pitch scores / Events. Results *are* the dashboard. |
| **Accuracy** | **Structured LLM output** | Use **OpenAI** or **Anthropic** with a prompt that returns **only valid JSON** (e.g. scores + suggestions). Parse once, no regex. |
| **Performance** | **SQLite + optional cache** | Index key columns; optionally cache LLM response by hash of pitch text to avoid duplicate API calls. |

**Result:** One repo, one `streamlit run app.py`, all results visible in the same dashboard (tables + charts).

---

## Option B – No-code / low-code dashboard + your backend

If you want a **separate** dashboard tool:

| Tool | Role | Pros | Cons |
|------|------|-----|-----|
| **Retool** | Drag-and-drop dashboard, connects to DB + API | Fast UI, looks pro | Need to expose LLM via a small API (e.g. FastAPI); Retool calls it. More pieces. |
| **Supabase** | Postgres + optional Realtime | “Real” DB, good for portfolio | You still build UI (e.g. React or Streamlit) or use Supabase Studio only for tables (no custom charts). |
| **Airtable** | Tables + views as “dashboard” | Very fast for CRUD views | AI/LLM must live in Make.com, n8n, or a tiny script; not everything in one place. |

**Recommendation:** For a **2-hour hackathon**, stay with **Option A** (Streamlit + SQLite). Add Retool or Supabase only if you are already comfortable with them.

---

## How to “show results in dashboard”

With **Streamlit** you don’t need a separate dashboard product:

1. **Pitch analysis results**
   - After “Analyze pitch deck”, show: **overall score** (`st.metric`), **section scores** (e.g. `st.bar_chart` or `st.progress`), **suggestions** (`st.write` or list). Store in DB and show the same in a “Past analyses” view (table + filters).

2. **Startup / Investor CRUD**
   - **List view** = `st.dataframe` or `st.data_editor` (dynamic table). **Add/Edit** = `st.form` + inputs. **Delete** = button + confirm. This *is* your dashboard for entities.

3. **AI startup evaluation**
   - “Evaluate” button → LLM → show score + bullets in the same page; optionally save to DB and show in a “Evaluations” tab.

4. **Events**
   - Table of events; optional simple chart (e.g. count by month) with `st.bar_chart`.

5. **Networking (e.g. “Suggest investors”)**
   - Show result as a list of cards or a table in the same app.

So: **all “results” are shown inside the Streamlit app** as metrics, tables, and charts. No extra dashboard tool required.

---

## Accuracy: getting reliable LLM output

- **Use one strong model:** e.g. **OpenAI `gpt-4o`** or **Anthropic `claude-3-5-sonnet`** for evaluation and pitch scoring.
- **Structured output:** In the prompt, ask for **only valid JSON** with fixed keys, e.g.:
  - `overall_score` (1–10)
  - `section_scores`: `{ "problem": 7, "solution": 8, "market": 6, "traction": 5, "ask": 7 }`
  - `improvement_suggestions`: [ "…", "…" ]
- **Parse once:** Use `json.loads()` (and a try/except) or LangChain’s structured output so you never parse free text for numbers.
- **Reuse** your existing `prompts.py` pattern (return only JSON, clear field names) for both “startup evaluation” and “pitch deck analysis”.

This gives **best accuracy** for scoring and suggestions without fragile regex.

---

## Performance (fast + scalable enough for demo)

- **SQLite:** Single file, no server. Create indexes on `startup_id`, `investor_id`, `created_at` for pitch_analyses and events so list/filter stay fast.
- **Optional LLM cache:** Before calling the API, hash the pitch text (e.g. `hashlib.sha256(text).hexdigest()`). If that hash exists in a small cache table or dict, return cached score/suggestions. Reduces cost and latency for repeated decks.
- **One LLM call per action:** For “evaluate startup” or “analyze pitch”, do a single request with a clear rubric in the prompt; avoid multi-step chains in the 2-hour window.

---

## Summary: what to build and in what order

1. **DB (SQLite):** Tables for `startups`, `investors`, `events`, `pitch_analyses` (and optional `evaluations`). Add indexes as above.
2. **Streamlit app (single `app.py` or a few pages):**
   - Tabs or sidebar: **Startups** (CRUD), **Investors** (CRUD), **Events** (list + add), **AI Evaluation** (button + result), **Pitch Deck Analysis** (upload/paste → score + suggestions → save), **Networking** (e.g. suggest investors).
3. **Dashboard = same app:** Every result (scores, tables, lists) is shown with `st.metric`, `st.dataframe`, `st.bar_chart`, etc.
4. **LLM:** One prompt for startup evaluation (JSON), one for pitch analysis (JSON). Parse JSON and display in the UI; save to DB where needed.

This gives you **one runnable app**, **all results in a dashboard**, **best accuracy** via structured LLM output, and **good performance** with SQLite + optional caching.
