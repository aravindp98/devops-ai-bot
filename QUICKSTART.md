# 🚀 Quick Start Checklist

## Before You Begin

- [ ] Python 3.9+ installed (`python --version`)
- [ ] NVIDIA API Key obtained (from [build.nvidia.com](https://build.nvidia.com/explore/discover))
- [ ] About 5 minutes for setup

## Installation Steps

### 1️⃣ Get Your API Key
- [ ] Visit https://build.nvidia.com/explore/discover
- [ ] Sign up (free account)
- [ ] Find "Llama 3.1 70B Instruct"
- [ ] Click "Get API Key"
- [ ] Copy your key (format: `nvapi-...`)

### 2️⃣ Setup Environment
```bash
# Navigate to project
cd ai-devop-agent

# Create .env file
cp config/.env.example .env

# Edit .env - paste your API key
# (Use your favorite editor)
```

**Your .env should look like:**
```env
NVIDIA_API_KEY=nvapi-your-actual-key-here
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

Or with virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4️⃣ Verify Setup
```bash
python -m src.main test-api
```

**Expected output:**
```
ℹ Testing NVIDIA API connection...
✓ NVIDIA API connection successful!
```

## 🎯 First Commands

### Option A: Interactive Chat
```bash
python -m src.main chat
```

Then type:
```
You: How do I containerize a Python app?
```

### Option B: Analyze an Error
```bash
python -m src.main analyze-error "ModuleNotFoundError: No module named 'requests'"
```

### Option C: Review a Project
```bash
python -m src.main analyze-repo .
```

## 📚 Learn More

- **Full user guide:** `README.md`
- **Setup troubleshooting:** `SETUP.md`
- **Technical design:** `ARCHITECTURE.md`
- **Implementation details:** `IMPLEMENTATION_SUMMARY.md`

## ✨ What You Just Installed

- ✅ AI DevOps Mentor (NVIDIA-powered)
- ✅ Error analyzer
- ✅ Project analyzer
- ✅ Persistent memory system
- ✅ Comprehensive CLI interface
- ✅ Full test suite

## 🆘 If Something Goes Wrong

```bash
# Check API connection
python -m src.main test-api

# View your configuration
python -m src.main config

# Check logs for errors
tail -f logs/agent.log

# Clear memory and start fresh
python -m src.main clear-memory
```

## 🎓 Next: Learn DevOps!

```bash
python -m src.main chat

# Try these topics:
- "Explain Docker"
- "How do I use GitHub Actions?"
- "What is Kubernetes?"
- "How do I deploy to AWS?"
```

---

**You're ready! Start with:** `python -m src.main chat`
