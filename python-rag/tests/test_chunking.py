from app.chunking import chunk_text
def test_chunking():
    chunks=chunk_text("Sentence one. "+"x"*3000+". Sentence two.",500,50)
    assert len(chunks)>1 and all(chunks)
