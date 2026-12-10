"""
HTTP Communication Layer for GSIS.

A reusable, framework-independent HTTP client for data collection.
This module handles ONLY HTTP communication - no parsing or data extraction.

Architecture:
- HttpResponse: Structured response object (not tied to requests library)
- HttpError: Custom exceptions for different failure scenarios
- RateLimiter: Handles request rate limiting
- SessionManager: Manages HTTP sessions with retry logic
- HttpClient: Main client orchestrating all components

Each component has a single responsibility, making the code testable
and extensible for different use cases (scholarships, jobs, news, etc.)
"""
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from scraper.config.settings import config
from scraper.utils.logging import get_logger


# Module-level logger for HTTP operations
logger = get_logger(__name__)


# ============================================================================
# Response Object
# ============================================================================

@dataclass
class HttpResponse:
    """
    Structured HTTP response independent of the underlying library.
    
    This abstraction allows swapping the HTTP library (requests, httpx, aiohttp)
    without affecting code that consumes the responses.
    
    Attributes:
        url: The final URL after redirects
        status_code: HTTP status code
        headers: Response headers
        content: Raw response body as bytes
        text: Response body as string (decoded)
        elapsed_seconds: Time taken for the request
        redirect_count: Number of redirects followed
    """
    url: str
    status_code: int
    headers: dict[str, str]
    content: bytes
    text: str
    elapsed_seconds: float
    redirect_count: int = 0
    
    @property
    def is_success(self) -> bool:
        """Check if response indicates success (2xx)."""
        return 200 <= self.status_code < 300
    
    @property
    def is_redirect(self) -> bool:
        """Check if response is a redirect (3xx)."""
        return 300 <= self.status_code < 400
    
    @property
    def is_client_error(self) -> bool:
        """Check if response is a client error (4xx)."""
        return 400 <= self.status_code < 500
    
    @property
    def is_server_error(self) -> bool:
        """Check if response is a server error (5xx)."""
        return 500 <= self.status_code < 600


# ============================================================================
# Exceptions
# ============================================================================

class HttpError(Exception):
    """Base exception for HTTP-related errors."""
    
    def __init__(self, message: str, url: str = "") -> None:
        self.message = message
        self.url = url
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        if self.url:
            return f"{self.message} (URL: {self.url})"
        return self.message


class TimeoutError(HttpError):
    """Raised when a request times out."""
    pass


class ConnectionError(HttpError):
    """Raised when connection to the server fails."""
    pass


class TooManyRedirectsError(HttpError):
    """Raised when too many redirects occur."""
    pass


class HTTPStatusError(HttpError):
    """Raised when HTTP status code indicates an error."""
    
    def __init__(
        self,
        message: str,
        url: str,
        status_code: int,
        response_text: str = ""
    ) -> None:
        self.status_code = status_code
        self.response_text = response_text
        super().__init__(message, url)


class RateLimitError(HttpError):
    """Raised when rate limit is exceeded (429 status)."""
    
    def __init__(
        self,
        message: str,
        url: str,
        retry_after: Optional[int] = None
    ) -> None:
        self.retry_after = retry_after
        super().__init__(message, url)


# ============================================================================
# Rate Limiter
# ============================================================================

class RateLimiter:
    """
    Handles rate limiting between HTTP requests.
    
    Implements a simple token bucket algorithm to ensure requests
    don't exceed the configured rate limit.
    
    Why separate class?
    - Single responsibility: only handles rate limiting
    - Easy to test in isolation
    - Can be replaced with different implementations (Redis-based, etc.)
    """
    
    def __init__(self, min_delay: float = 1.0) -> None:
        """
        Initialize the rate limiter.
        
        Args:
            min_delay: Minimum seconds between requests
        """
        self.min_delay = min_delay
        self._last_request_time: float = 0
    
    def wait_if_needed(self) -> None:
        """Block if necessary to maintain rate limit."""
        now = time.time()
        elapsed = now - self._last_request_time
        
        if elapsed < self.min_delay:
            sleep_time = self.min_delay - elapsed
            logger.debug(f"Rate limiting: waiting {sleep_time:.2f}s")
            time.sleep(sleep_time)
        
        self._last_request_time = time.time()
    
    def reset(self) -> None:
        """Reset the rate limiter state."""
        self._last_request_time = 0


# ============================================================================
# Session Manager
# ============================================================================

class SessionManager:
    """
    Manages HTTP sessions with retry logic and connection pooling.
    
    Responsibilities:
    - Create and configure requests sessions
    - Implement retry strategy for transient failures
    - Handle connection pooling
    
    Why separate class?
    - Separates session lifecycle from request execution
    - Allows session reuse across multiple requests
    - Makes retry logic testable
    """
    
    def __init__(
        self,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
        timeout: int = 30
    ) -> None:
        """
        Initialize session manager.
        
        Args:
            max_retries: Maximum retry attempts for failed requests
            retry_backoff: Backoff multiplier between retries
            timeout: Request timeout in seconds
        """
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff
        self.timeout = timeout
        self._session: Optional[requests.Session] = None
    
    @property
    def session(self) -> requests.Session:
        """Lazily create and return the session."""
        if self._session is None:
            self._session = self._create_session()
        return self._session
    
    def _create_session(self) -> requests.Session:
        """Create a configured requests session."""
        session = requests.Session()
        
        # Configure retry strategy for transient failures
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=self.retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "HEAD"]
        )
        
        # Mount adapters for both HTTP and HTTPS
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def close(self) -> None:
        """Close the session and release resources."""
        if self._session is not None:
            self._session.close()
            self._session = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# ============================================================================
# HTTP Client (Main Entry Point)
# ============================================================================

