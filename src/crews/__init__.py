"""Crew configurations for CrewAI workshop.

This module provides pre-configured crews for the workshop exercises.
"""

from .research_crew import ResearchCrew, create_research_crew
from .hierarchical_crew import HierarchicalCrew, create_hierarchical_crew

__all__ = [
    "ResearchCrew",
    "create_research_crew",
    "HierarchicalCrew",
    "create_hierarchical_crew"
]
