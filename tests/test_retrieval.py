from src.retrieval.store import reciprocal_rank_fusion, to_or_query, to_pgvector


def test_rrf_rewards_items_found_by_both_searches():
    semantic = [1, 2, 3]
    keyword = [3, 4, 5]
    fused = [item for item, _ in reciprocal_rank_fusion([semantic, keyword])]
    assert fused[0] == 3  # the only chunk both searches agree on


def test_rrf_keeps_every_item():
    fused = reciprocal_rank_fusion([[1, 2], [3]])
    assert {item for item, _ in fused} == {1, 2, 3}


def test_or_query_strips_punctuation():
    assert to_or_query("Kredi kartı aidatı?") == "Kredi | kartı | aidatı"
    assert to_or_query("???") == ""


def test_pgvector_format():
    assert to_pgvector([0.1, 0.25]) == "[0.100000,0.250000]"
