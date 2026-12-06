from langchain.tools import tool
from agents.tools.config.db_conn import connect
import json


@tool
def sql_db_list_tables() -> str:
    """Input is an empty string, output is a comma-separated list of tables in the database."""
    try:
        con = connect()
    except Exception as e:
        return f"Error: could not connect to the database: {e}"
    tables=[]
    try:
        cursor = con.cursor()
        cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema');")
        for row in cursor.fetchall():
                tables.append({"table_name": row[0]})
        
        return json.dumps(tables, indent=4)
    finally:
        con.close()

@tool
def sql_db_query(query: str) -> str:
    """Input to this tool is a detailed and correct SQL query (SELECT or INSERT), output is a result from the database.
    For SELECT the rows are returned, for INSERT the number of inserted rows is returned.
    If the query is not correct, an error message will be returned.
    If an error is returned, rewrite the query, check the query, and try again.
    If you encounter an issue with Unknown column 'xxxx' in 'field list', use sql_db_schema to query the correct table fields."""
    try:
        con = connect()
    except Exception as e:
        return f"Error: could not connect to the database: {e}"
    try:
        cursor = con.cursor()
        cursor.execute(query)
        if cursor.description is None:
            con.commit()
            return f"OK: {cursor.rowcount} row(s) affected."
        res = cursor.fetchall()
        return str(res)
    except Exception as e:
        con.rollback()
        return f"Error: {e}"
    finally:
        con.close()


@tool
def sql_db_query_checker(query: str) -> str:
    """Use this tool to double check if your query is correct before executing it.
    Always use this tool before executing a query with sql_db_query!"""
    trigger_prompt = """{query}

    Double check the PostgreSQL query above for common mistakes, including:
    - Using NOT IN with NULL values
    - Using UNION when UNION ALL should have been used
    - Using BETWEEN for exclusive ranges
    - Data type mismatch in predicates or implicit conversions (e.g., comparing text to integers)
    - Incorrect handling of case sensitivity in identifiers (Postgres converts unquoted identifiers to lowercase; use "double_quotes" for mixed-case/reserved names)
    - Improper string concatenation (use `||` or `concat()`, not `+`)
    - Incorrect PostgreSQL casting syntax (e.g., use `::datatype` or `CAST(x AS datatype)`)
    - Schema qualification issues (e.g., forgetting `public.` or schema prefix when querying non-standard schemas)
    - Using the correct number of arguments and syntax for PostgreSQL-specific functions
    - Using the proper columns for joins

    If there are any of the above mistakes, rewrite the query. If there are no mistakes, just reproduce the original query.

    Output the final SQL query only.

    SQL Query: """.format(query=query)
    return trigger_prompt


tools = [sql_db_list_tables, sql_db_query, sql_db_query_checker]

