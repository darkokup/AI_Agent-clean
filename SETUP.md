# Setup and Installation Guide

This guide provides comprehensive, step-by-step instructions for setting up and running the AI Agent application locally and in a containerized environment.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Ollama Installation](#ollama-installation)
3. [Docker Setup](#docker-setup)
4. [Local Development Setup](#local-development-setup)
5. [ChromaDB Configuration](#chromadb-configuration)
6. [Environment Variables](#environment-variables)
7. [Ingesting Documents](#ingesting-documents)
8. [Running the Application](#running-the-application)
9. [Troubleshooting](#troubleshooting)
10. [Security Notes](#security-notes)

---

## Prerequisites

### Supported Operating Systems
- **Linux** (Ubuntu 20.04+, Debian 11+, etc.)
- **macOS** (10.15+)
- **Windows** (10/11 with WSL2 recommended for Docker)

### Required Software

#### Python
- **Version**: Python 3.10 or 3.11
- **Check version**: `python --version` or `python3 --version`
- **Install**: Download from [python.org](https://www.python.org/downloads/)

#### Docker & Docker Compose (for containerized setup)
- **Docker**: Version 20.10+
- **Docker Compose**: Version 2.0+
- **Check versions**:
  ```bash
  docker --version
  docker-compose --version
  ```
- **Install**:
  - **Linux**: Follow [Docker installation guide](https://docs.docker.com/engine/install/)
  - **macOS**: Install [Docker Desktop](https://www.docker.com/products/docker-desktop/)
  - **Windows**: Install [Docker Desktop with WSL2](https://docs.docker.com/desktop/windows/wsl/)

#### Git (optional but recommended)
```bash
git --version
```

---

## Ollama Installation

Ollama is required for LLM inference. It must be running before starting the AI Agent application.

### Installing Ollama

#### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

#### macOS
```bash
brew install ollama
# Or download from https://ollama.ai/download
```

#### Windows
Download and install from [ollama.ai/download](https://ollama.ai/download)

### Starting Ollama

#### As a Service (Linux/macOS)
```bash
# Start Ollama service
ollama serve
```

#### As Desktop App (macOS/Windows)
Launch the Ollama application from your Applications folder or Start menu.

### Pulling Models

Pull the required model (llama2 by default):

```bash
# Pull llama2 model (default)
ollama pull llama2

# Or pull a specific model
ollama pull mistral
ollama pull llama2:13b
```

### Verifying Ollama Installation

```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Should return JSON with available models
```

### Ollama Configuration

Default Ollama settings:
- **Host**: localhost
- **Port**: 11434
- **URL**: http://localhost:11434

To customize:
```bash
# Set custom host/port (Linux/macOS)
export OLLAMA_HOST=0.0.0.0:11434
ollama serve

# Windows (PowerShell)
$env:OLLAMA_HOST="0.0.0.0:11434"
ollama serve
```

---

## Docker Setup

### Docker Installation

#### Linux (Ubuntu/Debian)
```bash
# Update packages
sudo apt-get update

# Install Docker
sudo apt-get install -y docker.io docker-compose

# Add user to docker group (logout/login required)
sudo usermod -aG docker $USER
```

#### macOS
1. Download [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop/)
2. Install and launch Docker Desktop
3. Wait for Docker to start (whale icon in menu bar)

#### Windows
1. Install [WSL2](https://docs.microsoft.com/en-us/windows/wsl/install)
2. Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
3. Install and enable WSL2 integration
4. Launch Docker Desktop

### Verifying Docker Installation

```bash
# Check Docker
docker run hello-world

# Check Docker Compose
docker-compose --version
```

---

## Local Development Setup

For local development without Docker:

### 1. Clone Repository

```bash
git clone <repository-url>
cd AI_Agent
```

### 2. Create Virtual Environment

#### Linux/macOS
```bash
python3 -m venv venv
source venv/bin/activate
```

#### Windows (Command Prompt)
```cmd
python -m venv venv
venv\Scripts\activate
```

#### Windows (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- FastAPI & Uvicorn (backend)
- Flask (frontend)
- LangChain & LangGraph (agent orchestration)
- ChromaDB (vector database)
- sentence-transformers (embeddings)
- httpx, requests (HTTP clients)
- pytest (testing)
- And other dependencies

### 4. System Packages (if needed)

#### For ChromaDB (Linux)
```bash
# Ubuntu/Debian
sudo apt-get install -y build-essential python3-dev

# CentOS/RHEL
sudo yum install -y gcc gcc-c++ python3-devel
```

#### For PDF Support
Already included in requirements.txt (pypdf)

---

## ChromaDB Configuration

### Local Persistence

ChromaDB stores vectors in a local directory:

```bash
# Default location
./data/chroma

# Create directory
mkdir -p data/chroma
```

### Configuration Options

Set in `.env` file:
```env
CHROMA_DIR=./data/chroma
CHROMA_COLLECTION=ai_agent_docs
```

### Database Initialization

ChromaDB initializes automatically on first use. No manual setup required.

### Clearing/Rebuilding Index

```bash
# Linux/macOS
./scripts/rebuild_index.sh

# Windows
# Manually delete data\chroma directory
rmdir /s data\chroma
```

---

## Environment Variables

### 1. Copy Example Environment File

```bash
cp .env.example .env
```

### 2. Configure Variables

Edit `.env` file with your settings:

```env
# Ollama Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# ChromaDB Configuration
CHROMA_DIR=./data/chroma
CHROMA_COLLECTION=ai_agent_docs

# Embedding Configuration
EMBEDDING_PROVIDER=sentence-transformers/all-MiniLM-L6-v2

# FastAPI Configuration
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000

# Flask Configuration
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=False

# Streaming Configuration
STREAMING_CHUNK_SIZE=64

# RAG Configuration
RAG_K=4                  # Number of documents to retrieve
CHUNK_SIZE=500           # Document chunk size in tokens
CHUNK_OVERLAP=100        # Overlap between chunks

# Security
DEMO_TOOL_TOKEN=your_secure_token_here

# Logging
LOG_LEVEL=INFO
```

### Variable Descriptions

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_URL` | Ollama API endpoint | http://localhost:11434 |
| `OLLAMA_MODEL` | Model name for inference | llama2 |
| `CHROMA_DIR` | ChromaDB storage directory | ./data/chroma |
| `EMBEDDING_PROVIDER` | Embedding model | sentence-transformers/all-MiniLM-L6-v2 |
| `RAG_K` | Documents to retrieve | 4 |
| `CHUNK_SIZE` | Text chunk size | 500 |
| `CHUNK_OVERLAP` | Chunk overlap | 100 |
| `DEMO_TOOL_TOKEN` | Tool authentication token | my_demo_token_change_in_production |

---

## Ingesting Documents

### Supported File Formats
- `.txt` - Plain text files
- `.md` - Markdown files
- `.pdf` - PDF documents

### Ingesting Sample Documents

```bash
# Ingest provided sample documents
python scripts/ingest_docs.py data/sample_docs/

# Ingest with recursive directory traversal
python scripts/ingest_docs.py data/sample_docs/ --recursive

# Custom chunk settings
python scripts/ingest_docs.py data/sample_docs/ --chunk-size 300 --chunk-overlap 50
```

### Ingesting Custom Documents

```bash
# Single file
python scripts/ingest_docs.py /path/to/document.txt

# Directory of files
python scripts/ingest_docs.py /path/to/documents/

# With custom collection
python scripts/ingest_docs.py /path/to/documents/ --collection my_collection
```

### Verifying Ingestion

Check document count via API:
```bash
curl http://localhost:8000/api/status
```

Look for `chroma.document_count` in the response.

---

## Running the Application

### Option 1: Docker Compose (Recommended)

#### Start All Services

```bash
# Linux/macOS
./scripts/start.sh

# Windows
scripts\start.bat

# Or manually
docker-compose up -d
```

#### Pull Ollama Model (First Time)

```bash
docker exec -it ai-agent-ollama ollama pull llama2
```

#### Ingest Documents

```bash
# From host machine
python scripts/ingest_docs.py data/sample_docs/
```

#### Access Services

- **Frontend**: http://localhost:5000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Ollama**: http://localhost:11434

#### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f fastapi
```

#### Stop Services

```bash
docker-compose down

# Remove volumes too
docker-compose down -v
```

### Option 2: Local Development

#### Terminal 1: Start Ollama

```bash
ollama serve
```

#### Terminal 2: Start FastAPI Backend

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Start backend
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### Terminal 3: Start Flask Frontend

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Start frontend
python -m flask --app app.frontend.app run --host 0.0.0.0 --port 5000
```

#### Access Application

- **Frontend**: http://localhost:5000
- **API**: http://localhost:8000/docs

---

## Troubleshooting

### Ollama Issues

#### Ollama Not Reachable
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
killall ollama
ollama serve
```

#### Model Not Found
```bash
# Pull the model
ollama pull llama2

# List available models
ollama list
```

### ChromaDB Issues

#### ChromaDB Initialization Errors
```bash
# Clear and rebuild index
rm -rf data/chroma
python scripts/ingest_docs.py data/sample_docs/
```

#### Import Error: sqlite3
```bash
# Linux - Install SQLite development files
sudo apt-get install libsqlite3-dev

# Reinstall Python with SQLite support
```

### Docker Issues

#### Port Already in Use
```bash
# Find process using port
# Linux/macOS
lsof -i :8000

# Windows
netstat -ano | findstr :8000

# Change ports in docker-compose.yml or .env
```

#### Docker Permission Denied (Linux)
```bash
# Add user to docker group
sudo usermod -aG docker $USER
# Logout and login again
```

### Python Import Errors

```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Verify installation
pip list
```

### Missing Embeddings Model

First run downloads the embedding model (all-MiniLM-L6-v2). This may take a few minutes.

```bash
# Manually download in Python
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

---

## Security Notes

### Demo vs Production

This application includes demo security settings. **DO NOT use in production without proper security measures.**

### Tool Authentication

Tools require authentication via `X-Tool-Token` header:

```bash
# Set secure token in .env
DEMO_TOOL_TOKEN=your_very_secure_random_token_here

# Use in API calls
curl -X POST http://localhost:8000/api/tools/calculator \
  -H "X-Tool-Token: your_very_secure_random_token_here" \
  -H "Content-Type: application/json" \
  -d '{"parameters": {"expression": "2+2"}}'
```

### Production Recommendations

1. **Use HTTPS** with proper SSL certificates
2. **Implement authentication** for API endpoints (OAuth2, JWT)
3. **Rate limiting** to prevent abuse
4. **Input validation** and sanitization
5. **Firewall rules** to restrict access
6. **Environment variable protection** (use secrets management)
7. **Regular security updates** for dependencies

---

## Cleanup / Reset

### Clear ChromaDB Index

```bash
# Linux/macOS
./scripts/rebuild_index.sh

# Windows
rmdir /s /q data\chroma
mkdir data\chroma
```

### Reset Docker Environment

```bash
# Stop and remove containers, networks, volumes
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean rebuild
docker-compose up --build
```

### Reset Virtual Environment

```bash
# Deactivate
deactivate

# Remove venv
rm -rf venv  # Linux/macOS
rmdir /s venv  # Windows

# Recreate
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Next Steps

1. ✅ Complete installation and setup
2. ✅ Ingest sample documents
3. ✅ Start all services
4. ✅ Access frontend at http://localhost:5000
5. ✅ Try sample queries
6. ✅ Explore API docs at http://localhost:8000/docs
7. ✅ Run tests: `./scripts/run_tests.sh`
8. ✅ Add custom documents to `data/` and ingest
9. ✅ Customize configuration in `.env`
10. ✅ Extend with custom tools

---

For manual installation steps and advanced troubleshooting, see [MANUAL_STEPS.md](MANUAL_STEPS.md).
