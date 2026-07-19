from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path
from xml.etree import ElementTree


class FileParserService:
    def parse(self, file_path: str, file_type: str) -> str:
        suffix = file_type.lower()
        path = Path(file_path)
        if suffix == "csv":
            return self._parse_csv(path)
        if suffix == "docx":
            return self._parse_docx(path)
        if suffix == "txt":
            return path.read_text(encoding="utf-8", errors="ignore")
        if suffix == "pdf":
            return path.read_bytes().decode("utf-8", errors="ignore")
        return path.read_text(encoding="utf-8", errors="ignore")

    def _parse_csv(self, path: Path) -> str:
        rows = []
        with path.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
            reader = csv.reader(handle)
            for row in reader:
                rows.append(" | ".join(cell.strip() for cell in row if cell.strip()))
        return "\n".join(row for row in rows if row)

    def _parse_docx(self, path: Path) -> str:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml)
        texts = []
        for node in root.iter():
            if node.tag.endswith("}t") and node.text:
                texts.append(node.text)
        return "\n".join(texts)

