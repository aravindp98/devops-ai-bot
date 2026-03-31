"""NVIDIA API client for AI interactions."""
import requests
import time
from typing import Optional, List, Dict, Any
from src.config import get_config
from src.utils.logger import get_logger
from src.utils.validators import validate_api_key, validate_url, validate_model_name

logger = get_logger(__name__)


class NvidiaAPIError(Exception):
    """NVIDIA API error."""
    pass


class NvidiaClient:
    """Client for NVIDIA NIM API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Initialize NVIDIA API client.

        Args:
            api_key: NVIDIA API key (uses config if not provided)
            api_url: API endpoint URL
            model: Model name (uses config if not provided)

        Raises:
            NvidiaAPIError: If required credentials are missing
        """
        config = get_config()

        self.api_key = api_key or config.nvidia_api_key
        self.api_url = api_url or config.nvidia_api_url
        self.model = model or config.nvidia_model

        # Validate configuration
        try:
            self.api_key = validate_api_key(self.api_key)
            self.api_url = validate_url(self.api_url)
            self.model = validate_model_name(self.model)
        except ValueError as e:
            raise NvidiaAPIError(f"Invalid configuration: {e}")

        self.max_retries = 3
        self.retry_delay = 2  # seconds
        self.timeout = 180  # 3 minutes - NVIDIA API can be slow

        logger.info(f"Initialized NVIDIA client with model: {self.model}")

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
    ) -> str:
        """
        Get chat completion from NVIDIA API.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0-2)
            top_p: Nucleus sampling parameter

        Returns:
            AI response text

        Raises:
            NvidiaAPIError: If API call fails
        """
        config = get_config()

        # Use config defaults if not provided
        max_tokens = max_tokens or config.max_tokens
        temperature = temperature or config.temperature
        top_p = top_p or config.top_p

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        logger.debug(f"Calling NVIDIA API with {len(messages)} messages")

        # Retry logic
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.api_url,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout,
                )

                # Check for errors
                if response.status_code == 401:
                    raise NvidiaAPIError(
                        "Unauthorized - Invalid API key. Check your NVIDIA_API_KEY."
                    )
                elif response.status_code == 429:
                    # Rate limit - wait and retry
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (2 ** attempt)
                        logger.warning(
                            f"Rate limited, waiting {wait_time}s before retry"
                        )
                        time.sleep(wait_time)
                        continue
                    raise NvidiaAPIError("Rate limit exceeded")
                elif response.status_code >= 500:
                    # Server error - wait and retry
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (2 ** attempt)
                        logger.warning(
                            f"Server error, waiting {wait_time}s before retry"
                        )
                        time.sleep(wait_time)
                        continue
                    raise NvidiaAPIError(f"Server error: {response.status_code}")
                elif response.status_code != 200:
                    raise NvidiaAPIError(
                        f"API error {response.status_code}: {response.text}"
                    )

                # Parse response
                data = response.json()
                if "choices" not in data or len(data["choices"]) == 0:
                    raise NvidiaAPIError("Invalid response format from API")

                content = data["choices"][0].get("message", {}).get("content", "")
                if not content:
                    raise NvidiaAPIError("Empty response from API")

                logger.debug("Successfully received response from NVIDIA API")
                return content

            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    logger.warning(f"Timeout, retrying... (attempt {attempt + 1})")
                    time.sleep(self.retry_delay)
                    continue
                raise NvidiaAPIError("Request timeout after retries")

            except requests.exceptions.ConnectionError as e:
                if attempt < self.max_retries - 1:
                    logger.warning(f"Connection error, retrying... (attempt {attempt + 1})")
                    time.sleep(self.retry_delay)
                    continue
                raise NvidiaAPIError(f"Connection error: {e}")

            except Exception as e:
                logger.error(f"Unexpected error in API call: {e}")
                raise NvidiaAPIError(f"Unexpected error: {e}")

        raise NvidiaAPIError("Failed after all retries")

    def test_connection(self) -> bool:
        """
        Test API connection and authentication.

        Returns:
            True if connection successful

        Raises:
            NvidiaAPIError: If connection fails
        """
        try:
            logger.info("Testing NVIDIA API connection...")
            test_messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'connection successful'"},
            ]
            response = self.chat_completion(test_messages, max_tokens=10)
            logger.info("[OK] NVIDIA API connection successful")
            return True
        except NvidiaAPIError as e:
            logger.error(f"[FAILED] NVIDIA API connection failed: {e}")
            raise


def get_nvidia_client() -> NvidiaClient:
    """Get or create global NVIDIA API client."""
    if not hasattr(get_nvidia_client, "_instance"):
        get_nvidia_client._instance = NvidiaClient()
    return get_nvidia_client._instance
