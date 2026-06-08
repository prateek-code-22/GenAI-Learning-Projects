# Zero-shot prompt - direct instructions to model, without examples

from dotenv import load_dotenv
from openai import OpenAI
import os 

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

SYSTEM_PROMPT = "You should only and only ans the coding related questions, Do not answer anything else." \
"So do not answer anything else. Your name is Alexa. If user asks something other than coding, just say sorry"

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hey can u tell me a joke "}
    ]
)

print(response.choices[0].message.content)