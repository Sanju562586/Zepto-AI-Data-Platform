# Zepto Support Assistant

Module 3 of the Zepto AI Data Platform.

This module implements a small RAG-based customer support assistant for Zepto using:

- **Sentence Transformers** for local embeddings (`all-MiniLM-L6-v2`)
- **ChromaDB** for vector storage and retrieval
- **LangGraph** for intent routing and orchestration
- **Pydantic** for structured responses
- **FastAPI** for the REST API
- **Docker** for containerization

The required graded path runs completely offline using deterministic mock LLM logic.

---

## 1. Architecture

The complete processing pipeline:

```text
Zepto Policy Documents
        │
        ▼
     Ingestion
        │
        ▼
      Chunking
        │
        ▼
all-MiniLM-L6-v2
        │
        ▼
     ChromaDB
        │
        ▼
   LangGraph
        │
        ▼
 classify_intent
        │
   ┌────┴────┐
   │         │
   ▼         ▼
policy     general
question  question
   │         │
   ▼         ▼
retrieve_  direct_
and_answer answer
   │         │
   └────┬────┘
        ▼
  Pydantic Response
        │
        ▼
   FastAPI /ask
        │
        ▼
      Docker
```

---

## 2. Pipeline Stages

### Ingestion

The policy corpus is stored in the `docs/` directory. There are eight Zepto policy documents:

- `doc_01.txt`
- `doc_02.txt`
- `doc_03.txt`
- `doc_04.txt`
- `doc_05.txt`
- `doc_06.txt`
- `doc_07.txt`
- `doc_08.txt`

`ingest.py` loads these files and treats each document as one chunk because the documents are short. Each chunk receives a deterministic ID:

- `doc_01_chunk_01`
- `doc_02_chunk_01`
- ...
- `doc_08_chunk_01`

### Embedding

`embeddings.py` uses the local Sentence Transformers model: `all-MiniLM-L6-v2`. The eight document chunks are converted into embedding vectors locally. No external embedding API or API key is required.

### Vector Storage

The embeddings are stored in a persistent ChromaDB collection named `zepto_policies`. ChromaDB uses cosine similarity for retrieval. The collection contains the document text, embeddings, chunk IDs, and source metadata.

### Retrieval

For a policy-related question, the LangGraph node `retrieve_and_answer` calls `retrieve_documents()` from `embeddings.py`. The query is embedded using `all-MiniLM-L6-v2`, and the top 3 most similar chunks are retrieved from ChromaDB. Retrieval always happens in both mock mode and real-LLM mode.

### Generation

Generation happens after intent classification and retrieval.

**For policy questions:**
```text
classify_intent
       │
       ▼
retrieve_and_answer
       │
       ▼
ChromaDB top-3 results
       │
       ▼
answer generation
```

**For general questions:**
```text
classify_intent
       │
       ▼
direct_answer
```

The optional real-LLM generation uses the structured prompt defined in `prompts.py`. The prompt follows:
- Role
- Context
- Task
- Format
- Length

And includes:
- An explicit negative constraint
- A few-shot example

The negative constraint prevents the model from using information that is not present in the retrieved context.

---

## 3. LangGraph

The application uses a LangGraph `StateGraph`. The state contains:
- `query`
- `intent`
- `retrieved_chunks`
- `answer`
- `sources`
- `confidence`

The graph contains three required nodes:
- `classify_intent`
- `retrieve_and_answer`
- `direct_answer`

The graph execution flow:

```text
START
  │
  ▼
classify_intent
  │
  ├───────────────────────┐
  ▼                       ▼
policy_question     general_question
  │                       │
  ▼                       ▼
retrieve_and_answer  direct_answer
  │                       │
  └───────────────────────┤
                          ▼
                         END
```

---

## 4. Intent Classification

Intent classification supports two modes.

### Mock Mode (Default)

The query is converted to lowercase and checked for these policy keywords:
- `delivery`
- `return`
- `refund`
- `membership`
- `tracking`
- `cancel`
- `gift card`
- `support hours`

If any keyword occurs, the query is classified as `policy_question`. Otherwise, it is classified as `general_question`. No LLM call is made.

---

## 5. MOCK_LLM

The entire module is designed so that the graded baseline does not require an external LLM.

The default behavior is:
```env
MOCK_LLM=1
```
or leaving the variable unset in `.env`.

In mock mode:
- Intent classification uses the keyword heuristic.
- ChromaDB retrieval runs normally.
- Policy answers use deterministic canned generation.
- General questions use a fixed canned response.
- Pydantic validation is performed locally.
- No external LLM API is called.

---

## 6. Mock Policy Response

For a policy question, the application retrieves the top 3 chunks. The answer is generated from the most similar chunk using:

> `"Based on the retrieved context: <top chunk excerpt>"`

The response contains the IDs of the retrieved chunks, and confidence is deterministically set to `1.0`.

---

## 7. Mock General Response

For a general question, the fixed response is:

> `"I can only answer questions about Zepto policies right now."`

Response format:
```json
{
  "sources": [],
  "confidence": 1.0
}
```

---

## 8. Optional Real LLM Mode

Set `MOCK_LLM=0` and provide `GROQ_API_KEY=<your-api-key>` in `.env`.

The optional implementation uses Groq through `langchain-groq`. The real LLM is used for:
- Intent classification
- Policy answer generation
- General question generation

