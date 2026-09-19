from app.retrieval import rrf
def test_rrf_overlap_wins():
    assert rrf([{"id":"a"},{"id":"b"}],[{"id":"b"},{"id":"c"}])[0]["id"]=="b"
