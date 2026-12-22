"""All-in-one prototype for the AgroNova Smart Farming Assistant (FA-1)."""

from dataclasses import dataclass
import os
import sys
from typing import Optional
from flask import Flask, jsonify, request
from google import genai
from google.genai import types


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
    if crop:
        context_lines.append(f"Crop: {crop.strip()}")
    if season_or_month:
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


class AgroNovaService:
    """Wrapper around the google-genai client for agricultural queries."""

    def __init__(self, model: str = "gemini-3.5-flash-lite", temperature: float = 0.4) -> None:
        # Reads GEMINI_API_KEY from the environment automatically.
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Set it in your terminal before running app.py."
            )
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.temperature = temperature

    def generate_advice(self, req: AdviceRequest) -> AdviceResponse:
        if not req.region or not req.region.strip():
            return AdviceResponse(ok=False, model=self.model, error="Region is required.")
        if not req.question or not req.question.strip():
            return AdviceResponse(ok=False, model=self.model, error="Question is required.")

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
# 3. Flask REST API
# ==============================================================================

app = Flask(__name__)
DEFAULT_MODEL = os.environ.get("AGRONOVA_MODEL", "gemini-3.5-flash-lite")


def get_service() -> AgroNovaService:
    return AgroNovaService(model=DEFAULT_MODEL, temperature=0.4)


@app.get("/api/health")
def health_check():
    return jsonify({
        "status": "ok",
        "service": "agronova-assistant",
        "model": DEFAULT_MODEL,
        "api_key_configured": bool(os.environ.get("GEMINI_API_KEY")),
    })


@app.post("/api/advice")
def create_advice():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body."}), 400

    req = AdviceRequest(
        region=str(payload.get("region", "")),
        question=str(payload.get("question", "")),
        language=str(payload.get("language", "English")),
        task_type=str(payload.get("task_type", "general")),
        crop=payload.get("crop"),
        season_or_month=payload.get("season_or_month"),
    )

    try:
        svc = get_service()
    except RuntimeError as exc:
        return jsonify({"error": str(exc), "model": DEFAULT_MODEL}), 500

    result = svc.generate_advice(req)
    if not result.ok:
        return jsonify({"error": result.error, "model": result.model}), 400

    return jsonify(
        {
            "model": result.model,
            "region": req.region,
            "language": req.language,
            "task_type": req.task_type,
            "advice": result.advice,
        }
    )


# ==============================================================================
# 4. Sample Test Runner
# ==============================================================================

SAMPLE_CASES = [
    AdviceRequest(
        region="Western India (Gujarat)",
        language="English",
        task_type="crop_planning",
        season_or_month="Next month",
        question="What should I grow next month in western part of India?",
    ),
    AdviceRequest(
        region="Kenya",
        language="English",
        task_type="harvest_timing",
        crop="Tomatoes",
        question="Is this a good time to harvest tomatoes in Kenya?",
    ),
    AdviceRequest(
        region="Brazil",
        language="Portuguese",
        task_type="pest_control",
        crop="Cotton",
        question="What can I use to treat pests on cotton organically in Brazil?",
    ),
]


def run_tests() -> None:
    runner_service = get_service()
    for idx, case in enumerate(SAMPLE_CASES, start=1):
        print(f"=== Case {idx}: {case.region} ({case.language}) ===")
        res = runner_service.generate_advice(case)
        if res.ok:
            print(res.advice)
        else:
            print(f"[ERROR] {res.error}")
        print()


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        port = int(os.environ.get("PORT", "5001"))
        app.run(host="0.0.0.0", port=port, debug=True)
