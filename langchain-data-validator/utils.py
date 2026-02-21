"""Utility functions for the data validator tool."""

import os
from typing import Dict, Any


def get_api_url() -> str:
    """Get the API URL from environment or use default."""
    return os.getenv("DATA_VALIDATOR_API_URL", "https://data-validator-agent.up.railway.app/check")


def format_response(result: Dict[str, Any]) -> str:
    """Format the API response into a human-readable string."""
    return f"Result: {result['result']} (Cost: ${result['price']})"