# app.py
import streamlit as st
from src.recipe_generator import RecipeGenerator
from src.substitutions import get_substitutions
import json

# Initialize generator
@st.cache_resource
def get_generator():
    return RecipeGenerator()

def main():
    st.title("🍳 FlavorGraph - AI Recipe Generator")
    st.sidebar.header("Configuration")
    generator = get_generator()
    selected_model = st.sidebar.selectbox("Choose AI Model:", list(generator.models.keys()))

    # Ingredients input
    input_method = st.radio("Add ingredients:", ["Type manually", "Select from common ingredients"])
    ingredients = []

    if input_method == "Type manually":
        text_input = st.text_area("Enter ingredients (one per line):")
        if text_input:
            ingredients = [x.strip() for x in text_input.split("\n") if x.strip()]
    else:
        with open("data/common_ingredients.json") as f:
            common_ingredients = json.load(f)
        ingredients = st.multiselect("Select ingredients:", common_ingredients)

    if ingredients and st.button("Generate Recipe"):
        result = generator.generate_recipe(ingredients, selected_model)
        if "error" not in result:
            parsed = generator.parse_recipe(result["recipe"])
            st.subheader(parsed["title"] or "Generated Recipe")
            st.markdown("**Ingredients:**")
            st.text(parsed["ingredients"])
            st.markdown("**Instructions:**")
            st.text(parsed["instructions"])
        else:
            st.error(result["error"])

if __name__ == "__main__":
    main()
