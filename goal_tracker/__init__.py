"""Goal Tracker ADK agent package."""

from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root before anything reads environment variables.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from .agent import agent, root_agent  # noqa: E402,F401

__all__ = ["root_agent", "agent"]
