# src/recipe_generator.py
from typing import List, Dict
from .gemini_client import GeminiClient
import json
import re

class RecipeGenerator:
    def __init__(self):
        """Initializes the generator with a Gemini API client."""
        self.client = GeminiClient()
        # Using the stable Flash model
        self.model_id = "gemini-2.5-flash"

    def generate_recipe(self, ingredients: List[str], cuisine: str, diet: str, difficulty: str) -> Dict:
        """Generates a recipe using the Gemini API with retry logic."""
        
        # Concise JSON prompt to avoid truncation
        prompt = f"""Create a {difficulty.lower()} recipe with {', '.join(ingredients)}. Return valid JSON only:
{{
  "title": "Recipe Name",
  "ingredients": "• ingredient 1\\n• ingredient 2\\n• etc",
  "instructions": "1. step 1\\n2. step 2\\n3. etc"
}}"""

        # Try up to 2 times with slightly different prompts
        for attempt in range(2):
            try:
                recipe_text = self.client.generate_text(self.model_id, prompt, max_tokens=2048)
                
                if not recipe_text or recipe_text.strip() == "":
                    if attempt == 0:
                        # Try with a simplified prompt
                        prompt = f"Create a simple {difficulty.lower()} {cuisine if cuisine != 'Any' else ''} recipe using {', '.join(ingredients[:5])}. Reply with only JSON: {{\"title\": \"\", \"ingredients\": \"\", \"instructions\": \"\"}}"
                        continue
                    return {"error": "Empty response from API after retries. Please try different ingredients."}
                
                # Validate JSON
                try:
                    parsed = self.parse_recipe_from_json(recipe_text)
                    if "Raw Response" in parsed.get("instructions", "") or "Parsing Failed" in parsed.get("title", ""):
                        if attempt == 0:
                            continue  # Try again with simpler prompt
                        return {"error": "Failed to generate valid recipe format. Please try again."}
                except:
                    if attempt == 0:
                        continue
                
                return {
                    "recipe": recipe_text,
                    "model": self.model_id,
                    "ingredients_used": ingredients
                }
                
            except RuntimeError as e:
                error_str = str(e).lower()
                # Don't retry on certain errors
                if any(x in error_str for x in ["api key", "api error", "timeout", "connection"]):
                    return {"error": str(e)}
                # Retry on others
                if attempt == 0:
                    continue
                return {"error": str(e)}
        
        return {"error": "Failed to generate recipe after multiple attempts."}

    def get_nutritional_info(self, recipe_text: str) -> str:
        """Asks Gemini to analyze the recipe for nutritional information."""
        # Very simple prompt to avoid token issues
        prompt = f"""Estimate nutrition for: {recipe_text[:200]}

Format:
Calories: XXX
Protein: XXg
Carbs: XXg
Fat: XXg"""
        
        try:
            result = self.client.generate_text(self.model_id, prompt, max_tokens=1500)
            return result if result else "Could not retrieve nutritional information."
        except RuntimeError:
            return "Could not retrieve nutritional information."

    def get_pairing_suggestion(self, recipe_title: str, ingredients: List[str]) -> str:
        """Asks Gemini for beverage pairing suggestions."""
        prompt = f"""Suggest a beverage for "{recipe_title}" made with {', '.join(ingredients[:3])}. Keep response under 50 words."""
        
        try:
            result = self.client.generate_text(self.model_id, prompt, max_tokens=400)
            return result if result else "Could not retrieve pairing suggestions."
        except RuntimeError:
            return "Could not retrieve pairing suggestions."

    def parse_recipe_from_json(self, json_string: str) -> Dict[str, str]:
        """
        Parses the recipe from a JSON string returned by the API.
        Handles markdown wrapping, formatting issues, and truncated responses.
        """
        if not json_string or json_string.strip() == "":
            return {
                "title": "Error: Empty Response",
                "ingredients": "No data received from the API.",
                "instructions": "Please try generating the recipe again."
            }
        
        try:
            cleaned = json_string.strip()
            
            # Check if response appears truncated
            if not cleaned.endswith('}') and not cleaned.endswith('```'):
                # Try to fix incomplete JSON by closing it
                if '"instructions"' in cleaned and not cleaned.rstrip().endswith('"'):
                    # Find the last complete quote and add closing
                    last_quote = cleaned.rfind('"')
                    if last_quote != -1 and cleaned[last_quote-1] != '\\':
                        cleaned = cleaned[:last_quote+1] + '\n}'
                    else:
                        cleaned += '"\n}'
                elif not cleaned.endswith('}'):
                    cleaned += '}'
            
            # Remove markdown code blocks
            if cleaned.startswith("```"):
                # Remove first line (```json or ```)
                lines = cleaned.split('\n', 1)
                if len(lines) > 1:
                    cleaned = lines[1]
                else:
                    cleaned = ""
                
                # Remove trailing ```
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                
                cleaned = cleaned.strip()
            
            # Remove any remaining backticks
            cleaned = cleaned.replace("```json", "").replace("```", "").strip()
            
            # Parse JSON
            data = json.loads(cleaned)
            
            # Validate and extract fields
            title = data.get("title", "Generated Recipe")
            ingredients = data.get("ingredients", "")
            instructions = data.get("instructions", "")
            
            # Basic validation
            if not title or title == "Generated Recipe":
                if not ingredients and not instructions:
                    raise ValueError("Missing all recipe fields")
            
            return {
                "title": title,
                "ingredients": ingredients if ingredients else "No ingredients provided.",
                "instructions": instructions if instructions else "No instructions provided."
            }
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            return self._fallback_parse(json_string, str(e))
    
    def _fallback_parse(self, text: str, error_msg: str) -> Dict[str, str]:
        """
        Fallback parser when JSON parsing fails.
        Attempts to extract recipe information manually.
        """
        # Try to find a JSON object in the text using regex
        json_pattern = r'\{[\s\S]*?"title"[\s\S]*?"ingredients"[\s\S]*?"instructions"[\s\S]*?\}'
        match = re.search(json_pattern, text)
        
        if match:
            try:
                json_str = match.group(0)
                data = json.loads(json_str)
                return {
                    "title": data.get("title", "Generated Recipe"),
                    "ingredients": data.get("ingredients", "See raw response below"),
                    "instructions": data.get("instructions", "See raw response below")
                }
            except:
                pass
        
        # If all else fails, show the raw response
        return {
            "title": "❌ Parsing Failed",
            "ingredients": f"The API returned unexpected format.",
            "instructions": f"**Raw API Response:**\n\n```\n{text}\n```\n\n**Error:** {error_msg}\n\nTry clicking Generate again."
        }