# CrewAI Learning Guide

> A comprehensive guide to building multi-agent systems with CrewAI

## Introduction

CrewAI is a framework for orchestrating role-playing, autonomous AI agents. It enables you to create crews of agents that work together to accomplish complex tasks.

| Component | Purpose | When to Use |
|-----------|---------|-------------|
| **Agent** | Autonomous unit with role/goal | Specialized task execution |
| **Task** | Unit of work with expected output | Breaking down work |
| **Crew** | Team of agents working together | Multi-agent collaboration |
| **Flow** | State machine for complex workflows | Conditional logic, state management |
| **Pipeline** | Chain multiple crews | Multi-stage workflows |

---

## Part 1: Agent Patterns

### 1.1 Basic Agent Definition

Agents are the core building blocks. Each agent has a role, goal, and backstory.

```python
from crewai import Agent

researcher = Agent(
    role='Research Analyst',
    goal='Conduct thorough research on given topics and provide accurate information',
    backstory='''You are an experienced research analyst with a keen eye for detail.
    You excel at finding reliable sources and synthesizing complex information
    into clear, actionable insights.''',
    verbose=True,
    allow_delegation=False,
    max_iter=3,
    memory=True
)
```

**Key Properties:**

| Property | Description |
|----------|-------------|
| `role` | Agent's job title/function |
| `goal` | What the agent should accomplish |
| `backstory` | Context that shapes agent behavior |
| `verbose` | Enable detailed logging |
| `allow_delegation` | Can agent delegate to others |
| `max_iter` | Maximum iterations per task |
| `memory` | Enable conversation memory |

### 1.2 Agent with Custom LLM

```python
from crewai import Agent
from langchain_openai import ChatOpenAI

# Use a specific model
llm = ChatOpenAI(model='gpt-4o', temperature=0.7)

researcher = Agent(
    role='Researcher',
    goal='Research topics quickly and accurately',
    backstory='Fast and efficient researcher',
    llm=llm
)
```

### 1.3 Agent with Tools

```python
from crewai import Agent
from crewai_tools import SerperDevTool, WebsiteSearchTool

researcher = Agent(
    role='Research Analyst',
    goal='Find comprehensive information',
    backstory='Expert at web research',
    tools=[SerperDevTool(), WebsiteSearchTool()],
    verbose=True
)
```

### 1.4 Custom Tool Creation

```python
from crewai_tools import tool
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description='Search query')
    max_results: int = Field(default=5, ge=1, le=20)

@tool('search_database')
def search_database(query: str, max_results: int = 5) -> str:
    '''Search internal database for information.'''
    # Implementation
    return f'Found {max_results} results for {query}'

agent = Agent(
    role='Database Researcher',
    goal='Find information in database',
    backstory='Expert at querying databases',
    tools=[search_database]
)
```

---

## Part 2: Task Patterns

### 2.1 Basic Task Definition

```python
from crewai import Task

research_task = Task(
    description='''Research the latest developments in AI agent frameworks.
    Focus on LangChain, CrewAI, and AutoGen. Provide a comprehensive
    comparison of their features and use cases.''',
    agent=researcher,
    expected_output='''A detailed report with:
    1. Overview of each framework
    2. Key features comparison
    3. Use case recommendations
    4. Pros and cons of each'''
)
```

**Key Properties:**

| Property | Description |
|----------|-------------|
| `description` | What needs to be done |
| `agent` | Agent responsible for task |
| `expected_output` | Format and content of output |
| `context` | List of tasks whose output provides context |
| `async_execution` | Run task asynchronously |
| `output_file` | Save output to file |
| `human_input` | Require human approval |

### 2.2 Task Dependencies with Context

```python
research_task = Task(
    description='Research topic X',
    agent=researcher,
    expected_output='Research report'
)

write_task = Task(
    description='Write article based on research',
    agent=writer,
    expected_output='Article draft',
    context=[research_task]  # Uses output from research_task
)

review_task = Task(
    description='Review and edit article',
    agent=reviewer,
    expected_output='Final article',
    context=[write_task, research_task]  # Multiple contexts
)
```

### 2.3 Task with Human Input

```python
approval_task = Task(
    description='Review proposal and approve or request changes',
    agent=manager,
    expected_output='Approval decision with feedback',
    human_input=True  # Requires human approval
)
```

### 2.4 Async Task Execution

```python
parallel_task = Task(
    description='Process data independently',
    agent=processor,
    expected_output='Processed data',
    async_execution=True  # Runs asynchronously
)
```

---

## Part 3: Crew Patterns

### 3.1 Sequential Crew

Tasks execute one after another in order.