class HttpClient:
    """
    Main HTTP client for making requests.
    
    Orchestrates SessionManager, RateLimiter, and response mapping
    to provide a clean, high-level interface for HTTP requests.
    
    Responsibilities:
    - Execute HTTP requests with proper error handling
    - Convert library-specific responses to HttpResponse
    - Manage rate limiting
    - Log all operations
    
    Why this design?
    - Returns HttpResponse (not requests.Response) - library independent
    - Custom exceptions provide meaningful error context
    - Rate limiting and session management are isolated
    - Easy to extend with new features
    """
    
    DEFAULT_USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    
    def __init__(
        self,
        timeout: Optional[int] = None,
        user_agent: Optional[str] = None,
        rate_limit_delay: float = 1.0,
        max_retries: int = 3
    ) -> None:
        """
        Initialize the HTTP client.
        
        Args:
            timeout: Request timeout in seconds
            user_agent: User-Agent header value
            rate_limit_delay: Minimum delay between requests
            max_retries: Maximum retry attempts
        """
        # Use config values as defaults, allow overrides
        self.timeout = timeout or config.scraper.request_timeout
        self.user_agent = user_agent or config.scraper.user_agent
        
        # Initialize components
        self._session_manager = SessionManager(
            max_retries=max_retries,
            timeout=self.timeout
        )
        self._rate_limiter = RateLimiter(min_delay=rate_limit_delay)
        
        # Track statistics
        self._request_count = 0
        self._total_elapsed = 0.0
    
    def get(
        self,
        url: str,
        params: Optional[dict] = None,
        headers: Optional[dict] = None,
        allow_redirects: bool = True,
        timeout: Optional[int] = None
    ) -> HttpResponse:
        """
        Perform an HTTP GET request.
        
        Args:
            url: Target URL
            params: Query parameters
            headers: Additional headers (merged with default headers)
            allow_redirects: Whether to follow redirects
            timeout: Override default timeout for this request
        
        Returns:
            HttpResponse: Structured response object
            
        Raises:
            TimeoutError: If request times out
            ConnectionError: If connection fails
            TooManyRedirectsError: If too many redirects
            RateLimitError: If rate limit exceeded (429)
            HTTPStatusError: For other HTTP error statuses
        """
        request_headers = self._build_headers(headers)
        request_timeout = timeout or self.timeout
        
        # Apply rate limiting
        self._rate_limiter.wait_if_needed()
        
        # Log request start
        logger.info(f"GET request started: {url}")
        
        try:
            start_time = time.time()
            
            response = self._session_manager.session.get(
                url=url,
                params=params,
                headers=request_headers,
                timeout=request_timeout,
                allow_redirects=allow_redirects
            )
            
            elapsed = time.time() - start_time
            
            # Update statistics
            self._request_count += 1
            self._total_elapsed += elapsed
            
            # Handle different status codes
            http_response = self._build_response(response, elapsed)
            self._handle_status(http_response, url)
            
            # Log success
            logger.info(
                f"GET request completed: {url} "
                f"[{http_response.status_code}] ({elapsed:.2f}s)"
            )
            
            return http_response
            
        except requests.Timeout as e:
            logger.error(f"GET request timed out: {url}")
            raise TimeoutError(f"Request timed out after {request_timeout}s", url) from e
            
        except requests.ConnectionError as e:
            logger.error(f"GET request connection failed: {url}")
            raise ConnectionError(f"Failed to connect to {url}", url) from e
            
        except requests.TooManyRedirects as e:
            logger.error(f"GET request too many redirects: {url}")
            raise TooManyRedirectsError("Too many redirects", url) from e
            
        except requests.HTTPError as e:
            logger.error(f"GET request HTTP error: {url} - {e}")
            raise self._convert_http_error(e, url)
    
    def _build_headers(self, custom_headers: Optional[dict]) -> dict:
        """Build request headers with defaults."""
        headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }
        
        if custom_headers:
            headers.update(custom_headers)
        
        return headers
    
    def _build_response(
        self,
        response: requests.Response,
        elapsed: float
    ) -> HttpResponse:
        """Convert requests.Response to our HttpResponse."""
        return HttpResponse(
            url=response.url,
            status_code=response.status_code,
            headers=dict(response.headers),
            content=response.content,
            text=response.text,
            elapsed_seconds=elapsed,
            redirect_count=len(response.history)
        )
    
    def _handle_status(self, response: HttpResponse, url: str) -> None:
        """Handle HTTP status codes and raise appropriate exceptions."""
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                "Rate limit exceeded",
                url,
                retry_after=int(retry_after) if retry_after else None
            )
        
        if response.is_server_error:
            raise HTTPStatusError(
                f"Server error: {response.status_code}",
                url,
                response.status_code,
                response.text[:500]
            )
        
        if response.is_client_error:
            raise HTTPStatusError(
                f"Client error: {response.status_code}",
                url,
                response.status_code,
                response.text[:500]
            )
    
    def _convert_http_error(
        self,
        error: requests.HTTPError,
        url: str
    ) -> HTTPStatusError:
        """Convert requests HTTPError to our custom exception."""
        response = error.response
        status_code = response.status_code if response else 0
        response_text = response.text[:500] if response else ""
        
        return HTTPStatusError(
            f"HTTP error: {status_code}",
            url,
            status_code,
            response_text
        )
    
    @property
    def request_count(self) -> int:
        """Get total number of requests made."""
        return self._request_count
    
    @property
    def average_response_time(self) -> float:
        """Get average response time in seconds."""
        if self._request_count == 0:
            return 0.0
        return self._total_elapsed / self._request_count
    
    def close(self) -> None:
        """Close all resources."""
        self._session_manager.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()