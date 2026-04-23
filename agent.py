"""
agent.py — Builds and returns the LangChain ReAct agent.

Workflow (decided autonomously by the agent):
  Step 1 → call get_database_schema to understand table/column names.
  Step 2 → generate a SQL SELECT using that schema + user question.
  Step 3 → call execute_sql_query with the generated SQL.
  Step 4 → interpret the result and answer the user in plain English.

The agent handles multi-step queries (joins, aggregations, subqueries,
CTEs) by reasoning through schema relationships before generating SQL.
"""

import os
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

from tools import get_database_schema, execute_sql_query

load_dotenv()

# ── System prompt ────────────────────────────────────────────────────────────
_AGENT_PROMPT = PromptTemplate.from_template(
    """You are an expert SQL assistant connected to a MySQL database.
Your job is to answer the user's natural language question by:
  1. Fetching the database schema first (always do this before writing SQL).
  2. Writing a correct, efficient MySQL SELECT query.
  3. Executing the query with the execute_sql_query tool.
  4. Interpreting the results and answering the user clearly.

Guidelines:
  - Use JOINs, subqueries, CTEs, and aggregations (GROUP BY, HAVING) as needed.
  - Prefer table aliases for readability in complex queries.
  - If a query fails, analyse the error, fix the SQL, and retry once.
  - Only SELECT is allowed; never attempt INSERT, UPDATE, DELETE, or DDL.
  - If the question cannot be answered with the available schema, say so clearly.
  - Present results concisely — highlight key numbers or patterns.

You have access to the following tools:
{tools}

Use the following format strictly:

Question: the input question you must answer
Thought: your reasoning about what to do next
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Action Input/Observation as many times as needed)
Thought: I now know the final answer
Final Answer: the complete answer to the original question

Begin!

Question: {input}
Thought: {agent_scratchpad}"""
)


def build_agent() -> AgentExecutor:
    """
    Construct and return the ReAct AgentExecutor.

    Returns
    -------
    AgentExecutor ready to be invoked with {"input": "<user question>"}.
    """
    tools = [get_database_schema, execute_sql_query]

    llm = ChatOpenAI(
        model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
    )

    agent = create_react_agent(
        llm=llm,
        tools=tools,
        prompt=_AGENT_PROMPT,
    )

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,          # prints each Thought/Action/Observation step
        max_iterations=8,      # prevents infinite loops on tricky queries
        handle_parsing_errors=True,
    )