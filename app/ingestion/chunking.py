import re
from app.core.config import settings

def _split(text: str, max_chars: int) -> list[str]:
    parts=re.split(r"(?<=[.!?])\s+|\n{2,}", text.strip())
    result=[]; current=""
    for part in (p.strip() for p in parts if p.strip()):
        if len(current)+len(part)+1<=max_chars: current=(current+"\n"+part).strip()
        else:
            if current: result.append(current)
            if len(part)>max_chars:
                result.extend(part[i:i+max_chars] for i in range(0,len(part),max_chars)); current=""
            else: current=part
    if current: result.append(current)
    return result

def chunk_pages(pages: list[dict], chunk_size: int|None=None, overlap: int|None=None) -> list[dict]:
    # Approximate English token count at ~4 characters/token; replace with tokenizer-aware sizing for production.
    target=chunk_size or settings.chunk_size; overlap_tokens=settings.chunk_overlap if overlap is None else overlap
    max_chars=target*4; overlap_chars=overlap_tokens*4
    output=[]; idx=0
    for page in pages:
        previous=""
        for segment in _split(page["text"], max_chars):
            content=(previous+"\n"+segment).strip() if previous else segment
            output.append({"chunk_index":idx,"page_number":page["page_number"],"content":content}); idx+=1
            previous=segment[-overlap_chars:] if overlap_chars else ""
    return output
