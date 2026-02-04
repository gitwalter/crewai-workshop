"""Hierarchical Crew - Manager-Worker Pattern.

This module demonstrates a hierarchical crew with a manager delegating to workers.

Workshop: L5 CrewAI Multi-Agent Systems
Objective: Build a crew with hierarchical process and delegation.

Learning Goals:
- Understand Process.hierarchical pattern
- Create manager agents with allow_delegation=True
- Configure manager_llm for coordination
- Observe how manager delegates tasks
"""
from __future__ import annotations

import os
import time
from typing import Dict, Any, List
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()


class HierarchicalOutput(BaseModel):
    """Structured output from hierarchical crew."""
    result: str = Field(description="Final crew result")
    execution_time: float = Field(description="Execution time in seconds")


class HierarchicalCrew:
    """Hierarchical Crew - Manager-Worker Pattern.
    
    This crew uses Process.hierarchical where:
    - Manager coordinates and delegates tasks
    - Workers execute specialized subtasks
    - Manager synthesizes results
    
    The manager decides which worker should handle each subtask
    and coordinates the overall workflow.
    
    Example:
        >>> crew = HierarchicalCrew()
        >>> result = crew.kickoff({"project": "AI Research Report"})
        >>> print(result.result)
    """
    
    def __init__(
        self,
        verbose: bool = True,
        memory: bool = True,
        max_iter: int = 5
    ):
        """Initialize the hierarchical crew.
        
        Args:
            verbose: Enable detailed logging.
            memory: Enable shared memory.
            max_iter: Maximum iterations per agent.
        """
        self.verbose = verbose
        self.memory = memory
        self.max_iter = max_iter
        
        # Create manager
        self.manager = self._create_manager()
        
        # Create workers
        self.workers = self._create_workers()
        
        # Create task
        self.task = self._create_task()
        
        # Create crew with hierarchical process
        self.crew = Crew(
            agents=[self.manager] + self.workers,
            tasks=[self.task],
            process=Process.hierarchical,
            verbose=verbose,
            memory=memory,
            manager_agent=self.manager
        )
    
    def _create_manager(self) -> Agent:
        """Create the manager agent.
        
        The manager coordinates workers and makes delegation decisions.
        
        Returns:
            Configured manager Agent.
        """
        manager = Agent(
            role='Project Manager',
            goal='Coordinate the team to deliver high-quality results on the project',
            backstory='''You are an experienced project manager who excels at:
            - Breaking down complex projects into tasks
            - Assigning tasks to the right team members
            - Ensuring quality and completeness
            - Synthesizing results into cohesive outputs
            
            You delegate effectively and review all work before delivery.''',
            verbose=self.verbose,
            allow_delegation=True,  # Manager can delegate
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        return manager
    
    def _create_workers(self) -> List[Agent]:
        """Create worker agents.
        
        Workers are specialized agents that the manager delegates to.
        
        Returns:
            List of worker Agents.
        """
        # Research Worker
        researcher = Agent(
            role='Research Specialist',
            goal='Conduct thorough research and provide accurate information',
            backstory='''You are an expert researcher who finds and
            synthesizes information from multiple sources. You provide
            well-researched, factual content.''',
            verbose=self.verbose,
            allow_delegation=False,  # Workers don't delegate
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        # Writing Worker
        writer = Agent(
            role='Content Specialist',
            goal='Create clear, engaging written content',
            backstory='''You are a skilled writer who creates
            professional content. You focus on clarity, structure,
            and audience engagement.''',
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        # Analysis Worker
        analyst = Agent(
            role='Analysis Specialist',
            goal='Analyze data and provide actionable insights',
            backstory='''You are an expert analyst who extracts
            meaningful insights from information. You provide
            clear, data-driven recommendations.''',
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            memory=self.memory
        )
        
        return [researcher, writer, analyst]
    
    def _create_task(self) -> Task:
        """Create the main task for the crew.
        
        In hierarchical mode, the manager receives the task and
        delegates subtasks to appropriate workers.
        
        Returns:
            Configured Task for the manager.
        """
        task = Task(
            description='''Complete the following project: {project}
            
            This requires:
            1. Research on the topic
            2. Analysis of key findings
            3. Written report or content
            
            Coordinate with your team members to:
            - Assign research to the Research Specialist
            - Have the Analysis Specialist analyze findings
            - Work with the Content Specialist on final output
            
            Ensure quality and completeness before delivery.''',
            agent=self.manager,
            expected_output='''Complete project deliverable including:
            - Research findings
            - Key insights and analysis
            - Professional written content
            - Executive summary'''
        )
        
        return task
    
    def kickoff(self, inputs: Dict[str, Any]) -> HierarchicalOutput:
        """Execute the hierarchical crew.
        
        Args:
            inputs: Dictionary with input values (e.g., {"project": "..."}).
        
        Returns:
            HierarchicalOutput with result and execution time.
        
        Example:
            >>> result = crew.kickoff({"project": "AI Research Report"})
        """
        start_time = time.time()
        
        try:
            result = self.crew.kickoff(inputs=inputs)
            execution_time = time.time() - start_time
            
            return HierarchicalOutput(
                result=str(result),
                execution_time=execution_time
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return HierarchicalOutput(
                result=f"Error: {str(e)}",
                execution_time=execution_time
            )


def create_hierarchical_crew(verbose: bool = True) -> HierarchicalCrew:
    """Factory function to create a hierarchical crew.
    
    Args:
        verbose: Enable detailed logging.
    
    Returns:
        Configured HierarchicalCrew instance.
    """
    return HierarchicalCrew(verbose=verbose)


# =============================================================================
# EXERCISE: Create Your Own Hierarchical Crew
# =============================================================================
#
# TODO: Design a hierarchical crew for a different use case.
#
# Ideas:
# 1. Code Review Crew
#    - Manager: Tech Lead
#    - Workers: Security Reviewer, Performance Reviewer, Style Reviewer
#
# 2. Customer Service Crew
#    - Manager: Support Manager
#    - Workers: Technical Support, Billing Support, General Inquiry Handler
#
# 3. Content Creation Crew
#    - Manager: Editor in Chief
#    - Workers: Researcher, Writer, SEO Specialist, Designer
#
# Remember:
# - Manager should have allow_delegation=True
# - Workers should have allow_delegation=False
# - Use Process.hierarchical
# - Consider what LLM to use for manager decisions
# =============================================================================


def main():
    """Run the hierarchical crew example."""
    print("=" * 60)
    print("CrewAI Hierarchical Crew - Manager-Worker Pattern")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n*** WARNING: OPENAI_API_KEY not set ***")
        print("Set your API key in .env file or environment variable.")
        print("\nShowing crew configuration without execution...\n")
        
        crew = HierarchicalCrew(verbose=False)
        print(f"Manager: {crew.manager.role}")
        print(f"  - allow_delegation: {crew.manager.allow_delegation}")
        print("\nWorkers:")
        for worker in crew.workers:
            print(f"  - {worker.role} (delegation: {worker.allow_delegation})")
        print("\nProcess: Hierarchical")
        print("\nSet OPENAI_API_KEY to run the crew!")
        return
    
    # Create and run crew
    print("\nCreating hierarchical crew...")
    crew = HierarchicalCrew(verbose=True)
    
    print(f"\nManager: {crew.manager.role}")
    print(f"  - Goal: {crew.manager.goal[:60]}...")
    print(f"  - Delegation: {crew.manager.allow_delegation}")
    
    print("\nWorkers:")
    for worker in crew.workers:
        print(f"  - {worker.role}")
    
    print("\n" + "-" * 60)
    print("Starting hierarchical execution...")
    print("(Manager will delegate to workers)")
    print("-" * 60)
    
    result = crew.kickoff({
        "project": "Create a comprehensive report on AI Agent frameworks"
    })
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\nExecution Time: {result.execution_time:.2f} seconds")
    print(f"\nFinal Output:\n{result.result[:1000]}...")


if __name__ == "__main__":
    main()
