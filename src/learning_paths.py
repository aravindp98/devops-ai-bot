"""Step-by-step learning paths for DevOps concepts."""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class LearningLevel(Enum):
    """Learning progression levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass
class Lesson:
    """A single lesson in a learning path."""
    id: str
    title: str
    description: str
    key_concepts: List[str]
    learning_outcomes: List[str]  # What they'll be able to do
    content: str  # Main teaching content
    working_example: str  # Code/command example
    practice_tasks: List[str]  # What to try
    common_mistakes: List[str]  # What people get wrong
    next_lesson_id: Optional[str] = None
    prerequisite_ids: List[str] = field(default_factory=list)
    estimated_time: str = "5-10 minutes"
    difficulty: LearningLevel = LearningLevel.BEGINNER
    sources: List[str] = field(default_factory=list)  # URLs to official docs


@dataclass
class LearningPath:
    """A complete learning path (collection of lessons)."""
    id: str
    title: str
    description: str
    target_level: LearningLevel
    lessons: List[Lesson]
    estimated_total_time: str
    prerequisites: List[str]  # What should you know first


class LearningPathEngine:
    """Manages step-by-step learning paths."""

    def __init__(self):
        """Initialize learning paths."""
        self.paths: Dict[str, LearningPath] = {}
        self.lessons: Dict[str, Lesson] = {}
        self.user_progress: Dict[str, Dict[str, Any]] = {}  # Track user progress
        self._initialize_paths()

    def _initialize_paths(self):
        """Initialize core learning paths."""

        # DOCKER LEARNING PATH
        docker_intro = Lesson(
            id="docker-intro-what-is",
            title="What is Docker? (The Lunchbox Analogy)",
            description="Understand Docker using a simple everyday analogy",
            difficulty=LearningLevel.BEGINNER,
            key_concepts=[
                "Containers - sealed packages for apps",
                "Images - blueprints for containers",
                "Reproducibility - same everywhere"
            ],
            learning_outcomes=[
                "Explain Docker to a friend",
                "Understand why Docker matters",
                "Know difference between image and container"
            ],
            content="""
## Docker Explained Simply

Imagine you made a perfect sandwich at home. You want to send it to your friend.

**Without Docker:**
- You tell friend: "Get whole wheat bread, add turkey, tomatoes, mayo..."
- Friend's grocery store might not have same bread
- They add extra lettuce by accident
- Sandwich is different!

**With Docker:**
- You seal sandwich in airtight container with everything inside
- Container goes to friend unchanged
- Friend opens it - SAME sandwich!

**That's Docker!**

Your app is the "sandwich". Docker is the "sealed container".

### Why This Matters
- Your code on laptop might need Python 3.9, Flask 2.0, PostgreSQL
- On server, different versions might be installed
- Without Docker: "Works on my machine" problem
- With Docker: Works EVERYWHERE, same way

