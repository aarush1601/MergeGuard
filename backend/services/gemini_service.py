import os

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

class GeminiService:

    def __init__(self):
        env_path = Path(__file__).resolve().parents[2] / ".env"
        load_dotenv(env_path)

        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_MODEL")

        if not api_key:
            raise ValueError("Gemini API key not found")

        if not self.model:
            raise ValueError("Gemini model not configured")

        if not api_key:
            raise ValueError("Gemini API key not found")

        if not self.model:
            raise ValueError("Gemini model not configured")

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=30000)
            )

    def generate(self, prompt):
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response")

        return response.text