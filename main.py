import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai

app = FastAPI()

# Allow your index.html (anywhere) to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

@app.post("/")
async def handle_request(request: Request):
    data = await request.json()
    lang = data.get("language", "English")

    if data.get("type") == "chat":
        question = data.get("question", "")
        prompt = (
            f"Answer this home health question calmly in {lang}: '{question}'. "
            f"Return ONLY valid JSON: {{\"reply\": \"your answer\"}}."
        )
    else:
        age = data.get("age", "")
        duration = data.get("duration_days", "")
        severity = data.get("severity", "")
        symptoms = data.get("symptoms", [])
        prompt = (
            f"Act as a calm home health awareness assistant in {lang}. "
            f"Patient Age: {age}, Duration: {duration} days, Severity: {severity}, Symptoms: {symptoms}. "
            f"Return ONLY valid JSON with these exact 3 keys: "
            f"{{\"possible_conditions\": \"...\", \"home_care\": \"...\", \"red_flags\": \"...\"}}"
        )

    res = model.generate_content(
        prompt,
        generation_config={"response_mime_type": "application/json"}
    )
    return res.text
