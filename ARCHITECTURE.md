# AI DevOps Agent - Architecture Documentation

## System Overview

The AI DevOps Agent is a modular, extensible CLI application that provides intelligent guidance for DevOps and MLOps practitioners.

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Interface                         │
│                   (src/main.py)                          │
├─────────────────────────────────────────────────────────┤
│         Analyzers      │           Tools                │
│  • Error Analyzer      │  • Shell                       │
│  • Project Analyzer    │  • File Reader                 │
│                        │  • GitHub Reader               │
├─────────────────────────────────────────────────────────┤
│                    AI Layer                              │
│  ┌──────────────────────────────────────────────┐      │
│  │  NVIDIA API Client (src/ai/client.py)       │      │
│  │  • Connection pooling                       │      │
│  │  • Retry logic & rate limiting              │      │
│  │  • Error handling                           │      │
│  └──────────────────────────────────────────────┘      │
│  ┌──────────────────────────────────────────────┐      │
│  │  Prompts Library (src/ai/prompts.py)        │      │
│  │  • System prompts                           │      │
│  │  • Task-specific templates                  │      │
│  └──────────────────────────────────────────────┘      │
│  ┌──────────────────────────────────────────────┐      │
│  │  Response Handler (src/ai/response_handler.py)│    │
│  │  • Formatting                               │      │
│  │  • Extraction (steps, code, key points)     │      │
│  └──────────────────────────────────────────────┘      │
├─────────────────────────────────────────────────────────┤
│                  Infrastructure                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Memory      │  │   Config     │  │   Logger     │ │
│  │  (JSON-based) │  │  (YAML/.env) │  │ (File+       │ │
│  │              │  │              │  │  Console)    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## Component Details

### 1. CLI Interface (`src/main.py`)

**Responsibility:** Entry point and command orchestration

**Commands:**
- `chat` - Interactive conversation
- `analyze-error` - Error diagnosis
- `analyze-repo` - Project analysis
- `show-memory` - View conversation history
- `clear-memory` - Reset memory
- `config` - View configuration
- `test-api` - Test connectivity

**Implementation:**
- Uses `Click` framework for clean CLI
- Uses `Rich` library for terminal formatting
- Manages user session and input validation
- Delegates to analyzers and tools for actual work

**Key Design:**
- Single `DevOpsAgent` class coordinates components
- Separates command parsing from business logic
- Helper functions (`_handle_*`) contain operation logic

### 2. AI Layer

#### 2.1 NVIDIA API Client (`src/ai/client.py`)

**Responsibility:** Communicate with NVIDIA NIM API

**Features:**
- **Authentication:** Bearer token via API key
- **Retry Logic:** Exponential backoff for transient failures
- **Rate Limiting:** Handles 429 responses
- **Error Handling:** Distinguishes auth, server, and network errors
- **Connection Testing:** Verify API access before use

**Implementation:**
```python
# Retry logic with exponential backoff
for attempt in range(max_retries):
    try:
        response = requests.post(...)
        if status == 429:  # Rate limited
            wait = retry_delay * (2 ** attempt)
            time.sleep(wait)
            continue
        # ... handle response
    except Timeout:
        if attempt < max_retries - 1:
            time.sleep(retry_delay)
            continue
```

**Configuration Parameters:**
- `nvidia_api_key` - Authentication
- `nvidia_api_url` - Endpoint (configurable for future providers)
- `nvidia_model` - Model selection
- `max_tokens` - Response length limit
- `temperature` - Sampling randomness (0=deterministic, 2=max creativity)
- `top_p` - Nucleus sampling parameter

#### 2.2 Prompts Library (`src/ai/prompts.py`)

**Responsibility:** Manage AI behavior through prompts

**Prompt Categories:**

1. **System Prompt** - Establishes agent personality
   - Senior DevOps/MLOps architect
   - Explain like to 10-year-old (but technically accurate)
   - Step-by-step, never skip details
   - Teach "why" not just "how"

2. **Error Analysis Prompt** - Error diagnosis mode
   - Categorize error
   - Explain cause
   - Provide solution
   - Prevent future occurrences
   - Relate to DevOps concepts

3. **Project Analysis Prompt** - Architecture review
   - Detect project type
   - Identify tech stack
   - Suggest deployment path
   - Point out improvements
   - Provide next steps

4. **Context Injection** - Include relevant memory

**Design Pattern:**
```python
class Prompts:
    @staticmethod
    def format_error_analysis(error):
        return TEMPLATE.format(error=error)

    @staticmethod
    def format_with_context(prompt, context):
        return f"{context}\n\n{prompt}"
```

