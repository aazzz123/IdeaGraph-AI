from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


class DocxExporterService:
    def export(self, proposal: dict, output_path: str) -> str:
        document_xml = self._build_document_xml(proposal)
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
            archive.writestr("_rels/.rels", RELS_XML)
            archive.writestr("word/document.xml", document_xml)
        return str(path)

    def _build_document_xml(self, proposal: dict) -> str:
        paragraphs = []
        title = proposal.get("final_concept", {}).get("name") or "IdeaGraph AI 产品提案"
        paragraphs.append(self._paragraph(title))
        background = proposal.get("background", {})
        paragraphs.append(self._paragraph(f"品类：{background.get('category', '')}"))
        paragraphs.append(self._paragraph(f"场景：{background.get('scenario', '')}"))
        paragraphs.append(self._paragraph(f"目标：{background.get('exploration_goal', '')}"))
        for opportunity in proposal.get("opportunities", []):
            paragraphs.append(self._paragraph(f"机会：{opportunity['title']}"))
            paragraphs.append(self._paragraph(opportunity["current_problem"]))
        final_concept = proposal.get("final_concept") or {}
        paragraphs.append(self._paragraph(f"最终概念定位：{final_concept.get('positioning', '暂无可靠方案')}"))
        for feature in final_concept.get("key_features", []):
            paragraphs.append(self._paragraph(f"- {feature}"))
        return DOCUMENT_XML_TEMPLATE.format(body="".join(paragraphs))

    @staticmethod
    def _paragraph(text: str) -> str:
        escaped = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        return f"<w:p><w:r><w:t xml:space=\"preserve\">{escaped}</w:t></w:r></w:p>"


CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

DOCUMENT_XML_TEMPLATE = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas"
 xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"
 xmlns:o="urn:schemas-microsoft-com:office:office"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"
 xmlns:v="urn:schemas-microsoft-com:vml"
 xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:w10="urn:schemas-microsoft-com:office:word"
 xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"
 xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup"
 xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk"
 xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml"
 xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
 mc:Ignorable="w14 wp14">
 <w:body>{body}<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr></w:body>
</w:document>
"""

