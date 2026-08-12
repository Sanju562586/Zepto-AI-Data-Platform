from pathlib import Path
from config import DOCS_DIR

def load_documents(docs_dir=DOCS_DIR):
    documents = []
    docs_dir = Path(docs_dir)
    for file_path in sorted(docs_dir.glob("doc_*.txt")):
        text = file_path.read_text(encoding="utf-8").strip()

        if not text:
            continue

        document_id = file_path.stem
        chunk_id = f"{document_id}_chunk_01"

        documents.append(
            {
                "id": chunk_id,
                "document_id": document_id,
                "source": file_path.name,
                "text": text
            }
        )

    if len(documents) != 8:
        raise ValueError(
            f"Expected 8 documents, but found only {len(documents)}"
        )

    print("Loaded 8 Zepto policy documents.")
    return documents

if __name__ == "__main__":
    documents = load_documents(DOCS_DIR)