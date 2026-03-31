"""Tests for memory system."""
import json
import tempfile
from pathlib import Path
import pytest
from src.memory.store import Memory


@pytest.fixture
def temp_memory():
    """Create a temporary memory directory for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Memory(memory_dir=tmpdir)


def test_memory_initialization(temp_memory):
    """Test memory system initializes with required files."""
    assert temp_memory.conversations_file.exists()
    assert temp_memory.errors_file.exists()
    assert temp_memory.analyses_file.exists()
    assert temp_memory.metadata_file.exists()


def test_add_conversation(temp_memory):
    """Test adding conversations to memory."""
    entry = temp_memory.add_conversation(
        user_message="Hello",
        ai_response="Hi there!",
        mode="chat"
    )

    assert entry["user_message"] == "Hello"
    assert entry["ai_response"] == "Hi there!"
    assert entry["mode"] == "chat"
    assert "timestamp" in entry

    # Verify stored
    conversations = temp_memory.get_conversations()
    assert len(conversations) == 1
    assert conversations[0]["user_message"] == "Hello"


def test_add_error(temp_memory):
    """Test adding errors to memory."""
    entry = temp_memory.add_error(
        error_message="Connection refused",
        error_type="network",
        explanation="Port not open",
        solution="Check firewall"
    )

    assert entry["error_type"] == "network"
    assert entry["error_message"] == "Connection refused"
    assert entry["explanation"] == "Port not open"

    # Verify stored
    errors = temp_memory.get_errors()
    assert len(errors) == 1
    assert errors[0]["error_type"] == "network"


def test_get_errors_by_type(temp_memory):
    """Test filtering errors by type."""
    temp_memory.add_error("Error 1", "syntax")
    temp_memory.add_error("Error 2", "runtime")
    temp_memory.add_error("Error 3", "syntax")

    syntax_errors = temp_memory.get_errors("syntax")
    assert len(syntax_errors) == 2

    runtime_errors = temp_memory.get_errors("runtime")
    assert len(runtime_errors) == 1


def test_save_and_get_analysis(temp_memory):
    """Test analysis caching."""
    result = {"stack": "Python", "status": "good"}

    temp_memory.save_analysis(
        "/path/to/project",
        "tech_stack",
        result
    )

    cached = temp_memory.get_analysis("/path/to/project", "tech_stack")
    assert cached == result


def test_conversation_limit(temp_memory):
    """Test conversation retrieval with limit."""
    # Add 10 conversations
    for i in range(10):
        temp_memory.add_conversation(f"Message {i}", f"Response {i}")

    # Get recent conversations with limit
    conversations = temp_memory.get_conversations(limit=5)
    assert len(conversations) == 5
    # Should be the last 5 added
    assert conversations[0]["user_message"] == "Message 5"
    assert conversations[-1]["user_message"] == "Message 9"


def test_metadata(temp_memory):
    """Test metadata operations."""
    temp_memory.update_metadata({"team": "DevOps", "version": "1.0"})

    metadata = temp_memory.get_metadata()
    assert metadata["team"] == "DevOps"
    assert "created_at" in metadata
    assert "last_updated" in metadata


def test_clear_all(temp_memory):
    """Test clearing all memory."""
    temp_memory.add_conversation("Hello", "Hi")
    temp_memory.add_error("Error", "type")

    temp_memory.clear_all()

    assert temp_memory.get_conversations() == []
    assert temp_memory.get_errors() == []
