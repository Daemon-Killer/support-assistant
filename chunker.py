
from  pathlib import Path
import json
import hashlib
from  tokenizers import Tokenizer

def load_tokenizer():
    tok = Tokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
    tok.no_padding() # explain these methods
    tok.no_truncation()
    return tok

def count_tokens(tok,text):
    return len(tok.encode(text,add_special_tokens=True).ids) # what is ts

def make_chunk_id(source_id,strategy,version,start_char,end_char,overlap,text,max_tokens)->str:
    chunk = f"{source_id}|{version}|{strategy}|{max_tokens}|{overlap}|{start_char}|{end_char}|{text}"
    chunk_id = hashlib.sha256(chunk.encode("utf-8")).hexdigest()[:16]
    return chunk_id

def split_text_by_tokens(tok,text,heading_prefix,max_tokens,overlap)->list[dict]:
    prefix_tokens = len(tok.encode(heading_prefix,add_special_tokens=False).ids)
    body_budget = max_tokens - prefix_tokens -2 
    if body_budget<=0 or  overlap<0 or overlap>=body_budget:
        raise ValueError("budget for tokenizing is finished")
    
    enc = tok.encode(text,add_special_tokens=False)

    chunks = []
    start = 0
    jump = body_budget-overlap
    while start<len(enc.ids):
        end = min(start+body_budget,len(enc.ids))
        start_char = enc.offsets[start][0]
        end_char = enc.offsets[end-1][1]
        chunk_body = text[start_char:end_char]
        chunk_text = f"{heading_prefix}{chunk_body}"
        token_count = count_tokens(tok,chunk_text)
        while token_count>max_tokens and end>start+1:
            end-=1
            end_char = enc.offsets[end-1][1]
            chunk_body = text[start_char:end_char]
            chunk_text = f"{heading_prefix}{chunk_body}"
            token_count = count_tokens(tok,chunk_text)
        chunks.append({"text":chunk_text,"char_span":[start_char,end_char],"token_span":[start,end],"token_count":token_count})
        if end==len(enc.ids):
            break
        start = max(end-overlap,start+1)
    return chunks

    
def chunk_document(doc,tok,strategy,max_tokens=256,overlap=0):
    results = []
    for section in doc["sections"]:
        heading_path = section["heading_path"]
        heading_prefix = (" > ".join(heading_path)+"\n") if heading_path else ""
        pieces = split_text_by_tokens(tok,section["text"],heading_prefix,max_tokens,overlap)
        for piece in pieces:
            chunk = make_chunk_id(source_id=doc["source_id"],strategy=strategy,start_char=piece["char_span"][0],overlap=overlap,end_char=piece["char_span"][1],version=doc["version"],max_tokens=max_tokens,text=piece["text"])
            results.append({
                "chunk_id":chunk,
                "source_id":doc["source_id"],
                "version":doc["version"],
                "tenant":doc["tenant"],
                "heading_path":heading_path,
                "char_span":piece["char_span"],
                "token_span":piece["token_span"],
                "token_count":piece["token_count"],
                "text":piece["text"],
                "strategy":strategy,
                "splitter_settings":{"max_tokens":max_tokens,"overlap":overlap}
            })
    return results
def build_chunks(extracted_path:Path = Path("corpus/extracted.jsonl"),out_path:Path=Path("corpus/chunks_heading.jsonl"),tok=None,
                 strategy:str="heading",
                 max_tokens:int=256,
                 overlap:int=0)->list[dict]:
    if tok is None:
        tok = load_tokenizer()
    path = extracted_path
    all_chunks = []
    with open(path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            all_chunks.extend(chunk_document(record,tok,strategy,max_tokens,overlap))
    new_path = out_path
    with open(new_path,"w",encoding="utf-8",newline="\n") as f:
        for c in all_chunks:
            f.write(json.dumps(c)+"\n")
    # print(len(all_chunks))
    return all_chunks

if __name__ == "__main__":
    print(len(build_chunks()))
