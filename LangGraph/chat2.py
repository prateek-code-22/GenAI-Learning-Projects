# conditional edge , smart routing, checkpoints and saving state persistence

from dotenv import load_dotenv
from openai import OpenAI
from typing_extensions import TypedDict
from typing import Optional, Literal
from langgraph.graph import StateGraph, START, END
import os


load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)


class State(TypedDict):
    user_query: str
    llm_output: Optional[str]
    is_good:Optional[bool]


def chatbot(state: State):
    print("chatbot Node", state)
    
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        messages=[
            {
                "role": "user", "content": state.get("user_query")
            }
        ]
    )

    state["llm_output"] = response.choices[0].message.content
    return state

def evalaute_response(state: State) -> Literal["chatbot_openai", "endnode"]:
    print("Evaluate Node", state)
    
    if True:
        return "endnode"
    
    return "chatbot_openai"    
   
def chatbot_openai(state: State):
    print("OpenAI Chatbot Node", state)
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user", "content": state.get("user_query")
            }
        ]
    )
    state["llm_output"] = response.choices[0].message.content
    return state

def endnode(state: State):
    print("Endnode Node", state)
    return state

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("chatbot_openai",chatbot_openai)
graph_builder.add_node("endnode", endnode)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", evalaute_response)

graph_builder.add_edge("chatbot_openai", "endnode")
graph_builder.add_edge("endnode", END)

graph = graph_builder.compile()

updated_state = graph.invoke(State({"user_query":"Hey, what is 2+2 ?"}))
print(updated_state)


