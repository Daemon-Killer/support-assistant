from regex import P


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
                "source_id":"12"
            },
            {
                        "chunk_id":"c",
                        "source_id":"2"
                    },
                    {
                                "chunk_id":"a",
                                "source_id":"121"
                            }
        ]
    pass

def test_missing_item_gets_zero():
    pass

def test_deterministic_tie_break():
    pass

def test_duplicate_doesnt_double_vote():
    pass