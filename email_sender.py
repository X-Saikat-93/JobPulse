import csv
import os
import random
import smtplib
import time
from datetime import datetime
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from config import Config
from csv_reader import HRContact


PREVIEW_DIR = "previews"


def _strip_signoff(text: str) -> str:
    lines = text.strip().split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip().lower()
        if any(stripped.startswith(w) for w in ["best", "sincerely", "thanks", "regards", "cheers", "warmly", "yours"]):
            continue
        cleaned.append(line)
    return "\n".join(cleaned).strip()


def build_html_body(first_name: str, ai_body: str, company: str) -> str:
    ai_body = _strip_signoff(ai_body)
    paragraphs = ai_body.strip().split("\n\n")
    html_paragraphs = "\n".join(
        f'<p style="margin:0 0 15px 0;font-size:15px;line-height:1.7;color:#222;">'
        f'{p.strip().replace(chr(10), " ")}</p>'
        for p in paragraphs if p.strip()
    )

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
</head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,Helvetica,Arial,sans-serif;">
<div style="max-width:560px;margin:0 auto;padding:25px 20px;">
{html_paragraphs}
<p style="margin:25px 0 2px 0;font-size:15px;line-height:1.5;color:#222;">
Thanks,<br><span style="font-weight:600;">Saikat Das</span><br>
<span style="font-size:13px;color:#555;">Full Stack Developer</span>
</p>
<p style="margin:0;font-size:13px;color:#777;line-height:1.5;">
+91 93826 69410 · ibx.saikat37@gmail.com<br>
<a href="https://xsaikat.vercel.app" style="color:#555;text-decoration:none;">portfolio</a> ·
<a href="https://github.com/X-Saikat-93" style="color:#555;text-decoration:none;">github</a> ·
<a href="https://linkedin.com/in/saikat933" style="color:#555;text-decoration:none;">linkedin</a>
</p>
</div>
</body>
</html>"""


def build_subject(contact: HRContact) -> str:
    return f"Full Stack Developer / {contact.company or ''}"


def create_message(contact: HRContact, ai_body: str) -> MIMEMultipart:
    msg = MIMEMultipart("mixed")
    msg["From"] = Config.GMAIL_ADDRESS
    msg["To"] = contact.email
    msg["Subject"] = build_subject(contact)

    html = build_html_body(contact.first_name, ai_body, contact.company or "")
    msg.attach(MIMEText(html, "html"))

    pdf_path = Config.RESUME_PDF_PATH
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            part = MIMEApplication(f.read(), _subtype="pdf")
            part.add_header(
                "Content-Disposition",
                "attachment",
                filename=os.path.basename(pdf_path),
            )
            msg.attach(part)

    return msg


def load_sent_set() -> set:
    sent = set()
    if os.path.exists(Config.SENT_LOG_PATH):
        with open(Config.SENT_LOG_PATH, "r") as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if row:
                    sent.add(row[0].strip().lower())
    return sent


def log_sent(email: str, status: str):
    exists = os.path.exists(Config.SENT_LOG_PATH)
    with open(Config.SENT_LOG_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["email", "date", "status"])
        writer.writerow([email, datetime.now().isoformat(), status])


def save_preview(contact: HRContact, ai_body: str, index: int):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    safe_name = f"{index:03d}_{contact.first_name}_{contact.company[:20]}".replace(" ", "_")
    safe_name = "".join(c for c in safe_name if c.isalnum() or c in "_-").strip("_")

    html = build_html_body(contact.first_name, ai_body, contact.company or "")
    path = os.path.join(PREVIEW_DIR, f"{safe_name}.html")
    with open(path, "w") as f:
        f.write(html)

    txt_path = os.path.join(PREVIEW_DIR, f"{safe_name}.txt")
    with open(txt_path, "w") as f:
        f.write(f"TO: {contact.email}\n")
        f.write(f"SUBJECT: {build_subject(contact)}\n")
        f.write(f"PROVIDER: {getattr(contact, '_provider', 'unknown')}\n")
        f.write("=" * 60 + "\n")
        f.write(ai_body)
        f.write("\n" + "=" * 60 + "\n")

    return path


def send_email(contact: HRContact, ai_body: str, dry_run: bool = False) -> str:
    if dry_run:
        html_path = save_preview(contact, ai_body, getattr(contact, "_index", 0))
        print(f"\n{'='*60}")
        print(f"TO:       {contact.email}")
        print(f"SUBJECT:  {build_subject(contact)}")
        print(f"COMPANY:  {contact.company}")
        print(f"PREVIEW:  {html_path}")
        print(f"{'='*60}")
        print(ai_body[:500] + ("..." if len(ai_body) > 500 else ""))
        print(f"{'='*60}")
        return "preview"

    msg = create_message(contact, ai_body)

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(Config.GMAIL_ADDRESS, Config.GMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        log_sent(contact.email, "sent")
        print(f"  ✓ Sent to {contact.email}")
        return "sent"
    except smtplib.SMTPRecipientsRefused as e:
        log_sent(contact.email, f"refused:{e}")
        print(f"  ✗ Refused: {contact.email} — {e}")
        return "refused"
    except smtplib.SMTPSenderRefused as e:
        print(f"  ✗ Sender refused — possible Gmail block: {e}")
        return "blocked"
    except smtplib.SMTPException as e:
        log_sent(contact.email, f"smtp_error:{e}")
        print(f"  ✗ SMTP error: {contact.email} — {e}")
        return "error"
    except Exception as e:
        log_sent(contact.email, f"error:{e}")
        print(f"  ✗ Unexpected error: {contact.email} — {e}")
        return "error"


def send_batch(
    contacts: list[HRContact],
    resume_text: str,
    dry_run: bool = False,
    limit: int = 30,
    start_index: int = 0,
):
    from email_generator import generate_email

    sent_set = load_sent_set()

    batch = contacts[start_index: start_index + limit]

    for idx, c in enumerate(batch):
        c._index = start_index + idx

    print(f"\n{'='*60}")
    print(f"BATCH: {len(batch)} contacts (CSV index {start_index}–{start_index + len(batch) - 1})")
    print(f"MODE:  {'DRY RUN — previews saved to previews/' if dry_run else 'LIVE — sending with 45-60s delay'}")
    print(f"{'='*60}\n")

    sent_count = 0
    start_time = time.time()

    for i, contact in enumerate(batch, 1):
        email_lower = contact.email.strip().lower()

        if email_lower in sent_set and not dry_run:
            print(f"  [{i}/{len(batch)}] ⏭ {contact.first_name} @ {contact.company} — already sent")
            continue

        elapsed = time.time() - start_time
        avg = elapsed / max(i - 1, 1) if i > 1 else 0
        eta = (len(batch) - i) * avg if i > 1 else 0
        print(f"  [{i}/{len(batch)}] {contact.first_name} @ {contact.company}")
        print(f"         {contact.email} | provider: gemini→groq fallback")

        body, provider = generate_email(contact, resume_text)

        if not body:
            print(f"         ✗ Both AI providers failed — skipped")
            if not dry_run:
                log_sent(contact.email, "failed_no_body")
            continue

        contact._provider = provider
        status = send_email(contact, body, dry_run)

        if status == "blocked":
            print("\n  ⛔ Gmail blocked further sends. Stopping to protect account.")
            log_sent(contact.email, "blocked")
            break

        sent_count += 1

        if i < len(batch) and not dry_run and status not in ("refused", "preview"):
            delay = random.randint(45, 60)
            print(f"         ⏳ waiting {delay}s... (ETA: {eta/60:.1f}m remaining)")
            time.sleep(delay)

    total_time = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"DONE: {sent_count}/{len(batch)} processed in {total_time/60:.1f} minutes")
    if dry_run:
        print(f"HTML previews saved to: {PREVIEW_DIR}/")
    print(f"{'='*60}")