```python
from crewai import Crew, Process

crew = Crew(
    agents=[researcher, writer, reviewer],
    tasks=[research_task, write_task, review_task],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff(inputs={'topic': 'AI Agents'})
print(result.raw)
```

### 3.2 Hierarchical Crew

Manager agent coordinates worker agents.

```python
from crewai import Crew, Process, Agent
from langchain_openai import ChatOpenAI

manager = Agent(
    role='Project Manager',
    goal='Coordinate team and ensure quality deliverables',
    backstory='Experienced manager who delegates effectively',
    allow_delegation=True,
    verbose=True
)

crew = Crew(
    agents=[manager, researcher, writer, reviewer],
    tasks=[complex_task],
    process=Process.hierarchical,
    manager_llm=ChatOpenAI(model='gpt-4o'),
    verbose=True
)
```

### 3.3 Crew with Memory

```python
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    memory=True,  # Shared memory across crew
    verbose=True
)
```

### 3.4 Crew Execution Methods

```python
# Standard execution
result = crew.kickoff(inputs={'topic': 'AI'})

# Async execution
result = await crew.kickoff_async(inputs={'topic': 'AI'})

# Execute for multiple inputs
results = crew.kickoff_for_each(inputs=[
    {'topic': 'AI Safety'},
    {'topic': 'AI Ethics'},
    {'topic': 'AI Governance'}
])
```

---

## Part 4: Flow Patterns

Flows provide state management and conditional routing for complex workflows.

### 4.1 Basic Flow

```python
from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel

class ResearchState(BaseModel):
    topic: str = ""
    research_results: str = ""
    article: str = ""

class ResearchFlow(Flow[ResearchState]):
    
    @start()
    def set_topic(self):
        self.state.topic = "AI Agents"
        return self.state.topic
    
    @listen(set_topic)
    def research(self, topic):
        # Research crew runs here
        self.state.research_results = research_crew.kickoff(
            inputs={"topic": topic}
        ).raw
        return self.state.research_results
    
    @listen(research)
    def write_article(self, research):
        self.state.article = writing_crew.kickoff(
            inputs={"research": research}
        ).raw
        return self.state.article

# Run the flow
flow = ResearchFlow()
result = flow.kickoff()
```

### 4.2 Conditional Routing

```python
from crewai.flow.flow import Flow, listen, start, router

class ConditionalFlow(Flow[MyState]):
    
    @start()
    def analyze(self):
        self.state.score = analyze_data()
        return self.state.score
    
    @router(analyze)
    def route_by_score(self, score):
        if score > 0.8:
            return "high_quality"
        elif score > 0.5:
            return "medium_quality"
        return "low_quality"
    
    @listen("high_quality")
    def handle_high(self):
        return "Approved automatically"
    
    @listen("medium_quality")
    def handle_medium(self):
        return "Needs review"
    
    @listen("low_quality")
    def handle_low(self):
        return "Rejected"
```

### 4.3 Parallel Execution in Flows

```python
from crewai.flow.flow import Flow, listen, start, or_, and_

class ParallelFlow(Flow[MyState]):
    
    @start()
    def begin(self):
        return "starting"
    
    @listen(begin)
    def task_a(self, _):
        return crew_a.kickoff()
    
    @listen(begin)
    def task_b(self, _):
        return crew_b.kickoff()
    
    @listen(or_(task_a, task_b))
    def when_any_completes(self):
        # Runs when EITHER task completes
        return "One finished"
    
    @listen(and_(task_a, task_b))
    def when_all_complete(self):
        # Runs when ALL tasks complete
        return "All finished"
```

---

## Part 5: Pipeline Patterns

Pipelines chain multiple crews in sequence.

### 5.1 Basic Pipeline

```python
from crewai import Pipeline

# Define crews
research_crew = Crew(agents=[researcher], tasks=[research_task])
writing_crew = Crew(agents=[writer], tasks=[write_task])
review_crew = Crew(agents=[reviewer], tasks=[review_task])

# Create pipeline
pipeline = Pipeline(
    stages=[research_crew, writing_crew, review_crew]
)

# Run pipeline
results = pipeline.kickoff(inputs=[{"topic": "AI Agents"}])

# Access results from each stage
for result in results:
    print(result.raw)
```

### 5.2 Parallel Pipeline Stages

```python
from crewai import Pipeline

pipeline = Pipeline(
    stages=[
        [crew_a, crew_b],  # Parallel stage
        crew_c              # Sequential after parallel
    ]
)

results = pipeline.kickoff(inputs=[{"data": "input"}])
```

---

## Part 6: Knowledge Integration

### 6.1 Knowledge Sources

