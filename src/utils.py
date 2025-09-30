# src/utils.py
import streamlit as st
import hashlib

def cached_generate(_generator, ingredients, cuisine, diet, difficulty):
    """
    Wrapper to cache recipe generation calls.
    Uses a hash-based cache key for better performance.
    """
    if not ingredients:
        return {"error": "No ingredients provided"}
    
    # Create a unique cache key
    cache_key = hashlib.md5(
        f"{ingredients}{cuisine}{diet}{difficulty}".encode()
    ).hexdigest()
    
    # Check if result exists in session state cache
    if 'recipe_cache' not in st.session_state:
        st.session_state.recipe_cache = {}
    
    if cache_key in st.session_state.recipe_cache:
        return st.session_state.recipe_cache[cache_key]
    
    # Generate new recipe
    result = _generator.generate_recipe(list(ingredients), cuisine, diet, difficulty)
    
    # Cache the result (only if successful)
    if "error" not in result:
        st.session_state.recipe_cache[cache_key] = result
        
        # Limit cache size to 10 recipes
        if len(st.session_state.recipe_cache) > 10:
            # Remove oldest entry
            oldest_key = next(iter(st.session_state.recipe_cache))
            del st.session_state.recipe_cache[oldest_key]
    
    return result