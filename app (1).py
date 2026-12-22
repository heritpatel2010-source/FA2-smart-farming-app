import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AgroNova AI", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.stApp {background: linear-gradient(180deg,#f3fbf2,#eaf5ed);}
.hero {background:linear-gradient(110deg,#0b512d,#16834b);padding:24px;border-radius:18px;color:white}
.hero h1 {color:white;margin:0}.hero p{color:#e7ffed}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🌱 AgroNova AI</h1><p>Smart Farming Assistant powered by Generative AI</p></div>', unsafe_allow_html=True)
st.write("Get understandable farming information based on your farm context.")

def api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("🚜 Farmer Profile")
    location = st.text_input("Location *", "Ahmedabad, Gujarat")
    soil = st.selectbox("Soil type", ["Not sure","Black soil","Alluvial soil","Red soil","Sandy soil","Clay soil","Loamy soil"])
    crop = st.text_input("Crop (optional)", "Cotton")
    language = st.selectbox("Preferred language", ["English","Gujarati","Hindi","Marathi","Tamil","Telugu"])
    model = st.text_input("Gemini model", "gemini-2.5-flash")

tab1, tab2, tab3 = st.tabs(["💬 Ask AgroNova","🌾 Farming Guides","ℹ️ Project Details"])

with tab1:
    st.subheader("Ask a farming question")
    topic = st.selectbox("Topic", ["Crop selection","Soil health","Irrigation and water management","Pest and disease management","Sustainable farming","General farming"])
    question = st.text_area("Your question", placeholder="Example: How can I improve soil health for my cotton crop?")
    key = api_key()
    if not key:
        st.info("The app interface works without an API key. Add GEMINI_API_KEY to Streamlit Secrets to enable live Gemini answers.")
    if st.button("✨ Generate AI Advice", type="primary"):
        if not location.strip() or not question.strip():
            st.warning("Please enter your location and question.")
        elif not key:
            st.error("Gemini API key not found. Follow the setup instructions in README.md.")
        else:
            prompt = f"""
You are AgroNova, a careful agricultural information assistant.
Farmer location: {location}
Soil type: {soil}
Crop: {crop or 'Not provided'}
Preferred language: {language}
Topic: {topic}
Question: {question}

Give clear, practical, sustainable general guidance in the requested language.
Do not invent live weather, market prices, soil test results or crop diagnoses.
Ask for missing details when needed. For pest or disease concerns, explain
that text-only identification is uncertain and recommend local expert confirmation.
Do not prescribe pesticide quantities or unsafe chemical mixtures. Advise users
to follow locally approved product labels and qualified local guidance.
Use headings, concise steps, and finish with 'What to check next'.
"""
            try:
                client = genai.Client(api_key=key)
                with st.spinner("AgroNova is preparing your answer..."):
                    result = client.models.generate_content(
                        model=model.strip(),
                        contents=prompt,
                        config=types.GenerateContentConfig(temperature=0.4, max_output_tokens=1200)
                    )
                st.subheader("🌿 AgroNova's Recommendation")
                st.markdown(result.text or "The model returned an empty answer. Please try again.")
                st.caption("Verify important decisions with a local agricultural expert.")
            except Exception as e:
                st.error(f"Could not contact Gemini. Check your API key, model access and internet connection. Details: {e}")

with tab2:
    st.subheader("Explore farming support areas")
    a,b = st.columns(2)
    with a:
        st.markdown("### 🌱 Crop planning")
        st.write("Consider season, region, soil, water availability and crop rotation.")
        st.markdown("### 🪱 Soil health")
        st.write("Explore soil testing, composting, organic matter and balanced nutrients.")
        st.markdown("### 💧 Water management")
        st.write("Learn about efficient irrigation and water conservation.")
    with b:
        st.markdown("### 🐛 Pest management")
        st.write("Learn about monitoring, correct identification and integrated pest management.")
        st.markdown("### 🌍 Sustainable farming")
        st.write("Explore practices that protect soil, water and biodiversity.")
        st.markdown("### 🗣️ Multilingual support")
        st.write("Request explanations in the language selected in the farmer profile.")
    st.warning("This prototype does not fetch live weather or market data, read farm sensors, or diagnose crops automatically.")

with tab3:
    st.subheader("About the project")
    st.write("AgroNova is a Generative AI prototype designed to make agricultural information easier to access. Farmers provide context such as location, soil type, crop and preferred language. Prompt engineering combines this context with the farmer's question before sending it to Google's Gemini API.")
    st.markdown("**Technology stack**")
    st.markdown("- Python — application logic\n- Streamlit — web interface\n- Google Gemini API — generated responses\n- Google Gen AI SDK — API connection\n- Prompt engineering — structured, context-aware instructions")
    st.markdown("**Sustainable Development Goals**")
    st.write("The project relates to SDG 2 (Zero Hunger) and SDG 13 (Climate Action). FA-1 focuses on ideation, prompt design and API planning.")

st.divider()
st.caption("AgroNova AI · Smarter farming through responsible Generative AI")
