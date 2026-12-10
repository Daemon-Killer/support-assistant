from pathlib import Path
manifest_path = Path("corpus/manifest.jsonl")

def ingest():
    data = []
    with open(manifest_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            row = json.loads(line)
