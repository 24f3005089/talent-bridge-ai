import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BaseAgent")

class BaseAgent:
    def __init__(self, name: str, instructions: str, mock_data_generator=None):
        self.name = name
        self.instructions = instructions
        self.mock_data_generator = mock_data_generator

    def execute(self, prompt: str, api_key: str = None, context: dict = None) -> dict:
        """
        Executes the agent's logic. If api_key is provided, it calls the Gemini API.
        Otherwise, it falls back to the high-fidelity mock generator.
        """
        logger.info(f"Agent '{self.name}' executing task...")
        
        # Build prompt incorporating agent instructions
        full_prompt = f"{self.instructions}\n\nTask Input:\n{prompt}"
        
        if api_key:
            try:
                # Call Gemini API directly via HTTP (avoiding dependency issues)
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                headers = {"Content-Type": "application/json"}
                payload = {
                    "contents": [{
                        "parts": [{"text": full_prompt}]
                    }],
                    "generationConfig": {
                        "responseMimeType": "application/json" if "json" in self.instructions.lower() else "text/plain"
                    }
                }
                
                response = requests.post(url, headers=headers, json=payload, timeout=15)
                response.raise_for_status()
                res_data = response.json()
                
                content_text = res_data["candidates"][0]["content"]["parts"][0]["text"]
                
                # If we expect JSON, try parsing it
                if "json" in self.instructions.lower():
                    try:
                        # Clean markdown json formatting if LLM returned it
                        cleaned_text = content_text.strip()
                        if cleaned_text.startswith("```json"):
                            cleaned_text = cleaned_text[7:]
                        if cleaned_text.endswith("```"):
                            cleaned_text = cleaned_text[:-3]
                        return {"status": "success", "result": json.loads(cleaned_text.strip()), "logs": [f"Agent {self.name} successfully called Gemini API."]}
                    except json.JSONDecodeError:
                        return {"status": "partial_success", "result": content_text, "logs": [f"Agent {self.name} API response was not valid JSON, returned raw text."]}
                
                return {"status": "success", "result": content_text, "logs": [f"Agent {self.name} completed successfully."]}
                
            except Exception as e:
                logger.error(f"Error calling Gemini API for agent {self.name}: {str(e)}")
                # Fail gracefully by falling back to mock generator
                if self.mock_data_generator:
                    mock_res = self.mock_data_generator(prompt, context)
                    mock_res["logs"].insert(0, f"Gemini API Call failed ({str(e)}). Fell back to mock generator.")
                    return mock_res
                return {"status": "error", "error": str(e), "logs": [f"Gemini API call failed: {str(e)}"]}
        else:
            # Fallback to high-quality mock data generator
            if self.mock_data_generator:
                return self.mock_data_generator(prompt, context)
            return {
                "status": "success",
                "result": "Demo/Mock mode: Gemini API Key not set. No mock generator defined for this agent.",
                "logs": [f"Agent {self.name} executed in mock mode without template generator."]
            }
