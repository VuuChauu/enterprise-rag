# Enterprise Knowledge Assistant

A multilingual Retrieval-Augmented Generation (RAG) system designed
to provide reliable, context-aware answers based on organizational
documents, with source citations and controlled refusal when
insufficient information is available.

The demonstration dataset consists of synthetic Vietnamese university
documents covering academic regulations, tuition fees, scholarships,
and student services.

## Overview

Organizations often store important information across multiple
documents, making it difficult for users to find accurate answers
efficiently.

Enterprise Knowledge Assistant combines semantic search, lexical search,
reranking, and local Large Language Model inference to build a
document-grounded question-answering system.

## Key Features

- PDF document processing and recursive text chunking.
- Multilingual semantic search using Sentence Transformers.
- Vector storage and similarity search using Qdrant.
- Lexical retrieval using BM25.
- Hybrid retrieval with Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking for improved retrieval relevance.
- Local LLM inference using Qwen3 through Ollama.
- Context-aware answer generation with source citations.
- Structured response validation and insufficient-evidence refusal.
- REST API built with FastAPI.
- Interactive chatbot interface built with Streamlit.
- Retrieval and end-to-end evaluation.
- Automated unit tests and smoke tests.
- Docker-based deployment.
- Request logging and latency monitoring.
- Continuous Integration workflow using GitHub Actions.

## System Architecture

```mermaid
flowchart TD
    PDF[PDF Documents] --> PROCESS[Document Processing]
    PROCESS --> CHUNKS[Text Chunks]

    CHUNKS --> EMBEDDING[Embedding Model]
    EMBEDDING --> QDRANT[(Qdrant)]
    CHUNKS --> BM25[BM25 Index]

    USER[User] --> UI[Streamlit]
    UI --> API[FastAPI]
    API --> RETRIEVAL[Hybrid Retrieval]

    QDRANT --> RETRIEVAL
    BM25 --> RETRIEVAL

    RETRIEVAL --> RERANKER[Cross-Encoder Reranker]
    RERANKER --> PROMPT[Prompt Builder]
    PROMPT --> LLM[Qwen3 via Ollama]
    LLM --> VALIDATION[Response Validation]
    VALIDATION --> API

    API --> MONITORING[Logging and Monitoring]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Document Processing | PyPDF |
| Text Chunking | Recursive Chunking |
| Embedding Model | intfloat/multilingual-e5-small |
| Embedding Dimensions | 384 |
| Vector Database | Qdrant |
| Lexical Retrieval | BM25 |
| Hybrid Retrieval | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| Reranker Model | cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 |
| Large Language Model | Qwen3 4B |
| LLM Runtime | Ollama |
| Backend | FastAPI |
| Frontend | Streamlit |
| Testing | unittest, HTTPX |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |
| Monitoring | Python Logging, API Metrics |

## Project Structure

```text
enterprise-rag/
├── .github/
│   └── workflows/
│       └── ci.yml
├── api/
│   ├── main.py
│   ├── schemas.py
│   └── monitoring.py
├── src/
│   ├── document_loader.py
│   ├── text_splitter.py
│   ├── embedding.py
│   ├── vector_store.py
│   ├── bm25_search.py
│   ├── hybrid_search.py
│   ├── reranker.py
│   ├── prompt_builder.py
│   ├── llm.py
│   └── rag_pipeline.py
├── frontend/
├── data/
│   ├── raw/
│   ├── processed/
│   └── qdrant/
├── sample_data/
├── evaluation/
├── scripts/
│   ├── check_project.py
│   ├── start_api.py
│   └── smoke_test.py
├── tests/
│   └── test_deployment.py
├── main.py
├── build_index.py
├── chat.py
├── evaluate_retrieval.py
├── evaluate_advanced.py
├── evaluate_rag.py
├── score_rag.py
├── streamlit_app.py
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

The application supports two execution methods.

- Docker-based deployment for running the complete application.
- Local Python execution for development and debugging.

All commands below should be executed from the project root.

## Option 1 — Docker Deployment (Recommended)

### Prerequisites

Install the following software.

