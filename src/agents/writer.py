"""Writer Agent Definition.

This module demonstrates creating a content writer agent.

Workshop: L5 CrewAI Multi-Agent Systems - Exercise 1
Objective: Create a specialized agent with clear role and goal.

Learning Goals:
- Define clear, specific agent roles
- Write detailed backstories that guide behavior
- Understand agent configuration options

EXERCISE: Complete the TODO sections to create your own agent!
"""
from __future__ import annotations

import os
from dotenv import load_dotenv

from crewai import Agent

# Load environment variables
load_dotenv()


def create_writer(
    verbose: bool = True,
    memory: bool = True,
    max_iter: int = 3,
    allow_delegation: bool = False
) -> Agent:
    """Create a content writer agent.
    
    The writer agent specializes in creating clear, engaging content
    based on research and information provided to it.
    
    Args:
        verbose: Enable detailed logging.
        memory: Enable conversation memory.
        max_iter: Maximum iterations per task.
        allow_delegation: Whether agent can delegate.
    
    Returns:
        Configured Agent instance.
    
    Example:
        >>> writer = create_writer()
        >>> print(writer.role)
        'Content Writer'
    """
    agent = Agent(
        role='Content Writer',
        goal='Create clear, engaging content based on research and information provided',
        backstory='''You are a skilled content writer who transforms complex
        information into readable, engaging content. You focus on clarity,
        structure, and audience appropriateness.
        
        Your writing style:
        - Clear and concise
        - Well-structured with logical flow
        - Engaging and reader-friendly
        - Accurate to the source material
        - Appropriately formatted with headers and sections''',
        verbose=verbose,
        memory=memory,
        max_iter=max_iter,
        allow_delegation=allow_delegation
    )
    
    return agent


# Pre-configured writer for quick use
writer = create_writer()


# =============================================================================
# EXERCISE: Create Your Own Agent
# =============================================================================
# 
# TODO: Create a data analyst agent by completing the function below.
# 
# Requirements:
# 1. Define a clear, specific role (e.g., "Data Analyst")
# 2. Write a goal that describes what the agent should accomplish
# 3. Create a detailed backstory that guides the agent's behavior
# 4. Consider what settings make sense (max_iter, memory, etc.)
#
# Hints:
# - Think about what makes a good data analyst
# - The backstory should describe expertise and approach
# - Keep the goal actionable and measurable
# =============================================================================

def create_data_analyst(
    verbose: bool = True,
    memory: bool = True,
    max_iter: int = 3
) -> Agent:
    """Create a data analyst agent.
    
    TODO: Complete this function to create a data analyst agent.
    
    Args:
        verbose: Enable detailed logging.
        memory: Enable conversation memory.
        max_iter: Maximum iterations per task.
    
    Returns:
        Configured Agent instance.
    """
    # TODO: Define the agent's role
    role = "Data Analyst"  # Change this to your role
    
    # TODO: Define the agent's goal
    goal = "Analyze data and extract meaningful insights"  # Complete this
    
    # TODO: Write a detailed backstory
    backstory = """You are an expert data analyst...
    
    TODO: Complete this backstory with:
    - Your expertise and experience
    - Your analytical approach
    - How you present findings
    """
    
    agent = Agent(
        role=role,
        goal=goal,
        backstory=backstory,
        verbose=verbose,
        memory=memory,
        max_iter=max_iter,
        allow_delegation=False
    )
    
    return agent


# =============================================================================
# STRETCH GOAL: Create an Agent with Custom Tools
# =============================================================================
#
# TODO: Create an agent with a custom tool.
# 
# Example tool structure:
#
# from crewai_tools import tool
# from pydantic import BaseModel, Field
#
# class AnalysisInput(BaseModel):
#     data: str = Field(description="Data to analyze")
#
# @tool('analyze_data')
# def analyze_data(data: str) -> str:
#     '''Analyze the provided data.'''
#     # Your implementation here
#     return f"Analysis of: {data}"
#
# Then add the tool to your agent:
#   tools=[analyze_data]
# =============================================================================


def main():
    """Demonstrate writer agent configuration."""
    print("=" * 60)
    print("Writer Agent Configuration")
    print("=" * 60)
    
    agent = create_writer(verbose=True)
    
    print(f"\nRole: {agent.role}")
    print(f"Goal: {agent.goal}")
    print(f"Backstory (first 200 chars): {agent.backstory[:200]}...")
    
    print("\n" + "-" * 60)
    print("EXERCISE: Complete create_data_analyst() function")
    print("-" * 60)
    
    # Test your data analyst
    try:
        analyst = create_data_analyst()
        print(f"\nYour Data Analyst Role: {analyst.role}")
        print(f"Your Data Analyst Goal: {analyst.goal}")
        if "TODO" in analyst.backstory:
            print("\n*** Backstory still contains TODO - complete the exercise! ***")
        else:
            print("Backstory looks complete!")
    except Exception as e:
        print(f"\nError creating data analyst: {e}")
        print("Make sure to complete the exercise!")


if __name__ == "__main__":
    main()
