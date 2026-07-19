from __future__ import annotations

from app.schemas.evidence import EvidenceUnit
from app.utils import new_id


class EvidenceExtractorService:
    def extract(self, cleaned_text: str, source_location_prefix: str) -> list[dict]:
        lines = [line.strip() for line in cleaned_text.splitlines() if line.strip()]
        evidence_units: list[dict] = []
        for index, line in enumerate(lines[:80], start=1):
            lowered = line.lower()
            evidence_type = "market_signal"
            if any(keyword in lowered for keyword in ["问题", "麻烦", "不便", "吐槽", "痛点"]):
                evidence_type = "complaint"
            elif any(keyword in lowered for keyword in ["需要", "希望", "想要"]):
                evidence_type = "need"
            elif any(keyword in lowered for keyword in ["额外", "绕行", "临时", "另外带"]):
                evidence_type = "workaround"
            elif any(keyword in lowered for keyword in ["w", "mah", "接口", "usb", "价格", "重量"]):
                evidence_type = "product_parameter"
            elif any(keyword in lowered for keyword in ["安全", "温度", "认证", "协议"]):
                evidence_type = "technical_constraint"
            evidence_units.append(
                EvidenceUnit(
                    id=new_id("evd"),
                    original_text=line,
                    summary=line[:120],
                    evidence_type=evidence_type,
                    user_type=None,
                    scenario=None,
                    product_name=None,
                    quality_level="medium" if len(line) > 30 else "low",
                    source_location=f"{source_location_prefix}#L{index}",
                    metadata={"length": len(line)},
                ).model_dump()
            )
        return evidence_units

