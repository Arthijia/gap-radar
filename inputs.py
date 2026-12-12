import re
from pypdf import PdfReader

MIN_SYLLABUS = 200
MAX_SYLLABUS = 60000
MIN_JDS = 3
MAX_JDS_TOTAL = 40000
MAX_PDF_MB = 10
MAX_PAGES = 300


def read_pdf(file):
    if file.size > MAX_PDF_MB * 1024 * 1024:
        raise ValueError(f"PDF is too big. Maximum is {MAX_PDF_MB} MB.")
    reader = PdfReader(file)
    if len(reader.pages) > MAX_PAGES:
        raise ValueError(f"PDF has too many pages. Maximum is {MAX_PAGES}.")
    text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if not text:
        raise ValueError("No text found. This PDF may be a scan. Paste the text instead.")
    return text


def split_jds(raw):
    parts = re.split(r"^\s*---\s*$", raw, flags=re.MULTILINE)
    return [p.strip() for p in parts if p.strip()]


def check_inputs(role, syllabus, jds):
    errors = []
    if not role.strip():
        errors.append("Enter a target role.")
    elif len(role.strip()) > 60:
        errors.append("Target role is too long. Keep it under 60 characters.")
    n = len(syllabus.strip())
    if n < MIN_SYLLABUS:
        errors.append(f"Syllabus is too short ({n} characters). Add at least {MIN_SYLLABUS}.")
    elif n > MAX_SYLLABUS:
        errors.append(f"Syllabus is too long ({n} characters, limit {MAX_SYLLABUS}). Keep only the technical courses.")
    if len(jds) < MIN_JDS:
        errors.append(f"Add at least {MIN_JDS} job descriptions (found {len(jds)}). Put a line with only --- between them.")
    elif sum(len(j) for j in jds) > MAX_JDS_TOTAL:
        errors.append(f"Job descriptions are too long in total (limit {MAX_JDS_TOTAL} characters).")
    return errors