#### 2.3 Response Handler (`src/ai/response_handler.py`)

**Responsibility:** Parse and format AI responses

**Capabilities:**
- **Formatting:** Clean up whitespace, preserve structure
- **Extraction:** Pull out steps, code blocks, key points
- **Analysis:** Detect if response discusses errors
- **Summarization:** Create brief summaries

**Implementation:**
```python
# Extract numbered steps
steps = extract_steps(response)  # [1, 2, 3, ...]

# Extract code blocks
blocks = extract_code_blocks(response)
# [{"language": "python", "code": "..."}]

# Extract bold highlights
key_points = extract_key_points(response)
```

### 3. Tools Layer

**Pattern:** Abstract base class with concrete implementations

#### 3.1 Base Tool (`src/tools/base.py`)

```python
class Tool(ABC):
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute tool, return standardized result"""
        pass

    def _success(self, data):
        return {"success": True, "data": data}

    def _error(self, error):
        return {"success": False, "error": error}
```

**Design Benefits:**
- Consistent interface for all tools
- Easy to add new tools
- Standardized error handling
- Results always have same structure

#### 3.2 Concrete Tools

**Shell Tool** (`src/tools/shell.py`)
- Execute commands safely
- Dangerous command filtering
- Capture stdout/stderr
- Timeout support

**File Reader Tool** (`src/tools/file_reader.py`)
- Read files with line limiting
- Directory tree generation
- File listing with filtering
- Ignore patterns (`.git`, `__pycache__`, etc.)

**GitHub Reader Tool** (`src/tools/github_reader.py`)
- Clone repositories (with caching)
- Extract README
- Get repo metadata
- Count file types

### 4. Analyzers

#### 4.1 Error Analyzer (`src/analyzers/error_analyzer.py`)

**Workflow:**
```
User Error → Categorize → Query AI → Store → Return
```

**Categorization:**
- Pattern matching on keywords
- Maps to error types: syntax, import, runtime, network, etc.
- Helps AI understand context

**Memory Integration:**
- Stores error + explanation for pattern matching
- Retrieves similar past errors
- Learns from interactions

#### 4.2 Project Analyzer (`src/analyzers/project_analyzer.py`)

**Workflow:**
```
Project → Structure + Tech Detection → Query AI → Cache → Return
```

**Tech Detection:**
- File pattern matching
- Detects: Python, Node, Java, Go, Rust, Docker, K8s, CI/CD
- Returns matched files as proof

**Caching:**
- Stores analysis results in memory
- Avoids redundant API calls
- Invalidates on request

**Deployment Suggestions:**
- Maps tech stack to deployment platforms
- Example: Python + Docker → EC2, Heroku, Railway

### 5. Memory System (`src/memory/store.py`)

**Storage Format:** JSON files + metadata

**Files:**
```
memory/
├── conversations.json      # All chat exchanges
├── errors.json            # Analyzed errors
├── analyses.json          # Project analyses
└── metadata.json          # Creation timestamp, etc.
```

**Features:**
- **Conversation Storage**
  - User message + AI response
  - Mode (chat/error/project)
  - Metadata (error type, tech stack, etc.)
  - Timestamp for context

- **Error Logging**
  - Original error message
  - Category (syntax, runtime, etc.)
  - AI explanation
  - Suggested solution

- **Analysis Caching**
  - Project path → Recent analysis
  - Timestamp for freshness
  - Full result data

**Cleanup:**
- Auto-trim to max entries (configurable)
- Manual cleanup by age
- Clear all option

**Design Choice: JSON over Database**
✅ **Advantages:**
- No external dependencies
- Human-readable and inspectable
- Easy to version control / share
- Simple to backup
- Works offline

❌ **Tradeoffs:**
- Slower for large datasets (mitigated by trimming)
- No advanced querying (pattern matching sufficient)
- Concurrent writes unsafe (single process OK)

### 6. Configuration System (`src/config.py`)

**Configuration Hierarchy:**
```
1. Defaults (hardcoded)
   ↓
2. YAML config (config/default.yaml)
   ↓
3. Environment variables (.env or system)
```

**Last-one-wins principle:** Each layer overrides previous

**Validation:**
- API key non-empty
- URL format valid
- Model name format (provider/model)
- Required fields present

**Usage:**
```python
config = get_config()  # Singleton pattern
api_key = config.nvidia_api_key
```

### 7. Logging System (`src/utils/logger.py`)

**Output Channels:**
- **Console:** INFO+ level, readable format
- **File:** DEBUG+ level, detailed format with timestamps

