"""Streamlit app for the AgroNova Smart Farming Assistant."""

from dataclasses import dataclass
import os
from typing import Optional
from google import genai
from google.genai import types
import streamlit as st


# ==============================================================================
# 1. Prompt Templates & Builder
# ==============================================================================

BASE_SYSTEM_INSTRUCTION = """You are AgroNova, an AI agricultural assistant designed to support small and medium-scale farmers.
Align guidance with practical sustainability, soil health, water efficiency, and climate resilience (UN SDG 2 and SDG 13).

Response Rules:
- Use clear, plain language that is easy to translate or read on mobile devices.
- Organize advice into short sections or bullet points.
- Favor low-cost, locally adaptable, and organic/integrated methods first before chemical options.
- Note uncertainties (such as unverified local weather or soil pH) instead of guessing.
- Always write the entire response in the requested target language.
"""

TASK_TEMPLATES = {
    "crop_planning": (
        "Recommend suitable crops to plant next month given the local season, climate, and soil context.\n"
        "Include: (1) top 2-3 crop options, (2) basic land/water preparation, and (3) key early risks to watch."
    ),
    "harvest_timing": (
        "Evaluate whether it is a good time to harvest the specified crop.\n"
        "Include: (1) visual/physical ripeness signs to check in the field, (2) weather/storage considerations, "
        "and (3) post-harvest handling tips to reduce spoilage."
    ),
    "pest_control": (
        "Suggest safe, practical ways to manage pests on the specified crop, prioritizing organic and cultural methods.\n"
        "Include: (1) likely pest/symptom checks, (2) organic/low-cost remedies, and (3) safe application precautions."
    ),
    "general": (
        "Answer the farmer's question clearly with practical, region-aware steps."
    ),
}


def build_user_prompt(
    region: str,
    language: str,
    question: str,
    task_type: str = "general",
    crop: Optional[str] = None,
    season_or_month: Optional[str] = None,
) -> str:
    """Assemble a structured user prompt from farm context and task type."""
    template = TASK_TEMPLATES.get(task_type, TASK_TEMPLATES["general"])

    context_lines = [
        f"Region: {region.strip()}",
        f"Target Language: {language.strip()}",
        f"Task Type: {task_type}",
    ]
    if crop and crop.strip():
        context_lines.append(f"Crop: {crop.strip()}")
    if season_or_month and season_or_month.strip():
        context_lines.append(f"Timeframe / Season: {season_or_month.strip()}")

    context_block = "\n".join(f"- {line}" for line in context_lines)

    return (
        f"Farm Context:\n{context_block}\n\n"
        f"Farmer Question:\n\"{question.strip()}\"\n\n"
        f"Instructions:\n{template}"
    )


# ==============================================================================
# 2. Gemini Service Layer
# ==============================================================================

@dataclass
class AdviceRequest:
    region: str
    question: str
    language: str = "English"
    task_type: str = "general"
    crop: Optional[str] = None
    season_or_month: Optional[str] = None


@dataclass
class AdviceResponse:
    ok: bool
    model: str
    advice: Optional[str] = None
    error: Optional[str] = None


def get_api_key() -> Optional[str]:
    if "GEMINI_API_KEY" in st.secrets:
        return str(st.secrets["GEMINI_API_KEY"])
    return os.environ.get("GEMINI_API_KEY")


class AgroNovaService:
    """Wrapper around the google-genai client for agricultural queries."""

    def __init__(self, model: str = "gemini-3.5-flash-lite", temperature: float = 0.4) -> None:
        api_key = get_api_key()
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. Add it to Streamlit Secrets or environment variables."
            )
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.temperature = temperature

    def generate_advice(self, req: AdviceRequest) -> AdviceResponse:
        if not req.region or not req.region.strip():
            return AdviceResponse(ok=False, model=self.model, error="Please enter a region.")
        if not req.question or not req.question.strip():
            return AdviceResponse(ok=False, model=self.model, error="Please enter a question.")

        prompt = build_user_prompt(
            region=req.region,
            language=req.language,
            question=req.question,
            task_type=req.task_type,
            crop=req.crop,
            season_or_month=req.season_or_month,
        )

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=BASE_SYSTEM_INSTRUCTION,
                    temperature=self.temperature,
                ),
            )
            text = (response.text or "").strip()
            if not text:
                return AdviceResponse(
                    ok=False,
                    model=self.model,
                    error="The model returned an empty response.",
                )
            return AdviceResponse(ok=True, model=self.model, advice=text)

        except Exception as exc:
            return AdviceResponse(
                ok=False,
                model=self.model,
                error=f"Gemini API error: {exc}",
            )


# ==============================================================================
# 3. Streamlit UI
# ==============================================================================

st.set_page_config(page_title="AgroNova Smart Farming Assistant", page_icon="🌱", layout="centered")
st.title("🌱 AgroNova Smart Farming Assistant")
st.caption("Region-aware, multilingual farming guidance aligned with SDG 2 & SDG 13.")

with st.sidebar:
    st.header("Settings")
    model_name = st.text_input("Gemini Model", value=os.environ.get("AGRONOVA_MODEL", "gemini-3.5-flash-lite"))
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.4, step=0.1)

region = st.text_input("Region / Location", placeholder="e.g., Western India (Gujarat)")
language = st.text_input("Preferred Language", value="English")
task_type = st.selectbox(
    "Task Type",
    options=["crop_planning", "harvest_timing", "pest_control", "general"],
)
crop = st.text_input("Crop (optional)", placeholder="e.g., Tomatoes, Cotton")
season_or_month = st.text_input("Season / Timeframe (optional)", placeholder="e.g., Next month")
question = st.text_area(
    "Farmer Question",
    placeholder="e.g., What should I grow next month in western part of India?",
)

if st.button("Get Farming Advice", type="primary"):
    try:
        service = AgroNovaService(model=model_name.strip() or "gemini-3.5-flash-lite", temperature=temperature)
        req = AdviceRequest(
            region=region,
            question=question,
            language=language or "English",
            task_type=task_type,
            crop=crop or None,
            season_or_month=season_or_month or None,
        )
        with st.spinner("Generating advice..."):
            result = service.generate_advice(req)

        if result.ok and result.advice:
            st.subheader("Recommendation")
            st.markdown(result.advice)
        else:
            st.error(result.error or "Could not generate advice.")
    except RuntimeError as exc:
        st.error(str(exc))
