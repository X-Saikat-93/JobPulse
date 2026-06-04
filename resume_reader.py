import fitz


def extract_resume_text(pdf_path: str) -> str:
    try:
        doc = fitz.open(pdf_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        cleaned = " ".join(text.split())
        print(f"Resume extracted: {len(cleaned)} chars from {pdf_path}")
        return cleaned
    except FileNotFoundError:
        print(f"Resume PDF not found at: {pdf_path}")
        print("The script will work without resume text, but emails won't be personalized.")
        return ""
    except Exception as e:
        print(f"Error reading resume: {e}")
        return ""
