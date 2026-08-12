from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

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


@app.get("/")
def root():
    return {
        "message": "Zepto Support Assistant is running."
    }


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    try:
        response = ask_question(request.query)
        return response

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )