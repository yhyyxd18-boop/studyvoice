# language: Python, file: core/llm.py
import requests

import os
API_KEY = os.environ.get("GROQ_API_KEY", "")
MODEL = "llama-3.3-70b-versatile"
URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM = (
    "انت مساعد مذاكرة عربي. جاوب بدقة وباختصار، اشرح خطوة بخطوة، "
    "واسأل سؤال متابعة لو يفيد. الرد بصيغة مناسبة للنطق الصوتي بلا رموز."
)


class Llm:
    def __init__(self):
        self.history = [{"role": "system", "content": SYSTEM}]

    def ask(self, user_text: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        if len(self.history) > 22:
            del self.history[1:len(self.history) - 20]
        r = requests.post(
            URL,
            headers={"Authorization": f"Bearer {API_KEY}",
                     "Content-Type": "application/json"},
            json={"model": MODEL, "messages": self.history,
                  "temperature": 0.4, "max_tokens": 800},
            timeout=60,
        )
        r.raise_for_status()
        reply = r.json()["choices"][0]["message"]["content"].strip()
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def reset(self):
        self.history = [{"role": "system", "content": SYSTEM}]
