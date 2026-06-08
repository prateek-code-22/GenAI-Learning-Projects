# Chain of thought - Reasoning (stepwise instruction)

from dotenv import load_dotenv
from openai import OpenAI
import json, os

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

SYSTEM_PROMPT = """
    You are an expert AI Assistant in resolving user queries using chain of thoughts
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an output.

    Rules:
    - Strictly Follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN(That can be multiple times) 
    and finally OUTPUT (which is going to displayed to the user)  

    Output JSON Format: 
    { "step": "START" | "PLAN" | "OUTPUT", "content": "string"}

    Example:
    START: Hey can you solve 2 + 3 * 5 
    PLAN: { "step": "PLAN": "content": "looking at the problem, we should solve this using BODMAS method"}
    PLAN: { "step": "PLAN": "content": "Yes, The BODMAS is correct thing to be done here"}
    PLAN: { "step": "PLAN": "content": "first we must multiply 3 * 5 which is 15"}
    PLAN: { "step": "PLAN": "content": "first we must add the 2"}
    PLAN: { "step": "PLAN": "content": "now the output of equation is 17"}
    OUTPUT: {"step": "OUTPUT": "content": "3.5"}
    """

message_history = [
        {"role": "system", "content": SYSTEM_PROMPT},
]

print("\n\n\n")

user_query = input("=> ")
message_history.append({"role": "user", "content": user_query })

while True:
    response = client.chat.completions.create(
    model="gemini-2.5-flash",
    response_format={"type": "json_object"},
    messages=message_history
    )

    raw_result = response.choices[0].message.content
    message_history.append({"role": "assistant", "content": raw_result})
    parsed_result = json.loads(raw_result)

    if parsed_result.get("step") == "START":
        print("Strating:: ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "PLAN":
        print("Thinking:: ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "OUTPUT":
        print("Result:: ", parsed_result.get("content"))
        break


print("\n\n\n")

    # for mannual passing of next thought as message to model
    # messages=[
    #     {"role": "system", "content": SYSTEM_PROMPT},
    #     {"role": "user", "content": "Hey can u write code for substracting 2 numbers"},
    #     # add the next messages.
    #     {"role": "assistant", "content": json.dumps({""})},

    # ]

