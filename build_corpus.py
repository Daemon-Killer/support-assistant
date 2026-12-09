import hashlib, json
from pathlib import Path
import httpx
url = "https://en.wikipedia.org/w/api.php"
wiki_license = "CC BY-SA 4.0"
res = httpx.get(
    url,
    params= {"action":"query","format":"json","explaintext":"1","prop":"extracts|revisions"
            ,"titles":"Photoelectric Effect","redirects":"1","formatversion":"2","rvprop":"ids"},
    headers = {"User-Agent":"support-assistant-study/1.0 (educational corpus builder)"},
    timeout=10.0
)

res.raise_for_status()
data = res.json()
# print(data)
page = data["query"]["pages"][0]
if page.get("missing") or "extract" not in page:
    raise ValueError("api data not correctly received")

out_path = Path("corpus/raw/")
out_path.parent.mkdir(parents=True,exist_ok=True)
with out_path.open("w",encoding="utf-8",newline="\n") as f: # so that newlines are same on windows and Mac/Linux
    f.write(page["extract"])

with out_path.open("rb") as f:
    digest = hashlib.file_digest(f,"sha256").hexdigest()


row = {"local_path":out_path.as_posix(),"sha256":digest,"source_id":f"wiki-{page["title"]}",
      "origin":f"https://en.wikipedia.org/wiki/{page['title'].replace(' ', '_')}","license":wiki_license,"version":str(page["revisions"][0]["revid"]),"owner":"science-editorial",
      "tenant":"science"}
Path("corpus/manifest.jsonl").write_text(json.dumps(row)+"\n",encoding="utf-8")