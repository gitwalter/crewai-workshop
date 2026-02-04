"""Research Crew - Sequential Multi-Agent System.

This module demonstrates a sequential crew with researcher, writer, and reviewer.

Workshop: L5 CrewAI Multi-Agent Systems
Objective: Build a crew that executes tasks in sequence with dependencies.

Learning Goals:
- Create crews with multiple agents
- Define sequential task execution
- Use Process.sequential for ordered execution
- Pass data between tasks using context
"""
from __future__ import annotations

import os
import time
from typing import Dict, Any, Optional
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()


class CrewOutput(BaseModel):
    """Structured output from crew execution."""
    result: str = Field(description="Final crew result")
    execution_time: float = Field(description="Execution time in seconds")
    tasks_completed: int = Field(description="Number of tasks completed")


class ResearchCrew:
    """Research Crew - Sequential Multi-Agent System.
    
    This crew consists of:
    - Researcher: Gathers information on a topic
    - Writer: Creates content based on research
    - Reviewer: Reviews and provides feedback
    
    Tasks execute sequentially: research -> write -> review
    
    Example:
        >>> crew = ResearchCrew()
        >>> result = crew.kickoff({"topic": "AI Agents"})
        >>> print(result.result)
    """
    
    def __init__(
        self,
        verbose: bool = True,
        memory: bool = True,
        max_iter: int = 3
    ):
        """Initialize the research crew.
        
        Args:
            verbose: Enable detailed logging.
            memory: Enable shared memory across agents.
            max_iter: Maximum iterations per agent.
        """
        self.verbose = verbose
        self.memory = memory
        self.max_iter = max_iter
        
        # Create agents
        self.agents = self._create_agents()
        
        # Create tasks
        self.tasks = self._create_tasks()
        
        # Create crew
        self.crew = Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=verbose,
            memory=memory
        )
    
    def _create_agents(self) -> list[Agent]:
        """Create agents for the crew.
        
        Returns:
            List of configured Agent instances.
        """
        # Research Agent
        researcher = Agent(
            role='Research Analyst',
            goal='Conduct thorough research and provide accurate, well-sourced information',
            backstory='''You are an experienced research analyst with expertise
            in finding and synthesizing information. You verify facts and
            provide comprehensive, well-structured reports.''',
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        # Writer Agent
        writer = Agent(
            role='Content Writer',
            goal='Create clear, engaging content based on research',
            backstory='''You are a skilled content writer who transforms
            complex information into readable content. You focus on
            clarity, structure, and audience engagement.''',
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        # Reviewer Agent
        reviewer = Agent(
            role='Quality Reviewer',
            goal='Ensure accuracy, quality, and completeness of content',
            backstory='''You are a meticulous editor who checks for
            accuracy, clarity, and completeness. You provide
            constructive, specific feedback.''',
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        return [researcher, writer, reviewer]
    
    def _create_tasks(self) -> list[Task]:
        """Create tasks for the crew.
        
        Returns:
            List of configured Task instances with dependencies.
        """
        researcher, writer, reviewer = self.agents
        
        # Task 1: Research
        research_task = Task(
            description='''Research the following topic: {topic}
            
            Provide comprehensive information including:
            1. Current state and key facts
            2. Recent developments and trends
            3. Expert opinions and analysis
            4. Future outlook and implications''',
            agent=researcher,
            expected_output='''Research report with:
            - Executive summary
            - Key findings (bullet points)
            - Detailed analysis
            - Sources referenced'''
        )
        
        # Task 2: Write (depends on research)
        write_task = Task(
            description='''Based on the research, write an engaging article.
            
            Requirements:
            - 500-800 words
            - Clear structure with headers
            - Engaging introduction
            - Key takeaways section''',
            agent=writer,
            expected_output='''Article in markdown format with:
            - Compelling title
            - Introduction
            - Main sections
            - Conclusion with takeaways''',
            context=[research_task]  # Depends on research
        )
        
        # Task 3: Review (depends on both previous tasks)
        review_task = Task(
            description='''Review the article for quality.
            
            Check:
            1. Factual accuracy (vs research)
            2. Clarity and readability
            3. Structure and flow
            4. Completeness''',
            agent=reviewer,
            expected_output='''Review with:
            - Overall assessment
            - Accuracy verification
            - Specific feedback
            - Final recommendation''',
            context=[research_task, write_task]  # Depends on both
        )
        
        return [research_task, write_task, review_task]
    
    def kickoff(self, inputs: Dict[str, Any]) -> CrewOutput:
        """Execute the crew.
        
        Args:
            inputs: Dictionary with input values (e.g., {"topic": "AI"}).
        
        Returns:
            CrewOutput with result, execution time, and task count.
        
        Example:
            >>> result = crew.kickoff({"topic": "AI Agents"})
            >>> print(result.result)
        """
        start_time = time.time()
        
        try:
            result = self.crew.kickoff(inputs=inputs)
            execution_time = time.time() - start_time
            
            return CrewOutput(
                result=str(result),
                execution_time=execution_time,
                tasks_completed=len(self.tasks)
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return CrewOutput(
                result=f"Error: {str(e)}",
                execution_time=execution_time,
                tasks_completed=0
            )


def create_research_crew(verbose: bool = True) -> ResearchCrew:
    """Factory function to create a research crew.
    
    Args:
        verbose: Enable detailed logging.
    
    Returns:
        Configured ResearchCrew instance.
    """
    return ResearchCrew(verbose=verbose)


def main():
    """Run the research crew example."""
    print("=" * 60)
    print("CrewAI Research Crew - Sequential Execution")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n*** WARNING: OPENAI_API_KEY not set ***")
        print("Set your API key in .env file or environment variable.")
        print("\nShowing crew configuration without execution...\n")
        
        crew = ResearchCrew(verbose=False)
        print("Agents:")
        for agent in crew.agents:
            print(f"  - {agent.role}")
        print("\nTasks:")
        for i, task in enumerate(crew.tasks, 1):
            print(f"  {i}. {task.description[:50]}...")
        print("\nProcess: Sequential")
        print("\nSet OPENAI_API_KEY to run the crew!")
        return
    
    # Create and run crew
    print("\nCreating research crew...")
    crew = ResearchCrew(verbose=True)
    
    print("\nAgents:")
    for agent in crew.agents:
        print(f"  - {agent.role}")
    
    print("\nTasks:")
    for i, task in enumerate(crew.tasks, 1):
        context_info = f" (context: {len(task.context)} tasks)" if task.context else ""
        print(f"  {i}. {task.agent.role}: {task.description[:40]}...{context_info}")
    
    print("\n" + "-" * 60)
    print("Starting crew execution...")
    print("-" * 60)
    
    result = crew.kickoff({"topic": "The Future of AI Agents in 2025"})
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\nExecution Time: {result.execution_time:.2f} seconds")
    print(f"Tasks Completed: {result.tasks_completed}")
    print(f"\nFinal Output:\n{result.result[:1000]}...")


if __name__ == "__main__":
    main()
