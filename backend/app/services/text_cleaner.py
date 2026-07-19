from __future__ import annotations

import re


class TextCleaner:
    def clean(self, text: str) -> str:
        text = text.replace("\u3000", " ").replace("\r", "\n")
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        return text.strip()

