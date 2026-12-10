import json
from pathlib import Path
import hashlib
import re
def parse_heading(line:str)->tuple[int,str]|None:
    s = line.strip()
    m = re.match(r"^(={2,6})\s*(.+?)\s*\1$", s)
    if m:
        return (len(m.group(1)),m.group(2).strip())
    m = re.match(r"^(#{1,6})\s+(.+)$", s)
    if m:
        return (len(m.group(1)),m.group(2).strip())
    return None
def extract_sections(text:str):
    BOILERPLATE = {"see also", "references", "external links", "further reading", "notes", "bibliography"}
    stack = []
    sections = []
    buf=[]
    skip_level=None
    def flush()->None:
        body = "\n".join(buf).strip()
        if body:
            sections.append({"heading_path":[name for _,name in stack],"text":body})
        buf.clear()
    for line in text.splitlines():
        item = parse_heading(line)
        if item:
            level,heading = item
            if skip_level is not None:
                if level<=skip_level:
                    skip_level=None
                else:
                    continue
            flush()
            if heading.lower() in BOILERPLATE:
                skip_level = level
                continue
            while stack and stack[-1][0]>=level:
                stack.pop()
            stack.append((level,heading))
        elif skip_level is None:
            buf.append(line)
    flush()
    return sections
            

def ingest(manifest_path:Path=Path("corpus/manifest.jsonl"),output_dir:Path=Path("corpus"))->dict:
    extracted_data = []
    report_rows = []
    seen_hashes = {}
    with open(manifest_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            row = json.loads(line)# can this line not create a jsonerror or something?
            try:
                raw_text = Path(row["local_path"]).read_text(encoding="utf-8")
                # record = {"extracted":}
            except (FileNotFoundError,OSError,UnicodeDecodeError) as err:
                print(f"Parsing failed {err}")
                report = {
                    "source_id":row.get("source_id"),
                    "tenant":row.get("tenant"),
                    "owner":row.get("owner"),
                    "version":row.get("version"),
                    "status":"failed",
                    "content_sha256":None,
                    "duplicate_of":None,
                    "section_count":0,
                    "reason":f"{type(err).__name__}: {err}"
                }
                report_rows.append(report)
                continue
            sections = extract_sections(raw_text)
            cleaned_text = "\n\n".join(section["text"] for section in sections)
            content_sha256 = hashlib.sha256(cleaned_text.encode("utf-8")).hexdigest()
            if content_sha256 in seen_hashes:
                status,duplicate_of = "deduplicated",seen_hashes[content_sha256]
                record = {
                     "source_id":row.get("source_id"),
                    "tenant":row.get("tenant"),
                    "owner":row.get("owner"),
                    "version":row.get("version"),
                    "status":"deduplicated",
                    "content_sha256":content_sha256,
                    "duplicate_of":duplicate_of,
                    "section_count":len(sections),
                    "reason":None
                }
                report_rows.append(record) # why do we need two variables?
                extracted_data.append({**record,"sections":sections})
            else:
                seen_hashes[content_sha256] = row["source_id"]
                status,duplicate_of = "extracted",None
                record = {
                    "source_id":row.get("source_id"),
                    "tenant":row.get("tenant"),
                    "owner":row.get("owner"),
                    "version":row.get("version"),
                    "status":"extracted",
                    "content_sha256":content_sha256,
                    "duplicate_of":None,
                    "section_count":len(sections),
                    "reason":None
                }
                extracted_data.append({**record,"sections":sections})
                report_rows.append(record)
    output_dir.mkdir(parents=True,exist_ok=True)
    with (output_dir/"extracted.jsonl").open("w",encoding="utf-8",newline="\n") as f:
        for item in extracted_data:
            f.write(json.dumps(item)+"\n")
    failed = sum(1 for r in report_rows if r["status"]=="failed")
    deduplicated = sum(1 for r in report_rows if r["status"]=="deduplicated")
    extracted = sum(1 for r in report_rows if r["status"]=="extracted")
    summary = {
        "records":report_rows,
        "total":len(report_rows),
        "extracted":extracted,
        "deduplicated":deduplicated,
        "failed":failed,
    }

    Path(output_dir/"ingest_report.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return summary


if __name__=="__main__":
    summary = ingest()
    print(f"total: {summary["total"]} extracted:{summary["extracted"]} dedup:{summary["deduplicated"]} failed:{summary["failed"]}")