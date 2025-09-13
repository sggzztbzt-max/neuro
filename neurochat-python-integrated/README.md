# NeuroChat Python Integrated

A powerful AI platform that combines conversational AI with multi-agent workflows, integrating Microsoft AutoGen and OpenHands for advanced task automation and workspace management.

## 🚀 Features

### Chat Mode
- **Conversational AI**: Standard chat interface with support for multiple AI models
- **Multi-Provider Support**: OpenAI, Anthropic, Google AI, and OpenRouter
- **Conversation Management**: Persistent conversation history and session management
- **Real-time Responses**: WebSocket-based real-time communication

### Agent Mode
- **Multi-Agent Workflows**: Powered by Microsoft AutoGen for collaborative AI agents
- **Workspace Management**: Integrated OpenHands-style sandboxed environments
- **Task Automation**: Complex task execution with planning, execution, and review agents
- **Code Execution**: Safe code execution in isolated Docker containers
- **File Management**: Complete workspace file system with real-time updates

### Security & Isolation
- **Sandboxed Execution**: Docker-based isolation for safe code execution
- **Command Filtering**: Comprehensive security filtering for dangerous commands
- **Path Validation**: Protection against directory traversal attacks
- **Resource Limits**: Configurable limits for memory, execution time, and file sizes
- **API Key Management**: Secure storage and validation of API credentials

## 📋 Requirements

- Python 3.11+
- Docker (optional, for workspace isolation)
- Node.js 16+ (for frontend dependencies)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/neurochat-python-integrated.git
cd neurochat-python-integrated
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install AutoGen (Optional)

For full multi-agent functionality:

```bash
pip install autogen-agentchat autogen-core autogen-ext
```

### 4. Install OpenHands (Optional)

For advanced workspace features:

```bash
# Clone OpenHands repository
git clone https://github.com/All-Hands-AI/OpenHands.git
cd OpenHands
pip install -e .
cd ..
```

### 5. Setup Docker (Optional)

For workspace isolation:

```bash
# Install Docker following official documentation
# https://docs.docker.com/get-docker/

# Pull the OpenHands Docker image
docker pull ghcr.io/all-hands-ai/openhands:main
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Application Settings
DEBUG=False
PORT=8080
HOST=0.0.0.0

# API Keys (add your keys here)
OPENAI_API_KEY=sk-your-openai-key-here
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key-here
GOOGLE_API_KEY=your-google-ai-key-here
OPENROUTER_API_KEY=sk-or-your-openrouter-key-here

# AutoGen Settings
AUTOGEN_CACHE_SEED=42
AUTOGEN_MAX_ROUND=10
AUTOGEN_TIMEOUT=300

# OpenHands Settings
OPENHANDS_WORKSPACE_DIR=~/.neurochat/workspace
OPENHANDS_DOCKER_IMAGE=ghcr.io/all-hands-ai/openhands:main
OPENHANDS_SANDBOX_TIMEOUT=300

# Security Settings
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=["*"]

# Database Settings
DATABASE_URL=sqlite:///neurochat.db

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/neurochat.log
```

### API Key Configuration

You can add API keys through the web interface or environment variables:

1. **Through Web Interface**: Click the "Add API Key" button in the header
2. **Through Environment**: Set the appropriate environment variables in `.env`

Supported providers:
- **OpenAI**: Keys starting with `sk-`
- **Anthropic**: Keys starting with `sk-ant-`
- **Google AI**: 39-character alphanumeric keys
- **OpenRouter**: Keys starting with `sk-or-`

## 🚀 Usage

### Starting the Application

```bash
python app.py
```

The application will be available at `http://localhost:8080`

### Chat Mode

1. Select "Chat Mode" from the header
2. Choose an AI model from the dropdown
3. Start chatting with the AI assistant
4. View conversation history in the sidebar

### Agent Mode

1. Select "Agent Mode" from the header
2. Choose multiple AI models for the multi-agent workflow
3. Create or select a workspace
4. Describe your task in the input field
5. Watch as multiple agents collaborate to complete the task
6. Monitor progress in the workspace panel

### Workspace Features

- **Files Tab**: Browse and manage workspace files
- **Console Tab**: Execute commands in the workspace
- **Agents Tab**: Monitor active agents and their status

## 🏗️ Architecture

### Project Structure

