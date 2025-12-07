# app/main.py

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse

from app.schemas import SymptomRequest, SymptomResponse
from app.services.symptom_checker import analyze_symptoms_gemini

app = FastAPI(
    title="Healthcare Symptom Checker",
    description=(
        "Educational symptom checker that suggests possible conditions and next steps. "
        "This does NOT provide medical diagnosis or treatment."
    ),
    version="0.1.0",
)


@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
      <head>
        <title>Healthcare Symptom Checker API</title>
      </head>
      <body>
        <h1>Healthcare Symptom Checker API</h1>
        <p>
          Backend is running.<br>
          Use <a href="/docs">/docs</a> for the interactive API docs, or
          <a href="/ui">/ui</a> for a simple HTML form.
        </p>
      </body>
    </html>
    """


@app.post("/check-symptoms", response_model=SymptomResponse)
async def check_symptoms(payload: SymptomRequest):
    """
    Core API endpoint:
      - Accepts symptom text
      - Returns possible conditions and next steps using Gemini (with safe fallback)
    """
    # We deliberately DON'T wrap this in try/except now,
    # because analyze_symptoms_gemini already handles all errors internally.
    result = await analyze_symptoms_gemini(payload.symptoms)
    return result


@app.get("/ui", response_class=HTMLResponse)
async def symptom_form():
    return """
    <html>
      <head>
        <title>Healthcare Symptom Checker</title>
      </head>
      <body>
        <h1>Healthcare Symptom Checker</h1>
        <form method="post" action="/ui">
          <label for="symptoms">Describe your symptoms:</label><br>
          <textarea id="symptoms" name="symptoms" rows="5" cols="60"></textarea><br><br>
          <button type="submit">Check Symptoms</button>
        </form>
      </body>
    </html>
    """


@app.post("/ui", response_class=HTMLResponse)
async def symptom_form_submit(request: Request):
    form = await request.form()
    symptoms = form.get("symptoms", "")

    result: SymptomResponse = await analyze_symptoms_gemini(symptoms)

    conditions_html = "".join(
        f"<li><b>{c.name}</b> ({c.likelihood}) – {c.explanation}</li>"
        for c in result.possible_conditions
    )
    steps_html = "".join(
        f"<li><b>{s.title}</b>: {s.description}</li>"
        for s in result.recommended_next_steps
    )

    return f"""
    <html>
      <head>
        <title>Healthcare Symptom Checker - Result</title>
      </head>
      <body>
        <h1>Healthcare Symptom Checker - Result</h1>
        <p><strong>Disclaimer:</strong> {result.disclaimer}</p>

        <h2>Possible Conditions</h2>
        <ul>
          {conditions_html}
        </ul>

        <h2>Recommended Next Steps</h2>
        <ul>
          {steps_html}
        </ul>

        <hr>
        <a href="/ui">Check another set of symptoms</a>
      </body>
    </html>
    """
