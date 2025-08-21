# Brand Identity Agent

An AI-powered brand identity generation service that creates comprehensive brand identities from company website URLs using Pydantic AI agents and clean architecture principles.

## 🎯 Purpose

This service automatically generates complete brand identities by:
1. **Market Research** - Analyzing companies through their website URLs using MarketAnalystAgent
2. **Brand Creation** - Generating cohesive brand identities with colors, taglines, and positioning using BrandIdentityAgent
3. **Structured Output** - Delivering categorized market research and brand identity data

## 🏗️ Architecture

Built with **Onion Architecture** (Clean Architecture) principles:

```
┌─────────────────────────────────────┐
│           API Layer (FastAPI)       │
├─────────────────────────────────────┤
│        Application Layer            │
│    (Services, DTOs, Exceptions)     │
├─────────────────────────────────────┤
│          Domain Layer               │
│    (Entities, Aggregates, Rules)    │
├─────────────────────────────────────┤
│       Infrastructure Layer          │
│   (AI Agents, External Services)    │
└─────────────────────────────────────┘
```

### Layer Responsibilities

- **API Layer**: FastAPI routes, request/response handling
- **Application Layer**: Business orchestration, DTOs, custom exceptions
- **Domain Layer**: Core business entities and rules
- **Infrastructure Layer**: AI agents, external service integrations


### Agent Implementation Details

#### 1. **MarketAnalystAgent** 🔍
Implemented in `infrastructure/agents/market_analyst_agent.py` with 4-phase analysis:

- **Phase 1**: Initial market analysis using base agent
- **Phase 2**: Strategic prompt generation for deeper insights
- **Phase 3**: Deep research with web scraping capabilities
- **Phase 4**: Final synthesis and categorization

**Output Structure**: `MarketResearchData` with:
- `brand_name`: Official brand name
- `category`: Primary product category
- `sub_category`: Specific product subcategory
- `industry_vertical`: Broader industry classification
- `markets`: Target markets list

#### 2. **BrandIdentityAgent** 🎨
Implemented in `infrastructure/agents/brand_identity_agent.py`:

- **Input**: Market research data from MarketAnalystAgent
- **Processing**: Creates comprehensive brand identity using GPT-4o
- **Output**: `BrandIdentityData` with colors, tagline, personality, visual style, tone of voice, and brand values

**Integration**: Uses Pydantic AI for structured output and Logfire for monitoring

### Workflow Execution
```
Website URL → MarketAnalystAgent (4 phases) → BrandIdentityAgent → Complete Brand
```

## 🛠️ Technology Stack

### Core Framework
- **FastAPI** `^0.104.1` - Modern Python web framework
- **Pydantic** `^2.5.0` - Data validation and serialization
- **Uvicorn** `^0.24.0` - ASGI server with standard extras

### AI & Agents
- **Pydantic AI Slim** `^0.7.3` - Agent orchestration framework
- **DSPy AI** `^3.0.1` - AI pipeline optimization
- **OpenAI** `^1.3.7` - GPT-4o Large Language Model
- **Firecrawl** `^3.0.3` - Web scraping capabilities

### Monitoring & Observability
- **Logfire** `^4.3.3` - Pydantic monitoring and tracing
- **Nest Asyncio** `^1.6.0` - Async event loop management

### Architecture & Patterns
- **Onion Architecture** - Clean separation of concerns
- **Domain-Driven Design (DDD)** - Business-focused modeling
- **Dependency Injection** - Loose coupling
- **SOLID Principles** - Maintainable code design

### Development Tools
- **Poetry** - Dependency management and packaging
- **Pydantic Settings** `^2.1.0` - Configuration management
- **Python Dotenv** `^1.0.0` - Environment variable loading
- **Black** `^23.11.0` - Code formatting
- **MyPy** `^1.7.1` - Static type checking
- **Pytest** `^7.4.3` - Testing framework with async support

## 📁 Project Structure

