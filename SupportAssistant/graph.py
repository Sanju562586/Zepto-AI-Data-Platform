import json
from typing import TypedDict
# pyrefly: ignore [missing-import]
from langgraph.graph import END, START, StateGraph

from config import (
    DEFAULT_CONFIDENCE, GENERAL_MOCK_RESPONSE,
    GROQ_API_KEY, GROQ_MODEL,
    MAX_LLM_RETRIES, MOCK_LLM, POLICY_KEYWORDS,
)

from embeddings import retrieve_documents
from prompts import build_direct_prompt, build_prompt
from schemas import AskResponse


class SupportState(TypedDict, total=False):
    query: str
    intent: str
    retrieved_chunks: list
    answer: str
    sources: list[str]
    confidence: float


def classify_intent(state: SupportState) -> SupportState:

    query = state["query"]
    query_lower = query.lower()

    if MOCK_LLM:
        intent = "general_question"

        for keyword in POLICY_KEYWORDS:
            if keyword in query_lower:
                intent = "policy_question"
                break

        return {"intent": intent}

    # pyrefly: ignore [missing-import]
    from langchain_groq import ChatGroq

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is required when MOCK_LLM=0.")

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY
    )

    prompt = f"""
        You are an intent classifier for a Zepto customer support assistant.

        Classify the user's question into exactly one of these categories:

        policy_question
        general_question

        Use policy_question when the question is about Zepto's delivery,
        returns, refunds, membership, tracking, cancellation, gift cards,
        or customer support policies.

        Use general_question for unrelated questions.

        Return only one label.

        User question:
        {query}"""

    response = llm.invoke(prompt)
    intent = response.content.strip().lower()

    if intent not in {"policy_question", "general_question"}:
        intent = "general_question"

    return {
        "intent": intent
    }


def retrieve_and_answer(state: SupportState) -> SupportState:

    query = state["query"]

    retrieved_chunks = retrieve_documents(query)

    if not retrieved_chunks:
        return {
            "retrieved_chunks": [],
            "answer": "No relevant Zepto policy information was found.",
            "sources": [],
            "confidence": 0.0,
        }


    if MOCK_LLM:
        top_chunk = retrieved_chunks[0]

        snippet = top_chunk["text"][:200].strip()

        answer = (
            f"Based on the retrieved context: {snippet}"
        )

        sources = [
            chunk["id"]
            for chunk in retrieved_chunks
        ]

        return {
            "retrieved_chunks": retrieved_chunks,
            "answer": answer,
            "sources": sources,
            "confidence": DEFAULT_CONFIDENCE,
        }


    answer_response = generate_with_llm(
        query=query,
        retrieved_chunks=retrieved_chunks,
    )

    return {
        "retrieved_chunks": retrieved_chunks,
        "answer": answer_response.answer,
        "sources": answer_response.sources,
        "confidence": answer_response.confidence,
    }


def direct_answer(state: SupportState) -> SupportState:

    query = state["query"]

    if MOCK_LLM:
        return {
            "answer": GENERAL_MOCK_RESPONSE,
            "sources": [],
            "confidence": DEFAULT_CONFIDENCE,
        }


    # pyrefly: ignore [missing-import]
    from langchain_groq import ChatGroq

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is required when MOCK_LLM is not in use."
        )

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY
    )

    prompt = build_direct_prompt(query)
    response = llm.invoke(prompt)

    parsed = parse_llm_response(response.content)
    return {
        "answer": parsed.answer,
        "sources": parsed.sources,
        "confidence": parsed.confidence,
    }


def generate_with_llm(query, retrieved_chunks):
    # pyrefly: ignore [missing-import]
    from langchain_groq import ChatGroq

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is required when MOCK_LLM=0.")

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0,
    )

    prompt = build_prompt(
        query=query,
        retrieved_chunks=retrieved_chunks,
    )

    last_error = None

    for attempt in range(MAX_LLM_RETRIES + 1):
        if attempt == 0:
            current_prompt = prompt
        else:
            current_prompt = f"""
                    {prompt}

                    Your previous response failed JSON/Pydantic validation.

                    Return ONLY a valid JSON object with exactly these fields:

                    {{
                        "answer": "string",
                        "sources": ["chunk_id"],
                        "confidence": 0.0
                    }}

                    Do not include Markdown.
                    Do not include ```json.
                    Make sure confidence is between 0 and 1.
                    """

        response = llm.invoke(current_prompt)

        try:
            return parse_llm_response(response.content)

        except Exception as error:
            last_error = error

    return AskResponse(
        answer=(
            "ERROR: The real LLM response could not be validated "
            f"after {MAX_LLM_RETRIES + 1} attempts. "
            f"Validation error: {last_error}"
        ),
        sources=[],
        confidence=0.0,
    )


def parse_llm_response(raw_response: str) -> AskResponse:

    content = raw_response.strip()

    if content.startswith("```json"):
        content = content[7:]

    if content.startswith("```"):
        content = content[3:]

    if content.endswith("```"):
        content = content[:-3]

    content = content.strip()

    data = json.loads(content)

    return AskResponse.model_validate(data)


def route_intent(state: SupportState) -> str:

    if state["intent"] == "policy_question":
        return "retrieve_and_answer"

    return "direct_answer"


def build_graph():

    graph = StateGraph(SupportState)

    graph.add_node(
        "classify_intent",
        classify_intent,
    )

    graph.add_node(
        "retrieve_and_answer",
        retrieve_and_answer,
    )

    graph.add_node(
        "direct_answer",
        direct_answer,
    )

    graph.add_edge(
        START,
        "classify_intent",
    )

    graph.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "retrieve_and_answer": "retrieve_and_answer",
            "direct_answer": "direct_answer",
        },
    )

    graph.add_edge(
        "retrieve_and_answer",
        END,
    )

    graph.add_edge(
        "direct_answer",
        END,
    )

    return graph.compile()


support_graph = build_graph()


def ask_question(query: str) -> AskResponse:

    result = support_graph.invoke(
        {
            "query": query
        }
    )

    return AskResponse(
        answer=result["answer"],
        sources=result.get("sources", []),
        confidence=result.get(
            "confidence",
            DEFAULT_CONFIDENCE,
        ),
    )


if __name__ == "__main__":
    print("Testing policy question:")
    print()

    policy_result = ask_question(
        "What is the refund policy?"
    )

    print(policy_result.model_dump_json(indent=2))
    
    print()
    print("-" * 60)
    print()

    print("Testing general question:")
    print()

    general_result = ask_question(
        "What is machine learning?"
    )

    print(general_result.model_dump_json(indent=2))