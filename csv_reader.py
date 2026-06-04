import csv
import re
from dataclasses import dataclass, fields


@dataclass
class HRContact:
    first_name: str
    last_name: str
    title: str
    role: str
    company: str
    email: str
    phone: str
    linkedin: str
    country: str


EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def is_valid_email(email: str) -> bool:
    if not email or not email.strip():
        return False
    return bool(EMAIL_RE.match(email.strip()))


def _clean_field(row: dict, key: str) -> str:
    for k in row:
        if k.strip() == key:
            return (row.get(k, "") or "").strip()
    return ""


def load_contacts(csv_path: str) -> list[HRContact]:
    contacts = []
    skipped = 0

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        raw_lines = f.readlines()

    data_start = None
    for i, line in enumerate(raw_lines):
        stripped = line.strip().strip(",")
        if stripped and not all(c == "," for c in line.strip()):
            data_start = i
            break

    if data_start is None:
        print("Could not find header in CSV.")
        return contacts

    reader = csv.DictReader(raw_lines[data_start:])

    for row in reader:
            email = _clean_field(row, "Active Email")

            if not is_valid_email(email):
                skipped += 1
                continue

            contact = HRContact(
                first_name=_clean_field(row, "First Name"),
                last_name=_clean_field(row, "Last Name"),
                title=_clean_field(row, "Title"),
                role=_clean_field(row, "Role"),
                company=_clean_field(row, "Company Name"),
                email=email,
                phone=_clean_field(row, "Phone"),
                linkedin=_clean_field(row, "LinkedIn Profile"),
                country=_clean_field(row, "Person Country"),
            )

            if not contact.email:
                continue
            contacts.append(contact)

    print(f"Loaded {len(contacts)} contacts ({skipped} skipped — no valid email)")
    return contacts
