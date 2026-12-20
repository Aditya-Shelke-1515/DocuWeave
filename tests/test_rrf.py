from app.retrieval.rrf import reciprocal_rank_fusion
def test_rrf_promotes_items_ranked_in_both_lists():
    a=[{"id":"a","content":"A"},{"id":"b","content":"B"}]
    b=[{"id":"b","content":"B"},{"id":"c","content":"C"}]
    result=reciprocal_rank_fusion([a,b])
    assert result[0]["id"]=="b"
    assert len(result)==3
