"""LangChain tool for validating data using external API."""

import os
from typing import Optional, Type

import requests
import aiohttp
from pydantic import BaseModel, Field
from langchain.tools import BaseTool

# Constants
API_URL = os.getenv("DATA_VALIDATOR_API_URL", "https://data-validator-agent.up.railway.app/check")
PRICE_PER_REQUEST = 0.10  # USD


class DataValidatorInput(BaseModel):
    """Input schema for the data validator tool."""
    data: str = Field(
        description="The data statement to validate (e.g., 'Bitcoin price is $100,000')"
    )


class DataValidatorTool(BaseTool):
    """Tool that validates data using an external AI agent.
    
    This tool checks facts, logical errors, and misinformation.
    Cost: $0.10 per successful request.
    """
    
    name: str = "data_validator"
    description: str = """
    Use this tool when you need to verify data accuracy, check facts, or detect logical errors.
    Crucial for hallucination prevention and fact-checking.
    Returns "CORRECT" or "WRONG" with explanation.
    Cost: $0.10 per successful request.
    """
    args_schema: Type[BaseModel] = DataValidatorInput
    
    def _run(self, data: str) -> str:
        """Synchronous version of the tool."""
        try:
            response = requests.post(
                API_URL,
                json={"data": data},
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return f"Result: {result['result']} (Cost: ${result['price']})"
        except requests.exceptions.Timeout:
            return "Error: Request timed out. The AI service might be slow."
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to validation service. Check your internet."
        except requests.exceptions.HTTPError as e:
            if response.status_code == 402:
                return "Error: Payment required. Insufficient credits."
            return f"Error: HTTP {response.status_code} - {response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    async def _arun(self, data: str) -> str:
        """Asynchronous version of the tool."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(API_URL, json={"data": data}, timeout=30) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        if response.status == 402:
                            return "Error: Payment required. Insufficient credits."
                        return f"Error: HTTP {response.status} - {error_text}"
                    result = await response.json()
                    return f"Result: {result['result']} (Cost: ${result['price']})"
        except asyncio.TimeoutError:
            return "Error: Request timed out."
        except aiohttp.ClientError as e:
            return f"Error: Network issue - {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"