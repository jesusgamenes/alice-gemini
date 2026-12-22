import os
import requests
from fastapi import FastAPI, Request

app = FastAPI()

GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


@app.api_route("/{full_path:path}", methods=["GET", "POST"])
async def handler(request: Request, full_path: str):
    if request.method == "GET":
        return {"status": "ok"}

    body = await request.json()
    user_text = body.get("request", {}).get("original_utterance", "")

    if not user_text:
        return {
            "version": body.get("version", "1.0"),
            "session": body.get("session", {}),
            "response": {
                "end_session": False,
                "text": "Привет! Спроси меня о чём-нибудь."
            }
        }

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )

    try:
        r = requests.post(
            url,
            json={"contents": [{"parts": [{"text": user_text}]}]},
            timeout=4
        )
        if r.status_code != 200:
            answer = f"Ошибка Gemini (код {r.status_code}). Попробуйте позже."
        else:
            data = r.json()
            candidates = data.get("candidates")
            if not candidates:
                answer = "Gemini вернул пустой ответ."
            else:
                answer = candidates[0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"Исключение при запросе к Gemini: {e}")
        answer = "Извините, произошла ошибка при обращении к модели."

    return {
        "version": body.get("version", "1.0"),
        "session": body.get("session", {}),
        "response": {
            "end_session": False,
            "text": answer
        }
    }