```
neurochat-python-integrated/
├── app.py                      # Main application entry point
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .env.example               # Environment variables template
├── src/                       # Source code
│   ├── core/                  # Core application modules
│   │   ├── app_factory.py     # Flask application factory
│   │   └── config.py          # Configuration management
│   ├── modes/                 # Application modes
│   │   ├── chat_mode.py       # Chat mode implementation
│   │   └── agent_mode.py      # Agent mode implementation
│   ├── agents/                # Agent integrations
│   │   └── autogen_integration.py  # AutoGen integration
│   ├── workspace/             # Workspace management
│   │   └── openhands_integration.py  # OpenHands integration
│   ├── utils/                 # Utility modules
│   │   ├── logger.py          # Logging utilities
│   │   └── security.py        # Security utilities
│   └── api/                   # API endpoints
│       ├── routes.py          # HTTP routes
│       └── websocket.py       # WebSocket handlers
├── templates/                 # HTML templates
│   └── index.html            # Main application template
├── static/                    # Static assets
│   ├── css/                   # Stylesheets
│   │   └── style.css         # Main stylesheet
│   ├── js/                    # JavaScript files
│   │   └── app.js            # Main application script
│   └── images/               # Image assets
├── tests/                     # Unit tests
│   ├── test_chat_mode.py     # Chat mode tests
│   ├── test_agent_mode.py    # Agent mode tests
│   └── test_security.py      # Security tests
└── config/                    # Configuration files
```

### Technology Stack

- **Backend**: Flask, Flask-SocketIO, Python 3.11+
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Socket.IO
- **AI Integration**: AutoGen, OpenAI API, Anthropic API, Google AI API
- **Workspace**: OpenHands, Docker
- **Database**: SQLite (configurable)
- **Security**: bcrypt, PyJWT, custom security utilities

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest

# Run specific test files
pytest tests/test_chat_mode.py
pytest tests/test_agent_mode.py
pytest tests/test_security.py

# Run with coverage
pytest --cov=src tests/
```

## 🔒 Security

NeuroChat Python Integrated implements multiple security layers:

### API Key Security
- Secure validation and storage of API keys
- Provider-specific key format validation
- Encrypted storage (in production environments)

### Workspace Isolation
- Docker-based sandboxing for code execution
- Path traversal protection
- File extension filtering
- Resource limits (memory, CPU, execution time)

### Command Filtering
- Comprehensive blacklist of dangerous commands
- Pattern-based injection attack prevention
- Whitelist of allowed commands for workspace execution

### Input Validation
- File content scanning for malicious patterns
- Size limits for uploads and content
- Sanitization of user inputs

## 🚀 Deployment

### Local Development

```bash
python app.py
```

### Production Deployment

1. **Set Production Environment Variables**:
   ```env
   DEBUG=False
   SECRET_KEY=your-secure-secret-key
   DATABASE_URL=postgresql://user:pass@localhost/neurochat
   ```

2. **Use a Production WSGI Server**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8080 app:app
   ```

3. **Setup Reverse Proxy** (nginx example):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8080;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       location /socket.io/ {
           proxy_pass http://127.0.0.1:8080;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8080

CMD ["python", "app.py"]
```

```bash
docker build -t neurochat-python-integrated .
docker run -p 8080:8080 neurochat-python-integrated
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guidelines
- Add unit tests for new features
- Update documentation for API changes
- Ensure security best practices are followed

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Microsoft AutoGen**: For the multi-agent framework
- **OpenHands**: For workspace management inspiration
- **Original NeuroChat**: For the initial concept and design
- **Flask Community**: For the excellent web framework
- **Socket.IO**: For real-time communication capabilities

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/neurochat-python-integrated/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/neurochat-python-integrated/discussions)
- **Documentation**: [Wiki](https://github.com/your-username/neurochat-python-integrated/wiki)

## 🗺️ Roadmap

### Version 1.1
- [ ] Enhanced AutoGen agent templates
- [ ] Advanced workspace file editor
- [ ] Real-time collaboration features
- [ ] Plugin system for custom agents

### Version 1.2
- [ ] Multi-user support with authentication
- [ ] Advanced analytics and monitoring
- [ ] Cloud workspace providers
- [ ] Mobile-responsive design improvements

### Version 2.0
- [ ] Distributed agent execution
- [ ] Advanced AI model fine-tuning
- [ ] Enterprise features and SSO
- [ ] Advanced security and compliance features

---

**Built with ❤️ by the NeuroChat team**

