import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    RESUME_PDF_PATH = os.getenv("RESUME_PDF_PATH", "resume.pdf")

    CSV_PATH = os.getenv("CSV_PATH", "sample.csv")
    SENT_LOG_PATH = "sent_log.csv"

    @classmethod
    def validate(cls):
        missing = []
        if not cls.GMAIL_ADDRESS or not cls.GMAIL_APP_PASSWORD:
            missing.append("GMAIL_ADDRESS / GMAIL_APP_PASSWORD")
        if not cls.GEMINI_API_KEY and not cls.GROQ_API_KEY:
            missing.append("GEMINI_API_KEY or GROQ_API_KEY (at least one)")
        if missing:
            print("Missing config:\n  " + "\n  ".join(missing))
            print(f"\nCopy .env.example to .env and fill in the values.")
            return False
        return True
