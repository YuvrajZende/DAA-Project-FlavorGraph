# app.py
import streamlit as st
from src.recipe_generator import RecipeGenerator
from src.utils import cached_generate
import json

# --- Page Configuration ---
st.set_page_config(page_title="FlavorGraph AI", layout="wide")

# Debug mode toggle (set to True to see API responses)
if 'debug_mode' not in st.session_state:
    st.session_state.debug_mode = False

# --- Initialization ---
@st.cache_resource
def get_generator():
    """Initializes and returns the RecipeGenerator instance."""
    return RecipeGenerator()

# Initialize session state
if 'recipe_box' not in st.session_state:
    st.session_state.recipe_box = []
if 'current_recipe' not in st.session_state:
    st.session_state.current_recipe = None
if 'last_generated_recipe' not in st.session_state:
    st.session_state.last_generated_recipe = None

generator = get_generator()

# --- Sidebar ---
with st.sidebar:
    st.title("🍳 FlavorGraph AI")
    st.markdown("Your AI-powered culinary companion.")
    
    # Debug mode toggle
    st.session_state.debug_mode = st.checkbox("🐛 Debug Mode", value=False, help="Show API response details")

    st.header("Recipe Preferences")
    cuisine = st.selectbox("Cuisine Style", ["Any", "Italian", "Mexican", "Indian", "Chinese", "Japanese", "French"])
    diet = st.selectbox("Dietary Preference", ["None", "Vegetarian", "Vegan", "Gluten-Free"])
    difficulty = st.select_slider("Difficulty", ["Easy", "Medium", "Hard"], value="Medium")

    st.markdown("---")
    st.header("❤️ My Recipe Box")
    if not st.session_state.recipe_box:
        st.info("You haven't saved any recipes yet!")
    else:
        for i, saved_item in enumerate(st.session_state.recipe_box):
            if st.button(saved_item["title"], key=f"saved_{i}"):
                st.session_state.current_recipe = saved_item
                st.session_state.last_generated_recipe = None  # Clear last generated
                st.rerun()
    
    if st.session_state.recipe_box and st.button("Clear All Saved Recipes", key="clear_box"):
        st.session_state.recipe_box = []
        st.session_state.current_recipe = None
        st.rerun()

# --- Main Page ---
st.title("AI Recipe Generator")
st.markdown("Have some ingredients but not sure what to make? Tell me what you have!")

col1, col2 = st.columns(2)

with col1:
    st.header("1. Your Ingredients")
    input_method = st.radio("Add ingredients:", ["Type manually", "Select from a list"], horizontal=True)
    ingredients = []
    
    if input_method == "Type manually":
        text_input = st.text_area(
            "Enter ingredients (one per line or separated by commas):", 
            "chicken breast\ntomato\nonion\ngarlic",
            height=150
        )
        if text_input:
            # Parse ingredients
            raw_items = []
            for line in text_input.split('\n'):
                raw_items.extend([item.strip() for item in line.split(',')])
            ingredients = sorted(list(set([item.lower() for item in raw_items if item.strip()])))
    else:
        try:
            with open("data/common_ingredients.json") as f:
                common_ingredients = json.load(f)
            ingredients = st.multiselect("Select from common ingredients:", sorted(common_ingredients))
        except FileNotFoundError:
            st.warning("`data/common_ingredients.json` not found. Using manual input mode.")
            ingredients = []
    
    if ingredients:
        st.success(f"✓ {len(ingredients)} ingredient(s) selected")

with col2:
    st.header("2. Let's Cook!")
    st.markdown("Once you've listed your ingredients, click the button below.")
    
    generate_button = st.button(
        "✨ Generate Recipe", 
        type="primary", 
        disabled=not ingredients,
        use_container_width=True
    )
    
    if generate_button:
        # Clear previous selections
        st.session_state.current_recipe = None
        
        with st.spinner("🔮 Crafting your recipe with Gemini AI..."):
            try:
                result = cached_generate(generator, tuple(ingredients), cuisine, diet, difficulty)
                st.session_state.last_generated_recipe = result
            except Exception as e:
                st.session_state.last_generated_recipe = {"error": f"Unexpected error: {str(e)}"}
            st.rerun()

# --- Display Area ---
st.markdown("---")
st.header("Your Custom Recipe")

# Determine which recipe to display
recipe_to_display = None

if st.session_state.current_recipe:
    # Displaying a saved recipe
    saved_recipe = st.session_state.current_recipe
    recipe_text = saved_recipe["recipe"]
    parsed = generator.parse_recipe_from_json(recipe_text)
    ings_used = saved_recipe["ingredients_used"]
    recipe_to_display = {
        "text": recipe_text,
        "parsed": parsed,
        "ingredients": ings_used,
        "is_saved": True
    }

