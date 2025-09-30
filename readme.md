# FlavorGraph AI

FlavorGraph AI is an AI-powered recipe generator web app built with Streamlit. Enter your available ingredients and preferences, and get creative, custom recipes generated using Google's Gemini API.

## Features

- **AI Recipe Generation:** Get recipes tailored to your ingredients, cuisine, diet, and difficulty.
- **Nutritional Analysis:** Estimate nutrition for generated recipes.
- **Beverage Pairing:** Get beverage suggestions for your dish.
- **Recipe Box:** Save and manage your favorite generated recipes.
- **Ingredient Selection:** Type ingredients manually or select from a common list.
- **Debug Mode:** Inspect API responses for troubleshooting.

## Project Structure

```
.
├── app.py
├── requirements.txt
├── .streamlit/
│   └── secrets.toml
├── data/
│   └── common_ingredients.json
└── src/
    ├── __init__.py
    ├── gemini_client.py
    ├── recipe_generator.py
    ├── substitutions.py
    └── utils.py
```

## Setup

1. **Clone the repository:**
   ```sh
   git clone <your-repo-url>
   cd <repo-folder>
   ```

2. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   ```

3. **Set up your Gemini API key:**
   - Get your API key from [Google AI Studio](https://aistudio.google.com/app/apikey).
   - Edit `.streamlit/secrets.toml` and replace `YOUR_API_KEY`:
     ```
     GEMINI_API_KEY = "your_actual_api_key_here"
     ```

4. **(Optional) Edit `data/common_ingredients.json`** to customize the ingredient list.

## Running the App

```sh
streamlit run app.py
```

The app will open in your browser. Enter your ingredients and preferences to generate recipes!

## File Overview

- [`app.py`](app.py): Main Streamlit app.
- [`src/recipe_generator.py`](src/recipe_generator.py): Recipe generation logic using Gemini API.
- [`src/gemini_client.py`](src/gemini_client.py): Handles API requests to Gemini.
- [`src/utils.py`](src/utils.py): Utility functions (e.g., caching).
- [`src/substitutions.py`](src/substitutions.py): Ingredient substitution logic.
- [`data/common_ingredients.json`](data/common_ingredients.json): List of common ingredients for selection.

## Troubleshooting

- **API Key Issues:** Make sure your API key is correct in `.streamlit/secrets.toml`.
- **No Recipe Generated:** Try different or fewer ingredients, or enable Debug Mode in the sidebar for more info.
- **Dependencies:** Ensure you have Python 3.8+ and all packages in `requirements.txt` installed.

## License

MIT License

---

Made with ❤️ using Streamlit and Gemini AI.