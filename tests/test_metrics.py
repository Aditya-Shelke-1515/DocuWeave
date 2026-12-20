from evaluation.metrics import precision_at_k, recall_at_k

def test_precision_and_recall_at_k():
    retrieved = ["a", "b", "c"]
    relevant = {"b", "c", "d"}
    assert precision_at_k(retrieved, relevant, 2) == 0.5
    assert recall_at_k(retrieved, relevant, 2) == 1 / 3
