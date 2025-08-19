# AI Agent Application

A Python AI agent application built using onion architecture with Pydantic AI and FastAPI.

## 🏗️ Architecture

This application follows the **Onion Architecture** pattern with the following layers:

```
🎯 Domain Layer (Core)
├── entities.py     - Pure business entities
└── aggregates.py   - Domain aggregates and business logic

⚙️ Application Layer  
├── services.py     - Application services and orchestration
├── dtos.py         - Data transfer objects (Pydantic models)
└── exceptions.py   - Custom application exceptions

🔌 Infrastructure Layer
├── repos.py        - Repository implementations (Firestore)
└── adapters.py     - External service adapters (Pub/Sub, etc.)

🌐 API Layer
└── routes.py       - FastAPI route definitions
```

## 🚀 Features

- **AI Agent Management**: Create and configure AI agents with custom prompts
- **Conversation Handling**: Multi-turn conversations with context preservation
- **Task Processing**: Assign and process tasks using AI capabilities
- **Event-Driven Architecture**: Pub/Sub events for system integration
- **Authentication & Authorization**: JWT-based auth with fine-grained permissions
- **Pydantic AI Integration**: Modern AI framework with type safety
- **Firestore Persistence**: Scalable document-based storage

## 🛠️ Tech Stack

- **Python 3.10+**
- **FastAPI** - Modern, fast web framework
- **Pydantic AI** - Type-safe AI framework
- **Pydantic** - Data validation using Python type annotations
- **Google Cloud Firestore** - Document database
- **Google Cloud Pub/Sub** - Event messaging
- **Poetry** - Dependency management
- **Uvicorn** - ASGI web server

## 📦 Installation

1. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Install dependencies**:
   ```bash
   poetry install
   ```

3. **Activate virtual environment**:
   ```bash
   poetry shell
   ```

## ⚙️ Configuration

1. **Google Cloud Setup**:
   - Set up a Google Cloud project
   - Enable Firestore and Pub/Sub APIs
   - Create service account and download credentials
   - Set environment variables:
     ```bash
     export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/credentials.json"
     export GCP_PROJECT_ID="your-project-id"
     ```

2. **Environment Variables**:
   ```bash
   # JWT Configuration
   export SECRET_KEY="your-secret-key-here"
   export ALGORITHM="HS256"
   
   # AI Model Configuration (optional)
   export OPENAI_API_KEY="your-openai-api-key"
   ```

## 🚀 Running the Application

### Start the API Server

```bash
# Development mode with hot reload
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Run the Demo

```bash
# Run the standalone demo (no server required)
python demo.py
```

### Run Examples

```bash
# Make sure the server is running first, then:
python example_usage.py
```

## 📚 Usage Examples

### 1. Create an AI Agent

```python
from ai_agent.application.dtos import AgentConfigurationInput

agent_config = AgentConfigurationInput(
    workspace_id="my-workspace",
    name="Customer Support Agent",
    agent_type="chat",
    system_prompt="You are a helpful customer support agent.",
    max_tokens=1000,
    temperature=0.7
)

agent = await service.create_agent(agent_config)
```

### 2. Start a Conversation

```python
from ai_agent.application.dtos import ConversationInput

conv_input = ConversationInput(
    workspace_id="my-workspace",
    title="Customer Inquiry",
    context={"customer_type": "premium"}
)

conversation = await service.start_conversation("my-workspace", conv_input)
```

### 3. Chat with the Agent

```python
from ai_agent.application.dtos import ChatRequest

chat_request = ChatRequest(
    conversation_id=conversation.id,
    message="Hello, I need help with my account",
    stream=False
)

response = await service.chat("my-workspace", chat_request)
print(f"Agent: {response.response.content}")
```

### 4. Assign a Task

```python
from ai_agent.application.dtos import TaskInput

task_input = TaskInput(
    workspace_id="my-workspace",
    description="Analyze customer feedback",
    input_data={"source": "emails", "count": 100}
)

task = await service.assign_task("my-workspace", task_input)
processed_task = await service.process_task("my-workspace", task.id)
```

## 🔌 API Endpoints

### Agent Management
- `POST /api/v1/agents/` - Create agent
- `GET /api/v1/agents/` - Get agent
- `GET /api/v1/agents/stats` - Get agent statistics

### Conversations
- `POST /api/v1/agents/conversations` - Start conversation
- `GET /api/v1/agents/conversations/{id}` - Get conversation
- `POST /api/v1/agents/chat` - Send message

### Tasks
- `POST /api/v1/agents/tasks` - Assign task
- `POST /api/v1/agents/tasks/{id}/process` - Process task

### Health
- `GET /health` - Health check
- `GET /api/v1/agents/health` - Agent service health

## 🔐 Authentication

The API uses JWT-based authentication with the following permissions:

```python
# Agent permissions
"agent:create", "agent:read", "agent:update", "agent:delete"

# Conversation permissions  
"conversation:create", "conversation:read", "conversation:update"

# Task permissions
"task:create", "task:read", "task:update"

# Workspace permissions
"workspace:admin", "workspace:read", "workspace:edit"
```

### Generate Test Token

```python
from ai_agent.common.auth_wrapper import create_test_token, Permissions

token = create_test_token(
    user_id="user-123",
    workspace_id="workspace-456", 
    permissions=[Permissions.AGENT_READ, Permissions.CONVERSATION_CREATE]
)

headers = {"Authorization": f"Bearer {token}"}
```

## 📊 Monitoring & Events

The application publishes events for monitoring and integration:

- `agent_created` - When a new agent is created
- `conversation_started` - When a conversation begins
- `message_exchanged` - When messages are sent/received
- `task_assigned` - When a task is assigned
- `task_completed` - When a task finishes
- `task_failed` - When a task fails

## 🧪 Testing

```bash
# Run tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=ai_agent

# Run specific test file
poetry run pytest tests/test_services.py
```

## 🐳 Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN pip install poetry && poetry install --no-dev

COPY . .
EXPOSE 8000

CMD ["python", "main.py"]
```

## 📈 Performance & Scaling

- **Async/Await**: Full async support for high concurrency
- **Connection Pooling**: Firestore client connection management
- **Event Sourcing**: Events for audit trails and system integration
- **Caching**: Redis adapter for response caching
- **Metrics**: Built-in metrics collection for monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Follow the onion architecture principles
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

For questions or issues:
- Check the `/docs` endpoint for API documentation
- Run `python demo.py` for usage examples
- Review the `example_usage.py` for integration patterns