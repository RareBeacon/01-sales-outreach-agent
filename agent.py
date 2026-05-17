"""
AI Sales Outreach Agent
=======================
Researches prospects, crafts hyper-personalized cold emails, tracks opens,
and follows up automatically — all without human input.

Real-world use: Sales teams at SaaS companies, agencies, recruiters.
"""

import os, json, smtplib, time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from openai import OpenAI
import requests

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
SERPER_KEY = os.getenv("SERPER_API_KEY")
SMTP_HOST  = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT  = int(os.getenv("SMTP_PORT", 587))
SMTP_USER  = os.getenv("SMTP_USER")
SMTP_PASS  = os.getenv("SMTP_PASS")


# ── 1. RESEARCH AGENT ────────────────────────────────────────────────────────

def research_prospect(company: str, name: str, title: str) -> dict:
    """Uses Serper to find recent news, LinkedIn info, and pain points."""
    queries = [
        f"{company} recent news 2024",
        f"{company} {title} challenges",
        f"{name} {company} LinkedIn",
    ]
    results = []
    for q in queries:
        r = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": SERPER_KEY, "Content-Type": "application/json"},
            json={"q": q, "num": 3},
        )
        if r.ok:
            items = r.json().get("organic", [])
            results.extend([i.get("snippet", "") for i in items[:2]])

    context = "\n".join(results)

    summary = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Summarize key facts about this prospect for a sales email. Focus on pain points, recent wins, and company challenges. Be concise."},
            {"role": "user", "content": f"Company: {company}\nPerson: {name}, {title}\n\nSearch Results:\n{context}"},
        ],
        max_tokens=300,
    )
    return {
        "company": company,
        "name": name,
        "title": title,
        "research": summary.choices[0].message.content,
        "raw_context": context[:500],
    }


# ── 2. EMAIL WRITER AGENT ────────────────────────────────────────────────────

def write_email(prospect: dict, product_pitch: str) -> dict:
    """Writes a personalized cold email using research + GPT-4o."""
    prompt = f"""
You are an elite sales copywriter trained by Alex Hormozi and David Ogilvy.

Write a cold email from a sales rep to the prospect below.
Rules:
- Subject line under 8 words, curiosity-driven
- Opening line references something SPECIFIC from research (no generic openers)
- Body: 3 sentences max. One pain, one result, one CTA
- CTA: ask for a 15-min call, not a demo
- No buzzwords. Sound human, not corporate.
- Tone: confident, direct, warm

PROSPECT:
Name: {prospect['name']}
Title: {prospect['title']}
Company: {prospect['company']}
Research summary: {prospect['research']}

PRODUCT/SERVICE BEING SOLD:
{product_pitch}

Return JSON with keys: subject, body
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=500,
    )
    return json.loads(response.choices[0].message.content)


# ── 3. EMAIL SENDER ──────────────────────────────────────────────────────────

def send_email(to_email: str, subject: str, body: str, from_name: str = "Philip") -> bool:
    """Sends email via SMTP with open tracking pixel."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"{from_name} <{SMTP_USER}>"
    msg["To"]      = to_email

    tracking_pixel = f'<img src="https://yourtracker.com/open?id={to_email}" width="1" height="1"/>'
    html_body = f"<p>{body.replace(chr(10), '<br>')}</p>{tracking_pixel}"

    msg.attach(MIMEText(body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, to_email, msg.as_string())
        print(f"✅ Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send to {to_email}: {e}")
        return False


# ── 4. FOLLOW-UP AGENT ───────────────────────────────────────────────────────

def write_followup(original_email: dict, days_since: int) -> dict:
    """Writes a follow-up email referencing the original."""
    prompt = f"""
Write a short follow-up email (2 sentences max) for someone who didn't reply to this email after {days_since} days.
Don't be pushy. Add a new insight or a different angle. End with a yes/no question.

Original subject: {original_email['subject']}
Original body: {original_email['body']}

Return JSON with keys: subject, body
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=250,
    )
    return json.loads(response.choices[0].message.content)


# ── 5. ORCHESTRATOR ──────────────────────────────────────────────────────────

def run_outreach_campaign(prospects: list[dict], product_pitch: str, send: bool = False):
    """
    Full campaign: research → write → send → log results.
    Set send=True in production. Defaults to dry run (prints only).
    """
    campaign_log = []

    for p in prospects:
        print(f"\n🔍 Researching {p['name']} at {p['company']}...")
        prospect = research_prospect(p["company"], p["name"], p["title"])

        print(f"✍️  Writing email for {p['name']}...")
        email = write_email(prospect, product_pitch)

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "prospect": prospect,
            "email": email,
            "sent": False,
        }

        print(f"\n📧 EMAIL TO {p.get('email', '[no email]')}")
        print(f"Subject: {email['subject']}")
        print(f"Body:\n{email['body']}")

        if send and p.get("email"):
            sent = send_email(p["email"], email["subject"], email["body"])
            log_entry["sent"] = sent
            time.sleep(2)  # Rate limiting

        campaign_log.append(log_entry)

    # Save log
    with open("campaign_log.json", "w") as f:
        json.dump(campaign_log, f, indent=2)

    print(f"\n📊 Campaign complete. {len(campaign_log)} prospects processed.")
    print("Results saved to campaign_log.json")
    return campaign_log


# ── EXAMPLE RUN ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    prospects = [
        {"name": "Sarah Chen",  "title": "VP of Sales",      "company": "Acme SaaS",   "email": "sarah@acme.com"},
        {"name": "Marcus Webb", "title": "Head of Marketing", "company": "GrowthCo",    "email": "marcus@growthco.io"},
        {"name": "Aisha Patel", "title": "CEO",               "company": "StartupX",    "email": "aisha@startupx.com"},
    ]

    product_pitch = """
    We help B2B SaaS companies book 30% more demos using AI-personalized outreach.
    Our clients typically see results within 14 days. No long contracts.
    """

    run_outreach_campaign(prospects, product_pitch, send=False)  # Set send=True to go live
