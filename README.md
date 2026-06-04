<p align="center">
  <h1 align="center">JobPulse</h1>
  <p align="center">AI-powered job application email automation. Send personalized cold-emails to HR contacts at scale — safely.</p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License">
</p>

---

## Features

- **AI-generated emails** — Gemini Pro (primary) + Groq (free fallback). Each email is unique, personalized, and human-sounding.
- **Dual AI fallback** — If Gemini fails (rate limit / downtime), Groq takes over automatically.
- **Smart prompts** — AI infers company domain from name and writes context-aware hooks.
- **Resume attachment** — Your CV is attached to every email automatically.
- **Rate-limited sending** — 45-60s random delay between emails. Gradual warmup schedule.
- **Duplicate prevention** — `sent_log.csv` tracks every send. Never email the same person twice.
- **Dry-run mode** — Preview emails and save HTML files before going live.
- **Placeholder validation** — Rejects emails with `[brackets]` or broken content.
- **Gmail-safe HTML** — Clean, minimal template that renders correctly in Gmail/Outlook. No spam flags.

---

## Architecture

```
CSV (HR contacts)
    │
    ▼
CSV Reader ──► Email Generator ──► Email Sender ──► Gmail SMTP
                    │                       │
                    ▼                       ▼
              Gemini Pro ──fail?──►   sent_log.csv
                  │                       ▲
                  ▼                       │
              Groq (free fallback)    Duplicate check
```

---

## Prerequisites

- Python 3.11+
- A Gmail account (with [App Password](https://support.google.com/accounts/answer/185833))
- At least one AI API key:
  - [Google Gemini API key](https://aistudio.google.com/apikey) (recommended, free tier works)
  - [Groq API key](https://console.groq.com/keys) (free, no credit card)

---

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/jobpulse.git
cd jobpulse
python3 -m venv venv
source venv/bin/activate      # Linux/Mac
# venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
```

Fill in your `.env`:

```ini
GMAIL_ADDRESS=your.email@gmail.com
GMAIL_APP_PASSWORD=abcd efgh ijkl mnop

GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-3.1-flash-lite

GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile
```

### 3. Add Your Data

- **CSV**: Replace `sample.csv` with your HR contacts file (same column structure)
- **Resume**: Place your PDF as `resume.pdf` (or set `RESUME_PDF_PATH` in `.env`)

### 4. Run

```bash
# Check everything is loaded
python main.py --stats

# Preview 3 emails (saves HTML to previews/)
python main.py --dry-run --limit 3

# Send 1 test to yourself
python main.py --test-email your.email@gmail.com

# Send first batch (10 emails)
python main.py --send --limit 10

# Continue where you left off
python main.py --send --limit 20 --start 10

# Track progress
python main.py --stats
```

---

## CLI Reference

| Command | Description |
|---|---|
| `--stats` | Show sent/remaining progress |
| `--dry-run` | Preview mode — no emails sent |
| `--send` | Send emails for real |
| `--limit N` | Max emails this session (default: 30) |
| `--start N` | Start from row index N (default: 0) |
| `--test-email EMAIL` | Send one test email to verify setup |

Examples:
```bash
python main.py --dry-run --limit 5
python main.py --send --limit 25
python main.py --send --limit 20 --start 50
python main.py --stats
```

---

## Safety & Gmail Limits

| Limit | Value | Details |
|---|---|---|
| Gmail daily cap | 500 recipients/day | Hard limit from Google |
| Recommended max | 25-30/day | Cold outreach safe zone |
| Delay between sends | 45-60s | Random jitter included |
| Warmup | 10→15→20→25→30 | Increase over 2 weeks |

**To avoid blocks:**
- Never exceed 30 emails/day from one account
- Send Mon-Fri only (human pattern)
- Keep bounce rate low (your CSV is already filtered)
- Use a dedicated Gmail account if possible

---

## Deployment (Free Options)

### Option 1: Render + cron-job.org (Recommended)

**Step 1:** Push your code to GitHub (private or public).

**Step 2:** Deploy on [Render](https://render.com):

1. New → **Web Service** → Connect your repo
2. Name: `jobpulse`
3. Runtime: **Python 3**
4. Build Command: `pip install -r requirements.txt && pip install fastapi uvicorn`
5. Start Command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
6. Add Environment Variables (all your `.env` values + `CRON_TOKEN=your-secret`)
7. Free plan → **Create Web Service**

**Step 3:** Set up [cron-job.org](https://cron-job.org) (free):

1. Create account → **New Cronjob**
2. URL: `https://your-app.onrender.com/send?token=your-secret&limit=25`
3. Schedule: Daily at 8 AM (or your preferred time)
4. Save — done.

Render wakes up when cron-job.org calls it, runs the batch, then sleeps. **100% free.**

### Option 2: Fly.io

```bash
fly launch
fly secrets set GMAIL_ADDRESS=... GMAIL_APP_PASSWORD=... # etc
fly cron create "daily-send" "0 8 * * 1-5" "python main.py --send --limit 25"
fly deploy
```

Free tier includes 3 shared VMs with 160GB/month transfer.

### Option 3: Local cron (Simplest)

```bash
crontab -e
# Add (runs weekdays at 8:30 AM):
30 8 * * 1-5 cd /path/to/jobpulse && source venv/bin/activate && python main.py --send --limit 25
```

---

## Project Structure

```
jobpulse/
├── main.py                 # CLI entry point
├── server.py               # Web server for Render/Fly.io deployment
├── config.py               # Environment config loader
├── csv_reader.py           # CSV parser + email validation
├── resume_reader.py        # PDF text extraction
├── email_generator.py      # AI prompt builder + Gemini/Groq calls
├── email_sender.py         # SMTP sender + rate limiting + HTML template
├── .env.example            # Configuration template
├── sample.csv              # Demo data (replace with your CSV)
├── requirements.txt
├── sent_log.csv            # Created automatically — tracks sent emails
└── previews/               # Created during dry-run
```

---

## License

MIT — use freely, modify, share.

---

## Disclaimer

This tool is for **legitimate job searching only**. Do not use it for spam. Respect Gmail's terms of service and the recipients' privacy. The authors are not responsible for misuse.
