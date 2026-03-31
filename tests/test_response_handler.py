"""Tests for AI response handling."""
from src.ai.response_handler import ResponseHandler


def test_format_for_display():
    """Test response formatting."""
    response = "  Hello\n\n  World  "
    formatted = ResponseHandler.format_for_display(response)

    # Should clean up whitespace
    assert formatted.startswith("Hello")
    assert "World" in formatted


def test_extract_steps():
    """Test extracting numbered steps."""
    response = """
Here's how to do it:
1. First step
2. Second step
3. Third step
Done!
"""
    steps = ResponseHandler.extract_steps(response)

    assert len(steps) == 3
    assert steps[0] == "First step"
    assert steps[2] == "Third step"


def test_extract_code_blocks():
    """Test extracting code blocks."""
    response = """
Here's the code:

```python
def hello():
    print("Hello")
```

And another:

```bash
echo "test"
```
"""
    blocks = ResponseHandler.extract_code_blocks(response)

    assert len(blocks) == 2
    assert blocks[0]["language"] == "python"
    assert blocks[1]["language"] == "bash"
    assert "print" in blocks[0]["code"]


def test_extract_key_points():
    """Test extracting bold key points."""
    response = """
Important findings:
- **Key Point 1** is critical
- **Key Point 2** needs attention
- Regular text here
"""
    key_points = ResponseHandler.extract_key_points(response)

    assert len(key_points) >= 2
    assert "Key Point 1" in key_points
    assert "Key Point 2" in key_points


def test_is_error_response():
    """Test error detection."""
    error_response = "This error occurred because the connection failed"
    assert ResponseHandler.is_error_response(error_response) is True

    normal_response = "Here's how to check your configuration"
    assert ResponseHandler.is_error_response(normal_response) is False


def test_summarize():
    """Test summarization."""
    long_response = """
This is a very long response that contains a lot of information.
The first sentence is the most important.
It describes the key concept that needs understanding.
And there's much more detail following.
"""
    summary = ResponseHandler.summarize(long_response, max_length=100)

    # Should be shorter
    assert len(summary) < len(long_response)
    assert len(summary) <= 100
    assert "first sentence" in summary.lower() or "important" in summary.lower()
