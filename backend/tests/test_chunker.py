from app.services.chunker import TextChunker

def test_chunker():
    chunks = TextChunker(chunk_size=10, overlap=2).chunk("a" * 25)
    assert len(chunks) >= 3
