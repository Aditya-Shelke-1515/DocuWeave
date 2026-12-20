from app.ingestion.chunking import chunk_pages
def test_chunker_keeps_page_number():
    chunks=chunk_pages([{"page_number":3,"text":"Paragraph. "*120}],chunk_size=40,overlap=5)
    assert chunks and all(c["page_number"]==3 for c in chunks)
