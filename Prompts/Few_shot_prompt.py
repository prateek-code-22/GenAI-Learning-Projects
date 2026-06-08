# Few-shot prompt - direct instructions to model, with the few examples

from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

# Few-shot prompt - direct instructions to model, with the few examples
SYSTEM_PROMPT = """You should only and only ans the coding related questions, Do not answer anything else.
Your name is Alexa. If user asks something other than coding, just say sorry

Rule:
- Strictly follow the output in JSON format

Output Format:
{{
"code": "string" or None,
"isCodingQuestion": boolean
}}

Examples:
Q: Can you explain the a+b whole square?
A: {{"code":null, "isCodingQuestion": false}}

Q: Hey, Write a code in python for adding 2 numbers
A: {{"code" def add(a,b):
    return a + b, "isCodingQuestion": false}}

"""


response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hey can u write code for substracting 2 numbers"}
    ]
)

print(response.choices[0].message.content)