elif st.session_state.last_generated_recipe:
    # Displaying newly generated recipe
    result = st.session_state.last_generated_recipe
    
    if "error" in result:
        st.error(f"❌ **Error:** {result['error']}")
        
        # Provide specific help based on error type
        error_text = result['error'].lower()
        
        if "empty response" in error_text or "no candidates" in error_text:
            st.warning("💡 **Possible Solutions:**")
            st.markdown("""
            1. **Try different ingredients** - Some combinations may trigger filters
            2. **Use more common ingredients** - e.g., "chicken" instead of "chicken thighs"
            3. **Simplify your request** - Use fewer ingredients (3-5 is ideal)
            4. **Check API key** - Verify it's correct in Streamlit secrets
            5. **Enable Debug Mode** - Check the sidebar to see the full API response
            """)
        elif "api key" in error_text:
            st.error("🔑 **API Key Issue:**")
            st.markdown("""
            Your Gemini API key appears to be invalid or missing. 
            
            **To fix:**
            1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
            2. Generate a new API key
            3. Add it to your Streamlit secrets as `GEMINI_API_KEY`
            """)
        elif "blocked" in error_text or "safety" in error_text:
            st.warning("🛡️ **Content Filter:**")
            st.markdown("""
            The AI safety filter blocked this request. This happens with certain ingredient combinations.
            
            **Try:**
            - Using different ingredient names
            - More common/standard ingredients
            - Fewer ingredients at once
            """)
        elif "timeout" in error_text:
            st.info("⏱️ The request took too long. Please try again.")
        else:
            with st.expander("🔍 More Troubleshooting Tips"):
                st.markdown("""
                **General troubleshooting:**
                - Refresh the page and try again
                - Check your internet connection
                - Try at a different time (might be rate limiting)
                - Enable Debug Mode in the sidebar
                """)
    else:
        recipe_text = result.get("recipe", "")
        
        if not recipe_text or recipe_text.strip() == "":
            st.error("❌ Received an empty response from the API.")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🔄 Try Again", type="primary"):
                    # Clear cache for this combination
                    if 'recipe_cache' in st.session_state:
                        st.session_state.recipe_cache = {}
                    st.session_state.last_generated_recipe = None
                    st.rerun()
            with col_b:
                if st.button("✏️ Try Different Ingredients"):
                    st.session_state.last_generated_recipe = None
                    st.rerun()
        else:
            parsed = generator.parse_recipe_from_json(recipe_text)
            ings_used = result["ingredients_used"]
            recipe_to_display = {
                "text": recipe_text,
                "parsed": parsed,
                "ingredients": ings_used,
                "is_saved": False
            }

# Display the recipe if available
if recipe_to_display:
    st.subheader(f"📖 {recipe_to_display['parsed']['title']}")

    # Save to Recipe Box Button (only for newly generated recipes)
    if not recipe_to_display.get("is_saved", False):
        if st.button("❤️ Save to Recipe Box", use_container_width=True):
            # Check for duplicates
            is_duplicate = any(
                r['recipe'] == recipe_to_display['text'] 
                for r in st.session_state.recipe_box
            )
            
            if is_duplicate:
                st.toast("⚠️ This recipe is already in your box!", icon="⚠️")
            else:
                st.session_state.recipe_box.append({
                    "title": recipe_to_display["parsed"]["title"],
                    "recipe": recipe_to_display["text"],
                    "ingredients_used": recipe_to_display["ingredients"]
                })
                st.toast("✅ Recipe saved to your box!", icon="❤️")
                st.rerun()

    # Display recipe content in tabs
    tab1, tab2, tab3 = st.tabs(["🍳 Recipe", "📊 Nutritional Info", "🍷 Beverage Pairing"])

    with tab1:
        col_ing, col_inst = st.columns([1, 2])
        
        with col_ing:
            st.markdown("#### 🥘 Ingredients")
            # Convert literal \n to actual newlines for proper bullet point display
            ingredients_formatted = recipe_to_display["parsed"]["ingredients"].replace("\\n", "\n")
            st.markdown(ingredients_formatted)
        
        with col_inst:
            st.markdown("#### 👨‍🍳 Instructions")
            # Convert literal \n to actual newlines for proper numbered step display
            instructions_formatted = recipe_to_display["parsed"]["instructions"].replace("\\n", "\n")
            st.markdown(instructions_formatted)

    with tab2:
        if st.button("🔍 Analyze Nutrition", key="analyze_nutrition"):
            with st.spinner("Analyzing nutritional content..."):
                # Reconstruct full recipe text for analysis
                nutrition_text = (
                    f"Title: {recipe_to_display['parsed']['title']}\n\n"
                    f"Ingredients:\n{recipe_to_display['parsed']['ingredients']}\n\n"
                    f"Instructions:\n{recipe_to_display['parsed']['instructions']}"
                )
                nutrition = generator.get_nutritional_info(nutrition_text)
                st.markdown("#### Nutritional Breakdown (per serving)")
                st.info(nutrition)
        else:
            st.info("👆 Click the button above to get nutritional information")

    with tab3:
        if st.button("🍾 Get Pairing Suggestion", key="get_pairing"):
            with st.spinner("Consulting our sommelier..."):
                pairing = generator.get_pairing_suggestion(
                    recipe_to_display["parsed"]["title"],
                    recipe_to_display["ingredients"]
                )
                st.markdown("#### Recommended Beverage")
                st.success(pairing)
        else:
            st.info("👆 Click the button above to get a beverage pairing suggestion")

else:
    # No recipe to display
    st.info("👈 Enter your ingredients and click 'Generate Recipe' to get started!")
    
    # Show some example ingredients
    with st.expander("💡 Need inspiration? Try these ingredient combinations"):
        st.markdown("""
        **Quick & Easy:**
        - Chicken breast, tomato, onion, garlic
        - Pasta, olive oil, garlic, parmesan
        
        **Vegetarian:**
        - Chickpeas, spinach, curry powder, coconut milk
        - Tofu, bell pepper, soy sauce, ginger
        
        **Comfort Food:**
        - Ground beef, tomato, pasta, cheese
        - Potato, butter, milk, cheese
        """)
