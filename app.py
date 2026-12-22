import streamlit as st
from google import genai

st.set_page_config(
    page_title="AgroNova AI",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.stApp { background-color: #f0f8ed; }
h1 { color: #176b35; text-align: center; }
h3 { color: #287a42; }
.stButton button {
    background-color: #238b45;
    color: white;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🌱 AgroNova AI")
st.subheader("Your Smart Farming Assistant")
st.write(
    "Welcome to AgroNova! Get intelligent farming suggestions "
    "powered by Generative AI."
)
st.divider()

st.sidebar.header("🚜 Farmer Information")
location = st.sidebar.text_input(
    "Your Location", placeholder="Example: Ahmedabad, Gujarat"
)
soil = st.sidebar.selectbox(
    "Soil Type",
    ["Select Soil", "Black Soil", "Alluvial Soil", "Red Soil",
     "Sandy Soil", "Clay Soil"]
)
language = st.sidebar.selectbox(
    "Choose Your Language",
    ["English", "Hindi", "Gujarati", "Marathi", "Tamil", "Telugu"]
)

st.header("🌾 Ask Your Farming Question")
question = st.text_area(
    "Enter your farming question:",
    placeholder="Example: Which crops should I grow next month?"
)

def create_prompt(question, location, soil, language):
    return f"""
You are AgroNova, an intelligent agricultural assistant.

Farmer location: {location}
Soil type: {soil}
Preferred language: {language}
Farmer's question: {question}

Instructions:
1. Answer in the selected language.
2. Use clear, simple language suitable for farmers.
3. Consider the farmer's location and soil type.
4. Suggest sustainable farming practices where relevant.
5. Do not invent current weather, market prices, or local conditions.
6. If important information is missing, ask for clarification.
7. For pesticides and fertilizers, advise following approved product
   labels and consulting local agricultural experts.
8. Explain when advice depends on current local weather or conditions.

Organize the answer with useful headings and practical suggestions.
"""

if st.button("🌱 Get AI Farming Advice"):
    if not question.strip():
        st.warning("Please enter your farming question.")
    elif not location.strip():
        st.warning("Please enter your location.")
    else:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "")
            if not api_key:
                st.error(
                    "Gemini API key is missing. Add it to "
                    ".streamlit/secrets.toml. See README.md."
                )
            else:
                client = genai.Client(api_key=api_key)
                prompt = create_prompt(question, location, soil, language)

                with st.spinner("AgroNova AI is preparing your advice..."):
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )

                st.success("AI farming advice generated!")
                st.subheader("🌿 AgroNova's Recommendation")
                st.write(response.text)

        except Exception:
            st.error(
                "Unable to generate a response. Check your internet "
                "connection, API key, and Gemini API access, then try again."
            )

st.divider()
st.header("🌻 Explore Farming Services")
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🌾 Crop Suggestions")
    st.write("Explore crops that may suit your region and soil.")

with col2:
    st.subheader("🐛 Pest Management")
    st.write("Learn about integrated and sustainable pest management.")

with col3:
    st.subheader("💧 Smart Irrigation")
    st.write("Discover ways to use water efficiently.")

st.divider()
st.caption("AgroNova AI | Smart Farming for a Sustainable Future")
st.caption(
    "AI-generated information is for general guidance. "
    "Verify important farming decisions with local agricultural experts."
)
