# AI Agent Application

A demonstration web application showcasing an AI Agent with RAG (Retrieval-Augmented Generation) capabilities, tool calling, and streaming responses. Built with FastAPI, Flask, Ollama, LangChain, and ChromaDB.

## 🌟 Features

- **RAG-Powered Responses**: Retrieves relevant documents from ChromaDB to augment LLM responses
- **Streaming Support**: Real-time streaming of responses using Server-Sent Events (SSE)
- **Tool Calling**: Extensible tool system with calculator and web search examples
- **Clean Architecture**: Modular design with clear separation of concerns
- **Docker Support**: Complete Docker Compose setup for easy deployment
- **Comprehensive Testing**: Unit and E2E tests with coverage reporting
- **Multiple Agent Frameworks**: Pluggable architecture supporting LangChain and LangGraph

## 🏗️ Architecture

```
┌─────────────┐
│   Flask     │  (Frontend - Port 5000)
│  Frontend   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   FastAPI   │  (Backend API - Port 8000)
│     API     │
└──────┬──────┘
       │
       ├─────▶ ┌──────────────┐
       │       │    Ollama    │  (LLM - Port 11434)
       │       └──────────────┘
       │
       ├─────▶ ┌──────────────┐
       │       │   ChromaDB   │  (Vector Store)
       │       └──────────────┘
       │
       └─────▶ ┌──────────────┐
               │    Tools     │  (Calculator, Search, etc.)
               └──────────────┘
```

## 📋 Prerequisites

See [SETUP.md](SETUP.md) for detailed installation instructions, or [MANUAL_STEPS.md](MANUAL_STEPS.md) for manual installation steps.

**Quick Prerequisites:**
- Python 3.10 or 3.11
- Docker and Docker Compose (for containerized setup)
- Ollama (for LLM inference)

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

1. **Clone and setup:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

2. **Start services:**
   ```bash
   # Linux/Mac
   ./scripts/start.sh
   
   # Windows
   scripts\start.bat
   ```

3. **Pull Ollama model:**
   ```bash
   docker exec -it ai-agent-ollama ollama pull llama2
   ```

4. **Ingest sample documents:**
   ```bash
   python scripts/ingest_docs.py data/sample_docs/
   ```

5. **Access the application:**
   - Frontend: http://localhost:5000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Local Development

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate  # Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install and start Ollama** (see [SETUP.md](SETUP.md))

4. **Set environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env as needed
   ```

5. **Ingest documents:**
   ```bash
   python scripts/ingest_docs.py data/sample_docs/
   ```

6. **Start backend:**
   ```bash
   uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Start frontend** (in another terminal):
   ```bash
   python -m flask --app app.frontend.app run --host 0.0.0.0 --port 5000
   ```

## 📚 Documentation

- **[SETUP.md](SETUP.md)** - Comprehensive setup and installation guide
- **[MANUAL_STEPS.md](MANUAL_STEPS.md)** - Manual installation steps and troubleshooting
- **API Documentation** - Available at http://localhost:8000/docs when running

## 🧪 Running Tests

```bash
# Run all tests with coverage
./scripts/run_tests.sh  # Linux/Mac
scripts\run_tests.bat   # Windows

# Or manually
pytest app/tests/ -v --cov=app --cov-report=html
```

## 🛠️ Project Structure

```
AI_Agent/
├── app/
│   ├── agent/              # Agent orchestration (LangChain/LangGraph)
│   │   ├── agent_adapter.py
│   │   └── ollama_adapter.py
│   ├── api/                # FastAPI backend
│   │   ├── main.py
│   │   └── models.py
│   ├── frontend/           # Flask frontend
│   │   ├── app.py
│   │   └── templates/
│   ├── tools/              # Tool implementations
│   │   ├── base.py
│   │   ├── calculator.py
│   │   ├── web_search.py
│   │   └── registry.py
│   ├── vectorstore/        # ChromaDB integration
│   │   ├── embeddings.py
│   │   └── chroma_store.py
│   ├── utils/              # Utilities
│   │   ├── helpers.py
│   │   └── logging.py
│   ├── tests/              # Unit and E2E tests
│   └── config.py           # Configuration management
├── scripts/
│   ├── ingest_docs.py      # Document ingestion
│   ├── start.sh/bat        # Startup scripts
│   ├── rebuild_index.sh    # Index rebuild
│   └── run_tests.sh/bat    # Test runners
├── data/
│   ├── chroma/             # ChromaDB storage
│   └── sample_docs/        # Sample documents
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## 🔧 Configuration

Key environment variables (see `.env.example`):

- `OLLAMA_URL` - Ollama API endpoint (default: http://localhost:11434)
- `OLLAMA_MODEL` - Model name (default: llama2)
- `CHROMA_DIR` - ChromaDB persistence directory
- `EMBEDDING_PROVIDER` - Embedding model to use
- `RAG_K` - Number of documents to retrieve (default: 4)
- `DEMO_TOOL_TOKEN` - Token for tool authentication

## 📡 API Endpoints

### Query Endpoint
```
POST /api/query
{
  "query": "What is Python?",
  "stream": true,
  "session_id": "optional-session-id"
}
```

### Status Endpoint
```
GET /api/status
```

### Tool Execution
```
POST /api/tools/{tool_name}
Headers: X-Tool-Token: <your-token>
{
  "parameters": {...}
}
```

## 🔌 Adding Custom Tools

1. Create a new tool class inheriting from `BaseTool`:

```python
from app.tools.base import BaseTool, ToolSchema, ToolParameter

class MyTool(BaseTool):
    @property
    def name(self) -> str:
        return "my_tool"
    
    @property
    def description(self) -> str:
        return "Description of what my tool does"
    
    def get_schema(self) -> ToolSchema:
        return ToolSchema(
            name=self.name,
            description=self.description,
            parameters=[...]
        )
    
    def execute(self, **kwargs):
        # Implementation
        return {"ok": True, "result": ...}
```

2. Register in `app/tools/registry.py`

## 🤝 Contributing

This is a demonstration project. Feel free to fork and extend it for your needs.

## 📄 License

MIT License - See LICENSE file for details

## 🐛 Troubleshooting

See [MANUAL_STEPS.md](MANUAL_STEPS.md) for common issues and solutions.

**Common Issues:**

1. **Ollama not reachable** - Ensure Ollama is running and accessible
2. **ChromaDB errors** - Clear and rebuild the index with `./scripts/rebuild_index.sh`
3. **Import errors** - Reinstall dependencies with `pip install -r requirements.txt`
4. **Port conflicts** - Check if ports 5000, 8000, or 11434 are already in use

## 📧 Support

For issues and questions, please refer to the documentation or create an issue in the repository.

---

Built with ❤️ using FastAPI, Flask, Ollama, LangChain, and ChromaDB