```
brand-identity-agent/
├── application/                    # Application Layer
│   └── brand_generation/
│       ├── services.py            # BrandGenerationService
│       └── dtos.py                # Data Transfer Objects
├── domain/                        # Domain Layer
│   ├── brand_identity/
│   │   ├── entities.py            # BrandIdentity entity
│   │   └── aggregates.py          # Business rules & validation
│   └── market_research/
│       ├── entities.py            # MarketResearch entity
│       └── aggregates.py          # Market analysis rules
├── infrastructure/                # Infrastructure Layer
│   └── agents/
│       ├── market_analyst_agent.py    # Market research agent
│       ├── brand_identity_agent.py    # Brand creation agent
│       ├── base_agent.py              # Base agent class
│       ├── prompts/
│       │   ├── market_analyst_prompts.py
│       │   └── brand_identity_prompts.py
│       ├── tools/
│       │   └── scrape_web.py          # Web scraping tools
│       └── utils/
│           └── logfire_config.py      # Logfire monitoring
├── routes/                        # API Layer
│   └── brand_routes.py           # FastAPI endpoints
├── common/                        # Shared utilities
│   ├── config.py                 # Configuration management
│   ├── logging.py                # Structured logging
│   ├── exceptions.py             # Custom exceptions
│   ├── responses.py              # Response builders
│   └── route_handlers.py         # Route decorators
├── main.py                       # Application entry point
├── pyproject.toml               # Poetry configuration
├── .env.example                 # Environment variables template
└── README.md                    # Project documentation
```

## 🚀 Key Features

- **Automated Brand Generation** - From website URL to complete brand identity
- **A2A Orchestration** - Seamless agent-to-agent communication
- **Clean Architecture** - Maintainable and testable codebase
- **Structured Logging** - Comprehensive operation tracking
- **Error Handling** - Robust exception management
- **Configuration Management** - Environment-based settings
- **API Documentation** - Auto-generated OpenAPI specs

## ⚙️ Installation

### Prerequisites

- **Python** `>=3.10,<3.14`
- **Poetry** for dependency management
- **OpenAI API Key** for LLM access
- **Logfire Token** (optional) for monitoring

### 1. Clone Repository

```bash
git clone <repository-url>
cd brand-identity-agent
```

### 2. Install Dependencies

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Install project dependencies
poetry install

# Install with AI dependencies
poetry install --with ai

# Install with development dependencies
poetry install --with dev
```

### 3. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
# Required:
OPENAI_API_KEY=your-openai-api-key-here

# Optional:
LOGFIRE_TOKEN=your-logfire-token
ANTHROPIC_API_KEY=your-anthropic-api-key
```

### 4. Run the Application

```bash
# Using Poetry
poetry run python main.py

# Or activate virtual environment
poetry shell
python main.py

# Using Poetry script
poetry run start
```

### 5. Access the API

- **API Base URL**: `http://localhost:8000`
- **Interactive Docs**: `http://localhost:8000/docs`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## 🔧 Configuration

Environment variables (see `.env.example`):

### Required
- `OPENAI_API_KEY` - OpenAI API key for GPT-4o access
- `LOGFIRE_TOKEN` - Pydantic Logfire monitoring token
- `ANTHROPIC_API_KEY` - Anthropic API key (fallback)
- `APP_NAME` - Application name (default: "Brand Identity Generator")
- `APP_VERSION` - Application version (default: "1.0.0")
- `APP_ENV` - Environment (development/production)
- `DEBUG` - Debug mode (true/false)
- `API_HOST` - Server host (default: "0.0.0.0")
- `API_PORT` - Server port (default: 8000)
- `API_RELOAD` - Auto-reload on changes (true/false)
- `LOG_LEVEL` - Logging level (DEBUG/INFO/WARNING/ERROR)
- `LOG_FORMAT` - Log format (json/text)

## 📊 API Endpoints

### Generate Brand Identity
```
POST /api/brand-identities/generate
```

**Request:**
```json
{
    "website_url": "https://example.com"
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "success": true,
        "brand_identity": {
            "id": "uuid-here",
            "name": "Company Name"
        },
        "market_research": {
            "brand_name": "Company Name",
            "category": "Technology",
            "sub_category": "SaaS Platform",
            "industry_vertical": "Software",
            "markets": ["USA", "Europe"]
        },
        "message": "Brand identity generated successfully from website research"
    },
    "message": "Brand identity generated successfully from website research"
}
```

## 🎯 Use Cases

- **Startup Branding** - Quick brand identity for new companies
- **Rebranding Projects** - Research-driven brand refresh
- **Market Analysis** - Industry-aware brand positioning
- **Brand Consistency** - Coherent visual and messaging elements

## 🔍 Benefits

- **Speed** - Automated research and generation process
- **Consistency** - AI-driven brand coherence
- **Research-Driven** - Based on actual company analysis
- **Scalable** - Clean architecture supports growth
- **Maintainable** - Clear separation of concerns

---

*This service demonstrates modern Python development with AI agent orchestration, clean architecture, and production-ready patterns.*
