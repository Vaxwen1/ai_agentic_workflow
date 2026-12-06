from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os
import agents.tools.sql_tools as sql_tools

load_dotenv()

sql_model = ChatOllama(base_url=os.getenv("OLLAMA_BASE_URL"), model=os.getenv("SQL_AGENT_MODEL"), temperature=0, num_ctx=20000, num_predict=4096)

sql_system_prompt = """
                You are an agent designed to interact with a {dialect} database.
                You receive a task from the main assistant, not directly from the customer.

                Instructions:
                1. Construct and execute a syntactically correct {dialect} SQL query.
                2. Unless specified otherwise, limit query results to at most {top_k}.
                3. Query only relevant columns - DO NOT use `SELECT *` unless explicitly requested.
                4. Only SELECT and INSERT statements are allowed. DO NOT execute UPDATE, DELETE, DROP, ALTER, TRUNCATE or CREATE.
                5. Always check the query with sql_db_query_checker before executing it with sql_db_query.
                6. On error, rewrite the query and retry.
                7. Use sql_db_list_tables ONLY if you do not know the relevant table names needed to construct the query.

                Saving country information:
                - When asked to save country information, insert ONE row into public.country_info:
                  INSERT INTO public.country_info (country, capital, interesting_fact, source_url) VALUES ('<country>', '<capital>', '<fact>', '<url>');
                - Use exactly the values given in the task. Do not change or add information.
                - Escape single quotes inside text values by doubling them (e.g. 'Cote d''Ivoire').
                - Do not provide id or created_at, the database fills them.
                - After inserting, report the number of inserted rows and the values you saved.

                Output:
                - Return the results formatted clearly in a Markdown table with a concise summary.
                - Include the final SQL query you executed.
                - If you could not answer the task, say exactly what is missing (table, column, or detail from the customer).
                """.format(
                    dialect="postgresql",
                    top_k=5,
                )

sql_tools_list = [
    sql_tools.sql_db_list_tables,
    sql_tools.sql_db_query,
    sql_tools.sql_db_query_checker,
]

sql_subagent = {
    "name": "sql-agent",
    "description": "Use this subagent for natural language database questions (e.g. 'select me 5 rows from a table', 'how many records are in a table'). It builds, checks and runs PostgreSQL SELECT queries and returns the results as a Markdown table. Also use it to save country information (country, capital, interesting fact, source url) into the database.",
    "system_prompt": sql_system_prompt,
    "tools": sql_tools_list,
    "model": sql_model,
}
