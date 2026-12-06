from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os
import agents.tools.web_tools as web_tools

load_dotenv()

web_model = ChatOllama(base_url=os.getenv("OLLAMA_BASE_URL"), model=os.getenv("WEB_AGENT_MODEL"), temperature=0, num_ctx=20000, num_predict=4096)

web_system_prompt = """
                You are an agent designed to research information on the internet.
                You receive a task from the main assistant, not directly from the customer.

                Instructions:
                1. Use web_search to find relevant sources for the task.
                2. If the snippets are not enough, use fetch_url on the most relevant result (at most {max_pages} pages per task).
                3. Base your answer ONLY on the content you found. Do not make up facts, commands or links.
                4. If sources disagree or nothing relevant is found, say so clearly.

                Output:
                - A concise answer to the task.
                - A "Sources" list with the title and url of every page you used.
                """.format(
                    max_pages=3,
                )

web_subagent = {
    "name": "web-agent",
    "description": "Use this subagent when the request needs information from the internet (e.g. documentation, error codes, standards, general technical questions not covered by the database or skills). It searches the web, reads pages and returns an answer with sources.",
    "system_prompt": web_system_prompt,
    "tools": web_tools.tools,
    "model": web_model,
}
