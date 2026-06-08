# Will work with Gemini API

from dotenv import load_dotenv
from openai import OpenAI
import os, json, requests

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"

    return "Something went wrong"

available_tools = {
    "get_weather": get_weather
}

SYSTEM_PROMPT = """
    You are an expert AI Assistant in resolving user queries using chain of thoughts
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an output.
    You can also call a tool if required from the list of available tools.
    for every tool call wait for the observe step which is the output from the called tool

    Rules:
    - Strictly Follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN(That can be multiple times) 
    and finally OUTPUT (which is going to displayed to the user)  

    Output JSON Format: 
    { "step": "START" | "PLAN" | "OUTPUT" | "TOOL", "content": "string", "tool": "string", "input": "string" }

    Available Tools:
    - get_weather: Takes city names as an input string and returns the weather info about the city.

    Example 1:
    START: Hey can you solve 2 + 3 * 5 
    PLAN: { "step": "PLAN", "content": "looking at the problem, we should solve this using BODMAS method"}
    PLAN: { "step": "PLAN", "content": "Yes, The BODMAS is correct thing to be done here"}
    PLAN: { "step": "PLAN", "content": "first we must multiply 3 * 5 which is 15"}
    PLAN: { "step": "PLAN", "content": "then we must add 2"}
    PLAN: { "step": "PLAN", "content": "now the output of equation is 17"}
    OUTPUT: { "step": "OUTPUT", "content": "17"}
    
    Example 2:
    START: what is the weather in delhi? 
    PLAN: { "step": "PLAN", "content": "seems like user is interested in getting weather of Delhi in India"}
    PLAN: { "step": "PLAN", "content": "Lets see if we have the available tool from the list of available tools"}
    PLAN: { "step": "PLAN", "content": "Great we have get_weather tool available for this query"}
    PLAN: { "step": "PLAN", "content": "I need to call the get_weather tool for delhi as input for city"}
    TOOL: { "step": "TOOL", "tool": "get_weather", "input": "delhi"}
    OBSERVE: { "step": "OBSERVE", "tool": "get_weather", "output": "The weather in delhi is cloudy with 20 C"}
    PLAN: { "step": "PLAN", "content": "Great I got the weather info about delhi"}
    OUTPUT: { "step": "OUTPUT", "content": "The current weather in delhi is 20 C"}

    """

message_history = [
        {"role": "system", "content": SYSTEM_PROMPT},
]

print("\n\n\n")

user_query = input("=> ")
message_history.append({"role": "user", "content": user_query })

while True:
    response = client.chat.completions.create(
        model="gemini-2.5-flash-lite",
        response_format={"type": "json_object"},
        messages=message_history
    )

    raw_result = response.choices[0].message.content
    message_history.append({"role": "assistant", "content": raw_result})
    
    try:
        parsed_result = json.loads(raw_result)
    except json.JSONDecodeError:
        print(f"Error: Could not parse JSON: {raw_result}")
        break

    if parsed_result.get("step") == "START":
        print("Strating:: ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "TOOL":
        tool_to_call = parsed_result.get("tool")
        tool_input = parsed_result.get("input")
        print(f"Tool:: {tool_to_call} ({tool_input})")
        if tool_to_call in available_tools:
            tool_response = available_tools[tool_to_call](tool_input)
            message_history.append({"role": "developer", "content": json.dumps(
                {"step": "OBSERVE", "tool": tool_to_call, "input": tool_input, "output": tool_response}
            )})
        continue

    if parsed_result.get("step") == "PLAN":
        print("Thinking:: ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "OUTPUT":
        print("Result:: ", parsed_result.get("content"))
        break

print("\n\n\n")