Retrieval still uses the local Sentence Transformers model and ChromaDB. The application never requires an external LLM for embeddings or retrieval.

---

## 9. Structured Output

The final response is validated using the Pydantic `AskResponse` model.

Response schema:
```json
{
  "answer": "string",
  "sources": ["chunk_id"],
  "confidence": 0.0
}
```

- `confidence` must be between `0.0` and `1.0`.
- For policy questions, `sources` contains the retrieved chunk IDs.
- For general questions, `sources` is empty.
- In real-LLM mode, invalid LLM output is retried with corrective instructions up to two additional times.

---

## 10. FastAPI API Endpoint

### `POST /ask`

**Request:**
```json
{
  "query": "What is the refund policy?"
}
```

**Response:**
```json
{
  "answer": "Based on the retrieved context: Grocery and perishable items may be reported for a return within 24 hours of delivery if damaged, spoiled, or incorrect; non-perishable packaged items may be returned within 7 days...",
  "sources": [
    "doc_02_chunk_01",
    "doc_06_chunk_01",
    "doc_05_chunk_01"
  ],
  "confidence": 1.0
}
```

The exact ordering of the retrieved chunks is determined by ChromaDB cosine similarity.

---

## 11. General Question Example

**Request:**
```json
{
  "query": "What is machine learning?"
}
```

**Response:**
```json
{
  "answer": "I can only answer questions about Zepto policies right now.",
  "sources": [],
  "confidence": 1.0
}
```

This query is routed to:
```text
classify_intent
      │
      ▼
general_question
      │
      ▼
direct_answer
```
No retrieval is performed.

---

## 12. Running Locally

From the `SupportAssistant` directory:

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   # or
   uvicorn main:app --reload --port 7860
   ```

3. Access endpoints:
   - Base URL: `http://localhost:7860`
   - Interactive Swagger UI: `http://localhost:7860/docs`

---

## 13. Testing from PowerShell

**Policy question:**
```powershell
Invoke-RestMethod `
  -Uri "http://localhost:7860/ask" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"query":"What is the refund policy?"}'
```

**General question:**
```powershell
Invoke-RestMethod `
  -Uri "http://localhost:7860/ask" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"query":"What is machine learning?"}'
```

---

## 14. Docker

Build the container image:
```bash
docker build -t zepto-support-assistant .
```

Run the container:
```bash
docker run -p 7860:7860 zepto-support-assistant
```

Access the application:
- Base URL: `http://localhost:7860`
- Swagger UI: `http://localhost:7860/docs`

The Docker container uses `MOCK_LLM=1` by default, so no LLM API key is required.

---

## 15. Docker Runtime Flow

```text
Docker Container
      │
      ▼
FastAPI startup
      │
      ▼
index_documents()
      │
      ├── Load policy documents
      │
      ├── Generate local embeddings
      │
      └── Store embeddings in ChromaDB
      │
      ▼
FastAPI ready
      │
      ▼
POST /ask
```

---

## 16. Module File Structure

```text
SupportAssistant/
│
├── docs/
│   ├── doc_01.txt
│   ├── doc_02.txt
│   ├── doc_03.txt
│   ├── doc_04.txt
│   ├── doc_05.txt
│   ├── doc_06.txt
│   ├── doc_07.txt
│   └── doc_08.txt
│
├── config.py
├── schemas.py
├── ingest.py
├── embeddings.py
├── prompts.py
├── graph.py
├── main.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── README.md
```

---

## 17. End-to-End Data Flow

```text
8 Zepto Policy Documents
          │
          ▼
       ingest.py
          │
          ▼
    Document Chunks
          │
          ▼
    embeddings.py
          │
          ▼
all-MiniLM-L6-v2
          │
          ▼
       ChromaDB
          │
          │
          │ User Query
          ▼
    classify_intent
          │
     ┌────┴─────┐
     │          │
     ▼          ▼
  Policy      General
  Question    Question
     │          │
     ▼          ▼
 Retrieval   Direct Answer
     │          │
     └────┬─────┘
          ▼
    Pydantic Model
          │
          ▼
      FastAPI
          │
          ▼
       JSON API
```

---

## 18. Mock vs Real LLM Comparison

| Component | `MOCK_LLM=1` | `MOCK_LLM=0` |
| :--- | :--- | :--- |
| **Document Ingestion** | Local | Local |
| **Embeddings** | Local (`all-MiniLM-L6-v2`) | Local (`all-MiniLM-L6-v2`) |
| **ChromaDB** | Local | Local |
| **Retrieval** | ChromaDB | ChromaDB |
| **Intent Classification** | Keyword heuristic | LLM (Groq) |
| **Policy Generation** | Deterministic mock | LLM (Groq) |
| **General Answer** | Fixed response | LLM (Groq) |
| **Pydantic Validation** | Yes | Yes |
| **External LLM API** | No | Yes |

*Note: The retrieval stage does not depend on `MOCK_LLM`. Only the generation/classification steps change between the two modes.*

---

## 19. Graded Baseline

The required baseline is `MOCK_LLM=1` or leaving `MOCK_LLM` unset. This path requires:

- No LLM API key
- No external LLM service
- No network access to an LLM provider
- Local Sentence Transformers embeddings
- Local ChromaDB
- LangGraph orchestration
- FastAPI REST service
- Docker containerization
