from src.embeddings import embed, DIMENSION

def test_embedding_is_normalized_and_deterministic():
    first = embed("The manager is Priya")
    second = embed("The manager is Priya")
    assert len(first) == DIMENSION
    assert first == second
    assert abs(sum(x*x for x in first) - 1.0) < 1e-6

def test_embedding_empty_text():
    assert embed("") == [0.0] * DIMENSION
