from pathlib import Path
import pandas as pd
from pypdf import PdfReader
from docx import Document

SUPPORTED = {".txt", ".md", ".pdf", ".docx", ".xlsx", ".xls", ".csv"}

class DocumentParser:
    def parse(self, path: Path) -> list[dict]:
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            return []
        if suffix in {".txt", ".md"}:
            return [{"section": "body", "text": path.read_text(encoding="utf-8", errors="ignore")}]
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            return [{"section": f"page-{i+1}", "text": page.extract_text() or ""} for i, page in enumerate(reader.pages)]
        if suffix == ".docx":
            doc = Document(str(path))
            return [{"section": "body", "text": "\n".join(p.text for p in doc.paragraphs)}]
        if suffix in {".xlsx", ".xls"}:
            sheets = pd.read_excel(path, sheet_name=None)
            return [{"section": name, "text": df.to_csv(index=False)} for name, df in sheets.items()]
        if suffix == ".csv":
            return [{"section": "csv", "text": pd.read_csv(path).to_csv(index=False)}]
        return []
