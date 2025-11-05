import os
import json
import pandas as pd
import nltk
import streamlit as st
import requests
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# -------------------------------
# 1️⃣ NLTK setup
# -------------------------------
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')

# -------------------------------
# 2️⃣ Streamlit UI setup
# -------------------------------
st.title("🧏‍♂️ Text to Sign Translator (WLASL + Giphy Fallback)")

# -------------------------------
# 3️⃣ Kaggle setup
# -------------------------------
os.environ['KAGGLE_CONFIG_DIR'] = os.path.expanduser("~/.kaggle")
DATA_DIR = "./wlasl_data"
WLASL_JSON_PATH = os.path.join(DATA_DIR, "WLASL_v0.3.json")

# Download dataset only if not present
if not os.path.exists(WLASL_JSON_PATH):
    st.info("Fetching WLASL dataset from Kaggle... this may take a minute ⏳")
    os.system("pip install kaggle")
    os.system("kaggle datasets download -d risangbaskoro/wlasl-processed --unzip -p ./wlasl_data")
    st.success("✅ WLASL dataset ready!")

# -------------------------------
# 4️⃣ Load WLASL metadata
# -------------------------------
word_to_video = {}
if os.path.exists(WLASL_JSON_PATH):
    with open(WLASL_JSON_PATH, "r") as f:
        wlasl_data = json.load(f)
    for entry in wlasl_data:
        word = entry.get("gloss", "").lower()
        if entry.get("instances"):
            video_url = entry["instances"][0].get("url")
            if video_url:
                word_to_video[word] = video_url

st.success(f"✅ Loaded {len(word_to_video)} WLASL sign entries!")

# -------------------------------
# 5️⃣ Giphy fallback setup
# -------------------------------
GIPHY_API_KEY = "YOUR_GIPHY_API_KEY"  # replace with your key
GIPHY_SEARCH_URL = "https://api.giphy.com/v1/gifs/search"

def fetch_giphy_gif(word):
    """Fallback to Giphy API if no WLASL video found"""
    params = {
        "api_key": GIPHY_API_KEY,
        "q": f"{word} sign language",
        "limit": 1,
        "rating": "g"
    }
    try:
        response = requests.get(GIPHY_SEARCH_URL, params=params)
        if response.status_code == 200:
            data = response.json()
            if data["data"]:
                return data["data"][0]["images"]["original"]["url"]
    except Exception as e:
        print(f"Giphy error: {e}")
    return None

# -------------------------------
# 6️⃣ Text simplification / Gloss
# -------------------------------
def simplify_text(text):
    text = text.lower()
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words('english'))
    lemmatizer = WordNetLemmatizer()
    clean_tokens = [
        lemmatizer.lemmatize(word)
        for word in tokens
        if word.isalpha() and word not in stop_words
    ]
    return ' '.join(clean_tokens)

# -------------------------------
# 7️⃣ Display signs (video or GIF)
# -------------------------------
def show_signs(gloss):
    words = gloss.split()
    for w in words:
        st.markdown(f"### {w}")
        if w in word_to_video:
            # Prefer WLASL video
            st.video(word_to_video[w])
        else:
            # Try Giphy fallback
            gif_url = fetch_giphy_gif(w)
            if gif_url:
                st.image(gif_url, caption=w)
            else:
                st.warning(f"No sign found for '{w}'")

# -------------------------------
# 8️⃣ Streamlit Input + Output
# -------------------------------
text = st.text_area("✏️ Enter English text:")

if st.button("Translate"):
    if text.strip():
        gloss = simplify_text(text)
        st.subheader("Simplified Gloss:")
        st.write(gloss)
        st.subheader("Sign Translation:")
        show_signs(gloss)
    else:
        st.warning("Please enter some text to translate.")
