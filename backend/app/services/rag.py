
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Locate the .env file inside backend/app/
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)


def generate_answer(question, context, language="English"):
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise ValueError(
            "Groq API key or model is missing. Check backend/app/.env"
        )

    client = Groq(api_key=api_key)

    prompt = f"""
You are an AI Customer Support Assistant.

Answer using ONLY the knowledge base context.
Do not invent information.

IMPORTANT LANGUAGE RULE:
Answer the customer only in {language}.
If the customer selects Telugu, answer in natural Telugu.
If the customer selects English, answer in English.

If the answer is unavailable, explain that in {language}
and ask the customer to contact customer support.

Knowledge Base:
{context}

Customer Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content
