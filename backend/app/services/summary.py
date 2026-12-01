
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)


def generate_summary(context, language="English"):

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise ValueError(
            "Groq API key or model is missing. Check backend/app/.env"
        )

    client = Groq(api_key=api_key)

    prompt = f"""
You are a document summarization assistant.

Summarize the following document content.
Use simple and clear language.
Include the important points.
Do not add information that is not present in the document.

Write the summary only in {language}.

Document Content:
{context}

Summary:
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content
