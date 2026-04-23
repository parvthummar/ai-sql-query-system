"""
main.py — Interactive CLI for the NL-to-SQL agent.

Usage
-----
    python main.py

Type a natural language question, press Enter.
Type 'exit' or 'quit' to stop.

Examples
--------
  > How many students are enrolled in each course?
  > List the top 5 teachers by average student grade.
  > Show all students who scored above 90 in Mathematics but below 70 in English.
  > What is the pass rate per department for the last semester?
"""

import sys
from agent import build_agent


BANNER = """
╔══════════════════════════════════════════════════════╗
║          Natural Language → SQL  (MySQL)             ║
║  Powered by LangChain + GPT  |  type 'exit' to quit  ║
╚══════════════════════════════════════════════════════╝
"""


def run_cli() -> None:
    print(BANNER)

    print("Initialising agent…", end=" ", flush=True)
    agent = build_agent()
    print("ready.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            sys.exit(0)

        if not question:
            continue

        if question.lower() in {"exit", "quit", "q"}:
            print("Goodbye!")
            break

        print()  # visual separator before verbose agent output
        try:
            result = agent.invoke({"input": question})
            print("\n" + "─" * 60)
            print("Answer:", result["output"])
            print("─" * 60 + "\n")
        except Exception as exc:
            print(f"\n[ERROR] {exc}\n")


if __name__ == "__main__":
    run_cli()