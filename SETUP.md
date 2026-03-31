# Setup Guide - AI DevOps Mentor Agent

## 📋 Prerequisites

- **Python 3.9+** (check with `python --version`)
- **pip** (Python package manager)
- **NVIDIA API Key** (free tier from [build.nvidia.com](https://build.nvidia.com/explore/discover))
- **Git** (optional, for cloning repositories with the agent)

## 🔑 Step 1: Get Your NVIDIA API Key

1. Go to [build.nvidia.com](https://build.nvidia.com/explore/discover)
2. Sign up (free account)
3. Navigate to **Models → Meta → Llama 3.1 70B Instruct**
4. Click **Get API Key**
5. Copy your key (starts with `nvapi-...`)

## 📦 Step 2: Install Dependencies

### Option A: Using pip (Recommended)

```bash
# Clone or navigate to project directory
cd ai-devop-agent

# Install all dependencies
pip install -r requirements.txt
```

### Option B: Using virtual environment (Recommended for teams)

```bash
cd ai-devop-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## ⚙️ Step 3: Configure Environment

### Create .env file

```bash
# Copy the example file
cp config/.env.example .env

# Edit .env and add your API key
```

Edit `.env` with your favorite editor:

```env
NVIDIA_API_KEY=nvapi-your-actual-key-here

# Optional settings (defaults work fine):
# LOG_LEVEL=INFO
# MAX_TOKENS=2000
# TEMPERATURE=0.7
```

**Important:** Never commit `.env` to version control!

## ✅ Step 4: Verify Installation

### Test API Connection

```bash
python -m src.main test-api
```

Expected output:
```
ℹ Testing NVIDIA API connection...
✓ NVIDIA API connection successful!
```

### View Configuration

```bash
python -m src.main config
```

Should show your settings without exposing the API key.

## 🚀 Step 5: Start Using

### Interactive Chat

```bash
python -m src.main chat
```

```
🚀 AI DevOps Mentor Agent
   Your personal AI guide for DevOps & MLOps

You: How do I containerize a Python app?
🤖 AI Mentor: Great question! Let me explain containerization...
```

Type `help` for commands or `quit` to exit.

### Analyze an Error

```bash
python -m src.main analyze-error "ModuleNotFoundError: No module named 'flask'"
```

### Analyze a Project

```bash
# Current directory
python -m src.main analyze-repo .

# Specific project
python -m src.main analyze-repo /path/to/project
```

### View Conversation History

```bash
python -m src.main show-memory
```

## 📁 Project Structure

After setup, you'll have:

```
ai-devop-agent/
├── .env                    # Your API key (do NOT commit!)
├── logs/                   # Application logs
├── memory/                 # Conversation history
├── src/                    # Source code
├── tests/                  # Test suite
├── requirements.txt        # Python dependencies
├── README.md              # User documentation
└── ARCHITECTURE.md        # Technical design
```

## 🧪 Running Tests (Optional)

```bash
# Install test dependencies (if not already installed)
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage report
pytest --cov=src
```

## 🐛 Troubleshooting

### Issue: "API key must be a non-empty string"

**Solution:** Check your `.env` file:
```bash
cat .env
# Should show: NVIDIA_API_KEY=nvapi-...
```

If empty or missing:
```bash
echo "NVIDIA_API_KEY=your-key-here" >> .env
```

### Issue: "Connection error"

**Solution:** Check internet connection and verify key works:
```bash
python -m src.main test-api
```

If still failing, your API key might be invalid. Generate a new one at [build.nvidia.com](https://build.nvidia.com).

### Issue: "Permission denied" on logs or memory

**Solution:** Check file permissions:
```bash
# Linux/macOS
chmod -R 755 logs memory

# Windows: Right-click folder → Properties → Security → Edit
```

### Issue: "Module not found" errors

**Solution:** Make sure you're in the right directory and installed dependencies:
```bash
cd ai-devop-agent
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m src.main test-api
```

## 📝 Commands Reference

```bash
# Interactive chat
python -m src.main chat

# Analyze errors
python -m src.main analyze-error "error message"

# Analyze projects
python -m src.main analyze-repo .
python -m src.main analyze-repo /path/to/project

# View memory
python -m src.main show-memory
python -m src.main clear-memory

# Configuration
python -m src.main config

# Test API
python -m src.main test-api
```

## 🎯 Common Workflows

### Workflow 1: Learn Deployment

```bash
python -m src.main chat
You: How do I deploy a Node.js app to AWS?
🤖 AI Mentor: [Explains step-by-step]
```

### Workflow 2: Fix a Docker Error

```bash
python -m src.main analyze-error "COPY failed: file not found"
🤖 AI Mentor: [Explains cause and solution]
```

### Workflow 3: Analyze Your Project

```bash
python -m src.main analyze-repo .
🤖 AI Mentor: [Detects tech stack]
              [Suggests deployment path]
              [Recommends improvements]
```

## 🔐 Security Tips

1. **Never commit `.env`** to version control
2. **Rotate API keys** periodically
3. **Check logs** for unusual activity: `tail -f logs/agent.log`
4. **Limit file permissions:** Memory contains your conversations
5. **Don't share memory files** with sensitive projects

## ♻️ Running on Schedule

### Want to use this as a team?

1. **Share the setup guide** with team members
2. **Each person gets their own API key** (free tier)
3. **Store memory files** in shared location (optional)
4. **Compare notes** from `memory/conversations.json`

## 📚 Next Steps

- Read [README.md](README.md) for full capabilities
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Run `python -m src.main chat` and start learning!

## 💡 Tips for Success

1. **Be specific** with questions - Include error messages, versions, etc.
2. **Follow the agent's guidance** - It teaches step-by-step
3. **Ask "why" questions** - Learn concepts, not just commands
4. **Review memory** - Recall previous learnings
5. **Check logs** - Understand what the agent is doing

## 🚨 Emergency Help

If something breaks:

```bash
# Clear everything and start fresh
python -m src.main clear-memory

# Check what's happening
tail -f logs/agent.log

# Verify each component
python -m src.main test-api
python -m src.main config

# Reinstall if needed
pip install --force-reinstall -r requirements.txt
```

---

You're all set! 🎉

Type `python -m src.main chat` and start learning DevOps with AI guidance!
