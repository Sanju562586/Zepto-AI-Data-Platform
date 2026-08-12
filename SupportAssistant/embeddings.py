import chromadb
from sentence_transformers import SentenceTransformer
from config import CHROMA_DIR, CHROMA_COLLECTION_NAME, EMBEDDING_MODEL, TOP_K
from ingest import load_documents

embedding_model = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)

collection = chroma_client.get_or_create_collection(
    name=CHROMA_COLLECTION_NAME,
    metadata={'hnsw:space':'cosine'}
)

def index_documents():
    documents = load_documents()

    ids = [document['id'] for document in documents]
    texts = [document['text'] for document in documents]

    embeddings = embedding_model.encode(
        texts, normalize_embeddings = True
    ).tolist()

    metadatas = [
        {
            'document_id': document['document_id'],
            'source': document['source']
        }
        for document in documents
    ]

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Indexed {len(documents)} documents in ChromaDB")

def retrieve_documents(query, top_k=TOP_K):
    query_embedding = embedding_model.encode(
        query, normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings = [query_embedding],
        n_results = top_k
    )

    documents = results["documents"][0]
    ids = results["ids"][0]
    metadatas = results["metadatas"][0]

    retrieved = []
    for document_id, document, metadata in zip(ids, documents, metadatas):
        retrieved.append({
            "id": document_id,
            "text": document,
            "document_id": metadata['document_id'],
            "source": metadata['source']
        })
        
    return retrieved

if __name__ == '__main__':
    index_documents()

    print("\nTesting retrieval:\n")
    results = retrieve_documents("What is the refund policy?")

    for result in results:
        print(f"{result['id']}: {result['text'][:150]}...")