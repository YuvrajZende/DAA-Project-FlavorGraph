# src/gemini_client.py
import requests
import streamlit as st
import json

class GeminiClient:
    def __init__(self):
        self.api_url_base = "https://generativelanguage.googleapis.com/v1beta/models/"
        self.api_key = st.secrets.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in Streamlit secrets. Please add it.")
        self.headers = {
            "Content-Type": "application/json",
        }

    def generate_text(self, model_id: str, prompt: str, max_tokens: int = 500) -> str:
        """Generates text using the Gemini API with proper error handling."""
        api_url = f"{self.api_url_base}{model_id}:generateContent?key={self.api_key}"

        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": 0.9,
                "topP": 0.95,
                "topK": 40
            },
            "safetySettings": [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
            ]
        }

        try:
            response = requests.post(api_url, headers=self.headers, json=payload, timeout=60)
            
            # Parse response first
            try:
                result = response.json()
            except json.JSONDecodeError:
                raise RuntimeError(f"Invalid JSON from API. Status: {response.status_code}, Body: {response.text[:200]}")
            
            # Check for API errors
            if response.status_code != 200:
                error_msg = result.get("error", {}).get("message", "Unknown error")
                raise RuntimeError(f"API Error ({response.status_code}): {error_msg}")
            
            # Debug mode: show full response
            if st.session_state.get('debug_mode', False):
                with st.expander("🔍 Debug - Full API Response"):
                    st.json(result)
            
            # Check for candidates
            if "candidates" not in result or not result["candidates"]:
                # Check for promptFeedback which indicates blocking
                if "promptFeedback" in result:
                    feedback = result["promptFeedback"]
                    if "blockReason" in feedback:
                        raise RuntimeError(f"Prompt blocked: {feedback.get('blockReason')}. Try different ingredients.")
                raise RuntimeError("No candidates in API response. The request may have been filtered.")
            
            candidate = result["candidates"][0]
            
            # Check finish reason
            finish_reason = candidate.get("finishReason", "UNKNOWN")
            if finish_reason == "SAFETY":
                safety_ratings = candidate.get("safetyRatings", [])
                blocked_categories = [r["category"] for r in safety_ratings if r.get("probability") in ["HIGH", "MEDIUM"]]
                raise RuntimeError(f"Content filtered for safety. Categories: {', '.join(blocked_categories) if blocked_categories else 'Unknown'}")
            elif finish_reason == "RECITATION":
                raise RuntimeError("Response blocked due to recitation of copyrighted content.")
            elif finish_reason == "MAX_TOKENS":
                # For MAX_TOKENS, we might still have partial content, so continue
                pass
            elif finish_reason not in ["STOP"]:
                raise RuntimeError(f"Unexpected finish reason: {finish_reason}")
            
            # Extract text
            if "content" not in candidate:
                raise RuntimeError("No content in candidate response.")
            
            content = candidate.get("content", {})
            parts = content.get("parts", [])
            
            if not parts:
                # Check if this is due to MAX_TOKENS truncation
                if finish_reason == "MAX_TOKENS":
                    raise RuntimeError("Response was truncated due to token limit. Try a shorter prompt or increase max_tokens.")
                else:
                    raise RuntimeError("No parts in content response.")
            
            text = parts[0].get("text", "")
            
            if not text or text.strip() == "":
                raise RuntimeError("Empty text in response. Try rephrasing or different ingredients.")
            
            return text.strip()

        except requests.exceptions.Timeout:
            raise RuntimeError("Request timed out after 60 seconds. Please try again.")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Connection failed. Check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Network error: {str(e)}")
        except RuntimeError:
            raise  # Re-raise RuntimeErrors as-is
        except Exception as e:
            raise RuntimeError(f"Unexpected error: {str(e)}")
        
        