- [Git](https://git-scm.com/downloads)
- [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/)

For Windows, configure Docker Desktop to run Linux containers.

Python and a separate Ollama installation are optional when running
the application entirely through Docker.

Verify the Docker installation.

```powershell
docker --version
docker compose version
docker version
```

### Step 1 — Clone the Repository

Clone this repository using its GitHub URL and enter the project directory.

```powershell
git clone "YOUR_REPOSITORY_URL" enterprise-rag
Set-Location enterprise-rag
```

Replace `YOUR_REPOSITORY_URL` with the actual repository URL.

### Step 2 — Prepare Documents

Create the raw document directory and copy the synthetic sample PDFs.

```powershell
New-Item -ItemType Directory -Path data/raw -Force

Copy-Item sample_data/*.pdf data/raw/
```

The sample dataset contains the following documents.

| Document | Description |
|---|---|
| quy_che_dao_tao.pdf | Academic regulations |
| hoc_bong.pdf | Scholarship policies |
| hoc_phi.pdf | Tuition policies |
| quy_che_sinh_vien.pdf | Student regulations and services |

Custom text-based PDF documents can also be placed in `data/raw/`.

### Step 3 — Validate Configuration

```powershell
docker compose config --quiet
```

### Step 4 — Build and Start Services

```powershell
docker compose up -d --build
```

During the initial startup, the system automatically performs the
following operations.

1. Builds the backend and frontend Docker images.
2. Starts the Ollama service.
3. Downloads Qwen3 4B if the model is unavailable.
4. Processes PDF documents.
5. Generates document embeddings.
6. Builds the Qdrant vector index.
7. Initializes the RAG pipeline.
8. Starts FastAPI and Streamlit.

The first startup may take several minutes depending on network
bandwidth, available memory, CPU performance, and model downloads.

### Step 5 — Check Service Status

```powershell
docker compose ps -a
```

Expected service status:

| Service | Expected Status |
|---|---|
| ollama | Healthy |
| model-init | Exited (0) |
| api | Healthy |
| frontend | Healthy |

The `model-init` service is a one-time initialization job.
An exit code of zero indicates successful completion.

### Step 6 — Access the Application

| Service | URL |
|---|---|
| Chat Interface | http://127.0.0.1:8501 |
| API Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |
| Document Information | http://127.0.0.1:8000/documents |
| Monitoring Metrics | http://127.0.0.1:8000/metrics |

Try the following Vietnamese question in the chat interface.

> Sinh viên được đăng ký tối đa bao nhiêu tín chỉ một kỳ?

The assistant generates an answer using relevant document evidence
and returns source citations.

## Service Communication

Docker Compose provides an internal network for communication
between services.

| Connection | Address |
|---|---|
| Browser to Streamlit | http://127.0.0.1:8501 |
| Browser to FastAPI | http://127.0.0.1:8000 |
| Streamlit to FastAPI | http://api:8000 |
| FastAPI to Ollama | http://ollama:11434 |

Ollama is accessed internally by the backend container.
Its port is not published directly to the host machine.

## Configuration

The system uses environment variables to support both local
development and Docker deployment.

| Variable | Local Default | Docker Value |
|---|---|---|
| RAG_OLLAMA_URL | http://localhost:11434 | http://ollama:11434 |
| RAG_API_URL | http://127.0.0.1:8000 | http://api:8000 |
| HF_HOME | Library default | /models/huggingface |

The Docker environment variables are defined in `compose.yaml`.

The default LLM is `qwen3:4b`. If the model is changed, its name must
be consistent between `src/llm.py` and the model initialization
command in `compose.yaml`.

### Retrieval Configuration

| Parameter | Value |
|---|---:|
| Retrieval Mode | rerank |
| Top K | 5 |
| Candidate K | 15 |
| RRF Constant | 60 |
| Embedding Dimension | 384 |

Retrieval settings can be configured in the RAG pipeline and API
initialization code.

## Daily Operations

Start existing containers.

```powershell
docker compose up -d
```

Rebuild the application after modifying source code.

```powershell
docker compose up -d --build
```

View service status.

```powershell
docker compose ps -a
```

View backend logs.

```powershell
docker compose logs -f api
```

View Ollama logs.

```powershell
docker compose logs -f ollama
```

Check container resource usage.

```powershell
docker stats --no-stream
```

Stop the application.

```powershell
docker compose down
```

Docker volumes preserve downloaded models, embedding model caches,
and the vector index between application restarts.

## Updating Documents

Add or modify PDF documents in `data/raw/`, then restart the API.

```powershell
docker compose restart api
```

The startup script calculates a SHA-256 fingerprint of document
contents and relevant processing code.

If the fingerprint changes, the vector index is rebuilt before
FastAPI starts. Otherwise, the existing index is reused.

After changing source code, rebuild the Docker images using
`docker compose up -d --build`.

## Option 2 — Local Python Development

Local execution is useful for debugging individual modules,
running evaluation experiments, and developing new features.

### Prerequisites

- [Python](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads)
- [Ollama](https://ollama.com/download)

Python 3.11 is recommended for consistency with the Docker image.

### Step 1 — Create a Virtual Environment

```powershell
py -3.11 -m venv .venv
```

If a compatible virtual environment already exists, reuse it.

Activate the environment.

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, enable it for the current
terminal session.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### Step 2 — Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 3 — Configure Ollama

Start the Ollama application.

Download the required model.

```powershell
ollama pull qwen3:4b
```

Verify that the model is available.

```powershell
ollama list
```

If the Ollama server is not running, start it in a separate terminal.

```powershell
ollama serve
```

### Step 4 — Process and Index Documents

Place PDF documents in `data/raw/`.

```powershell
python main.py
python build_index.py
```

Stop any process using the local Qdrant directory before rebuilding
the index.

### Step 5 — Run the Command-Line Chatbot

```powershell
python chat.py --mode rerank
```

Supported retrieval modes:

- dense
- bm25
- hybrid
- rerank

### Step 6 — Start FastAPI

Open a terminal and activate the virtual environment.

```powershell
.\.venv\Scripts\Activate.ps1

python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --workers 1
```

The application uses a single API worker because Qdrant runs in
embedded local mode.

### Step 7 — Start Streamlit

Open another terminal and activate the virtual environment.

```powershell
.\.venv\Scripts\Activate.ps1

python -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=8501
```

Open http://127.0.0.1:8501 in a web browser.

Stop the Docker services before running the local API and frontend
on the same ports.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API and pipeline status |
| GET | /documents | Retrieve document information |
| POST | /chat | Submit a question to the RAG pipeline |
| GET | /metrics | Retrieve operational metrics |
| GET | /docs | Interactive Swagger API documentation |

### Example API Request

```powershell
$body = @{
    question = "Một tín chỉ có giá bao nhiêu tiền?"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/chat" `
    -Method Post `
    -ContentType "application/json; charset=utf-8" `
    -Body $body
```

The response includes the generated answer, answerability status,
source citations, retrieval mode, retrieval latency, and
end-to-end latency.

## Retrieval Evaluation

The retrieval system was evaluated using 16 answerable questions
from the synthetic Vietnamese university dataset.

Experimental configuration:

- Recursive chunking.
- Top K = 5.
- Candidate K = 15.

### Benchmark Results

| Method | Hit@1 | Hit@5 | MRR | Mean Retrieval Latency |
|---|---:|---:|---:|---:|
| Dense | 81.25% | 93.75% | 0.8750 | 16.48 ms |
| BM25 | 68.75% | 93.75% | 0.79375 | 0.29 ms |
| Hybrid | 68.75% | 100.00% | 0.8333 | 16.58 ms |
| Rerank | 100.00% | 100.00% | 1.0000 | 463.52 ms |

These results were obtained from the local recursive-chunking
retrieval benchmark before Docker deployment.

Cross-encoder reranking improved the ranking of relevant documents
at the cost of additional retrieval latency.

The evaluation dataset is small and synthetic. Retrieval accuracy
does not establish complete answer correctness or production-level
performance.

## End-to-End RAG Evaluation

The evaluation dataset contains 19 questions.

- 16 answerable questions.
- 3 out-of-scope questions.

The evaluation pipeline supports retrieval evidence checks,
citation evidence checks, refusal evaluation, and latency measurement.

Answer correctness, faithfulness, answer relevance, and citation
support require additional human evaluation.

## Testing

The project includes automated tests without requiring the LLM
to be running.

For testing commands, activate a Python virtual environment
with the required dependencies installed.

### Project Validation

```powershell
python -m scripts.check_project
```

### Unit Testing

```powershell
python -m unittest discover -s tests -v
```

The unit tests cover:

- Request validation.
- Empty question handling.
- Data fingerprint generation.
- Document change detection.
- Missing document handling.
- Index preparation failures.
- HTTP error monitoring.
- Latency measurement.

Verified local result:

```text
Ran 10 tests
OK
```

### Smoke Testing

Start the Docker services before running the smoke test.

```powershell
python -m scripts.smoke_test
```

For the provided synthetic dataset, run the complete sample
and regression tests.

```powershell
python -m scripts.smoke_test --sample --q16
```

Verified integration result:

```text
[OK] API health
[OK] Documents
[OK] Frontend health
[OK] Request validation
[OK] Q09: Correct tuition and citation
[OK] Q19: Correct refusal
[OK] Q16: Expected terms and citation
[OK] Monitoring

ALL SMOKE TESTS PASSED
```

The Q16 regression check detects a previously observed scholarship
answer error. Automated keyword checks are supplemented by manual
review of the answer and its cited evidence.

## Monitoring

Operational metrics are available at `/metrics`.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/metrics
```

| Metric | Description |
|---|---|
| chat_requests | Total chat requests |
| chat_2xx | Successful HTTP responses |
| chat_4xx | Client-side HTTP errors |
| chat_5xx | Server-side HTTP errors |
| mean_ms | Mean successful request latency |
| p95_ms | 95th percentile successful request latency |
| recent_success_count | Number of successful latency samples |

Example results from the successful Docker smoke test:

| Metric | Observed Value |
|---|---:|
| Total Requests | 4 |
| Successful Responses | 3 |
| Client Errors | 1 |
| Server Errors | 0 |
| Mean Latency | 32,344.96 ms |
| P95 Latency | 55,206.64 ms |

The client error was an intentional HTTP 422 validation test.

Latency values were measured using CPU-based inference with
three successful requests. They are smoke-test observations;
a larger benchmark is required to characterize performance.

Monitoring statistics are stored in memory and reset when
the API restarts.

## Continuous Integration

The GitHub Actions workflow is defined in
`.github/workflows/ci.yml`.

It includes:

1. Project structure validation.
2. Python syntax checking.
3. Docker Compose configuration validation.
4. Automated unit testing.

Live LLM integration tests are executed separately using the
Docker smoke-test commands.

## Troubleshooting

| Issue | Solution |
|---|---|
| Connection refused on port 8000 | Check API container status and logs. |
| Model not found | Verify that `qwen3:4b` exists inside the Ollama container. |
| Port already in use | Stop existing local API or frontend processes. |
| API unhealthy | Review startup, indexing, and model initialization logs. |
| Slow inference | Inspect CPU and memory usage, and compare cold and warm requests. |
| Qdrant storage lock | Ensure that only one API worker accesses the local store. |
| PDF changes are not reflected | Restart the API to trigger index validation. |
| Missing environment variables | Review `compose.yaml` and local client defaults. |

Check available Ollama models inside Docker.

```powershell
docker compose exec ollama ollama list
```

Download the required model if it is missing.

```powershell
docker compose exec ollama ollama pull qwen3:4b
```

Inspect backend errors.

```powershell
docker compose logs --tail 100 api ollama
```

## Security and Data Privacy

- The demonstration documents contain synthetic data.
- Private source documents and generated vector indexes are
  excluded from version control.
- API and frontend ports are bound to localhost in Docker.
- Local LLM inference reduces the need to send document contents
  to external LLM services.
- Authentication, authorization, and HTTPS are required before
  exposing the application publicly.

## Current Limitations

- The evaluation dataset is relatively small.
- CPU-based LLM inference may introduce significant latency.
- Scanned PDFs require OCR support.
- Qdrant currently operates in embedded local mode.
- Monitoring metrics are stored in memory.
- The application is intended for local demonstration and
  development environments.

## Project Status

Implemented and verified as a local Docker-based RAG application.

## Author

Developed as an AI Engineering portfolio project focused on
Retrieval-Augmented Generation, AI system evaluation,
backend development, and application deployment.