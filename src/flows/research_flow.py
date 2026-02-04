"""Research Flow - State Management with Flows.

This module demonstrates CrewAI Flows for complex state management.

Workshop: L5 CrewAI Multi-Agent Systems - Challenge
Objective: Implement Flows for conditional routing and state management.

Learning Goals:
- Use Pydantic BaseModel for typed state
- Decorate entry point with @start()
- Use @listen() for step dependencies
- Use @router() for conditional branching
- Manage state across multiple steps
"""
from __future__ import annotations

import os
import time
from typing import Optional
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process
from crewai.flow.flow import Flow, listen, start, router

# Load environment variables
load_dotenv()


# =============================================================================
# State Definition
# =============================================================================

class ResearchState(BaseModel):
    """State model for the research flow.
    
    Flows use Pydantic models to define typed state that persists
    across all steps in the workflow.
    
    Attributes:
        topic: The research topic.
        research_results: Output from research step.
        quality_score: Quality assessment (0.0-1.0).
        article: Final article content.
        status: Current workflow status.
    """
    topic: str = ""
    research_results: str = ""
    quality_score: float = 0.0
    article: str = ""
    status: str = "pending"
    error_message: Optional[str] = None


# =============================================================================
# Flow Implementation
# =============================================================================

class ResearchFlow(Flow[ResearchState]):
    """Research Flow with conditional routing.
    
    This flow demonstrates:
    - State management with Pydantic
    - Sequential step execution with @listen()
    - Conditional routing with @router()
    - Quality-based branching
    
    Flow structure:
    1. set_topic -> 2. research -> 3. evaluate_quality
                                        |
                    +-------------------+-------------------+
                    |                   |                   |
                high_quality      medium_quality       low_quality
                    |                   |                   |
                    +-------------------+-------------------+
                                        |
                                  write_article
                                        |
                                     finalize
    
    Example:
        >>> flow = ResearchFlow()
        >>> result = flow.kickoff()
        >>> print(result)
    """
    
    def __init__(self, topic: str = "AI Agents"):
        """Initialize the research flow.
        
        Args:
            topic: The topic to research.
        """
        super().__init__()
        self._initial_topic = topic
        
        # Create agents for the flow
        self.researcher = Agent(
            role='Research Analyst',
            goal='Conduct thorough research',
            backstory='Expert researcher who finds accurate information.',
            verbose=True,
            max_iter=3
        )
        
        self.writer = Agent(
            role='Content Writer',
            goal='Create engaging content',
            backstory='Skilled writer who creates clear articles.',
            verbose=True,
            max_iter=3
        )
    
    # -------------------------------------------------------------------------
    # Step 1: Entry Point
    # -------------------------------------------------------------------------
    
    @start()
    def set_topic(self):
        """Entry point - set the research topic.
        
        The @start() decorator marks this as the flow entry point.
        This step runs first when flow.kickoff() is called.
        
        Returns:
            The topic string for the next step.
        """
        print(f"\n[FLOW] Step 1: Setting topic to '{self._initial_topic}'")
        self.state.topic = self._initial_topic
        self.state.status = "researching"
        return self.state.topic
    
    # -------------------------------------------------------------------------
    # Step 2: Research
    # -------------------------------------------------------------------------
    
    @listen(set_topic)
    def research(self, topic: str):
        """Research step - gather information on the topic.
        
        The @listen(set_topic) decorator means this step runs
        after set_topic completes, receiving its return value.
        
        Args:
            topic: The topic from the previous step.
        
        Returns:
            Research results string.
        """
        print(f"\n[FLOW] Step 2: Researching '{topic}'")
        
        # Check if API key is available for actual execution
        if not os.getenv("OPENAI_API_KEY"):
            # Simulate research for demo purposes
            self.state.research_results = f"""
            Simulated Research Results for: {topic}
            
            Key Findings:
            1. AI agents are autonomous software systems
            2. They can perform complex tasks independently
            3. Popular frameworks include CrewAI, LangChain, AutoGen
            4. Multi-agent systems enable collaboration
            5. State management is crucial for complex workflows
            
            (Set OPENAI_API_KEY for actual LLM-powered research)
            """
            return self.state.research_results
        
        # Create and run research task
        research_task = Task(
            description=f"Research the topic: {topic}. Provide key findings.",
            agent=self.researcher,
            expected_output="Comprehensive research findings"
        )
        
        crew = Crew(
            agents=[self.researcher],
            tasks=[research_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        self.state.research_results = str(result)
        
        return self.state.research_results
    
    # -------------------------------------------------------------------------
    # Step 3: Quality Evaluation (with routing)
    # -------------------------------------------------------------------------
    
    @listen(research)
    def evaluate_quality(self, research_results: str):
        """Evaluate research quality.
        
        Args:
            research_results: The research output to evaluate.
        
        Returns:
            Quality score for routing decision.
        """
        print(f"\n[FLOW] Step 3: Evaluating research quality")
        
        # Simple quality heuristic based on length
        # In production, you'd use LLM-based evaluation
        length = len(research_results)
        
        if length > 500:
            self.state.quality_score = 0.9
        elif length > 200:
            self.state.quality_score = 0.6
        else:
            self.state.quality_score = 0.3
        
        print(f"[FLOW] Quality score: {self.state.quality_score}")
        
        return self.state.quality_score
    
    # -------------------------------------------------------------------------
    # Step 4: Conditional Routing
    # -------------------------------------------------------------------------
    
    @router(evaluate_quality)
    def route_by_quality(self, quality_score: float) -> str:
        """Route to different handlers based on quality.
        
        The @router() decorator enables conditional branching.
        Return a string that matches a @listen() handler.
        
        Args:
            quality_score: The quality score from evaluation.
        
        Returns:
            Route name: "high_quality", "medium_quality", or "low_quality"
        """
        print(f"\n[FLOW] Step 4: Routing based on quality {quality_score}")
        
        if quality_score >= 0.8:
            return "high_quality"
        elif quality_score >= 0.5:
            return "medium_quality"
        else:
            return "low_quality"
    
    # -------------------------------------------------------------------------
    # Quality Handlers (conditional branches)
    # -------------------------------------------------------------------------
    
    @listen("high_quality")
    def handle_high_quality(self):
        """Handle high quality research - proceed directly."""
        print("[FLOW] High quality research - proceeding to writing")
        self.state.status = "high_quality_approved"
        return "approved"
    
    @listen("medium_quality")
    def handle_medium_quality(self):
        """Handle medium quality - add enhancement note."""
        print("[FLOW] Medium quality research - adding enhancement note")
        self.state.status = "medium_quality_enhanced"
        self.state.research_results += "\n\n[Note: Consider additional research for depth]"
        return "enhanced"
    
    @listen("low_quality")
    def handle_low_quality(self):
        """Handle low quality - flag for review."""
        print("[FLOW] Low quality research - flagging for review")
        self.state.status = "low_quality_flagged"
        self.state.research_results += "\n\n[WARNING: Research may need significant improvement]"
        return "flagged"
    
    # -------------------------------------------------------------------------
    # Step 5: Write Article (after any quality handler)
    # -------------------------------------------------------------------------
    
    @listen(handle_high_quality)
    @listen(handle_medium_quality)
    @listen(handle_low_quality)
    def write_article(self, quality_status: str):
        """Write article based on research.
        
        This step listens to all quality handlers, running after
        whichever one was triggered by the router.
        
        Args:
            quality_status: Status from the quality handler.
        
        Returns:
            Article content.
        """
        print(f"\n[FLOW] Step 5: Writing article (status: {quality_status})")
        
        # Check if API key is available
        if not os.getenv("OPENAI_API_KEY"):
            self.state.article = f"""
            # {self.state.topic}
            
            ## Introduction
            This article explores {self.state.topic} based on our research.
            
            ## Key Findings
            {self.state.research_results[:300]}...
            
            ## Conclusion
            {self.state.topic} represents an important area of development.
            
            ---
            *Quality Status: {quality_status}*
            
            (Set OPENAI_API_KEY for LLM-generated content)
            """
            return self.state.article
        
        # Create and run writing task
        write_task = Task(
            description=f"""Based on this research, write a short article:
            
            {self.state.research_results}
            
            Create engaging content with introduction, main points, and conclusion.""",
            agent=self.writer,
            expected_output="Article in markdown format"
        )
        
        crew = Crew(
            agents=[self.writer],
            tasks=[write_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        self.state.article = str(result)
        
        return self.state.article
    
    # -------------------------------------------------------------------------
    # Step 6: Finalize
    # -------------------------------------------------------------------------
    
    @listen(write_article)
    def finalize(self, article: str):
        """Final step - mark workflow complete.
        
        Args:
            article: The completed article.
        
        Returns:
            Final status message.
        """
        print(f"\n[FLOW] Step 6: Finalizing workflow")
        self.state.status = "completed"
        
        return f"Flow completed successfully. Article length: {len(article)} chars"


# =============================================================================
# EXERCISE: Create Your Own Flow
# =============================================================================
#
# TODO: Create a conditional flow for a different use case.
#
# Ideas:
# 1. Content Moderation Flow
#    - Check content -> Route by severity -> Handle appropriately
#
# 2. Customer Support Flow
#    - Categorize issue -> Route to specialist -> Resolve
#
# 3. Code Review Flow
#    - Analyze code -> Route by issue type -> Fix/Approve
#
# Template:
#
# class YourFlow(Flow[YourState]):
#     @start()
#     def begin(self):
#         # Entry point
#         pass
#     
#     @listen(begin)
#     def process(self, input):
#         # Processing step
#         pass
#     
#     @router(process)
#     def route(self, result):
#         # Return route name
#         return "route_a" or "route_b"
#     
#     @listen("route_a")
#     def handle_a(self):
#         pass
#     
#     @listen("route_b")
#     def handle_b(self):
#         pass
# =============================================================================


def main():
    """Run the research flow example."""
    print("=" * 60)
    print("CrewAI Flow - State Management Example")
    print("=" * 60)
    
    print("\nFlow Structure:")
    print("  1. set_topic (entry point)")
    print("  2. research (listens to set_topic)")
    print("  3. evaluate_quality (listens to research)")
    print("  4. route_by_quality (router)")
    print("     -> high_quality / medium_quality / low_quality")
    print("  5. write_article (listens to all quality handlers)")
    print("  6. finalize (listens to write_article)")
    
    print("\n" + "-" * 60)
    print("Starting flow execution...")
    print("-" * 60)
    
    # Create and run flow
    flow = ResearchFlow(topic="The Future of AI Agents")
    
    start_time = time.time()
    result = flow.kickoff()
    execution_time = time.time() - start_time
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\nExecution Time: {execution_time:.2f} seconds")
    print(f"Final Status: {flow.state.status}")
    print(f"Quality Score: {flow.state.quality_score}")
    print(f"\nArticle Preview:\n{flow.state.article[:500]}...")
    
    if not os.getenv("OPENAI_API_KEY"):
        print("\n" + "-" * 60)
        print("NOTE: Running in simulation mode.")
        print("Set OPENAI_API_KEY for full LLM-powered execution.")
        print("-" * 60)


if __name__ == "__main__":
    main()
