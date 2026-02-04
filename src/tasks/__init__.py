"""Task definitions for CrewAI workshop.

This module provides pre-configured tasks for the workshop exercises.
"""

from .research_tasks import (
    create_research_task,
    create_write_task,
    create_review_task,
    research_task,
    write_task,
    review_task
)

__all__ = [
    "create_research_task",
    "create_write_task",
    "create_review_task",
    "research_task",
    "write_task",
    "review_task"
]
