# 🚀 AI DevOps Mentor Agent

Your personal AI guide for learning and mastering DevOps and MLOps concepts.

## Overview

The **AI DevOps Agent** is a production-ready command-line application that:

- **Explains DevOps concepts** in simple, easy-to-understand terms
- **Analyzes errors** and provides step-by-step solutions
- **Reviews project structure** and recommends best practices
- **Remembers conversations** for continuous learning
- **Learns from interactions** with persistent memory

Built for **teams** who want an AI mentor available 24/7 to guide them through deployment, troubleshooting, and DevOps best practices.

## Quick Start

### Prerequisites

- Python 3.9+
- NVIDIA API Key (free tier available at [build.nvidia.com](https://build.nvidia.com/explore/discover))

### Installation

```bash
# Clone/download the project
cd ai-devop-agent

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp config/.env.example .env
# Edit .env and add your NVIDIA_API_KEY
```

### First Run

```bash
# Test API connection
python -m src.main test-api

# Start interactive chat
python -m src.main chat
```

## Usage

### 1. Interactive Chat Mode

```bash
python -m src.main chat
```

Start a conversation with the AI mentor:

```
You: How do I containerize a Python app?
🤖 AI Mentor: Great question! Let me break this down...
```

Type `/help` inside chat for special commands.

### 2. Analyze Errors

```bash
# Method 1: Direct command
python -m src.main analyze-error "ModuleNotFoundError: No module named 'django'"

# Method 2: In chat mode
You: /error ModuleNotFoundError: No module named 'django'
```

The agent will:
- Identify error type
- Explain what went wrong
- Provide step-by-step solution
- Suggest prevention strategies

### 3. Analyze Project Structure

```bash
# Analyze current directory
python -m src.main analyze-repo .

# Analyze specific project
python -m src.main analyze-repo /path/to/project
```

Get recommendations for:
- Technology stack detection
- Architecture overview
- Deployment strategies
- DevOps improvements

### 4. View Memory

```bash
# Show conversation history
python -m src.main show-memory

# Clear all memory
python -m src.main clear-memory
```

### 5. Configuration

```bash
# View current configuration
python -m src.main config
```

## Configuration

### Environment Variables

Create a `.env` file (copy from `config/.env.example`):

```env
# Required
NVIDIA_API_KEY=your_key_here

# Optional (defaults shown)
NVIDIA_MODEL=meta/llama-3.1-70b-instruct
LOG_LEVEL=INFO
MEMORY_DIR=memory
MAX_TOKENS=2000
TEMPERATURE=0.7
TEAM_NAME=DevOps Team
```

### YAML Configuration

Edit `config/default.yaml`:

```yaml
log_level: "INFO"
max_tokens: 2000
temperature: 0.7
enable_shell_tools: true
enable_github_tools: true
```

## Architecture

```
src/
├── main.py                 # CLI entry point
├── config.py              # Configuration management
├── memory/
│   └── store.py           # Persistent conversation storage
├── ai/
│   ├── client.py          # NVIDIA API integration
│   ├── prompts.py         # AI prompt templates
│   └── response_handler.py # Response formatting
├── tools/
│   ├── base.py            # Tool interface
│   ├── shell.py           # Execute commands
│   ├── file_reader.py     # Read project files
│   └── github_reader.py   # GitHub interactions
├── analyzers/
│   ├── error_analyzer.py  # Error diagnosis
│   └── project_analyzer.py # Project analysis
└── utils/
    ├── logger.py          # Logging system
    └── validators.py      # Input validation
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed design documentation.

## Features

### ✅ Available

- **Interactive Chat** - Conversational learning with context
- **Error Analysis** - Categorizes and explains errors
- **Project Analysis** - Detects tech stack and suggests improvements
- **Persistent Memory** - Remembers conversations across sessions
- **Configuration Management** - Flexible environment setup
- **Comprehensive Logging** - Track what the agent is doing
- **NVIDIA API Integration** - Uses Llama 3.1 70B model

### 🚀 Roadmap

- Auto Dockerfile generation
- GitHub Actions workflow suggestions
- Cost optimization analysis
- Multi-user team mode
- Web UI dashboard
- Docker deployment
- Kubernetes deployment guides
- Custom prompt library editor

## Examples

### Example 1: Fixing a Docker Error

```
You: /error COPY failed: file not found
🤖 AI Mentor: [Explains what happened]
              [Shows step-by-step fix]
              [Explains Dockerfile best practices]
```

### Example 2: Deploying a Node.js App

```
You: analyze-repo .
🤖 AI Mentor: [Detects Express.js, Docker ready]
              [Provides deployment path]
              [Suggests platforms: Heroku, Railway, AWS EC2]
```

### Example 3: Learning CI/CD

```
You: How do I set up GitHub Actions for a Python project?
🤖 AI Mentor: [Explains CI/CD concepts]
              [Provides example workflow YAML]
              [Links to best practices]
```

## Memory System

The agent stores:

- **Conversations** - Full chat history with timestamps
- **Errors** - Analyzed errors and solutions (for pattern recognition)
- **Analyses** - Cached project analyses
- **Metadata** - Config snapshots and stats

Stored in `memory/` directory as JSON files (human-readable, team-shareable):

```
memory/
├── conversations.json  # Your chat history
├── errors.json        # Learned error patterns
├── analyses.json      # Project analysis cache
└── metadata.json      # Agent metadata
```

## Team Usage

Great for teams because:

1. **Shared Knowledge** - Memory files can be shared in version control
2. **Onboarding** - New team members learn from existing conversations
3. **Consistency** - Same DevOps mentor for everyone
4. **Cost Effective** - API costs shared, no per-user licensing
5. **Offline Capable** - Can refer to cached analyses without API

## Troubleshooting

### API Key Error

```
❌ Error: Invalid configuration: API key must be a non-empty string
```

**Solution:** Add your NVIDIA API key to `.env`:

```bash
echo "NVIDIA_API_KEY=your_actual_key" > .env
```

### Connection Timeout

```
❌ Error: Connection error
```

**Solution:** Check internet connection and API endpoint:

```bash
python -m src.main test-api
```

### Memory Issues

Clear old entries:

```bash
python -m src.main clear-memory
```

Or manually edit `memory/conversations.json`.

## Contributing

Want to add features?

1. `src/analyzers/` - Add new analysis modes
2. `src/tools/` - Add new tools (inherit from `base.py`)
3. `src/ai/prompts.py` - Add prompt templates

All are designed for easy extension.

## License

MIT

## Support

- Check logs: `tail -f logs/agent.log`
- View config: `python -m src.main config`
- Test API: `python -m src.main test-api`

---

**Happy Learning! 🚀**

The best time to learn DevOps is now, and you have an AI mentor available anytime.
