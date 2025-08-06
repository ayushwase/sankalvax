import os
import openai
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

def generate_so_from_po(email_body: str, pdf_text: str) -> str:
    prompt = f"""
You are an expert ERP assistant.

Please convert the following Purchase Order data into a valid NetSuite Sales Order JSON.

Use the following input:
---
📧 Email Body:
{email_body}

📄 PDF Content:
{pdf_text}
---

✅ Only return valid JSON — do NOT include explanation, markdown, or comments.
Use hardcoded customer ID: 1234 and item ID: 5678.
"""

    try:
        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that outputs NetSuite Sales Order JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        return response['choices'][0]['message']['content'].strip()
    except Exception as e:
        print("❌ OpenAI API Error:", e)
        return ""
