import fitz
import unicodedata
import re
from docx import Document


def extract_text_from_pdf(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    full_text = ""
    for page in doc:
        text = page.get_text()
        full_text += text + "\n"
    doc.close()
    return full_text

def extract_text_from_word(word_path: str) -> str:
    doc = Document(word_path)
    full_text = []

    for paragraph in doc.paragraphs:
        full_text.append(paragraph.text)

    return "\n".join(full_text)


def normalize_text(text: str) -> str:

    text = unicodedata.normalize("NFC", text)

    text = re.sub(r"[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]", "", text)

    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

    lines = text.split("\n")

    def is_heading_or_list(line: str) -> bool:
        stripped = line.lstrip()

        if stripped.isupper() and 3 <= len(stripped) <= 120:
            return True

        if re.match(
            r"^(Điều|CHƯƠNG|Chương|MỤC|Mục|TIỂU MỤC|Tiểu mục|PHẦN|Phần)\b",
            stripped,
        ):
            return True

        if re.match(r"^(Khoản|KHOẢN|Điểm|ĐIỂM)\b", stripped):
            return True

        if re.match(r"^\d+[\.\)\-]\s", stripped):
            return True

        if re.match(r"^[a-zA-Z]\)\s", stripped):
            return True

        if re.match(r"^[-•●▪◦\u2013\u2014]\s*", stripped):
            return True

        return False

    normalized_lines: list[str] = []

    for raw_line in lines:
        line = re.sub(r"[ \t]+", " ", raw_line).rstrip()

        line = re.sub(
            r"^([•●▪◦\u2013\u2014])\s*", "- ", line.lstrip()
        )

        if not line.strip():
            if normalized_lines and normalized_lines[-1] != "":
                normalized_lines.append("")
            continue

        if not normalized_lines:
            normalized_lines.append(line.strip())
            continue

        prev = normalized_lines[-1]

        if is_heading_or_list(line):
            normalized_lines.append(line.strip())
            continue

        if is_heading_or_list(prev):
            normalized_lines.append(line.strip())
            continue

        if re.search(r"[A-Za-zÀ-ỹ0-9\)\]]$", prev) and not re.search(
            r"[\.?!:;]$", prev
        ):
            normalized_lines[-1] = prev + " " + line.lstrip()
        else:
            normalized_lines.append(line.strip())

    text = "\n".join(normalized_lines)

    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()


if __name__ == "__main__":
    pdf_text = extract_text_from_pdf("D:/btlttcs/pdfexample.pdf")
    normalized_text = normalize_text(pdf_text)
    print(pdf_text)