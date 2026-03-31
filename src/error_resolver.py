"""Error resolution system with step-by-step debugging guides."""
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import re


@dataclass
class ErrorPattern:
    """Pattern to match errors."""
    id: str
    error_regex: str  # Regex to match this error
    error_keywords: List[str]  # Keywords to match
    common_name: str  # What we call this error
    frequency: str  # How common ("very common", "common", "rare")


@dataclass
class ErrorSolution:
    """Complete solution for an error."""
    error_pattern_id: str
    title: str
    explanation: str  # Why did this happen? (explain like 10yr old)
    root_causes: List[str]  # What actually went wrong
    solutions: List[str]  # Step-by-step fixes (ordered by likelihood)
    verification: str  # How to verify the fix works
    prevention: str  # How to avoid in future
    related_concepts: List[str]  # Concepts to understand
    official_source: str  # Reference to official docs
    example_scenario: str  # Real example


class ErrorResolver:
    """Helps debug and resolve errors with guidance."""

    def __init__(self):
        """Initialize error resolver."""
        self.patterns: Dict[str, ErrorPattern] = {}
        self.solutions: Dict[str, ErrorSolution] = {}
        self._initialize_common_errors()

    def _initialize_common_errors(self):
        """Initialize patterns and solutions for common errors."""

        # DOCKER ERRORS
        docker_image_not_found = ErrorPattern(
            id="docker-image-not-found",
            error_regex=r"(no such image|image .* not found|Error response from daemon)",
            error_keywords=["image", "not found", "no such"],
            common_name="Docker Image Not Found",
            frequency="very common"
        )

        docker_image_not_found_solution = ErrorSolution(
            error_pattern_id="docker-image-not-found",
            title="Docker Image Not Found - How to Fix",
            explanation="""
You asked Docker to run an image that doesn't exist on your computer.

Think of it like trying to open a book that's not in your library.
""",
            root_causes=[
                "Image not downloaded to your computer yet",
                "Typo in image name",
                "Image for different architecture (ARM vs x86)",
                "Image is private and you're not logged in"
            ],
            solutions=[
                """
Solution 1: Download the image first
$ docker pull nginx:latest
This downloads the official Nginx image

Then run it:
$ docker run nginx:latest
""",
                """
Solution 2: Check if image exists
$ docker images
This shows all images on your computer.

Look for the image you want. If it's not there, docker pull it first.
""",
                """
Solution 3: Check for typos
Did you type it right?
✅ docker run nginx
❌ docker run ngnix (typo!)
❌ docker run Nginx (wrong case)
"""
            ],
            verification="""
After the fix:
$ docker run --rm ubuntu echo "Hello"
This runs ubuntu image, prints "Hello", and deletes the container.

If you see "Hello" printed, it worked!
""",
            prevention="""
1. Always pull first if not sure: docker pull <image>
2. Double-check spelling
3. For official images, use: docker run <name>
4. For private images, login first: docker login

Pro tip: Use `docker images | grep <name>` to search
""",
            related_concepts=[
                "Docker registry (where images live)",
                "docker pull (downloading images)",
                "Image naming conventions"
            ],
            official_source="https://docs.docker.com/engine/reference/commandline/run/",
            example_scenario="""
Student tried:
$ docker run myweb
Error: Unable to find image 'myweb:latest' locally

Problem: Image was named 'my-web' not 'myweb'

Fix:
$ docker pull my-web
$ docker run my-web

Lesson: Always double-check image names!
"""
        )

        self.patterns[docker_image_not_found.id] = docker_image_not_found
        self.solutions[docker_image_not_found.id] = docker_image_not_found_solution

        # CONNECTION REFUSED ERROR
        connection_refused = ErrorPattern(
            id="connection-refused",
            error_regex=r"(connection refused|ECONNREFUSED|Failed to connect|Connection refused)",
            error_keywords=["connection", "refused", "refused", "connect"],
            common_name="Connection Refused",
            frequency="very common"
        )

        connection_refused_solution = ErrorSolution(
            error_pattern_id="connection-refused",
            title="Connection Refused - Server Not Listening",
            explanation="""
You tried to talk to a server, but it's not listening.

Like calling a friend - if they don't pick up the phone, connection is refused.
""",
            root_causes=[
                "Server/application is not running",
                "Server is running but on different port",
                "Firewall is blocking the connection",
                "Server crashed",
                "Wrong IP address or hostname"
            ],
            solutions=[
                """
Solution 1: Start the server first
Make sure your app is running!

For example, Flask app:
$ python app.py
This starts the Flask server

Then open http://localhost:5000
""",
                """
Solution 2: Check what port it's running on
You started server on port 8000 but tried port 5000?

When you start Flask:
$ python app.py
It says: "Running on http://127.0.0.1:5000/"

Use that port!
""",
                """
Solution 3: Check if port is in use
$ netstat -tlnp | grep 5000
(On Linux/Mac)

Shows if something is using port 5000.

If nothing uses it, your app needs to start.
If something else uses it, use different port:
$ python app.py --port 8000
""",
                """
Solution 4: Check firewall
Maybe firewall blocks it?

Try: telnet localhost 5000
If it connects, firewall is OK.
If it doesn't, firewall might block it.
"""
            ],
            verification="""
After fix, your app should:
1. Be running: $ ps aux | grep app
2. Be listening on a port: $ netstat -tlnp
3. Accept connections: $ curl http://localhost:5000

If you see a response (not "connection refused"), it worked!
""",
            prevention="""
1. ALWAYS start your server before connecting
2. Use localhost not 127.0.0.1 for development
3. Check ports don't conflict: netstat -tlnp
4. Add logging to see when server starts

In your Flask app:
if __name__ == "__main__":
    print("Server starting on 5000...")  # Tell users!
    app.run(port=5000)
""",
            related_concepts=[
                "Ports (0-65535)",
                "Localhost/127.0.0.1",
                "TCP/IP basics",
                "Port forwarding"
            ],
            official_source="https://docs.python-requests.org/en/latest/user/advanced/",
            example_scenario="""
Student built a Flask app:
$ python app.py  # Starts server

Opened browser: http://localhost:5000
Got: Connection refused

Forgot to wait for server startup message!

Should see:
 * Running on http://127.0.0.1:5000

Then refresh browser = works!

Lesson: Check console output before calling!
"""
        )

        self.patterns[connection_refused.id] = connection_refused
        self.solutions[connection_refused.id] = connection_refused_solution

        # Module not found error
        module_not_found = ErrorPattern(
            id="module-not-found",
            error_regex=r"(ModuleNotFoundError|ImportError|No module named)",
            error_keywords=["module", "not found", "importerror"],
            common_name="Module Not Found",
            frequency="very common"
        )

        module_not_found_solution = ErrorSolution(
            error_pattern_id="module-not-found",
            title="Module Not Found - Missing Dependency",
            explanation="""
Your code tried to import a package that's not installed.

Like trying to read a book that's not in the library.
""",
            root_causes=[
                "Package never installed",
                "Package installed in different Python version",
                "Virtual environment not activated",
                "Package name is different",
                "Package version conflict"
            ],
            solutions=[
                """
Solution 1: Install the package
$ pip install flask

Replace 'flask' with whatever module you need.

This downloads and installs the package.
""",
                """
Solution 2: Check if Python is running right
$ python --version
$ pip --version

These should show Python 3.9+ for modern code.

If pip is different Python than python:
$ python -m pip install flask
This forces pip to use the right Python.
""",
                """
Solution 3: Activate virtual environment
If you use virtual env (recommended!):

$ source venv/bin/activate  # Linux/Mac
$ venv\\Scripts\\activate  # Windows

Then: $ pip install flask
""",
                """
Solution 4: Install from requirements.txt
If project has requirements.txt:
$ pip install -r requirements.txt

This installs all packages listed.
"""
            ],
            verification="""
After install, try importing:
$ python -c "import flask; print(flask.__version__)"

If you see a version number, it worked!
""",
            prevention="""
1. Always use requirements.txt:
   $ pip freeze > requirements.txt

2. For teams, keep requirements.txt updated:
   $ pip install -r requirements.txt (at start)
   $ pip freeze > requirements.txt (when done)

3. Use virtual environments:
   $ python -m venv venv
   $ source venv/bin/activate
""",
            related_concepts=[
                "pip (Python package manager)",
                "Virtual environments",
                "requirements.txt",
                "Python sys.path"
            ],
            official_source="https://docs.python.org/3/tutorial/modules.html",
            example_scenario="""
Student wrote:
import numpy as np

Got: ModuleNotFoundError: No module named 'numpy'

But forgot to install numpy first!

Fix:
$ pip install numpy

Now import works!

Lesson: Install before import!
"""
        )

        self.patterns[module_not_found.id] = module_not_found
        self.solutions[module_not_found.id] = module_not_found_solution

    def find_error_solution(self, error_message: str) -> Optional[Tuple[ErrorPattern, ErrorSolution]]:
        """Find matching error pattern and solution."""
        error_lower = error_message.lower()

        # Try keyword matching first (fastest)
        for pattern_id, pattern in self.patterns.items():
            for keyword in pattern.error_keywords:
                if keyword in error_lower:
                    return (pattern, self.solutions.get(pattern_id))

        # Try regex matching (slower but more precise)
        for pattern_id, pattern in self.patterns.items():
            if re.search(pattern.error_regex, error_message, re.IGNORECASE):
                return (pattern, self.solutions.get(pattern_id))

        return None

    def explain_error_simply(self, error_message: str) -> Optional[str]:
        """Get simple explanation of error (like explaining to 10yr old)."""
        result = self.find_error_solution(error_message)
        if not result:
            return None

        pattern, solution = result
        return solution.explanation if solution else None

    def get_step_by_step_fix(self, error_message: str) -> Optional[str]:
        """Get detailed step-by-step fix."""
        result = self.find_error_solution(error_message)
        if not result:
            return None

        pattern, solution = result
        if not solution:
            return None

        steps = "\n\n".join(solution.solutions)
        return steps

    def get_how_to_prevent(self, error_message: str) -> Optional[str]:
        """Get prevention tips."""
        result = self.find_error_solution(error_message)
        if not result:
            return None

        pattern, solution = result
        return solution.prevention if solution else None


def get_error_resolver() -> ErrorResolver:
    """Get or create global error resolver."""
    if not hasattr(get_error_resolver, "_instance"):
        get_error_resolver._instance = ErrorResolver()
    return get_error_resolver._instance
