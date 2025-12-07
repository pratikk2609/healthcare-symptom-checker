# app/services/symptom_checker.py

import json
import os

from app.schemas import SymptomResponse, Condition, NextStep


DISCLAIMER_TEXT = (
    "This tool does not provide medical diagnosis or treatment. "
    "It is intended for general educational purposes only and is not a substitute "
    "for professional medical advice, diagnosis, or treatment. "
    "Always consult a qualified healthcare provider about your symptoms or health condition. "
    "If you experience severe symptoms such as chest pain, difficulty breathing, "
    "confusion, or loss of consciousness, seek emergency medical care immediately."
)


async def analyze_symptoms_dummy(symptom_text: str) -> SymptomResponse:
    """
    Dummy implementation (no LLM). Safe fallback.
    """
    conditions = [
        Condition(
            name="Common Cold",
            likelihood="possible",
            explanation=(
                "Symptoms like runny nose, mild cough, and sore throat are commonly "
                "associated with a viral upper respiratory infection such as the common cold."
            ),
        ),
        Condition(
            name="Seasonal Allergies",
            likelihood="possible",
            explanation=(
                "If symptoms appear during certain seasons or in specific environments, "
                "they may be related to allergic reactions."
            ),
        ),
    ]

    next_steps = [
        NextStep(
            title="Monitor your symptoms",
            description="Observe your symptoms over the next 24–48 hours and note any changes or worsening.",
        ),
        NextStep(
            title="Use basic self-care",
            description=(
                "Stay hydrated, rest, and consider over-the-counter remedies if appropriate for you. "
                "Read labels carefully and follow instructions."
            ),
        ),
        NextStep(
            title="Consult a healthcare professional",
            description=(
                "If symptoms persist for several days, significantly worsen, or you feel very unwell, "
                "seek medical advice from a doctor."
            ),
        ),
    ]

    return SymptomResponse(
        disclaimer=DISCLAIMER_TEXT,
        possible_conditions=conditions,
        recommended_next_steps=next_steps,
    )


async def analyze_symptoms_gemini(symptom_text: str) -> SymptomResponse:
    """
    Main implementation using Gemini.
    VERY defensive: any error falls back to dummy.
    """

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("GEMINI_API_KEY not set, using dummy response.")
            return await analyze_symptoms_dummy(symptom_text)

        # Import here so missing package never breaks app import
        try:
            import google.generativeai as genai
        except ImportError:
            print("google-generativeai not installed, using dummy response.")
            return await analyze_symptoms_dummy(symptom_text)

        # Configure client
        genai.configure(api_key=api_key)

        prompt = f"""
You are an AI health information assistant.
You DO NOT provide medical diagnosis or treatment.
You only provide general, high-level educational information about possible conditions
and safe next steps based on the user's symptoms.

SAFETY RULES:
- Never claim to diagnose or treat diseases.
- Always clearly say that this is not a medical diagnosis and not a replacement for a doctor.
- Be extra cautious for severe or emergency symptoms (chest pain, difficulty breathing,
  confusion, loss of consciousness). Strongly recommend urgent medical care.
- Do NOT suggest exact medication names or dosages. Keep advice general.
- Always include a clear disclaimer.

User symptoms:
\"\"\"{symptom_text}\"\"\"

REQUIRED OUTPUT:
Return ONLY a single valid JSON object (no extra text) with this exact structure:

{{
  "disclaimer": string,
  "possible_conditions": [
    {{
      "name": string,
      "likelihood": string,
      "explanation": string
    }},
    ...
  ],
  "recommended_next_steps": [
    {{
      "title": string,
      "description": string
    }},
    ...
  ]
}}

Rules:
- 2 to 5 items in "possible_conditions".
- 3 to 6 items in "recommended_next_steps".
- Make sure the JSON is strictly valid and parseable.
- The disclaimer must match the safety rules above.
"""

        model = genai.GenerativeModel("gemini-1.5-flash")

        response = model.generate_content(
            prompt,
            generation_config={"temperature": 0.3},
        )

        # Some SDK versions may not have .text – be defensive
        content = ""
        if hasattr(response, "text") and response.text:
            content = response.text.strip()
        else:
            # Try to reconstruct from candidates/parts if needed
            try:
                parts = []
                for cand in getattr(response, "candidates", []) or []:
                    for part in getattr(cand, "content", {}).parts or []:
                        if hasattr(part, "text") and part.text:
                            parts.append(part.text)
                content = "\n".join(parts).strip()
            except Exception:
                pass

        if not content:
            print("Gemini returned empty content, using dummy response.")
            return await analyze_symptoms_dummy(symptom_text)

        print("Gemini raw content:", content)

        # Try parsing JSON
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            print("JSON parse error from Gemini:", repr(e))
            return await analyze_symptoms_dummy(symptom_text)

        disclaimer = data.get("disclaimer") or DISCLAIMER_TEXT

        possible_conditions_raw = data.get("possible_conditions", [])
        steps_raw = data.get("recommended_next_steps", [])

        possible_conditions = [
            Condition(
                name=item.get("name", "Unknown condition"),
                likelihood=item.get("likelihood", "unknown"),
                explanation=item.get(
                    "explanation",
                    "No explanation provided by the model.",
                ),
            )
            for item in possible_conditions_raw
        ]

        recommended_next_steps = [
            NextStep(
                title=item.get("title", "General advice"),
                description=item.get(
                    "description",
                    "No description provided by the model.",
                ),
            )
            for item in steps_raw
        ]

        return SymptomResponse(
            disclaimer=disclaimer,
            possible_conditions=possible_conditions,
            recommended_next_steps=recommended_next_steps,
        )

    except Exception as e:
        # Last-resort catch: absolutely never let exception go to the route
        print("Unexpected error in analyze_symptoms_gemini:", repr(e))
        return await analyze_symptoms_dummy(symptom_text)
