"""Research Agent Definition.

This module demonstrates creating a research analyst agent with tools.

Workshop: L5 CrewAI Multi-Agent Systems
Objective: Understand agent creation with role, goal, backstory, and tools.

Learning Goals:
- Define clear, specific agent roles
- Write detailed backstories that guide behavior
- Configure agent settings (max_iter, memory, verbose)
- Optionally add tools for enhanced capabilities
"""
from __future__ import annotations

import os
from dotenv import load_dotenv

from crewai import Agent

# Load environment variables
load_dotenv()


def create_researcher(
    verbose: bool = True,
    memory: bool = True,
    max_iter: int = 3,
    allow_delegation: bool = False,
    tools: list = None
) -> Agent:
    """Create a research analyst agent.
    
    The researcher agent is specialized in finding and synthesizing
    information from various sources. It excels at thorough research
    and providing well-sourced, accurate insights.
    
    Args:
        verbose: Enable detailed logging of agent actions.
        memory: Enable conversation memory for context retention.
        max_iter: Maximum iterations per task (prevents infinite loops).
        allow_delegation: Whether agent can delegate to other agents.
        tools: Optional list of tools for the agent to use.
    
    Returns:
        Configured Agent instance ready for use in a crew.
    
    Example:
        >>> researcher = create_researcher(verbose=True)
        >>> print(researcher.role)
        'Research Analyst'
    """
    agent = Agent(
        role='Research Analyst',
        goal='Conduct thorough research on given topics and provide accurate, well-sourced information',
        backstory='''You are an experienced research analyst with a keen eye for detail.
        You excel at finding reliable sources and synthesizing complex information
        into clear, actionable insights. You always verify facts from multiple
        sources and provide citations when possible.
        
        Your approach:
        1. Start with broad research to understand the landscape
        2. Deep dive into specific areas of interest
        3. Cross-reference information from multiple sources
        4. Synthesize findings into clear, structured reports
        5. Highlight key insights and recommendations''',
        verbose=verbose,
        memory=memory,
        max_iter=max_iter,
        allow_delegation=allow_delegation,
        tools=tools or []
    )
    
    return agent


# Pre-configured researcher for quick use
researcher = create_researcher()


def main():
    """Demonstrate researcher agent configuration."""
    print("=" * 60)
    print("Research Agent Configuration")
    print("=" * 60)
    
    agent = create_researcher(verbose=True)
    
    print(f"\nRole: {agent.role}")
    print(f"Goal: {agent.goal}")
    print(f"Backstory (first 200 chars): {agent.backstory[:200]}...")
    print(f"\nSettings:")
    print(f"  - verbose: {agent.verbose}")
    print(f"  - memory: {agent.memory}")
    print(f"  - max_iter: {agent.max_iter}")
    print(f"  - allow_delegation: {agent.allow_delegation}")
    print(f"  - tools: {len(agent.tools)} tools configured")
    
    print("\n" + "=" * 60)
    print("Agent ready for use in a crew!")
    print("=" * 60)


if __name__ == "__main__":
    main()
