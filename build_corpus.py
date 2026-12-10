import hashlib, json, re, time
from pathlib import Path
import httpx

url = "https://en.wikipedia.org/w/api.php"
def slugify(text:str)->str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


WIKI_PAGES = [
    # acme_science (17 wiki + 3 local = 20 docs)
    {"title": "Photoelectric effect",      "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Double-slit experiment",    "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Quantum entanglement",      "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Wave–particle duality",     "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Uncertainty principle",     "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Quantum tunneling",         "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Quantum superposition",     "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Quantum decoherence",       "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Bell's theorem",            "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Black-body radiation",      "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Compton scattering",        "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Planck constant",           "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Bose–Einstein condensate",  "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Special relativity",        "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "General relativity",        "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "Schrödinger equation",      "tenant": "acme_science", "owner": "science-editorial"},
    {"title": "De Broglie wavelength",     "tenant": "acme_science", "owner": "science-editorial"},
    # beta_eng (17 wiki + 3 local = 20 docs)
    {"title": "Cache invalidation",        "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "CAP theorem",               "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Consistent hashing",        "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Eventual consistency",      "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Write-ahead logging",       "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Load balancing (computing)","tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Content delivery network",  "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Rate limiting",             "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Raft (algorithm)",          "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Paxos (computer science)",  "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Database transaction",      "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Replication (computing)",   "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Database index",            "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Sharpe ratio",              "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Sortino ratio",             "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Price–earnings ratio",      "tenant": "beta_eng",     "owner": "eng-docs"},
    {"title": "Return on equity",          "tenant": "beta_eng",     "owner": "eng-docs"},
]
def fingerprint(file:Path)->str:
     with file.open("rb") as f:
            digest = hashlib.file_digest(f,"sha256").hexdigest()
     return digest
def fetch_wiki(title:str,tenant:str,owner:str)->dict:
    for attempt in range(4):
        res = httpx.get(
        url,
        params= {"action":"query","format":"json","explaintext":"1","prop":"extracts|revisions"
                ,"titles":title,"redirects":"1","formatversion":"2","rvprop":"ids"},
        headers = {"User-Agent":"support-assistant-study/1.0 (educational corpus builder)"},
        timeout=10.0
        )
        if res.status_code==429 and attempt<3:
              wait = float(res.headers.get("Retry-After",5*(attempt+1)))
              time.sleep(wait)
              continue
        res.raise_for_status()
        break

    wiki_license = "CC BY-SA 4.0" 

    data = res.json()
    # print(data)
    page = data["query"]["pages"][0]
    if page.get("missing") or "extract" not in page:
        raise ValueError(f"Missing page:{title}")
    slug = slugify(page["title"])
    out_path = Path("corpus/raw/")/f"wiki_{slug}.txt"
    out_path.parent.mkdir(parents=True,exist_ok=True)

    with out_path.open("w",encoding="utf-8",newline="\n") as f: # so that newlines are same on windows and Mac/Linux
        f.write(page["extract"])

   
    return{
        "source_id":f"wiki-{slug}",
        "origin":f"https://en.wikipedia.org/wiki/{page['title'].replace(' ', '_')}",
        "license":wiki_license,
        "version":str(page["revisions"][0]["revid"]),
        "local_path":out_path.as_posix(),
        "sha256":fingerprint(out_path),
        "owner":owner,
        "tenant":tenant
    }

LOCAL_NOTES = [
    {"path": "corpus/raw/note_quantum_double_slit.md", "tenant": "acme_science", "owner": "author"},
    {"path": "corpus/raw/note_finance_sharpe_vs_sortino.md", "tenant": "acme_science", "owner": "author"},
    {"path": "corpus/raw/note_sysdesign_cache_invalidation.md", "tenant": "acme_science", "owner": "author"},
    {"path": "corpus/raw/note_sysdesign_cap_and_replication.md", "tenant": "beta_eng", "owner": "author"},
    {"path": "corpus/raw/note_finance_pe_pb_roe.md", "tenant": "beta_eng", "owner": "author"},
    {"path": "corpus/raw/note_quantum_epr_paradox.md", "tenant": "beta_eng", "owner": "author"},
    # ...add your other 5 .md files here
]

def record_local_path(path_str:str,tenant:str,owner:str)->dict:
     path = Path(path_str)
     return {
             "source_id":f"local-{path.stem}",
             "origin":f"local-synthetic-note",
             "license":"self-authored",
             "version":"v1",
             "local_path":path.as_posix(),
             "sha256":fingerprint(path),
             "owner":owner,
             "tenant":tenant
         }

def build()->None:
     rows = []
     for item in WIKI_PAGES:
          rows.append(fetch_wiki(item["title"],item["tenant"],item["owner"]))
          time.sleep(1.0) # to prevent rate limit
     for item in LOCAL_NOTES:
          rows.append(record_local_path(item["path"],item["tenant"],item["owner"]))
     manifest_path = Path("corpus/manifest.jsonl")
     manifest_path.write_text("\n".join(json.dumps(r) for r in rows)+"\n",encoding="utf-8")
     print(f"Built manifest with {len(rows)} docs")


def verify(manifest_path:Path=Path("corpus/manifest.jsonl"))->None:
     mismatches = []
     with open(manifest_path,"r",encoding="utf-8") as f:
          for line_num,line in enumerate(f,start=1):
               if not line.strip():
                    continue
               row = json.loads(line)
               p = Path(row["local_path"])
               if not p.exists():
                            mismatches.append((row["source_id"],"missing"))
               elif fingerprint(p)!= row["sha256"]:
                            mismatches.append((row["source_id"],"hash_mismatch",line_num))
     if mismatches:
            raise ValueError(f"Manifest verification failed: {mismatches}")
     print("OK all files match")
                
    #  for line in manifest_path.read_text(encoding="utf-8").splitlines():
    #       row = json.loads(line)
    #       p = Path(row["local_path"])
    #       if not p.exists():
    #            mismatches.append((row["source_id"],"missing"))
    #       elif fingerprint(p)!= row["sha256"]:
    #            mismatches.append((row["source_id"],"hash_mismatch"))
    #  if mismatches:
    #       raise ValueError(f"Manifest verification failed: {mismatches}")
    #  print("OK all files match")



if __name__=="__main__":
     import sys
     if "--verify" in sys.argv:
          verify()
     else:
          build()
          verify()