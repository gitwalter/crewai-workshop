# CrewAI Development Rules

## Type Hints and Documentation

- Always use type hints for all function parameters and return values
- Use `from __future__ import annotations` for forward references
- Use Google-style docstrings with Args, Returns, Raises, Example sections

```python
from __future__ import annotations

def create_agent(role: str, goal: str, backstory: str) -> Agent:
    """Create a CrewAI agent with specified configuration.
    
    Args:
        role: The agent's job title/function.
        goal: What the agent should accomplish.
        backstory: Context that shapes agent behavior.
    
    Returns:
        Configured Agent instance.
    
    Example:
        >>> agent = create_agent("Researcher", "Find info", "Expert researcher")
        >>> print(agent.role)
    """
```

## Agent Creation

- Always define clear, specific roles
- Write detailed backstories that guide behavior
- Set max_iter to prevent infinite loops
- Enable memory when context matters

```python
from crewai import Agent

researcher = Agent(
    role='Research Analyst',
    goal='Conduct thorough research and provide accurate information',
    backstory='''You are an experienced research analyst with expertise
    in finding and synthesizing information from multiple sources.
    You verify facts and provide well-sourced insights.''',
    verbose=True,
    allow_delegation=False,
    max_iter=3,
    memory=True
)
```

## Task Definition

- Write clear, specific task descriptions
- Always define expected_output format
- Use context parameter for dependencies
- Set human_input for critical decisions

```python
from crewai import Task

research_task = Task(
    description='''Research the topic: {topic}
    
    Provide:
    1. Key facts and statistics
    2. Current trends
    3. Expert opinions
    4. Relevant sources''',
    agent=researcher,
    expected_output='Comprehensive research report with sources'
)

write_task = Task(
    description='Write article based on research',
    agent=writer,
    expected_output='Complete article in markdown format',
    context=[research_task]  # Uses research_task output
)
```

## Crew Configuration

- Start with Process.sequential for debugging
- Use Process.hierarchical for complex coordination
- Enable verbose during development
- Enable memory for context sharing

```python
from crewai import Crew, Process

crew = Crew(
    agents=[researcher, writer, reviewer],
    tasks=[research_task, write_task, review_task],
    process=Process.sequential,
    verbose=True,
    memory=True
)

result = crew.kickoff(inputs={'topic': 'AI Agents'})
```

## Custom Tools

- Use @tool decorator for custom tools
- Define Pydantic schemas for inputs
- Provide clear tool descriptions
- Handle errors gracefully

```python
from crewai_tools import tool
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description='Search query')
    max_results: int = Field(default=5, ge=1, le=20)

@tool('search_database')
def search_database(query: str, max_results: int = 5) -> str:
    '''Search internal database for information.
    
    Use this tool when you need to find data from our database.
    '''
    try:
        results = perform_search(query, max_results)
        return json.dumps(results, indent=2)
    except Exception as e:
        return f'Error: {str(e)}'
```

## Flow State Management

- Use Pydantic BaseModel for typed state
- Use @start() for entry point
- Use @listen() for step dependencies
- Use @router() for conditional branching

```python
from crewai.flow.flow import Flow, listen, start, router
from pydantic import BaseModel

class ResearchState(BaseModel):
    topic: str = ""
    research_results: str = ""
    quality_score: float = 0.0

class ResearchFlow(Flow[ResearchState]):
    
    @start()
    def set_topic(self):
        self.state.topic = "AI Agents"
        return self.state.topic
    
    @listen(set_topic)
    def research(self, topic):
        self.state.research_results = do_research(topic)
        return self.state.research_results
    
    @router(research)
    def route_by_quality(self, results):
        if len(results) > 1000:
            return "high_quality"
        return "low_quality"
    
    @listen("high_quality")
    def process_high(self):
        return "Approved"
    
    @listen("low_quality")
    def process_low(self):
        return "Needs more research"
```

## Error Handling

- Use try-except for API calls
- Provide meaningful error messages
- Implement fallback strategies

```python
def safe_crew_execution(crew: Crew, inputs: dict) -> str:
    """Execute crew with error handling.
    
    Args:
        crew: The crew to execute.
        inputs: Input dictionary.
    
    Returns:
        Result string or error message.
    """
    try:
        result = crew.kickoff(inputs=inputs)
        return result.raw
    except Exception as e:
        logger.error(f"Crew execution failed: {e}")
        return f"Execution failed: {str(e)}"
```

## Environment Variables

- Use python-dotenv for local development
- Never hardcode API keys
- Validate required variables at startup

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Validate required variables
required_vars = ["OPENAI_API_KEY"]
missing = [v for v in required_vars if not os.getenv(v)]
if missing:
    raise EnvironmentError(f"Missing: {', '.join(missing)}")
```

## Testing

- Use pytest with fixtures
- Mock LLM calls for reliable tests
- Test both success and error paths

```python
import pytest
from unittest.mock import patch, MagicMock

@pytest.fixture
def mock_agent():
    with patch("crewai.Agent") as mock:
        mock.return_value.execute_task.return_value = "Mocked result"
        yield mock

def test_crew_execution(mock_agent):
    crew = create_test_crew()
    result = crew.kickoff(inputs={"topic": "test"})
    assert result is not None
```

## Import Organization

```python
# Standard library
from __future__ import annotations
import os
import logging
from typing import Any, Dict, List, Optional

# Third-party
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# CrewAI
from crewai import Agent, Task, Crew, Process
from crewai.flow.flow import Flow, listen, start, router
from crewai_tools import tool, SerperDevTool

# Local
from .agents import researcher, writer
from .tasks import research_task
```

## Logging

- Use Python's logging module
- Set appropriate log levels
- Include context in log messages

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_crew(inputs: dict):
    logger.info(f"Starting crew execution with inputs: {inputs}")
    try:
        result = crew.kickoff(inputs=inputs)
        logger.info("Crew execution completed successfully")
        return result
    except Exception as e:
        logger.error(f"Crew execution failed: {e}")
        raise
```
