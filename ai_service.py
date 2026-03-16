"""AI service: startup evaluation and pitch deck analysis. Returns structured JSON."""
import os, json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
GROQ_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_KEY)


def _llm(system: str, user: str) -> str:
    if not GROQ_KEY:
        raise ValueError("Set GROQ_API_KEY in .env")
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
    )
    return (resp.choices[0].message.content or "").strip()


def evaluate_startup(description: str) -> dict:
    """Returns { overall_score, feedback_bullets, readiness_scores }."""
    system = """You are an expert startup evaluator. Return ONLY valid JSON, no markdown or extra text.
Use this exact structure:
{
  "overall_score": <number 1-10>,
  "feedback_bullets": ["bullet 1", "bullet 2", "bullet 3"],
  "readiness_scores": {
    "problem": <number 1-10>,
    "solution": <number 1-10>,
    "market": <number 1-10>,
    "traction": <number 1-10>,
    "team": <number 1-10>,
    "ask": <number 1-10>
  }
}
Score based on: clarity of problem/solution, market size, differentiation, traction if mentioned, strength of team and clarity of ask."""
    user = f"Startup description:\n{description[:4000]}"
    raw = _llm(system, user)
    # Strip markdown code block if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    return json.loads(raw)


def analyze_pitch(pitch_text: str, startup_name: str | None = None) -> dict:
    """Returns {
        overall_score,
        section_scores: { problem, solution, market, traction, ask },
        improvement_suggestions: [],
        explainability: { reasons: [], risk_tags: [] },
        improved_pitch: "<text>"
    }."""
    system = """You are an expert at evaluating startup pitch decks. Return ONLY valid JSON, no markdown or extra text.
Use this exact structure (all scores 1-10):
{
  "overall_score": <number>,
  "section_scores": {
    "problem": <number>,
    "solution": <number>,
    "market": <number>,
    "traction": <number>,
    "ask": <number>
  },
  "improvement_suggestions": ["suggestion 1", "suggestion 2", "suggestion 3", "suggestion 4", "suggestion 5"],
  "explainability": {
    "reasons": ["short reason per dimension, referencing the pitch"],
    "risk_tags": ["keyword risk tags such as 'no traction', 'unclear GTM'"]
  },
  "improved_pitch": "Rewrite of the pitch text that would score 9 or 10 across dimensions, preserving the startup's core idea but making it much clearer and stronger."
}
Evaluate: problem clarity, solution fit, market size, traction evidence, and clarity of the ask (funding/partnership)."""
    user = f"Pitch deck text:\n{pitch_text[:8000]}"
    raw = _llm(system, user)
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    return json.loads(raw)


def suggest_investors_for_startup(startup_description: str, sector: str, stage: str, investors_list: list) -> list:
    """Given a list of investor dicts (name, focus_sectors, check_size, stage_preference), return top matches as list of names with reason."""
    if not investors_list:
        return []
    summary = "\n".join([
        f"- {i.get('name','')}: sectors={i.get('focus_sectors','')}, check={i.get('check_size','')}, stage={i.get('stage_preference','')}"
        for i in investors_list[:30]
    ])
    system ="""You are an expert startup-investor matchmaking. 
        Return ONLY valid JSON array of objects: 
        [{"name": "Investor Name", "reason": "one short sentence why they match"}].
        Pick top 5 best matches. 
        Return max 5 items. 
        Do not match startup with founders which do not have a strong focus on the startup's sector, stage, or check size. 
        Consider the startup's description, sector, and stage, and match with investors whose focus sectors, stage preference, and check size align well. 
        The reason should reference specific aspects of the startup and investor focus.
    """
    user = f"Startup: {startup_description[:1500]}. Sector: {sector}. Stage: {stage}.\n\nInvestors:\n{summary}\n\nReturn JSON array of top 5 matches with name and reason."
    raw = _llm(system, user)
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return []


def generate_intro_email(startup: dict, investor: dict, match_reason: str) -> str:
    """Generate a warm intro email from founder to investor."""
    name = startup.get("name", "the startup")
    desc = startup.get("description", "")
    sector = startup.get("sector", "")
    stage = startup.get("stage", "")
    inv_name = investor.get("name", "the investor")
    focus = investor.get("focus_sectors", "")
    system = """You write concise, high-signal warm intro emails from founders to investors.
Return ONLY the email body as plain text (no JSON, no markdown).
Tone: crisp, respectful, confident. 4-6 short paragraphs max."""
    user = f"""
Startup: {name}
Stage: {stage}
Sector: {sector}
Description: {desc}

Investor: {inv_name}
Focus: {focus}
Why this investor is a fit: {match_reason}

Write a short warm intro email from the founder to {inv_name}, referencing the match reason explicitly.
"""
    text = _llm(system, user)
    # strip accidental code fencing if any
    if text.startswith("```"):
        parts = text.split("```")
        if len(parts) > 1:
            text = parts[1]
    return text.strip()
