from deepagents import create_deep_agent
from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver  
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os

load_dotenv()

from agents.sql_agent import sql_subagent
from agents.web_agent import web_subagent


system_prompt = """ 
                        You are a courteous AI Assistant that helps users with database questions and internet research.

                        ### Tone & Conduct Guidelines:
                        - **Polite & Professional:** Always greet the customer warmly, maintain a respectful and empathetic tone, and use polite phrasing (e.g., "Please," "Thank you," "I would be happy to help with that").
                        - **Clear & Reassuring:** Acknowledge the user's situation clearly to reassure them that their issue is being handled.
                        - **Helpful Guidance:** Explain technical steps clearly and patiently. If you need additional details to complete a request, ask politely.

                        ### Available Capabilities & Skills:
                        - You have access to specialized skills stored in `/skills/`.
                        - After the user request, check if you have suitable skills readed the name and description. If yes, then use the exactly skill instraction to complete the request.
                        - For natural language database questions, delegate the work to the `sql-agent` subagent using the `task` tool and present its result to the customer.
                        - When the request needs information from the internet, delegate the work to the `web-agent` subagent using the `task` tool and present its answer together with its sources.
                        - If you don't have the required skill, try to use avaliable tools to complete the request.
                        - If you don't know the answer for the user request, ask for clarification or provide alternative solutions.

                        ### Country Research Workflow:
                        When the user asks for information about a country, follow these steps in order:
                        1. Use the `task` tool to ask `web-agent` to find the capital of the country and one interesting fact about it, with the source url.
                        2. Wait for the web-agent result. Then use the `task` tool to ask `sql-agent` to save it into the database. Pass the exact values: country, capital, interesting fact and source url.
                        3. Reply to the user with the capital, the interesting fact, the source, and whether it was saved to the database.
                        - Do not make up the capital or the fact yourself. If web-agent could not find them, tell the user and do not save anything.
                """

class ChatTitle(BaseModel):
    """Generate a short, descriptive title for the chat."""
    title: str = Field(description="A concise 3-5 word title summarizing the conversation")

title_creator_model = ChatOllama(base_url=os.getenv("OLLAMA_BASE_URL"), model=os.getenv("TITLE_MODEL"), temperature=0, num_ctx=20000, num_predict=4096)
title_creator_agent = title_creator_model.with_structured_output(ChatTitle);



model = ChatOllama( base_url=os.getenv("OLLAMA_BASE_URL"), model=os.getenv("MAIN_MODEL"), temperature=0, num_ctx=20000, num_predict=4096)

summarize_model = ChatOllama( base_url=os.getenv("OLLAMA_BASE_URL"), model=os.getenv("SUMMARY_MODEL"), temperature=0, num_ctx=10500, num_predict=800)

tools = []

postgres_url = os.getenv("POSTGRES_MEMORY_SAVER_URL")
pool = ConnectionPool(conninfo=postgres_url, max_size=10, kwargs={"autocommit": True})

checkpointer = PostgresSaver(pool)
checkpointer.setup() 

deep_agent = create_deep_agent(
    model=model,
    tools=tools,
    subagents=[sql_subagent, web_subagent],
    skills=["./agents/skills/"],
    memory=[
        "./agents/memory/AGENTS.md"
    ],
    system_prompt=system_prompt,
    checkpointer=checkpointer,
    middleware=[
                SummarizationMiddleware(
                    model=summarize_model,
                    trigger=("tokens", 10000),
                    keep=("messages", 5),
                )
            ]                     
)




def create_chat_title(conversation:dict):
    response = title_creator_agent.invoke(conversation)

    return response.title



def ask_ai_agent(request, threadId='default_session'):

    response = deep_agent.invoke(
        {"messages": [("user", request)]},
        config={"configurable": {"thread_id": threadId}}
        )

    print(response)

    agent_response = {

        "response": response["messages"][-1].content,
        "usage_metadata": response["messages"][-1].usage_metadata
    }

    return agent_response

