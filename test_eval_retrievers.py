from search_lexical import search, load_chunks
from eval_retrievers import dedupe_sources, score_query
import pytest

def test_hand_calculated_partial_hit():
    source_ids = ["X","B","Y"]
    expected_ids = ["A","B"]
    src = dedupe_sources(source_ids)
    res = score_query(src,expected_ids)
    assert res["recall"]== 0.5
    assert res["hit"]==1
    assert res["rr"] ==0.5
def test_complete_miss():
    source_ids = ["X","C","Y"]
    expected_ids = ["A","B"]
    src = dedupe_sources(source_ids)
    res = score_query(src,expected_ids)
    assert res["recall"]== 0
    assert res["hit"]==0
    assert res["rr"] ==0

def test_dedupe_preserves_order():
    source_ids = ["X","X","C","C","Y"]
    expected_ids = ["A","C"]
    src = dedupe_sources(source_ids)
    res = score_query(src,expected_ids)
    assert res["recall"]== 0.5
    assert res["hit"]== 1
    assert res["rr"] ==0.5

def test_cross_tenant_negative():
    res =search("What causes ERR-4017 and how do we mitigate it?",load_chunks(),tenant="beta_eng",k=5)
    assert "local-note_sysdesign_cache_invalidation" not in [r["source_id"] for r in res]