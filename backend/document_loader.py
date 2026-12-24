import pypdf
import docx
from pathlib import Path

def load_document(file_path):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found :{file_path}")

    suffix = path.suffix.lower()
    
    if suffix == '.pdf':
        text = extract_text_from_pdf(path)
    elif suffix == '.docx':
        text = extract_text_from_docx(path)
    elif suffix in ['.txt', '.md', '.csv']:
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

    text = preprocess_text(text)

    return {
        "text": text,
        "metadata": {
            "source": path.name
        }
    }

def extract_text_from_pdf(path: Path) -> str:
    text_parts = []
    try:
        reader = pypdf.PdfReader(path)
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
    except Exception as e:
        raise RuntimeError(f"Error reading PDF {path.name}: {e}")
    return "\n".join(text_parts)

def extract_text_from_docx(path: Path) -> str:
    text_parts = []
    try:
        doc = docx.Document(path)
        for para in doc.paragraphs:
            text_parts.append(para.text)
    except Exception as e:
        raise RuntimeError(f"Error reading DOCX {path.name}: {e}")
    return "\n".join(text_parts)

def preprocess_text(text):
    lines = text.splitlines()

    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)