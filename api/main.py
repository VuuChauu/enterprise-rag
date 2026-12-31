import asyncio
import json
import logging

from pathlib import Path
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor

from api.monitoring import install_metrics
from fastapi import FastAPI, HTTPException, Request
from ollama import ResponseError
from httpx import TimeoutException

from api.schemas import (
    ChatRequest,
    ChatResponse,
    DocumentResponse
)

from src.rag_pipeline import RAGPipeline
from src.vector_store import COLLECTION_NAME


BASE_DIR = Path(__file__).resolve().parent.parent

CHUNKS_PATH = (
    BASE_DIR / "data" / "processed" / "chunks.json"
)

RETRIEVAL_MODE = "rerank"
TOP_K = 5
CANDIDATE_K = 15

logger = logging.getLogger(__name__)


def load_document_summary():

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "chunks.json not found. Run main.py first."
        )

    with CHUNKS_PATH.open(
        "r", encoding="utf-8"
    ) as file:
        chunks = json.load(file)

    if not chunks:
        raise ValueError("No processed chunks found")

    documents = {}

    for chunk in chunks:

        source = chunk["source"]

        if source not in documents:
            documents[source] = {
                "source": source,
                "pages": set(),
                "chunk_count": 0
            }

        documents[source]["pages"].add(
            chunk["page"]
        )

        documents[source]["chunk_count"] += 1

    results = []

    for document in documents.values():

        results.append({
            "source": document["source"],
            "pages": sorted(document["pages"]),
            "chunk_count": document["chunk_count"]
        })

    return len(chunks), results


def create_pipeline(expected_chunk_count):

    pipeline = RAGPipeline(
        top_k=TOP_K,
        mode=RETRIEVAL_MODE,
        candidate_k=CANDIDATE_K
    )

    try:

        client = pipeline.vector_store.client

        if not client.collection_exists(
            COLLECTION_NAME
        ):
            raise RuntimeError(
                "Collection not found. Run build_index.py."
            )

        actual_count = client.count(
            collection_name=COLLECTION_NAME,
            exact=True
        ).count

        if actual_count != expected_chunk_count:
            raise RuntimeError(
                "Vector index and chunks.json have "
                "different sizes. Rebuild the index."
            )

        return pipeline

    except Exception:
        pipeline.close()
        raise


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Starting Enterprise RAG API...")

    chunk_count, documents = load_document_summary()

    loop = asyncio.get_running_loop()

    with ThreadPoolExecutor(max_workers=1) as executor:

        pipeline = await loop.run_in_executor(
            executor,
            create_pipeline,
            chunk_count
        )

        app.state.pipeline = pipeline
        app.state.executor = executor
        app.state.documents = documents
        app.state.chunk_count = chunk_count

        print("RAG Pipeline initialized successfully.")

        try:
            yield
        finally:

            print("Closing RAG Pipeline...")

            await loop.run_in_executor(
                executor,
                pipeline.close
            )


app = FastAPI(
    title="Enterprise RAG API",
    description="Vietnamese document question answering",
    version="1.0.0",
    lifespan=lifespan
)
install_metrics(app)

@app.get("/")
async def root():

    return {
        "message": "Enterprise RAG API",
        "docs": "/docs"
    }


@app.get("/health")
async def health(request: Request):

    return {
        "status": "ok",
        "mode": RETRIEVAL_MODE,
        "top_k": TOP_K,
        "candidate_k": CANDIDATE_K,
        "total_chunks": request.app.state.chunk_count,
        "total_documents": len(
            request.app.state.documents
        )
    }


@app.get(
    "/documents",
    response_model=list[DocumentResponse]
)
async def get_documents(request: Request):

    return request.app.state.documents


@app.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(
    body: ChatRequest,
    request: Request
):

    pipeline = request.app.state.pipeline
    executor = request.app.state.executor

    loop = asyncio.get_running_loop()

    try:

        result = await loop.run_in_executor(
            executor,
            pipeline.ask,
            body.question
        )

        return {
            **result,
            "mode": RETRIEVAL_MODE
        }

    except TimeoutException as error:

        logger.exception("LLM request timed out")

        raise HTTPException(
            status_code=504,
            detail="LLM request timed out."
        ) from error

    except (ConnectionError, ResponseError) as error:

        logger.exception("LLM service unavailable")

        raise HTTPException(
            status_code=503,
            detail="LLM service is unavailable."
        ) from error

    except ValueError as error:

        logger.exception("Invalid pipeline response")

        raise HTTPException(
            status_code=502,
            detail="Invalid response from RAG pipeline."
        ) from error

    except Exception as error:

        logger.exception("Unexpected pipeline error")

        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        ) from error
