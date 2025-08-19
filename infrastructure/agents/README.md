# AI Agents Infrastructure

Organized agent system supporting multiple domains and agent-to-agent communication.

## 📁 Structure

```
infrastructure/agents/
├── __init__.py                     # Main exports
├── core/                          # Base infrastructure
│   ├── __init__.py
│   ├── base_agent.py             # Abstract base agent
│   └── agent_manager.py          # Agent orchestration
├── brand_identity/               # Brand identity domain
│   ├── __init__.py
│   └── brand_identity_agent.py   # Hybrid Pydantic AI + DSPy
├── utils/                        # Shared utilities
│   └── __init__.py
└── README.md                     # This file
```

## 🎯 Current Agents

### BrandIdentityAgent (Hybrid)
- **Location**: `brand_identity/brand_identity_agent.py`
- **Purpose**: Professional brand identity generation
- **Technology**: Pydantic AI + DSPy
- **Features**:
  - DSPy: Optimized prompts with chain-of-thought reasoning
  - Pydantic AI: Structured, validated outputs
  - Industry-specific color and tagline generation
  - Automatic fallback handling

## 🚀 Future Expansion

The structure is designed to support:

### Additional Domain Agents
```
marketing/
├── content_agent.py        # Content generation
├── campaign_agent.py       # Marketing campaigns
└── social_media_agent.py   # Social media content

design/
├── logo_agent.py           # Logo generation
├── layout_agent.py         # Design layouts
└── asset_agent.py          # Design assets

content/
├── copywriting_agent.py    # Professional copywriting
├── blog_agent.py           # Blog content
└── documentation_agent.py  # Technical docs
```

### Agent-to-Agent Communication
```
utils/
├── communication.py        # Agent messaging protocols
├── coordination.py         # Multi-agent workflows
├── shared_memory.py        # Shared context/memory
└── prompt_library.py       # Shared prompt templates
```

### Workflow Examples
```python
# Multi-agent brand development
brand_agent = BrandIdentityAgent()
logo_agent = LogoAgent()
content_agent = ContentAgent()

# Generate comprehensive brand package
brand = await brand_agent.generate_brand_identity(request)
logo = await logo_agent.generate_logo(brand.colors, brand.style)
content = await content_agent.generate_content(brand.voice, brand.values)
```

## 🔧 Usage

### Basic Usage
```python
from infrastructure.agents import AgentManager, AgentType

# Initialize agent manager
manager = AgentManager(AgentType.BRAND_IDENTITY)

# Generate brand identity
result = await manager.generate_brand_identity(request)
```

### Direct Agent Usage
```python
from infrastructure.agents import BrandIdentityAgent, BrandRequest

# Direct agent usage
agent = BrandIdentityAgent()
request = BrandRequest(
    company_name="TechFlow",
    industry="technology",
    additional_context="B2B SaaS platform"
)

result = await agent.generate_brand_identity(request)
```

## 🏗️ Architecture Benefits

1. **Modularity**: Each domain has its own agent space
2. **Scalability**: Easy to add new agent types
3. **Communication**: Designed for agent-to-agent interaction
4. **Maintenance**: Clear separation of concerns
5. **Testing**: Each agent can be tested independently
6. **Reusability**: Shared utilities and base classes

## 📋 Adding New Agents

1. Create domain folder: `infrastructure/agents/new_domain/`
2. Implement agent: `new_domain/new_agent.py`
3. Update exports: `new_domain/__init__.py`
4. Update main exports: `agents/__init__.py`
5. Register in AgentManager: `core/agent_manager.py`