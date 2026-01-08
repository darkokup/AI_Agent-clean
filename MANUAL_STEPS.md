# Manual Installation Steps and Troubleshooting

This document provides detailed manual installation steps, troubleshooting guides, and platform-specific instructions for setting up the AI Agent application.

## Table of Contents

1. [Manual Python Installation](#manual-python-installation)
2. [Manual Ollama Installation](#manual-ollama-installation)
3. [Manual Docker Installation](#manual-docker-installation)
4. [Manual Dependency Installation](#manual-dependency-installation)
5. [Manual Service Startup](#manual-service-startup)
6. [Platform-Specific Instructions](#platform-specific-instructions)
7. [Common Error Messages](#common-error-messages)
8. [Advanced Troubleshooting](#advanced-troubleshooting)
9. [Performance Tuning](#performance-tuning)
10. [Offline Installation](#offline-installation)

---

## Manual Python Installation

### Linux (Ubuntu/Debian)

```bash
# Update package lists
sudo apt-get update

# Install Python 3.11 and pip
sudo apt-get install -y python3.11 python3.11-venv python3-pip

# Verify installation
python3.11 --version
pip3 --version

# Set Python 3.11 as default (optional)
sudo update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1
```

### Linux (CentOS/RHEL)

```bash
# Enable EPEL repository
sudo yum install -y epel-release

# Install Python 3.11
sudo yum install -y python311 python311-pip

# Verify installation
python3.11 --version
```

### macOS

```bash
# Using Homebrew
brew install python@3.11

# Verify installation
python3.11 --version

# Add to PATH (add to ~/.zshrc or ~/.bash_profile)
export PATH="/usr/local/opt/python@3.11/bin:$PATH"
```

### Windows

1. Download Python 3.11 installer from [python.org](https://www.python.org/downloads/)
2. Run installer
3. **IMPORTANT**: Check "Add Python to PATH"
4. Click "Install Now"
5. Verify in Command Prompt:
   ```cmd
   python --version
   pip --version
   ```

---

## Manual Ollama Installation

### Linux (Detailed Steps)

```bash
# Download install script
curl -fsSL https://ollama.ai/install.sh -o install-ollama.sh

# Review script (recommended)
cat install-ollama.sh

# Make executable and run
chmod +x install-ollama.sh
./install-ollama.sh

# Verify installation
which ollama
ollama --version
```

### macOS (Detailed Steps)

#### Option 1: Homebrew
```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Ollama
brew install ollama

# Start Ollama service
brew services start ollama
```

#### Option 2: Manual Download
1. Visit https://ollama.ai/download
2. Download macOS installer (.dmg)
3. Open .dmg file
4. Drag Ollama to Applications
5. Launch Ollama from Applications

### Windows (Detailed Steps)

1. Visit https://ollama.ai/download
2. Download Windows installer (.exe)
3. Run installer as Administrator
4. Follow installation wizard
5. Ollama starts automatically after installation
6. Verify in PowerShell:
   ```powershell
   ollama --version
   ```

### Starting Ollama Service

#### Linux (systemd)
```bash
# Create systemd service
sudo tee /etc/systemd/system/ollama.service > /dev/null <<EOF
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=$USER
ExecStart=/usr/local/bin/ollama serve
Restart=always
Environment="OLLAMA_HOST=0.0.0.0:11434"

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable ollama
sudo systemctl start ollama

# Check status
sudo systemctl status ollama
```

#### macOS (launchd)
```bash
# Create launch agent
cat > ~/Library/LaunchAgents/com.ollama.serve.plist <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ollama.serve</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/ollama</string>
        <string>serve</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
EOF

# Load service
launchctl load ~/Library/LaunchAgents/com.ollama.serve.plist
```

#### Windows (Background Service)
Ollama runs as a Windows service after installation. To manage:

```powershell
# Check if running
Get-Service -Name "Ollama*"

# Start service
Start-Service -Name "OllamaService"

# Stop service
Stop-Service -Name "OllamaService"
```

### Pulling and Managing Models

```bash
# List available models online
ollama list

# Pull specific model
ollama pull llama2

# Pull specific version/size
ollama pull llama2:13b
ollama pull mistral:7b-instruct

# List downloaded models
ollama list

# Remove a model
ollama rm llama2

# Show model info
ollama show llama2
```

---

## Manual Docker Installation

### Linux (Ubuntu/Debian) - Complete Installation

```bash
# Remove old versions
sudo apt-get remove docker docker-engine docker.io containerd runc

# Install prerequisites
sudo apt-get update
sudo apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
    sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group (logout/login required)
sudo usermod -aG docker $USER

# Enable Docker service
sudo systemctl enable docker
sudo systemctl start docker

# Verify installation
docker run hello-world
```

### Linux (CentOS/RHEL)

```bash
# Remove old versions
sudo yum remove docker docker-client docker-client-latest docker-common \
    docker-latest docker-latest-logrotate docker-logrotate docker-engine

# Install prerequisites
sudo yum install -y yum-utils

# Add repository
sudo yum-config-manager \
    --add-repo \
    https://download.docker.com/linux/centos/docker-ce.repo

# Install Docker
sudo yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker $USER
```

### macOS - Docker Desktop

1. **Download**: Visit https://www.docker.com/products/docker-desktop/
2. **Install**: Open .dmg file and drag Docker to Applications
3. **Launch**: Open Docker Desktop from Applications
4. **Configure**:
   - Increase memory allocation (Settings > Resources > Memory): 4GB minimum
   - Enable Kubernetes if needed
5. **Verify**:
   ```bash
   docker --version
   docker compose version
   docker run hello-world
   ```

### Windows - Docker Desktop with WSL2

#### Prerequisites: Install WSL2

```powershell
# Run in PowerShell as Administrator

# Enable WSL
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart

# Enable Virtual Machine Platform
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# Restart computer
Restart-Computer

# After restart, set WSL2 as default
wsl --set-default-version 2

# Install Ubuntu from Microsoft Store
# Or via command:
wsl --install -d Ubuntu
```

#### Install Docker Desktop

1. Download from https://www.docker.com/products/docker-desktop/
2. Run installer
3. Ensure "Use WSL 2 instead of Hyper-V" is checked
4. Restart computer
5. Launch Docker Desktop
6. Go to Settings > Resources > WSL Integration
7. Enable integration with Ubuntu
8. Verify in WSL2 terminal:
   ```bash
   docker --version
   docker compose version
   ```

---

## Manual Dependency Installation

### Creating Virtual Environment

```bash
# Navigate to project directory
cd AI_Agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate

# Windows Command Prompt:
venv\Scripts\activate.bat

# Windows PowerShell:
.\venv\Scripts\Activate.ps1
```

### Installing Python Packages

```bash
# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install all dependencies
pip install -r requirements.txt

# Verify installations
pip list

# Check for vulnerabilities (optional)
pip install safety
safety check
```

### Troubleshooting Dependency Issues

#### ChromaDB Installation Fails

```bash
# Install build tools first
# Ubuntu/Debian:
sudo apt-get install -y build-essential python3-dev libsqlite3-dev

# CentOS/RHEL:
sudo yum install -y gcc gcc-c++ python3-devel sqlite-devel

# macOS:
xcode-select --install

# Windows:
# Install Visual Studio Build Tools from
# https://visualstudio.microsoft.com/downloads/

# Then retry
pip install chromadb
```

#### sentence-transformers Installation Fails

```bash
# Install PyTorch first
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Then install sentence-transformers
pip install sentence-transformers
```

#### SSL/Certificate Errors

```bash
# Update certificates
pip install --upgrade certifi

# Or use trusted host
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

---

## Manual Service Startup

### Starting Backend (FastAPI) Manually

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Set environment variables (Linux/macOS)
export OLLAMA_URL=http://localhost:11434
export OLLAMA_MODEL=llama2
export CHROMA_DIR=./data/chroma

# Set environment variables (Windows PowerShell)
$env:OLLAMA_URL="http://localhost:11434"
$env:OLLAMA_MODEL="llama2"
$env:CHROMA_DIR=".\data\chroma"

# Start FastAPI with uvicorn
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload

# Or with more workers (production)
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Starting Frontend (Flask) Manually

```bash
# In a new terminal, activate virtual environment
source venv/bin/activate  # Linux/macOS

# Set environment variables
export FLASK_APP=app.frontend.app
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
export FASTAPI_URL=http://localhost:8000

# Start Flask
python -m flask run --host 0.0.0.0 --port 5000

# Or with debug mode
FLASK_DEBUG=1 python -m flask run --host 0.0.0.0 --port 5000
```

### Creating systemd Services (Linux)

#### FastAPI Service

```bash
# Create service file
sudo tee /etc/systemd/system/ai-agent-api.service > /dev/null <<EOF
[Unit]
Description=AI Agent FastAPI Service
After=network.target ollama.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/path/to/AI_Agent
Environment="PATH=/path/to/AI_Agent/venv/bin"
ExecStart=/path/to/AI_Agent/venv/bin/uvicorn app.api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable ai-agent-api
sudo systemctl start ai-agent-api
```

#### Flask Service

```bash
sudo tee /etc/systemd/system/ai-agent-frontend.service > /dev/null <<EOF
[Unit]
Description=AI Agent Flask Frontend
After=network.target ai-agent-api.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/path/to/AI_Agent
Environment="PATH=/path/to/AI_Agent/venv/bin"
Environment="FLASK_APP=app.frontend.app"
ExecStart=/path/to/AI_Agent/venv/bin/python -m flask run --host 0.0.0.0 --port 5000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ai-agent-frontend
sudo systemctl start ai-agent-frontend
```

---

## Platform-Specific Instructions

### Windows Specific

#### Running Scripts

```powershell
# If script execution is disabled
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run batch files
.\scripts\start.bat
```

#### Port Conflicts

```powershell
# Find process using port
netstat -ano | findstr :8000

# Kill process by PID
taskkill /PID <pid> /F
```

#### File Paths

Use backslashes or forward slashes in .env:
```env
CHROMA_DIR=.\data\chroma
# or
CHROMA_DIR=./data/chroma
```

### macOS Specific

#### Permission Issues

```bash
# If "operation not permitted" errors
# Grant Terminal full disk access in System Preferences > Security & Privacy
```

#### ARM/Apple Silicon (M1/M2)

Some Python packages may need Rosetta 2:
```bash
# Install Rosetta 2
softwareupdate --install-rosetta

# Use arch prefix if needed
arch -x86_64 pip install <package>
```

### Linux Specific

#### SELinux Issues (CentOS/RHEL)

```bash
# Temporarily disable SELinux
sudo setenforce 0

# Or configure SELinux policies
sudo setsebool -P httpd_can_network_connect 1
```

#### Firewall Configuration

```bash
# Ubuntu/Debian (UFW)
sudo ufw allow 5000/tcp
sudo ufw allow 8000/tcp
sudo ufw allow 11434/tcp

# CentOS/RHEL (firewalld)
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --permanent --add-port=11434/tcp
sudo firewall-cmd --reload
```

---

## Common Error Messages

### "ModuleNotFoundError: No module named 'app'"

**Cause**: Python cannot find the app package

**Solutions**:
```bash
# Ensure you're in project root directory
pwd  # Should show .../AI_Agent

# Activate virtual environment
source venv/bin/activate

# Reinstall in development mode
pip install -e .

# Or add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### "Connection refused" when accessing Ollama

**Cause**: Ollama is not running or not accessible

**Solutions**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve

# Check firewall
sudo ufw status  # Linux
```

### "ChromaDB: unable to open database file"

**Cause**: Permission issues or corrupted database

**Solutions**:
```bash
# Fix permissions
chmod -R 755 data/chroma

# Rebuild index
rm -rf data/chroma
python scripts/ingest_docs.py data/sample_docs/
```

### "langchain.agents" import errors

**Cause**: Package version mismatch or missing installation

**Solutions**:
```bash
# Reinstall specific versions
pip install langchain==0.1.0 langchain-community==0.0.13

# Or force reinstall all
pip install --force-reinstall -r requirements.txt
```

### "Docker: permission denied"

**Cause**: User not in docker group (Linux)

**Solutions**:
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login
# Or use newgrp
newgrp docker

# Verify
docker run hello-world
```

---

## Advanced Troubleshooting

### Debugging with Logs

#### Enable Debug Logging

```bash
# Set in .env
LOG_LEVEL=DEBUG

# Or export
export LOG_LEVEL=DEBUG
```

#### View Application Logs

```bash
# Docker logs
docker-compose logs -f fastapi
docker-compose logs -f flask

# systemd logs
sudo journalctl -u ai-agent-api -f
```

### Network Debugging

```bash
# Test Ollama connectivity
curl -v http://localhost:11434/api/tags

# Test FastAPI
curl -v http://localhost:8000/api/status

# Test Flask
curl -v http://localhost:5000/health

# Check listening ports
# Linux:
sudo netstat -tlnp | grep -E '(5000|8000|11434)'

# macOS:
lsof -i -P | grep -E '(5000|8000|11434)'

# Windows:
netstat -ano | findstr /R "5000 8000 11434"
```

### Database Inspection

```bash
# Python interactive session
python
>>> from app.vectorstore.chroma_store import ChromaDBStore
>>> store = ChromaDBStore()
>>> print(store.get_collection_info())
>>> print(store.get_collection_count())
```

---

## Performance Tuning

### Ollama Performance

```bash
# Use GPU if available (Linux with NVIDIA)
OLLAMA_GPU=nvidia ollama serve

# Adjust concurrent requests
OLLAMA_NUM_PARALLEL=4 ollama serve

# Increase context window
OLLAMA_NUM_CTX=4096 ollama serve
```

### FastAPI Performance

```bash
# Use multiple workers
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --workers 4

# Use gunicorn for production
pip install gunicorn
gunicorn app.api.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### ChromaDB Performance

```env
# Increase batch size for ingestion
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Adjust retrieval count
RAG_K=6
```

---

## Offline Installation

### Download Dependencies

```bash
# On online machine
pip download -r requirements.txt -d ./packages

# Transfer packages/ directory to offline machine

# On offline machine
pip install --no-index --find-links=./packages -r requirements.txt
```

### Offline Ollama Models

```bash
# On online machine
ollama pull llama2
ollama show llama2 --modelfile > llama2.modelfile

# Copy ~/.ollama/models to offline machine
# On offline machine
cp -r models ~/.ollama/
```

---

## Getting Help

If you encounter issues not covered here:

1. Check the [README.md](README.md) for general information
2. Review the [SETUP.md](SETUP.md) for standard setup procedures
3. Search existing GitHub issues
4. Enable debug logging and review error messages
5. Create a new issue with:
   - Operating system and version
   - Python version
   - Full error message and stack trace
   - Steps to reproduce

---

**Last Updated**: December 2025
