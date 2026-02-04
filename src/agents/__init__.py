"""Agent definitions for CrewAI workshop.

This module provides pre-configured agents for the workshop exercises.
"""

from .researcher import create_researcher, researcher
from .writer import create_writer, writer

__all__ = ["create_researcher", "researcher", "create_writer", "writer"]