**Log Rotation:**
- Max 10MB per file
- Keep 5 backups
- Auto-rotate when full

**Usage:**
```python
logger = get_logger(__name__)
logger.info("User input: chat")
logger.error("API call failed", exc_info=True)
```

### 8. Validators (`src/utils/validators.py`)

**Validates:**
- File paths (exist, readable)
- Directory paths (exist, writable)
- API keys (format)
- URLs (http/https)
- Model names (provider/model format)

**Design:** Fail fast with descriptive errors

## Data Flow Examples

### Example 1: Error Analysis Flow

```
User: "analyze-error 'ModuleNotFoundError...'"
  ↓
CLI: parse command
  ↓
ErrorAnalyzer.analyze()
  • Categorize error type
  • Format prompt with error
  • Get context from memory
  ↓
NvidiaClient.chat_completion()
  • Validate API key
  • Build request
  • Handle retries
  • Parse response
  ↓
Memory.add_error() + add_conversation()
  ↓
ResponseHandler.format_for_display()
  ↓
User sees formatted explanation
```

### Example 2: Project Analysis Flow

```
User: "analyze-repo ."
  ↓
CLI: parse path
  ↓
ProjectAnalyzer.analyze()
  • Get project structure (FileReaderTool)
  • Detect tech stack (pattern matching)
  • Check memory cache
  ↓
NvidiaClient.chat_completion()
  • System: "You are architect"
  • User: "Analyze this structure..." + context
  ↓
Memory.save_analysis() + add_conversation()
  ↓
Suggest deployment platforms
  ↓
User sees analysis + suggestions
```

## Extension Points

### Adding a New Analyzer

```python
# src/analyzers/security_analyzer.py
class SecurityAnalyzer:
    def analyze(self, project_path: str) -> Dict[str, Any]:
        # Scan for secrets, insecure patterns
        # Query AI for recommendations
        # Store results in memory
        pass

# Add to CLI in main.py
@cli.command()
def analyze_security(project_path: str):
    analyzer = SecurityAnalyzer()
    result = analyzer.analyze(project_path)
```

### Adding a New Tool

```python
# src/tools/docker_tool.py
class DockerTool(Tool):
    def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action")
        if action == "build":
            # Build dockerfile
        elif action == "run":
            # Run container
        return self._success(...)

# Integrate in analyzers/tools as needed
```

### Adding a New Prompt Type

```python
# Edit src/ai/prompts.py
class Prompts:
    SECURITY_PROMPT = "Analyze for security vulnerabilities..."

    @staticmethod
    def format_security_analysis(code):
        return Prompts.SECURITY_PROMPT.format(code=code)
```

## Performance Considerations

1. **API Calls:**
   - Cached project analyses (hours)
   - Similar error lookup (local pattern matching)
   - No retry hammer (exponential backoff)

2. **Memory:**
   - Auto-trim to max entries
   - Lazy-load conversations
   - JSON simple to serialize/deserialize

3. **Logging:**
   - File rotation prevents bloat
   - Structured format for log analysis

## Security Considerations

1. **API Key:**
   - Never logged (validation only)
   - Loaded from .env (not committed)
   - Validated before transmission

2. **File Access:**
   - Path validation (prevent traversal)
   - Permission error handling
   - Ignore patterns for sensitive dirs

3. **Shell Commands:**
   - Dangerous command filtering
   - Subprocess with shell=True (limited exposure)
   - Timeout to prevent hanging

4. **Memory Files:**
   - No encryption (use OS-level access control)
   - No credentials stored (just messages)
   - Local-only by default

## Testing Strategy

(See tests/ directory)

1. **Unit Tests:**
   - Config loading
   - Memory operations
   - Validators
   - Response handler

2. **Integration Tests:**
   - Error analyzer (with mock API)
   - Project analyzer (with sample projects)
   - Tools (file ops, github ops)

3. **E2E Tests:**
   - Full chat flow
   - Error analysis flow
   - Project analysis flow

## Future Enhancements

- [ ] Web UI dashboard
- [ ] Multi-user team modes
- [ ] Plugin system for custom tools
- [ ] Prompt version control
- [ ] Analytics dashboard
- [ ] Voice interaction
- [ ] Integration with issue trackers
- [ ] Automated Dockerfile generation
- [ ] Cost estimation for deployments

---

**Design Principles Applied:**

1. **Single Responsibility** - Each class has one reason to change
2. **Open/Closed** - Open for extension (new tools), closed for modification
3. **Interface Segregation** - Small, focused interfaces (Tool base class)
4. **Dependency Injection** - Components receive dependencies
5. **DRY** - Prompts, error handling, logging centralized
