from typing import List, Dict
from xml.sax.saxutils import escape

def _merge_spans(spans: List[Dict], text_len: int) -> list[tuple[int,int]]:
    """Trie, clamp et fusionne les spans qui se chevauchent."""
    cleaned = []
    for sp in spans:
        try:
            s, e = int(sp["start"]), int(sp["end"])
        except Exception:
            continue
        if e <= s: 
            continue
        s = max(0, min(text_len, s))
        e = max(0, min(text_len, e))
        cleaned.append((s, e))
    cleaned.sort()
    merged = []
    for s, e in cleaned:
        if not merged or s > merged[-1][1]:
            merged.append([s, e])
        else:
            merged[-1][1] = max(merged[-1][1], e)
    return [(s, e) for s, e in merged]

def html_with_highlights(text: str, spans: List[Dict], color: str = "yellow") -> str:
    """Retourne le texte avec balises HTML pour surlignement ReportLab."""
    merged = _merge_spans(spans, len(text))
    out = []
    last = 0
    for s, e in merged:
        if s > last:
            out.append(escape(text[last:s]))
        out.append(f"<font backColor='{color}'>{escape(text[s:e])}</font>")
        last = e
    if last < len(text):
        out.append(escape(text[last:]))
    return "".join(out)

def chunk_html(html: str, max_chars: int = 4000) -> list[str]:
    """Divise le texte en morceaux pour Paragraph de ReportLab."""
    return [html[i:i+max_chars] for i in range(0, len(html), max_chars)]
