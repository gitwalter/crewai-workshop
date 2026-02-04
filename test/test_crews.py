"""Tests for CrewAI Workshop.

This module provides unit and integration tests for the workshop examples.

Workshop: L5 CrewAI Multi-Agent Systems
Objective: Learn testing patterns for CrewAI applications.

Learning Goals:
- Test agent configuration
- Test task dependencies
- Test crew setup (without LLM calls)
- Mock LLM responses for reliable tests
"""
from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


# =============================================================================
# Agent Tests
# =============================================================================

class TestAgents:
    """Test agent configurations."""
    
    def test_researcher_agent_creation(self):
        """Test that researcher agent is created with correct properties."""
        from agents.researcher import create_researcher
        
        researcher = create_researcher(verbose=False)
        
        assert researcher.role == 'Research Analyst'
        assert 'research' in researcher.goal.lower()
        assert researcher.max_iter == 3
        assert researcher.allow_delegation is False
    
    def test_researcher_with_custom_settings(self):
        """Test researcher with custom configuration."""
        from agents.researcher import create_researcher
        
        researcher = create_researcher(
            verbose=True,
            memory=False,
            max_iter=5,
            allow_delegation=True
        )
        
        assert researcher.verbose is True
        assert researcher.max_iter == 5
        assert researcher.allow_delegation is True
    
    def test_writer_agent_creation(self):
        """Test that writer agent is created correctly."""
        from agents.writer import create_writer
        
        writer = create_writer(verbose=False)
        
        assert writer.role == 'Content Writer'
        assert 'content' in writer.goal.lower() or 'write' in writer.goal.lower()
        assert writer.max_iter == 3
    
    def test_agent_has_required_attributes(self):
        """Test that agents have all required attributes."""
        from agents.researcher import create_researcher
        
        agent = create_researcher(verbose=False)
        
        # Check required attributes exist
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
        assert hasattr(agent, 'verbose')
        assert hasattr(agent, 'max_iter')
        
        # Check they are not empty
        assert agent.role != ''
        assert agent.goal != ''
        assert agent.backstory != ''


# =============================================================================
# Task Tests
# =============================================================================

class TestTasks:
    """Test task configurations."""
    
    def test_research_task_creation(self):
        """Test research task creation."""
        from agents.researcher import create_researcher
        from tasks.research_tasks import create_research_task
        
        researcher = create_researcher(verbose=False)
        task = create_research_task(researcher, topic="AI")
        
        assert task.agent == researcher
        assert 'AI' in task.description or '{topic}' in task.description
        assert task.expected_output != ''
    
    def test_write_task_with_context(self):
        """Test write task has proper context dependency."""
        from agents.researcher import create_researcher
        from agents.writer import create_writer
        from tasks.research_tasks import create_research_task, create_write_task
        
        researcher = create_researcher(verbose=False)
        writer = create_writer(verbose=False)
        
        research_task = create_research_task(researcher)
        write_task = create_write_task(writer, context_tasks=[research_task])
        
        assert write_task.context is not None
        assert len(write_task.context) == 1
        assert write_task.context[0] == research_task
    
    def test_task_chain_dependencies(self):
        """Test that tasks are properly chained."""
        from tasks.research_tasks import research_task, write_task, review_task
        
        # write_task should depend on research_task
        assert research_task in write_task.context
        
        # review_task should depend on write_task and research_task
        assert write_task in review_task.context
        assert research_task in review_task.context


# =============================================================================
# Crew Tests
# =============================================================================

class TestCrews:
    """Test crew configurations."""
    
    def test_research_crew_creation(self):
        """Test research crew is created with correct agents and tasks."""
        from crews.research_crew import ResearchCrew
        
        crew = ResearchCrew(verbose=False)
        
        assert len(crew.agents) == 3
        assert len(crew.tasks) == 3
        
        # Check agent roles
        roles = [agent.role for agent in crew.agents]
        assert 'Research Analyst' in roles
        assert 'Content Writer' in roles
        assert 'Quality Reviewer' in roles
    
    def test_research_crew_sequential_process(self):
        """Test that research crew uses sequential process."""
        from crews.research_crew import ResearchCrew
        from crewai import Process
        
        crew = ResearchCrew(verbose=False)
        
        assert crew.crew.process == Process.sequential
    
    def test_hierarchical_crew_creation(self):
        """Test hierarchical crew is created correctly."""
        from crews.hierarchical_crew import HierarchicalCrew
        
        crew = HierarchicalCrew(verbose=False)
        
        # Should have manager + workers
        assert crew.manager is not None
        assert len(crew.workers) == 3
        
        # Manager should allow delegation
        assert crew.manager.allow_delegation is True
        
        # Workers should not allow delegation
        for worker in crew.workers:
            assert worker.allow_delegation is False
    
    def test_hierarchical_crew_process(self):
        """Test that hierarchical crew uses hierarchical process."""
        from crews.hierarchical_crew import HierarchicalCrew
        from crewai import Process
        
        crew = HierarchicalCrew(verbose=False)
        
        assert crew.crew.process == Process.hierarchical


# =============================================================================
# Flow Tests
# =============================================================================

class TestFlows:
    """Test flow configurations."""
    
    def test_research_flow_state_initialization(self):
        """Test that flow state initializes correctly."""
        from flows.research_flow import ResearchFlow, ResearchState
        
        flow = ResearchFlow(topic="Test Topic")
        
        # State should be initialized with defaults
        assert flow.state.topic == ""  # Not set until kickoff
        assert flow.state.status == "pending"
        assert flow.state.quality_score == 0.0
    
    def test_research_state_model(self):
        """Test ResearchState Pydantic model."""
        from flows.research_flow import ResearchState
        
        state = ResearchState(
            topic="AI Agents",
            research_results="Some research",
            quality_score=0.85,
            article="Article content",
            status="completed"
        )
        
        assert state.topic == "AI Agents"
        assert state.quality_score == 0.85
        assert state.status == "completed"
    
    def test_research_state_defaults(self):
        """Test ResearchState default values."""
        from flows.research_flow import ResearchState
        
        state = ResearchState()
        
        assert state.topic == ""
        assert state.research_results == ""
        assert state.quality_score == 0.0
        assert state.status == "pending"
        assert state.error_message is None


# =============================================================================
# Integration Tests (Mocked)
# =============================================================================

class TestIntegration:
    """Integration tests with mocked LLM calls."""
    
    @pytest.fixture
    def mock_crew_kickoff(self):
        """Mock crew.kickoff to avoid actual LLM calls."""
        with patch('crewai.Crew.kickoff') as mock:
            mock.return_value = MagicMock(raw="Mocked result from crew")
            yield mock
    
    def test_crew_output_structure(self):
        """Test that crew output has expected structure."""
        from crews.research_crew import CrewOutput
        
        output = CrewOutput(
            result="Test result",
            execution_time=1.5,
            tasks_completed=3
        )
        
        assert output.result == "Test result"
        assert output.execution_time == 1.5
        assert output.tasks_completed == 3
    
    def test_hierarchical_output_structure(self):
        """Test that hierarchical output has expected structure."""
        from crews.hierarchical_crew import HierarchicalOutput
        
        output = HierarchicalOutput(
            result="Test result",
            execution_time=2.0
        )
        
        assert output.result == "Test result"
        assert output.execution_time == 2.0


# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
