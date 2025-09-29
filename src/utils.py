# src/utils.py
import streamlit as st

@st.cache_data
def cached_generate(generator, ingredients, model_name):
    return generator.generate_recipe(ingredients, model_name)
