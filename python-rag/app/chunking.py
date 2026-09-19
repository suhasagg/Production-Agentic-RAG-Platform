import re
def chunk_text(text:str,max_chars:int=1800,overlap:int=250)->list[str]:
    text=re.sub(r"\s+"," ",text).strip()
    if not text:return []
    out=[];start=0
    while start<len(text):
        end=min(len(text),start+max_chars)
        if end<len(text):
            boundary=max(text.rfind(". ",start,end),text.rfind("\n",start,end))
            if boundary>start+max_chars//2:end=boundary+1
        out.append(text[start:end].strip())
        if end>=len(text):break
        start=max(start+1,end-overlap)
    return out
