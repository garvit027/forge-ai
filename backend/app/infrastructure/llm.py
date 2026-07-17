import litellm
from typing import List, Dict, Any
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class LLMAdapter:
    def __init__(self, model_name: str = "gpt-4-turbo", api_key: str = None):
        self.model_name = model_name
        self.api_key = api_key or settings.OPENAI_API_KEY
        
    async def generate_response(self, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
        """
        Calls the LLM using LiteLLM to abstract away the specific provider API.
        """
        try:
            response = await litellm.acompletion(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                api_key=self.api_key
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM Generation failed: {e}")
            raise

    async def generate_json(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Forces JSON response if supported by model.
        """
        try:
            response = await litellm.acompletion(
                model=self.model_name,
                messages=messages,
                response_format={ "type": "json_object" },
                api_key=self.api_key
            )
            import json
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"LLM JSON Generation failed: {e}")
            raise
