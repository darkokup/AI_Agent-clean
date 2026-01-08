# Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Prerequisites Check
- [ ] Python 3.10+ installed
- [ ] Docker and Docker Compose installed
- [ ] Ollama installed

### Quick Setup

1. **Clone and Configure**
   ```bash
   cd AI_Agent
   cp .env.example .env
   ```

2. **Start with Docker** (Recommended)
   ```bash
   # Windows
   scripts\start.bat
   
   # Linux/Mac
   ./scripts/start.sh
   ```

3. **Pull AI Model**
   ```bash
   docker exec -it ai-agent-ollama ollama pull llama2
   ```

4. **Load Sample Data**
   ```bash
   python scripts/ingest_docs.py data/sample_docs/
   ```

5. **Access Application**
   - Open browser: http://localhost:5000
   - Try asking: "What is Python?" or "What are vector databases?"

## 📦 What Was Generated

### Core Application Files
- ✅ **FastAPI Backend** (`app/api/`) - REST API with streaming support
- ✅ **Flask Frontend** (`app/frontend/`) - Web UI with real-time streaming
- ✅ **Agent Layer** (`app/agent/`) - LangChain/LangGraph integration
- ✅ **Vector Store** (`app/vectorstore/`) - ChromaDB with embeddings
- ✅ **Tools** (`app/tools/`) - Calculator and web search examples
- ✅ **Tests** (`app/tests/`) - Unit and E2E test suites

### Configuration & Deployment
- ✅ **Docker Setup** - Complete docker-compose.yml with all services
- ✅ **Environment Config** - .env.example with all variables
- ✅ **Requirements** - All Python dependencies listed

### Scripts & Utilities
- ✅ **Start Scripts** - start.sh/bat for easy launching
- ✅ **Ingestion Script** - ingest_docs.py for loading documents
- ✅ **Test Runner** - run_tests.sh/bat for testing
- ✅ **Index Rebuild** - rebuild_index.sh for ChromaDB maintenance

### Documentation
- ✅ **README.md** - Project overview and quick start
- ✅ **SETUP.md** - Comprehensive setup guide (this file covers everything!)
- ✅ **MANUAL_STEPS.md** - Detailed manual installation and troubleshooting

### Sample Data
- ✅ **Sample Documents** - Knowledge base about Python, ML, and vector DBs

## ⚠️ Required Manual Steps

### 1. Install Ollama
**Why:** Ollama provides the LLM for agent responses

**How:**
- **Linux:** `curl -fsSL https://ollama.ai/install.sh | sh`
- **macOS:** `brew install ollama` or download from ollama.ai
- **Windows:** Download installer from ollama.ai

**Verify:** `ollama --version`

### 2. Start Ollama Service
**Why:** The application needs Ollama running to process queries

**How:**
```bash
ollama serve
```

**Or run as background service** (see MANUAL_STEPS.md for systemd/launchd setup)

### 3. Pull AI Model
**Why:** Downloads the language model for text generation

**How:**
```bash
# After starting Ollama
ollama pull llama2

# Or other models
ollama pull mistral
ollama pull llama2:13b
```

**Verify:** `ollama list`

### 4. Install Docker (for containerized setup)
**Why:** Runs all services in isolated containers

**How:**
- **Linux:** Follow https://docs.docker.com/engine/install/
- **macOS:** Install Docker Desktop from docker.com
- **Windows:** Install Docker Desktop with WSL2

**Verify:** `docker --version && docker-compose --version`

### 5. Install Python Dependencies (for local setup)
**Why:** Required for running services outside Docker

**How:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

**Verify:** `pip list`

### 6. Configure Environment Variables
**Why:** Customizes application settings

**How:**
```bash
cp .env.example .env
# Edit .env with your settings
```

**Important variables:**
- `OLLAMA_URL` - Ollama API endpoint
- `OLLAMA_MODEL` - Model name to use
- `DEMO_TOOL_TOKEN` - Change from default for security

### 7. Ingest Documents
**Why:** Loads knowledge base for RAG functionality

**How:**
```bash
python scripts/ingest_docs.py data/sample_docs/
```

**Add your own documents:**
```bash
python scripts/ingest_docs.py /path/to/your/documents/
```

## 🎯 Testing the Application

### 1. Check Service Status
```bash
curl http://localhost:8000/api/status
```

Should return healthy status for Ollama, ChromaDB, and tools.

### 2. Test API Query
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Python?", "stream": false}'
```

### 3. Try Frontend
1. Open http://localhost:5000
2. Enter query: "Explain machine learning"
3. Watch streaming response with source citations

### 4. Run Tests
```bash
# Windows
scripts\run_tests.bat

# Linux/Mac
./scripts/run_tests.sh
```

## 🔧 Common Issues & Solutions

### "Ollama not reachable"
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve
```

### "No module named 'app'"
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

### "Port already in use"
```bash
# Find process using port (Linux/Mac)
lsof -i :8000

# Kill process or change port in docker-compose.yml
```

### "ChromaDB empty/no documents"
```bash
# Re-ingest documents
python scripts/ingest_docs.py data/sample_docs/

# Verify count
curl http://localhost:8000/api/status | grep document_count
```

## 📖 Next Steps

1. ✅ **Explore the UI** - Try different questions at http://localhost:5000
2. ✅ **Check API Docs** - View at http://localhost:8000/docs
3. ✅ **Add Custom Docs** - Ingest your own .txt, .md, or .pdf files
4. ✅ **Create Custom Tools** - See app/tools/ for examples
5. ✅ **Customize Prompts** - Edit agent_adapter.py system prompt
6. ✅ **Review Code** - All code is commented and documented
7. ✅ **Run Tests** - Ensure everything works with test suite

## 📚 Full Documentation

- **[README.md](README.md)** - Overview and architecture
- **[SETUP.md](SETUP.md)** - Complete setup guide  
- **[MANUAL_STEPS.md](MANUAL_STEPS.md)** - Troubleshooting and advanced setup

## 🎉 You're All Set!

The AI Agent application is now ready to use. Ask questions and the agent will:
1. 🔍 Search your knowledge base (RAG)
2. 💬 Generate responses using Ollama
3. 🔧 Call tools when needed (calculator, search)
4. 📚 Cite sources from your documents
5. ⚡ Stream responses in real-time

**Enjoy building with AI!** 🚀
