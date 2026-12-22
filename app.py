import streamlit as st
from google import genai

st.set_page_config(page_title="AgroNova AI", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.stApp {background-color:#f1f8ef;}
.hero {background:linear-gradient(110deg,#07532f,#159447);padding:26px;border-radius:16px;color:white;}
.hero h1 {color:white;margin:0;}
.hero p {color:#eaffef;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🌱 AgroNova AI</h1>
<p>Your Smart Farming Assistant — powered by Generative AI</p>
</div>
""", unsafe_allow_html=True)

st.write("Get practical agricultural information based on your farming needs.")

with st.sidebar:
    st.header("🚜 Farmer Profile")
    location = st.text_input("Location *", placeholder="Ahmedabad, Gujarat")
    soil = st.selectbox("Soil type", ["Not sure","Black soil","Alluvial soil","Red soil","Sandy soil","Clay soil","Loamy soil"])
    crop = st.text_input("Crop (optional)", placeholder="Cotton, wheat, tomato...")
    language = st.selectbox("Preferred language", ["English","Gujarati","Hindi","Marathi","Tamil","Telugu"])

a,b,c = st.columns(3)
a.metric("AI engine", "Google Gemini")
b.metric("Interface", "Streamlit")
c.metric("Focus", "Sustainable farming")

st.divider()
st.subheader("🌾 Farming support")
x,y,z = st.columns(3)
with x:
    st.markdown("### 🌱 Crop planning")
    st.write("Explore crop-selection factors for your region and season.")
with y:
    st.markdown("### 🐛 Pest management")
    st.write("Learn about monitoring and integrated pest management.")
with z:
    st.markdown("### 💧 Water management")
    st.write("Explore water-saving and irrigation practices.")

st.divider()
st.subheader("🤖 Ask AgroNova AI")
topic = st.selectbox("Choose a topic", ["General farming","Crop recommendation","Soil management","Pest and disease management","Irrigation","Fertilizer guidance","Sustainable farming"])
question = st.text_area("Your farming question", placeholder="Example: How can I improve soil health for my crop?")

if st.button("✨ Generate farming advice", type="primary", use_container_width=True):
    if not location.strip() or not question.strip():
        st.warning("Please enter your location and your farming question.")
    else:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
            client = genai.Client(api_key=api_key)
            prompt = f"""
You are AgroNova, a careful agricultural information assistant.
Location: {location}
Soil: {soil}
Crop: {crop or "Not provided"}
Preferred language: {language}
Topic: {topic}
Question: {question}

Reply in the selected language using simple, clear headings and practical steps.
Consider the supplied context, but do not invent live weather, market prices,
soil test results, or crop diagnoses. Ask for missing details when necessary.
For pest and disease concerns, explain that text-only identification is uncertain
and recommend confirmation by a local agricultural expert. Do not prescribe
unsafe chemical mixtures or pesticide quantities. Encourage sustainable practices.
Finish with a short "What to check next" section.
"""
            with st.spinner("AgroNova is preparing your answer..."):
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
            st.success("Your farming advice is ready!")
            st.markdown("### 🌿 AgroNova's recommendation")
            st.markdown(response.text or "No response was returned. Please try again.")
            st.caption("Verify important farming decisions with a local agricultural expert.")
        except Exception as error:
            st.error("Gemini connection failed. Check your API key and configuration.")
            st.caption(f"Technical detail: {error}")

st.divider()
with st.expander("ℹ️ About this project"):
    st.write("AgroNova is a Generative AI prototype that uses farmer-provided context and prompt engineering to request agricultural guidance from Google's Gemini model.")
    st.markdown("""
**Technologies used**
- Python
- Streamlit
- Google Gemini API
- Google Gen AI SDK
- Prompt engineering

**Sustainable Development Goals**
- SDG 2 — Zero Hunger
- SDG 13 — Climate Action
""")
    st.info("This prototype does not fetch live weather or market data, use farm sensors, or independently diagnose crop problems.")

st.caption("AgroNova AI | Smarter farming through responsible Generative AI")