### The Key Idea
> **Same Docker image = Same behavior everywhere**
> (Laptop, Server, AWS, Coworker's machine)
""",
            working_example="""
# Docker command to see images you have
docker images

# Docker command to run a container
docker run -d nginx

# See running containers
docker ps
""",
            practice_tasks=[
                "Run: docker run hello-world",
                "Run: docker ps -a (see all containers)",
                "Explain Docker to someone in your own words"
            ],
            common_mistakes=[
                "Thinking container = virtual machine (it's lighter!)",
                "Thinking image changes when container runs (it doesn't)",
                "Deleting container deletes the image (they're separate)"
            ],
            next_lesson_id="docker-why-containers",
            sources=[
                "https://docs.docker.com/get-started/overview/",
                "https://docs.docker.com/engine/docker-overview/"
            ]
        )

        docker_why = Lesson(
            id="docker-why-containers",
            title="Why Do We Need Containers? (The Problem Docker Solves)",
            description="Understand the problem Docker solves and why DevOps needs it",
            difficulty=LearningLevel.BEGINNER,
            key_concepts=[
                "Dependency hell - version conflicts",
                "Environment consistency - same code, different servers",
                "Isolation - apps don't interfere"
            ],
            learning_outcomes=[
                "Explain why Docker changed DevOps",
                "Understand dependency management",
                "Know how containers solve isolation"
            ],
            content="""
## The Problem Before Docker

### Scenario: You built an app
Your app needs:
- Python 3.9
- MySQL 8.0
- Redis 6.0
- Node.js 16

### On Your Laptop
- You install all these
- Your app works perfectly
- You commit code to GitHub

### On Production Server
- Server has different versions
- Python 3.8 (you needed 3.9!)
- MySQL 8.1 (slightly different!)
- Redis configs are different
- Your app BREAKS

### This Happened To Everyone!

Developers say: "It works on my machine!"
Operations says: "Not my problem, you test it!"

### The Real Problem
Servers, laptops, AWS, staging - all different:
- Different OS versions
- Different installed packages
- Different global settings
- Different versions of everything

### Docker's Solution

Package EVERYTHING together:
✅ Your code
✅ Python 3.9 (exact version)
✅ MySQL 8.0 (exact version)
✅ Redis 6.0 (exact version)
✅ All configurations
✅ All libraries

All in ONE sealed container.

**Result:** Same container runs same everywhere!

### Why This Changed DevOps
Before: Ops needed to manually match environments
After: Everyone ships the same container
""",
            working_example="""
# Without Docker: "My laptop has Python 3.9"
python --version  # Maybe 3.8 on server?

# With Docker: "My image has Python 3.9 locked in"
FROM python:3.9
# Even if server has 3.8, container has 3.9
""",
            practice_tasks=[
                "List all versions on your laptop (python --version, node -v, etc)",
                "Ask: what if server has different versions?",
                "Understand why consistency matters for production"
            ],
            common_mistakes=[
                "Thinking Docker is about security (it's about consistency)",
                "Thinking Docker is slow (it's actually fast)",
                "Thinking you compress app into one file (not quite)"
            ],
            prerequisite_ids=["docker-intro-what-is"],
            next_lesson_id="docker-dockerfile-build",
            sources=["https://docs.docker.com/get-started/"]
        )

        docker_dockerfile = Lesson(
            id="docker-dockerfile-build",
            title="Writing Your First Dockerfile",
            description="Create a Dockerfile - the recipe for your app",
            difficulty=LearningLevel.BEGINNER,
            key_concepts=[
                "Dockerfile - recipe/blueprint",
                "Layers - each instruction creates a layer",
                "Build process - executing Dockerfile"
            ],
            learning_outcomes=[
                "Write a basic Dockerfile",
                "Understand each Dockerfile instruction",
                "Build and run your own Docker image"
            ],
            content="""
## Dockerfile = Recipe for Your App

Think of Dockerfile like a cooking recipe:

```
Recipe: Chocolate Cake
=======================
1. Start with: Flour base
2. Add: Sugar and butter
3. Add: Eggs and vanilla
4. Mix everything
5. Bake at 350°F for 30 min
6. Serve with: Frosting
```

Dockerfile style:
```
FROM flour-base
ADD sugar butter
ADD eggs vanilla
RUN mix everything
RUN bake 350F 30min
CMD serve-with frosting
```

## Common Dockerfile Instructions

### FROM - "Start with..."
```dockerfile
FROM python:3.9
```
Means: "Start with official Python 3.9 image"

Why: Saves you from installing Python from scratch

### RUN - "Execute this command"
```dockerfile
RUN pip install flask
```
Means: Install Flask library

Why: Installed during build, already in image

### COPY - "Add this file"
```dockerfile
COPY app.py /app/app.py
```
Means: Copy your app code into image

Why: Image needs your actual code!

### EXPOSE - "Allow this port"
```dockerfile
EXPOSE 5000
```
Means: This app listens on port 5000

Why: Documents to users what port to use

### CMD - "When container starts, run this"
```dockerfile
CMD ["python", "app.py"]
```
Means: Start the Python app

Why: this is the main thing the container does

## Building Layers (Important!)

Each instruction creates a layer:

```
Layer 1 (FROM python:3.9)
  ↓
Layer 2 (RUN pip install flask)
  ↓
Layer 3 (COPY app.py)
  ↓
Layer 4 (CMD ["python", "app.py"])

Final Image = All layers stacked
```

**Important:** Docker caches layers!
- If you change app.py (Layer 3)
- Docker reuses Layer 1 & 2 (fast!)
- Only rebuilds Layer 3 onward

**Real Consequence:**
Put things that CHANGE at the BOTTOM
Put things that DON'T change at the TOP
""",
            working_example="""
# Simple Flask app Dockerfile
FROM python:3.9

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install -r requirements.txt

# Copy app code
COPY . .

# Expose port
EXPOSE 5000

# Run app
CMD ["python", "app.py"]

# Build it
# docker build -t my-flask-app .

# Run it
# docker run -p 5000:5000 my-flask-app
""",
            practice_tasks=[
                "Create your first Dockerfile (see example above)",
                "Understand each line of the Dockerfile",
                "Run: docker build -t test-app .",
                "Run: docker run test-app",
                "Modify Flask app and rebuild (watch layer caching)"
            ],
            common_mistakes=[
                "Forgetting FROM (must start with a base image)",
                "COPY before RUN install (puts changing code in early layer)",
                "Not understanding WORKDIR (changes where commands run)",
                "Thinking each RUN is separate container (they're cached layers)"
            ],
            prerequisite_ids=["docker-intro-what-is", "docker-why-containers"],
            next_lesson_id="docker-image-container-diff",
            sources=["https://docs.docker.com/engine/reference/builder/"]
        )

        # Create path
        docker_path = LearningPath(
            id="docker-beginner",
            title="Docker for Beginners",
            description="Learn Docker from scratch - understand containers, images, Dockerfiles",
            target_level=LearningLevel.BEGINNER,
            lessons=[docker_intro, docker_why, docker_dockerfile],
            estimated_total_time="30-45 minutes",
            prerequisites=["Basic idea of programming or your app"]
        )

        # Store lessons
        for lesson in [docker_intro, docker_why, docker_dockerfile]:
            self.lessons[lesson.id] = lesson

        # Store path
        self.paths[docker_path.id] = docker_path

    def get_path(self, path_id: str) -> Optional[LearningPath]:
        """Get a learning path."""
        return self.paths.get(path_id)

    def get_lesson(self, lesson_id: str) -> Optional[Lesson]:
        """Get a specific lesson."""
        return self.lessons.get(lesson_id)

    def start_path(self, user_id: str, path_id: str) -> Optional[Lesson]:
        """Start learning a path."""
        path = self.get_path(path_id)
        if not path:
            return None

        first_lesson = path.lessons[0] if path.lessons else None
        if first_lesson:
            self.user_progress[user_id] = {
                "path_id": path_id,
                "current_lesson_id": first_lesson.id,
                "completed_lessons": [],
                "started_at": str(__import__('datetime').datetime.now())
            }
        return first_lesson

    def complete_lesson(self, user_id: str, lesson_id: str) -> Optional[Lesson]:
        """Mark lesson as complete and get next."""
        if user_id not in self.user_progress:
            return None

        progress = self.user_progress[user_id]
        progress["completed_lessons"].append(lesson_id)
        progress["current_lesson_id"] = lesson_id

        lesson = self.get_lesson(lesson_id)
        if lesson and lesson.next_lesson_id:
            return self.get_lesson(lesson.next_lesson_id)
        return None

    def get_user_progress(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user's learning progress."""
        return self.user_progress.get(user_id)


def get_learning_engine() -> LearningPathEngine:
    """Get or create global learning engine."""
    if not hasattr(get_learning_engine, "_instance"):
        get_learning_engine._instance = LearningPathEngine()
    return get_learning_engine._instance
