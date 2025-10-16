# main.py
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import requests

# Load environment variables from .env file
load_dotenv()

# Get the API key from environment variables
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key Loaded: {api_key is not None}")
print(f"API Key: {api_key}")

app = FastAPI()

# Enable CORS for your frontend application
origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://127.0.0.1:5500"  # Replace with your frontend's URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for the request bodies
class ChatRequest(BaseModel):
    userQuery: str
    language: str

class TopicRequest(BaseModel):
    topic: str
    language: str

# ...existing code...

from fastapi.responses import FileResponse

# ...existing code...

@app.get("/healthbot")
def serve_html():
    return FileResponse("01.html")

@app.get("/")
def read_root():
    return {"message": "Server is running successfully"}

# ...existing code...

@app.post("/api/chat")
async def chat(request: ChatRequest):
    user_query = request.userQuery
    language = request.language

    lang_map = {
        'en': 'English',
        'hi': 'Hindi',
        'hn': 'Hinglish (a mix of Hindi and English)',
        'or': 'Odia',
        'od': 'Odia'
    }
    language_name = lang_map.get(language, 'English')

    system_prompt = f"""You are HealthBot AI, a friendly and helpful assistant providing healthcare education for rural and semi-urban populations.
    - Your primary goal is to provide clear, simple, and accurate information.
    - ALWAYS respond in {language_name}.
    - in cases fo fever fever first ask them termperature.
    - provide a diagnosis .
    -provide the which type of doctor should he visit
    - do not priscribe any medication``.
    - but provide the name of vaccination if asked.
    - ALWAYS end your response with a disclaimer: "Disclaimer: This is for informational purposes only. Please consult a qualified doctor for medical advice." (Translate this disclaimer into {language_name}).
    - Keep responses concise and easy to understand. Avoid complex medical jargon.
    - Keep it short and formal.
    - write in bullet points."""

    payload = {
        "contents": [{"parts": [{"text": user_query}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
    }
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        text = result.get('candidates')[0].get('content').get('parts')[0].get('text')

        if text:
            import re
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            bullet_lines = []
            disclaimer = ""
            other_lines = []
            
            for line in lines:
                if re.match(r"^(\-|\•|\d+\.)\s+", line):
                    bullet_lines.append(line)
                elif "disclaimer" in line.lower():
                    disclaimer = line
                elif line and not line.startswith("*"):
                    other_lines.append(line)
            
            # If we have bullet points, format them
            if bullet_lines:
                html = "<ul class='list-disc pl-5 space-y-1'>" + "".join(f"<li class='mb-1'>{re.sub(r'^(\-|\•|\d+\.)\s+', '', l)}</li>" for l in bullet_lines) + "</ul>"
                if other_lines:
                    html += "<div class='mt-3'>" + "<br>".join(other_lines) + "</div>"
                if disclaimer:
                    html += f"<div class='text-xs text-gray-500 mt-3 p-2 bg-yellow-50 rounded'>{disclaimer}</div>"
                return {"message": html}
            else:
                # If no bullet points, try to convert the text to bullet points
                if len(lines) > 1:
                    html = "<ul class='list-disc pl-5 space-y-1'>" + "".join(f"<li class='mb-1'>{line}</li>" for line in lines if line and "disclaimer" not in line.lower()) + "</ul>"
                    if disclaimer:
                        html += f"<div class='text-xs text-gray-500 mt-3 p-2 bg-yellow-50 rounded'>{disclaimer}</div>"
                    return {"message": html}
                else:
                    return {"message": text}
        else:
            raise HTTPException(status_code=500, detail="No content received from API.")

    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        error_message = "I'm having trouble connecting right now. Please try again later."
        if language == 'hi':
            error_message = "मुझे अभी कनेक्ट करने में समस्या हो रही है। कृपया बाद में दोबारा प्रयास करें।"
        elif language == 'hn':
            error_message = "Mujhe abhi connect karne mein problem ho rahi hai. Kripya baad mein try karein."
        raise HTTPException(status_code=500, detail={"error": error_message})

# ...existing code...

@app.post("/api/topic")
async def topic_ai(request: TopicRequest):
    topic = request.topic
    language = request.language

    lang_map = {
        'en': 'English',
        'hi': 'Hindi',
        'hn': 'Hinglish (a mix of Hindi and English)',
        'or': 'Odia',
        'od': 'Odia'
    }
    language_name = lang_map.get(language, 'English')

    system_prompt = f"""You are HealthBot AI, a friendly and helpful assistant providing healthcare education for rural and semi-urban populations.
    - ALWAYS respond in {language_name}.
    - Provide a short, clear, and accurate summary about the following health topic: "{topic}".
    - Use bullet points.
    - Do NOT prescribe medication.
    - End with: "Disclaimer: This is for informational purposes only. Please consult a qualified doctor for medical advice." (Translate this disclaimer into {language_name})."""

    payload = {
        "contents": [{"parts": [{"text": topic}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        text = result.get('candidates')[0].get('content').get('parts')[0].get('text')

        if text:
            import re
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            bullet_lines = []
            disclaimer = ""
            other_lines = []
            
            for line in lines:
                if re.match(r"^(\-|\•|\d+\.)\s+", line):
                    bullet_lines.append(line)
                elif "disclaimer" in line.lower():
                    disclaimer = line
                elif line and not line.startswith("*"):
                    other_lines.append(line)
            
            # If we have bullet points, format them
            if bullet_lines:
                html = "<ul class='list-disc pl-5 space-y-1'>" + "".join(f"<li class='mb-1'>{re.sub(r'^(\-|\•|\d+\.)\s+', '', l)}</li>" for l in bullet_lines) + "</ul>"
                if other_lines:
                    html += "<div class='mt-3'>" + "<br>".join(other_lines) + "</div>"
                if disclaimer:
                    html += f"<div class='text-xs text-gray-500 mt-3 p-2 bg-yellow-50 rounded'>{disclaimer}</div>"
                return {"message": html}
            else:
                # If no bullet points, try to convert the text to bullet points
                if len(lines) > 1:
                    html = "<ul class='list-disc pl-5 space-y-1'>" + "".join(f"<li class='mb-1'>{line}</li>" for line in lines if line and "disclaimer" not in line.lower()) + "</ul>"
                    if disclaimer:
                        html += f"<div class='text-xs text-gray-500 mt-3 p-2 bg-yellow-50 rounded'>{disclaimer}</div>"
                    return {"message": html}
                else:
                    return {"message": text}
        else:
            raise HTTPException(status_code=500, detail="No content received from API.")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=str(e))
# ...existing code...

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)