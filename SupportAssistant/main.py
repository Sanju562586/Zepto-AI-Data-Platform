import uvicorn
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from config import API_HOST, API_PORT
from embeddings import index_documents
from graph import ask_question
from schemas import AskRequest, AskResponse

app = FastAPI(
    title="Zepto Support Assistant",
    description="RAG-based Zepto policy support assistant.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    """
    Load the Zepto policy documents, generate embeddings,
    and store them in ChromaDB when the application starts.
    """

    index_documents()


@app.get("/")
def root():
    return {
        "message": "Zepto Support Assistant is running."
    }


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.post(
    "/ask",
    response_model=AskResponse,
)
def ask(request: AskRequest):
    """
    Ask the Zepto Support Assistant a question.
    """

    try:
        return ask_question(request.query)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


if __name__ == "__main__":
    uvicorn.run("main:app", host=API_HOST, port=API_PORT, reload=True)