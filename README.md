🏥 Healthcare Symptom Checker

A simple FastAPI-based tool that takes user symptoms and returns possible conditions, recommended next steps, and a medical disclaimer.
Includes both an API endpoint and a browser UI.

🚀 How to Run
1. Clone the repo
git clone https://github.com/pratikk2609/healthcare-symptom-checker.git
cd healthcare-symptom-checker

2. Create virtual environment

Windows

python -m venv venv
venv\Scripts\activate


Mac/Linux

python -m venv venv
source venv/bin/activate

3. Install dependencies
pip install -r requirements.txt

4. Start the server
uvicorn app.main:app --reload

🌐 Endpoints
✔ API Docs

http://127.0.0.1:8000/docs

✔ HTML UI

http://127.0.0.1:8000/ui

✔ API Endpoint

POST /check-symptoms

{
  "symptoms": "I have a sore throat and mild fever."
}

🧠 Output Includes

possible_conditions (not a diagnosis)

recommended_next_steps

mandatory medical disclaimer

If no LLM key is set, the app uses a safe dummy response.



THERE ARE SOME ERRORS FETCHING THE UI PART, WILL FIX IT ASAP
