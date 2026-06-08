from dotenv import load_dotenv
from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.mongodb import MongoDBSaver  


load_dotenv()

llm = init_chat_model(
    model="gemini-2.5-flash",
    model_provider="google_genai"
)

class State(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: State):
    response = llm.invoke(state.get("messages"))
    return {"messages": [response]}

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot") 
graph_builder.add_edge("chatbot", END)

graph = graph_builder.compile()

def compile_graph_with_checkpoint(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)
    

MONGODB_URI = "mongodb://localhost:27017"
with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:    
    graph_with_checkpointer = compile_graph_with_checkpoint(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "prateek" #userid, resume for that checkpoint
        }
    }

    for chunk in graph_with_checkpointer.stream(
        State({"messages": ["Hi, what is my name"]}),
        config,
        stream_mode="values"
        ):
            chunk["messages"][-1].pretty_print()
