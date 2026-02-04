# CrewAI Multi-Agent Workshop

> Learning project for the Cursor Agent Factory AI Learning Path
> **Workshop ID:** L5 CrewAI Multi-Agent Systems

## Quick Start

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Unix

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
copy .env.example .env
# Edit .env with your API keys

# Run your first crew
python src/crews/research_crew.py
```

## Environment Variables

Set your OpenAI API key (required):

```bash
# Required
OPENAI_API_KEY=your-openai-key

# Optional: For web search tool
SERPER_API_KEY=your-serper-key
```

## Project Structure

```
crewai-workshop/
├── src/
│   ├── agents/              # Agent definitions
│   │   ├── researcher.py    # Research analyst agent
│   │   └── writer.py        # Content writer agent
│   ├── tasks/               # Task definitions
│   │   └── research_tasks.py
│   ├── crews/               # Crew configurations
│   │   ├── research_crew.py # Sequential crew example
│   │   └── hierarchical_crew.py # Manager-worker pattern
│   └── flows/               # Flow orchestrations
│       └── research_flow.py # State management with Flows
├── test/                    # Test files
├── docs/                    # Learning guides
│   └── LEARNING_GUIDE.md    # Comprehensive learning guide
├── .cursor/rules/           # AI coding rules
├── requirements.txt
└── README.md
```

## Workshop Phases (2.5 hours)

| Phase | Duration | Focus |
|-------|----------|-------|
| Concept | 30 min | Agent/Task/Crew architecture, process types |
| Demo | 30 min | Building a research crew live |
| Exercise 1 | 20 min | Create custom agents with roles/goals |
| Exercise 2 | 25 min | Build analyst team crew |
| Challenge | 30 min | Multi-step workflow with Flows |
| Reflection | 15 min | Production considerations, next steps |

## Learning Objectives

By the end of this workshop, you will be able to:

1. **Understand CrewAI's core concepts: agents, tasks, and crews** (Understand)
2. **Create specialized agents with roles, goals, and backstories** (Apply)
3. **Define tasks with expected outputs and agent assignments** (Apply)
4. **Orchestrate crews with sequential and hierarchical patterns** (Apply)
5. **Implement Flows for complex state management** (Apply)

## Core Concepts

### Agent
An autonomous unit with a specific role, goal, and backstory.

```python
from crewai import Agent

researcher = Agent(
    role='Research Analyst',
    goal='Find accurate information on topics',
    backstory='Expert researcher with attention to detail',
    verbose=True,
    memory=True,
    max_iter=3
)
```

### Task
A specific piece of work assigned to an agent.

```python
from crewai import Task

research_task = Task(
    description='Research the topic: {topic}',
    agent=researcher,
    expected_output='Comprehensive research report'
)
```

### Crew
A team of agents working together on tasks.

```python
from crewai import Crew, Process

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff(inputs={"topic": "AI Agents"})
```

## Exercises

### Exercise 1: Custom Agent Creation
**Difficulty:** Easy | **Duration:** 20 minutes

Create a data analyst agent with:
- Clear role and goal
- Detailed backstory
- Appropriate max_iter setting

File: `src/agents/writer.py` (complete the TODO)

### Exercise 2: Analyst Team Crew
**Difficulty:** Medium | **Duration:** 25 minutes

Build a crew with:
- Data analyst agent
- Market analyst agent
- Report writer agent
- Sequential task execution

File: `src/crews/research_crew.py`

### Challenge: Multi-Step Flow
**Difficulty:** Hard | **Duration:** 30 minutes

Create a Flow with:
- State management using Pydantic
- Conditional routing
- Error handling
- Human-in-the-loop (stretch goal)

File: `src/flows/research_flow.py`

## Self-Assessment

After completing this workshop, ask yourself:

- [ ] Can I explain the relationship between agents, tasks, and crews?
- [ ] Do I understand how to create effective agent roles and goals?
- [ ] Can I orchestrate a crew with proper task ordering?
- [ ] Do I know when to use sequential vs hierarchical process?
- [ ] Can I implement Flows for complex state management?

## Useful Commands

| Command | Description |
|---------|-------------|
| `pip install -r requirements.txt` | Install dependencies |
| `python src/crews/research_crew.py` | Run research crew example |
| `python src/crews/hierarchical_crew.py` | Run hierarchical crew |
| `python src/flows/research_flow.py` | Run Flow example |
| `pytest test/ -v` | Run all tests |

## Process Types

| Type | Use Case |
|------|----------|
| `Process.sequential` | Tasks run one after another |
| `Process.hierarchical` | Manager delegates to workers |

## Best Practices

1. **Clear Roles**: Each agent should have ONE clear responsibility
2. **Detailed Backstories**: Guide agent behavior with context
3. **Set max_iter**: Prevent infinite loops (typically 3-5)
4. **Use Context**: Chain tasks with the `context` parameter
5. **Enable Memory**: Use `memory=True` for better context

## Resources

### Official Documentation
- [CrewAI Docs](https://docs.crewai.com/)
- [CrewAI GitHub](https://github.com/joaomdmoura/crewAI)

### Tutorials
- [CrewAI Tutorials](https://docs.crewai.com/tutorials/)
- [CrewAI Flows](https://docs.crewai.com/how-to/Flows/)

### Community
- [CrewAI Discord](https://discord.gg/crewai)
- [GitHub Discussions](https://github.com/joaomdmoura/crewAI/discussions)

## Next Steps

After completing this workshop:

1. **Practice Projects:**
   - Customer research crew with multiple analysts
   - Code review crew with specialized reviewers
   - Content creation crew with writer, editor, publisher

2. **Deeper Learning:**
   - Advanced Flow patterns
   - Custom tool development
   - Production deployment and monitoring

3. **Related Workshops:**
   - L7 LangChain Fundamentals
   - L3 LangGraph Workflows
   - L18 Deep Research Agents

---

*Part of the Cursor Agent Factory Learning Workshop Ecosystem*
*Built with Love, Truth, and Beauty*
