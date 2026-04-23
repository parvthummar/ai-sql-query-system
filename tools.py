"""
tools.py — LangChain tools exposed to the ReAct agent.

Two tools:
  1. get_database_schema  — returns the live DB schema so the LLM can
                            generate accurate SQL.
  2. execute_sql_query    — validates then runs the SQL, returns a
                            formatted table or an error message.
"""

from langchain_core.tools import tool
from tabulate import tabulate

from database import get_schema, execute_query
from validator import validate_sql, ValidationError


@tool
def get_database_schema() -> str:
    """
    Returns the full schema of the connected MySQL database,
    including every table, column name, data type, primary keys,
    and foreign key relationships.

    Call this tool FIRST before writing any SQL so you know the
    exact table and column names.
    """
    try:
        schema = get_schema()
        return f"DATABASE SCHEMA:\n\n{schema}"
    except Exception as exc:
        return f"Error fetching schema: {exc}"


@tool
def execute_sql_query(sql: str) -> str:
    """
    Validates and executes a SQL SELECT query against the MySQL database.
    Returns the query results as a formatted table, or an error message
    if the query is invalid or unsafe.

    Args:
        sql: A SQL SELECT statement to execute. Must be a read-only query.
             Multi-step queries (joins, subqueries, aggregations) are supported.

    Rules enforced automatically:
      - Only SELECT statements are allowed.
      - DROP, DELETE, INSERT, UPDATE, etc. are rejected.
      - Stacked queries and obvious SQL injection patterns are blocked.
    """
    # ── 1. Validate ──────────────────────────────────────────────────────────
    try:
        clean_sql = validate_sql(sql)
    except ValidationError as exc:
        return f"[VALIDATION ERROR] {exc}\n\nPlease rewrite the query to fix this issue."

    # ── 2. Execute ───────────────────────────────────────────────────────────
    try:
        columns, rows = execute_query(clean_sql)
    except RuntimeError as exc:
        return f"[DATABASE ERROR] {exc}\n\nDouble-check table/column names against the schema."

    # ── 3. Format results ────────────────────────────────────────────────────
    if not rows:
        return "Query executed successfully. No rows returned."

    table = tabulate(rows, headers=columns, tablefmt="github")
    row_note = f"\n\n({len(rows)} row(s) returned)"
    return f"SQL: {clean_sql}\n\nRESULTS:\n{table}{row_note}"