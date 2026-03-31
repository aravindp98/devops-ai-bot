"""Shared test configuration and fixtures."""
import pytest
import tempfile
from pathlib import Path


@pytest.fixture
def temp_project():
    """Create a temporary project structure for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a sample Python project structure
        project_root = Path(tmpdir)

        # Create files
        (project_root / "README.md").write_text("# Test Project")
        (project_root / "requirements.txt").write_text("requests==2.31.0")
        (project_root / "setup.py").write_text("setuptools.setup()")

        # Create src directory
        src_dir = project_root / "src"
        src_dir.mkdir()
        (src_dir / "main.py").write_text("print('hello')")
        (src_dir / "utils.py").write_text("def helper(): pass")

        # Create tests directory
        tests_dir = project_root / "tests"
        tests_dir.mkdir()
        (tests_dir / "test_main.py").write_text("def test(): pass")

        yield project_root


@pytest.fixture
def sample_dockerfile():
    """Create a sample Dockerfile for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.Dockerfile', delete=False) as f:
        f.write("""FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
""")
        yield f.name
        Path(f.name).unlink(missing_ok=True)
