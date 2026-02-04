"""Research Task Definitions.

This module demonstrates creating tasks with dependencies.

Workshop: L5 CrewAI Multi-Agent Systems
Objective: Define tasks with expected outputs and dependencies using context.

Learning Goals:
- Create clear task descriptions
- Define expected output format
- Use context parameter for task dependencies
- Understand task execution order
"""
from __future__ import annotations

from crewai import Task, Agent

# Import agents (will use these when creating tasks)
from ..agents.researcher import create_researcher
from ..agents.writer import create_writer


def create_research_task(
    agent: Agent,
    topic: str = "{topic}",
    output_file: str = None
) -> Task:
    """Create a research task.
    
    The research task instructs an agent to research a topic and
    produce a comprehensive report.
    
    Args:
        agent: The agent responsible for this task.
        topic: The topic to research (can use {topic} placeholder).
        output_file: Optional file path to save output.
    
    Returns:
        Configured Task instance.
    
    Example:
        >>> task = create_research_task(researcher, topic="{topic}")
        >>> # Later: crew.kickoff(inputs={"topic": "AI Agents"})
    """
    task = Task(
        description=f'''Research the following topic: {topic}
        
        Conduct thorough research and provide:
        1. Key facts and current state
        2. Recent developments and trends
        3. Expert opinions and analysis
        4. Potential implications and future outlook
        5. Relevant sources and references
        
        Be comprehensive but focused. Verify information from multiple sources.''',
        agent=agent,
        expected_output='''A comprehensive research report containing:
        - Executive summary (2-3 sentences)
        - Key findings (bullet points)
        - Detailed analysis
        - Sources and references''',
        output_file=output_file
    )
    
    return task


def create_write_task(
    agent: Agent,
    context_tasks: list[Task] = None,
    output_file: str = None
) -> Task:
    """Create a writing task.
    
    The writing task creates content based on research.
    Uses context parameter to access output from previous tasks.
    
    Args:
        agent: The agent responsible for this task.
        context_tasks: List of tasks whose output provides context.
        output_file: Optional file path to save output.
    
    Returns:
        Configured Task instance.
    
    Example:
        >>> write_task = create_write_task(writer, context_tasks=[research_task])
    """
    task = Task(
        description='''Based on the research provided, write an engaging article.
        
        Requirements:
        - Length: 500-800 words
        - Include an engaging introduction
        - Use clear structure with headers
        - Provide practical insights
        - End with key takeaways
        
        Make the content accessible to a general audience while
        maintaining technical accuracy.''',
        agent=agent,
        expected_output='''A well-structured article in markdown format with:
        - Engaging title
        - Introduction hook
        - Main sections with headers
        - Key takeaways section
        - Professional tone throughout''',
        context=context_tasks or [],
        output_file=output_file
    )
    
    return task


def create_review_task(
    agent: Agent,
    context_tasks: list[Task] = None,
    output_file: str = None
) -> Task:
    """Create a review task.
    
    The review task checks content for quality and accuracy.
    Uses context to access both research and written content.
    
    Args:
        agent: The agent responsible for this task.
        context_tasks: List of tasks whose output provides context.
        output_file: Optional file path to save output.
    
    Returns:
        Configured Task instance.
    """
    task = Task(
        description='''Review the written article for quality and accuracy.
        
        Check for:
        1. Factual accuracy (compare with research)
        2. Grammar and clarity
        3. Structure and flow
        4. Engagement and readability
        5. Completeness of coverage
        
        Provide specific feedback and approve or request revisions.''',
        agent=agent,
        expected_output='''Review report containing:
        - Overall assessment (Approved/Needs Revision)
        - Accuracy check results
        - Specific feedback points
        - Suggested improvements (if any)
        - Final verdict''',
        context=context_tasks or [],
        output_file=output_file
    )
    
    return task


# =============================================================================
# Pre-configured tasks for quick use
# =============================================================================

# Create default agents
_researcher = create_researcher(verbose=False)
_writer = create_writer(verbose=False)

# Create a reviewer agent for the review task
_reviewer = Agent(
    role='Quality Reviewer',
    goal='Ensure accuracy and quality of content',
    backstory='''You are a meticulous editor who checks for accuracy,
    clarity, and completeness. You provide constructive feedback.''',
    verbose=False,
    max_iter=3
)

# Pre-configured tasks with dependencies
research_task = create_research_task(_researcher)
write_task = create_write_task(_writer, context_tasks=[research_task])
review_task = create_review_task(_reviewer, context_tasks=[write_task, research_task])


# =============================================================================
# EXERCISE: Create Your Own Task Pipeline
# =============================================================================
#
# TODO: Create a task pipeline for data analysis.
#
# Suggested tasks:
# 1. Data Collection Task - Gather data on a topic
# 2. Analysis Task - Analyze the data (depends on collection)
# 3. Visualization Task - Create visualizations (depends on analysis)
# 4. Report Task - Write final report (depends on all above)
#
# Remember:
# - Use the context parameter for dependencies
# - Define clear expected_output for each task
# - Consider what agent should do each task
# =============================================================================

def create_analysis_pipeline(
    data_agent: Agent,
    analyst_agent: Agent,
    report_agent: Agent
) -> list[Task]:
    """Create a data analysis task pipeline.
    
    TODO: Complete this function to create an analysis pipeline.
    
    Args:
        data_agent: Agent for data collection.
        analyst_agent: Agent for analysis.
        report_agent: Agent for report writing.
    
    Returns:
        List of Task instances in order of execution.
    """
    # TODO: Create data collection task
    collect_task = Task(
        description="TODO: Define data collection task",
        agent=data_agent,
        expected_output="TODO: Define expected output"
    )
    
    # TODO: Create analysis task with context
    analyze_task = Task(
        description="TODO: Define analysis task",
        agent=analyst_agent,
        expected_output="TODO: Define expected output",
        context=[collect_task]  # Depends on collection
    )
    
    # TODO: Create report task with context
    report_task = Task(
        description="TODO: Define report task",
        agent=report_agent,
        expected_output="TODO: Define expected output",
        context=[collect_task, analyze_task]  # Depends on both
    )
    
    return [collect_task, analyze_task, report_task]


def main():
    """Demonstrate task configuration."""
    print("=" * 60)
    print("Task Configuration Examples")
    print("=" * 60)
    
    # Show research task
    print("\n1. Research Task:")
    print(f"   Description (first 100 chars): {research_task.description[:100]}...")
    print(f"   Expected Output: {research_task.expected_output[:80]}...")
    print(f"   Agent: {research_task.agent.role}")
    print(f"   Context: None (first task)")
    
    # Show write task with dependency
    print("\n2. Write Task:")
    print(f"   Description (first 100 chars): {write_task.description[:100]}...")
    print(f"   Agent: {write_task.agent.role}")
    print(f"   Context: [research_task] - depends on research output")
    
    # Show review task with multiple dependencies
    print("\n3. Review Task:")
    print(f"   Description (first 100 chars): {review_task.description[:100]}...")
    print(f"   Agent: {review_task.agent.role}")
    print(f"   Context: [write_task, research_task] - depends on both")
    
    print("\n" + "=" * 60)
    print("Task Pipeline: research -> write -> review")
    print("=" * 60)
    
    print("\n" + "-" * 60)
    print("EXERCISE: Complete create_analysis_pipeline() function")
    print("-" * 60)


if __name__ == "__main__":
    main()
