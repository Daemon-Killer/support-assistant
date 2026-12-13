from search_lexical import load_chunks, search, tokenize
CHUNKS = load_chunks()

def test_exact_code_match_top_1():
    res = search("ERR-4017",CHUNKS,"acme_science",k=3)
    assert len(res)>0
    assert res[0]["source_id"]=="local-note_sysdesign_cache_invalidation"
def test_tenant_isolation():
     res1 = search("ERR-4017",CHUNKS,"beta_eng",k=3)
     res2 = search("ERR-8821",CHUNKS,"acme_science",k=3)
     assert res1 == []
     assert res2 == []

def test_version_filter_and_k_cap():
    res = search("cache stampede",CHUNKS,"acme_science",k=2)
    res1 = search("ERR-4017",CHUNKS,"acme_science",k=3,version="v999")
    assert len(res)<=2
    assert res1 == []

      


def test_unanswerable_and_tokenize():
    assert tokenize("ERR-4017, ok!") == ["err-4017","ok"]
    assert search("kubernetes helm chart",CHUNKS,"beta_eng",k=3) == []
