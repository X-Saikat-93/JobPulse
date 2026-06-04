import re
from config import Config


def _extract_key_skills(resume_text: str) -> str:
    if not resume_text:
        return ""
    lines = resume_text.split(". ")
    bullets = [l.strip() for l in lines if len(l.strip()) > 20]
    return "\n".join(f"• {b}" for b in bullets[:10])


def _extract_top_achievement(resume_text: str) -> str:
    if not resume_text:
        return ""
    lines = [l.strip() for l in resume_text.split(". ") if len(l.strip()) > 30]
    return lines[0] if lines else ""


def build_prompt(contact, resume_text: str) -> str:
    first = contact.first_name or ""
    last = contact.last_name or ""
    company = contact.company or "the company"
    job_title = (contact.title or "").strip()

    greeting = f"Hi {first}," if first else f"Hi there,"
    skills = _extract_key_skills(resume_text)
    achievement = _extract_top_achievement(resume_text)

    recipient_info = f"{first} {last}" if last else first
    if job_title:
        recipient_info += f", {job_title} at {company}"
    else:
        recipient_info += f" at {company}"

    return f"""Write a short, natural email from a Full Stack Developer named Saikat Das to {recipient_info}.

This is a genuine job inquiry — not spam. The goal is to start a conversation.

CONTEXT ABOUT SAIKAT (use naturally, don't list):
{skills[:1200]}

BEST ACHIEVEMENT TO REFERENCE (one line, use naturally):
{achievement[:300]}

TONE & STRUCTURE:
- Greeting: "{greeting}"
- First 2 sentences must be a HOOK — something specific about {company}'s work/domain that genuinely interests you (infer from company name what they do)
- Then briefly who you are + one concrete thing you've built/shipped
- Close with a low-friction ask: "open to a quick chat this week?"
- Do NOT include any sign-off / closing line / name at the end
- Max 100 words total
- Write like a real human — not corporate, not salesy, not desperate
- Don't sound like a template — this should feel like it was written just for {first}
- Avoid: 'I am writing to apply', 'I came across', 'I hope this finds you well', 'passionate', 'leverage', 'synergy', 'excited'

Write the email body only (no subject, no explanation):"""


def validate_body(body: str) -> str | None:
    if not body or len(body) < 60:
        return None
    if re.search(r"\[.*?\]|<.*?>|your name|company name", body, re.IGNORECASE):
        return None
    word_count = len(body.split())
    if word_count > 160:
        body = body.strip()
    return body.strip()


def generate_email(contact, resume_text: str) -> tuple[str | None, str]:
    prompt = build_prompt(contact, resume_text)

    provider_used = "none"
    body = None

    if Config.GEMINI_API_KEY:
        body = _try_gemini(prompt)
        if body:
            provider_used = "gemini"

    if not body and Config.GROQ_API_KEY:
        body = _try_groq(prompt)
        if body:
            provider_used = "groq"

    if body:
        body = validate_body(body)

    return body, provider_used


def _try_gemini(prompt: str) -> str | None:
    try:
        from google import genai

        client = genai.Client(api_key=Config.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=Config.GEMINI_MODEL,
            contents=prompt,
        )
        return response.text.strip() if response.text else None
    except Exception as e:
        from datetime import datetime
        print(f"  [{datetime.now().strftime('%H:%M:%S')}] Gemini error: {e}")
        return None


def _try_groq(prompt: str) -> str | None:
    try:
        from openai import OpenAI

        client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=Config.GROQ_API_KEY,
        )
        response = client.chat.completions.create(
            model=Config.GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        from datetime import datetime
        print(f"  [{datetime.now().strftime('%H:%M:%S')}] Groq error: {e}")
        return None
