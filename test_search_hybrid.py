from search_hybrid import reciprocal_rank_fusion
import pytest
def test_paper_example():
    keyword = [
        {
            "chunk_id":"a",
            "source_id":"12"
        },
        {
                    "chunk_id":"b",
                    "source_id":"2"
                },
                {
                            "chunk_id":"c",
                            "source_id":"121"
                        }
    ]
    vector = [
            {
                "chunk_id":"b",
                "source_id":"2"
            },
            {
                        "chunk_id":"c",
                        "source_id":"121"
                    },
                    {
                                "chunk_id":"a",
                                "source_id":"12"
                            }
        ]
    results = reciprocal_rank_fusion(keyword,vector)
    chunk_ids = [res["chunk_id"] for res in results]
    scores = [res["rrf_score"] for res in results]
    assert chunk_ids == ["b","a","c"]
    assert scores[0] == pytest.approx(1/61+1/62)
    assert scores[1] == pytest.approx(1/61+1/63)
    assert scores[2] == pytest.approx(1/62+1/63)

def test_missing_item_gets_zero():
    keyword = [
        {
            "chunk_id":"a",
            "source_id":"12"
        },
        {
                    "chunk_id":"b",
                    "source_id":"2"
                },
                {
                            "chunk_id":"c",
                            "source_id":"121"
                        }
    ]
    vector = [
            {
                "chunk_id":"b",
                "source_id":"2"
            },
            {
                        "chunk_id":"c",
                        "source_id":"121"
                    },
        ]
    # res = reciprocal_rank_fusion(keyword,vector)
    results = reciprocal_rank_fusion(keyword,vector)
    for res in results:
        if res["chunk_id"] == "a":
            assert res["dense_rank"] is None
    chunk_ids = [res["chunk_id"] for res in results]
    scores = [res["rrf_score"] for res in results]
    assert chunk_ids == ["b","c","a"]
    assert scores[2] == pytest.approx(1/61)

def test_deterministic_tie_break():
    keyword = [
        {
            "chunk_id":"a",
            "source_id":"12"
        },
        {
                    "chunk_id":"b",
                    "source_id":"13"
                },
                {
                            "chunk_id":"c",
                            "source_id":"121"
                        }
    ]
    vector = [
            {
                "chunk_id":"b",
                "source_id":"13"
            },
            {
                        "chunk_id":"a",
                        "source_id":"12"
                    },
                    {
                                "chunk_id":"c",
                                "source_id":"121"
                            }
        ]
    results = reciprocal_rank_fusion(keyword,vector)
    results_swapped = reciprocal_rank_fusion(vector,keyword)
    chunk_ids = [res["chunk_id"] for res in results]
    chunk_ids2 = [res["chunk_id"] for res in results_swapped]
    scores = [res["rrf_score"] for res in results]
    assert chunk_ids == ["a","b","c"] # a comes ahead because of earlier source id 
    assert scores[0] == scores[1]
    assert chunk_ids2 == ["a","b","c"]

def test_duplicate_doesnt_double_vote():
    keyword = [
        {
            "chunk_id":"a",
            "source_id":"12"
        },
                {
                            "chunk_id":"a",
                            "source_id":"121"
                        },
        {
                    "chunk_id":"b",
                    "source_id":"2"
                },
    ]
    vector = [
            {
                "chunk_id":"b",
                "source_id":"2"
            },
            {
                        "chunk_id":"c",
                        "source_id":"121"
                    },
                    {
                                "chunk_id":"a",
                                "source_id":"12"
                            }
        ]
    results = reciprocal_rank_fusion(keyword,vector)
    chunk_ids = [res["chunk_id"] for res in results]
    scores = [res["rrf_score"] for res in results]
    assert chunk_ids == ["b","a","c"] # a not repeated
    assert scores[0] == pytest.approx(1.0/61+1.0/62)
    assert scores[1] == pytest.approx(1.0/61+1.0/63)
    assert scores[2] == pytest.approx(0+1.0/62) # not in keyword
    assert results[1]["lexical_rank"] == 1

