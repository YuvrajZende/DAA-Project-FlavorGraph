import requests
import streamlit as st

class GeminiClient:
    def __init__(self):
        self.api_url_base = "https://api.google.com/gemini/v1/models/"
        self.api_key = st.secrets["GEMINI_API_KEY"]
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def generate_text(self, model_id, prompt, max_tokens=250):
        api_url = f"{self.api_url_base}{model_id}:generate"
        payload = {
            "inputs": prompt,
            "parameters": {"max_new_tokens": max_tokens}
        }
        response = requests.post(api_url, headers=self.headers, json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "")
            return "Could not parse the generated text from API response."
        elif response.status_code == 503:
            return "Model is loading, please try again."
        else:
            raise RuntimeError(f"Gemini API Error {response.status_code}: {response.text}")
