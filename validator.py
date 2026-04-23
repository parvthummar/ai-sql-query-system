"""
validator.py — Safety and basic correctness checks for generated SQL.
"""

import re

# ── Dangerous statement types that must never be executed ────────────────────
_DANGEROUS_PATTERNS = [
    r"\bDROP\b",
    r"\bDELETE\b",
    r"\bTRUNCATE\b",
    r"\bINSERT\b",
    r"\bUPDATE\b",
    r"\bCREATE\b",
    r"\bALTER\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
    r"\bEXEC\b",
    r"\bEXECUTE\b",
    r"\bXP_\w+",          # SQL Server extended procedures (defensive)
    r"\bLOAD\s+DATA\b",   # MySQL file read
    r"\bINTO\s+OUTFILE\b",
    r"\bINTO\s+DUMPFILE\b",
]

# ── SQL injection red-flags ──────────────────────────────────────────────────
_INJECTION_PATTERNS = [
    r";\s*\w",            # stacked queries  (e.g. SELECT 1; DROP TABLE …)
    r"--\s*$",            # inline comment stripping (end of line)
    r"/\*.*?\*/",         # block comments
    r"\bOR\s+1\s*=\s*1\b",
    r"\bOR\s+'[^']*'\s*=\s*'[^']*'",
]

_MAX_QUERY_LENGTH = 4_000   # characters


class ValidationError(ValueError):
    """Raised when the generated SQL fails a safety or correctness check."""


def validate_sql(sql: str) -> str:
    """
    Validate and lightly normalise a generated SQL string.

    Checks performed
    ----------------
    1. Non-empty and within length limit.
    2. Must start with SELECT (only read operations allowed).
    3. No dangerous DDL / DML keywords.
    4. No obvious injection patterns.
    5. Balanced parentheses.

    Parameters
    ----------
    sql : Raw SQL string from the LLM.

    Returns
    -------
    Cleaned SQL string (stripped, semicolons removed from the end).

    Raises
    ------
    ValidationError on any failed check.
    """
    if not sql or not sql.strip():
        raise ValidationError("Empty SQL query received.")

    sql = sql.strip().rstrip(";").strip()

    if len(sql) > _MAX_QUERY_LENGTH:
        raise ValidationError(
            f"Query exceeds maximum allowed length ({_MAX_QUERY_LENGTH} chars)."
        )

    upper = sql.upper()

    # Must be a SELECT statement
    if not upper.lstrip().startswith("SELECT"):
        raise ValidationError(
            "Only SELECT statements are permitted. "
            f"Received: {sql[:60]}…"
        )

    # Check for dangerous keywords
    for pattern in _DANGEROUS_PATTERNS:
        if re.search(pattern, upper):
            raise ValidationError(
                f"Query contains a forbidden keyword matched by pattern '{pattern}'."
            )

    # Check for injection patterns
    for pattern in _INJECTION_PATTERNS:
        if re.search(pattern, sql, re.IGNORECASE | re.DOTALL):
            raise ValidationError(
                f"Query contains a suspected injection pattern '{pattern}'."
            )

    # Balanced parentheses
    if sql.count("(") != sql.count(")"):
        raise ValidationError("Query has unbalanced parentheses.")

    return sql