```python
from crewai import Crew
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource

# String knowledge source
company_info = StringKnowledgeSource(
    content="Our company specializes in AI solutions...",
    metadata={"type": "company_info"}
)

# File knowledge source
docs = TextFileKnowledgeSource(
    file_path="docs/product_guide.txt"
)

# Create crew with knowledge
crew = Crew(
    agents=[support_agent],
    tasks=[support_task],
    knowledge_sources=[company_info, docs],
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    }
)
```

### 6.2 PDF Knowledge Source

```python
from crewai.knowledge.source.pdf_knowledge_source import PDFKnowledgeSource

manual = PDFKnowledgeSource(
    file_path="docs/user_manual.pdf",
    metadata={"source": "official_docs"}
)

crew = Crew(
    agents=[agent],
    tasks=[task],
    knowledge_sources=[manual]
)
```

---

## Part 7: Training and Testing

### 7.1 Crew Training

```python
# Train the crew on examples
crew.train(
    n_iterations=5,
    filename="training_data.pkl",
    inputs={"topic": "AI Safety"}
)

# Use trained crew
result = crew.kickoff(inputs={"topic": "New Topic"})
```

### 7.2 Unit Testing Agents

```python
def test_researcher_agent():
    researcher = Agent(
        role='Researcher',
        goal='Research topics',
        backstory='Test researcher'
    )
    
    task = Task(
        description='Research AI frameworks',
        agent=researcher,
        expected_output='Research report'
    )
    
    # Mock or run with test LLM
    result = task.execute()
    assert 'framework' in result.lower()
```

---

## Best Practices

### Agent Design

1. **Define clear, specific roles** - Each agent should have ONE responsibility
2. **Write detailed backstories** - Guide behavior with context
3. **Choose appropriate tools** - Only tools relevant to agent's role
4. **Set max_iter** - Prevent infinite loops (typically 3-5)
5. **Enable memory** - Use `memory=True` when context matters

### Task Design

1. **Write clear descriptions** - Specific, actionable instructions
2. **Define expected_output** - Clear format and content expectations
3. **Set dependencies correctly** - Use `context` for task chains
4. **Use human_input wisely** - For critical decisions only

### Crew Design

1. **Start with sequential** - Simpler to debug
2. **Use hierarchical for complex coordination** - When delegation matters
3. **Enable verbose for debugging** - Understand agent behavior
4. **Test with simple tasks first** - Before complex scenarios

### Performance

1. **Use async_execution** - For independent tasks
2. **Choose appropriate LLM** - Cost vs capability trade-off
3. **Monitor token usage** - Track costs
4. **Cache results when possible** - Reduce API calls

---

## Anti-Patterns to Avoid

| Anti-Pattern | Problem | Solution |
|--------------|---------|----------|
| **Vague Roles** | Agents don't know what to do | Define specific, actionable roles |
| **Missing Dependencies** | Tasks execute wrong order | Use context parameter |
| **Infinite Loops** | Agents run indefinitely | Set appropriate max_iter |
| **Tool Overload** | Confusion, poor tool selection | Limit to 3-5 tools per agent |
| **God Agent** | One agent doing everything | Split into specialized agents |

---

## Common Errors and Solutions

### Agent Loops Infinitely

```python
# Problem: No max_iter set
agent = Agent(role="...", goal="...", backstory="...")

# Solution: Set max_iter
agent = Agent(role="...", goal="...", backstory="...", max_iter=3)
```

### Wrong Task Order

```python
# Problem: No context set
task1 = Task(description="Research", agent=researcher, expected_output="Report")
task2 = Task(description="Write based on research", agent=writer, expected_output="Article")

# Solution: Use context
task2 = Task(
    description="Write based on research",
    agent=writer,
    expected_output="Article",
    context=[task1]  # Now task2 has access to task1's output
)
```

### Tool Failures

```python
# Solution: Handle errors in tool implementations
@tool('my_tool')
def my_tool(query: str) -> str:
    '''Tool description.'''
    try:
        result = perform_operation(query)
        return result
    except Exception as e:
        return f'Error: {str(e)}'
```

---

## Resources

### Official Documentation
- [CrewAI Documentation](https://docs.crewai.com/)
- [CrewAI GitHub](https://github.com/joaomdmoura/crewAI)

### Tutorials
- [CrewAI Tutorials](https://docs.crewai.com/tutorials/)
- [CrewAI Flows Guide](https://docs.crewai.com/how-to/Flows/)

### Community
- [CrewAI Discord](https://discord.gg/crewai)
- [GitHub Discussions](https://github.com/joaomdmoura/crewAI/discussions)

---

*Part of the Cursor Agent Factory Learning Workshop Ecosystem*
