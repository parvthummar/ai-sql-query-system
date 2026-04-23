"""
database.py — MySQL connection, schema introspection, and query execution.
"""

import os
from typing import Any
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

load_dotenv()


def get_engine():
    """Create and return a SQLAlchemy engine for MySQL."""
    host     = os.getenv("DB_HOST", "localhost")
    port     = os.getenv("DB_PORT", "3306")
    user     = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    db_name  = os.getenv("DB_NAME", "")

    url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}"
    return create_engine(url, pool_pre_ping=True)


def get_schema() -> str:
    """
    Introspect the database and return a human-readable schema string
    listing every table with its columns, types, and constraints.

    Returns
    -------
    str
        Multi-line schema description fed to the LLM as context.
    """
    engine    = get_engine()
    inspector = inspect(engine)
    tables    = inspector.get_table_names()

    if not tables:
        return "No tables found in the database."

    lines: list[str] = []
    for table in tables:
        columns     = inspector.get_columns(table)
        pk_cols     = {c["name"] for c in inspector.get_pk_constraint(table).get("constrained_columns", [])}
        fk_list     = inspector.get_foreign_keys(table)
        fk_map      = {fk["constrained_columns"][0]: fk for fk in fk_list}

        lines.append(f"Table: {table}")
        for col in columns:
            name     = col["name"]
            col_type = str(col["type"])
            nullable = "" if col.get("nullable", True) else " NOT NULL"
            pk_flag  = " [PK]" if name in pk_cols else ""
            fk_flag  = ""
            if name in fk_map:
                ref = fk_map[name]
                fk_flag = f' [FK → {ref["referred_table"]}.{ref["referred_columns"][0]}]'
            lines.append(f"  - {name}: {col_type}{nullable}{pk_flag}{fk_flag}")
        lines.append("")          # blank line between tables

    return "\n".join(lines).strip()


def execute_query(sql: str, max_rows: int | None = None) -> tuple[list[str], list[tuple[Any, ...]]]:
    """
    Execute a (pre-validated) SELECT query and return (columns, rows).

    Parameters
    ----------
    sql     : Raw SQL string to execute.
    max_rows: Optional row cap (defaults to env MAX_QUERY_RESULTS).

    Returns
    -------
    (columns, rows) where columns is a list of column name strings and
    rows is a list of tuples.

    Raises
    ------
    RuntimeError on any DB-level error.
    """
    if max_rows is None:
        max_rows = int(os.getenv("MAX_QUERY_RESULTS", 100))

    engine = get_engine()
    try:
        with engine.connect() as conn:
            result   = conn.execute(text(sql))
            columns  = list(result.keys())
            rows     = result.fetchmany(max_rows)
            return columns, [tuple(r) for r in rows]
    except SQLAlchemyError as exc:
        raise RuntimeError(f"Database error: {exc}") from exc