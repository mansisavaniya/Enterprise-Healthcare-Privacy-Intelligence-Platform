
import re
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class RedactionDecision:
    original: str
    replacement: str
    label: str
    reason: str
    confidence: float

@dataclass
class RedactionResult:
    text: str
    decisions: List[RedactionDecision]

class DefaultPatterns:
    EMAIL = re.compile(r"\b[a-zA-Z0-9._%+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
    PHONE = re.compile(r"(?:(?:\+\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}")
    SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    DATE = re.compile(r"(?:\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{1,2}-[A-Za-z]{3}-\d{2}\b|\b[A-Za-z]{3,9}\s+\d{1,2},\s*\d{4}\b)")
    NAME = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b")
    MRN = re.compile(r"\b(?:MR\d{6,12}|H\d{6,12})\b")
    INSURANCE = re.compile(r"\b(?:[A-Z]{2,4}\d{8,12}|\d{9,12})\b")
    NPI = re.compile(r"\b[1-9]\d{9}\b")
    ADDRESS = re.compile(r"\b(\d{3,6})\s+([A-Za-z0-9.'-]+\s+(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Boulevard|Blvd))\b", re.IGNORECASE)
    RARE_DISEASE = re.compile(r"\b(gauchers|tay-sachs|als|huntington's)\b", re.IGNORECASE)

def _preserve_phone(s: str) -> str:
    return re.sub(r"\d", "X", s)

def _preserve_date(s: str) -> str:
    import re as _re
    if _re.match(r"\d{1,2}/\d{1,2}/\d{2,4}", s):
        parts = s.split("/")
        return f"{parts[0]}/XX/XXXX"
    m = _re.match(r"([A-Za-z]{3,9})\s+\d{1,2},\s*\d{4}", s)
    if m:
        return f"{m.group(1)} XX, XXXX"
    m = _re.match(r"\d{1,2}-([A-Za-z]{3})-\d{2}", s)
    if m:
        return f"XX-{m.group(1)}-XX"
    return "XX/XX/XXXX"

def _preserve_address(value: str) -> str:
    m = DefaultPatterns.ADDRESS.search(value)
    if not m:
        return re.sub(r"\d", "X", value)
    number = m.group(1)
    rest = m.group(2)
    return f"{'X'*len(number)} {rest}"

def _format_preserving(label: str, value: str) -> str:
    if label == "PHONE":
        return _preserve_phone(value)
    if label == "DATE":
        return _preserve_date(value)
    if label == "ADDRESS":
        return _preserve_address(value)
    if label in {"MRN","INSURANCE","SSN","NPI"}:
        return re.sub(r"\d", "X", value)
    if label in {"EMAIL","NAME"}:
        return "[REDACTED]"
    return "[REDACTED]"

class Redactor:
    def __init__(self, thresholds: Optional[Dict[str, float]] = None):
        self.thresholds = thresholds or {}

    def _detect(self, text: str):
        ents = []
        def add(pattern, label, conf):
            for m in pattern.finditer(text):
                ents.append((m.start(), m.end(), m.group(0), label, conf))
        add(DefaultPatterns.EMAIL, "EMAIL", 0.99)
        add(DefaultPatterns.PHONE, "PHONE", 0.98)
        add(DefaultPatterns.SSN, "SSN", 0.99)
        add(DefaultPatterns.DATE, "DATE", 0.95)
        add(DefaultPatterns.NAME, "NAME", 0.70)
        add(DefaultPatterns.MRN, "MRN", 0.98)
        add(DefaultPatterns.INSURANCE, "INSURANCE", 0.80)
        add(DefaultPatterns.NPI, "NPI", 0.85)
        for m in DefaultPatterns.ADDRESS.finditer(text):
            ents.append((m.start(), m.end(), m.group(0), "ADDRESS", 0.92))
        for m in DefaultPatterns.RARE_DISEASE.finditer(text):
            ents.append((m.start(), m.end(), m.group(0), "RARE_DISEASE", 0.90))

        ents.sort(key=lambda e: (e[0], -(e[1]-e[0])))
        filtered = []
        last_end = -1
        for e in ents:
            if e[0] >= last_end:
                filtered.append(e)
                last_end = e[1]
        return filtered

    def redact(self, text: str, explain: bool = True) -> RedactionResult:
        ents = self._detect(text)
        out = []
        decisions = []
        cursor = 0
        for start, end, val, label, conf in ents:
            thr = self.thresholds.get(label, 0.0)
            if conf < thr:
                continue
            out.append(text[cursor:start])
            rep = _format_preserving(label, val)
            out.append(rep)
            cursor = end
            if explain:
                decisions.append(RedactionDecision(
                    original=val, replacement=rep, label=label,
                    reason="rule_match", confidence=conf
                ))
        out.append(text[cursor:])
        return RedactionResult(text="".join(out), decisions=decisions)
