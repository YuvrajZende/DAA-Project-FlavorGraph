# src/recipe_generator.py
from typing import List, Dict
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

class RecipeGenerator:
    def __init__(self):
        self.models = {
            "Flan-T5 Small (Fast)": "Chama99/flan-t5-small-recipe-generator",
            "T5 Recipe Generator (Full)": "flax-community/t5-recipe-generation"
        }
        self.tokenizers = {}
        self.models_loaded = {}

    def _load_model(self, model_name: str):
        """Load model and tokenizer if not already loaded"""
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")
        if model_name not in self.models_loaded:
            model_id = self.models[model_name]
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
            self.tokenizers[model_name] = tokenizer
            self.models_loaded[model_name] = model
        return self.tokenizers[model_name], self.models_loaded[model_name]

    def generate_recipe(self, ingredients: List[str], model_name: str) -> Dict:
        tokenizer, model = self._load_model(model_name)
        prompt = f"Generate a recipe using these ingredients: {', '.join(ingredients)}"
        inputs = tokenizer(prompt, return_tensors="pt")
        outputs = model.generate(**inputs, max_new_tokens=250)
        recipe_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return {
            "recipe": recipe_text,
            "model": model_name,
            "ingredients_used": ingredients
        }

    def parse_recipe(self, recipe_text: str) -> Dict[str, str]:
        sections = {
            "title": "",
            "ingredients": "",
            "instructions": "",
            "full_text": recipe_text
        }

        lines = recipe_text.split("\n")
        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if any(k in line.lower() for k in ['title:', 'recipe:', 'dish:']):
                sections["title"] = line.split(":")[-1].strip()
            elif any(k in line.lower() for k in ['ingredients:', 'you need:', 'required:']):
                current_section = "ingredients"
            elif any(k in line.lower() for k in ['instructions:', 'directions:', 'steps:', 'method:']):
                current_section = "instructions"
            else:
                if current_section:
                    if sections[current_section]:
                        sections[current_section] += "\n"
                    sections[current_section] += line
        return sections
