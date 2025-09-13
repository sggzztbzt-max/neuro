"""
API routes for NeuroChat Python Integrated
"""

import json
import asyncio
from flask import Blueprint, request, jsonify, current_app
from typing import Dict, Any

from src.modes.chat_mode import ChatMode
from src.modes.agent_mode import AgentMode
from src.utils.logger import get_logger

logger = get_logger(__name__)

def register_routes(app):
    """Register all API routes"""
    
    # API Blueprint
    api = Blueprint('api', __name__, url_prefix='/api')
    
    @api.route('/models', methods=['GET'])
    def get_models():
        """Get available AI models"""
        try:
            config = current_app.config['NEUROCHAT_CONFIG']
            
            # Get available providers
            providers = config.get_available_providers()
            
            if not providers:
                return jsonify({
                    "models": [],
                    "message": "No API keys configured. Please add API keys to see available models."
                })
            
            # Mock model list - in real implementation, this would query each provider
            models = []
            
            if "openai" in providers:
                models.extend([
                    {"id": "gpt-4", "name": "GPT-4", "provider": "openai"},
                    {"id": "gpt-3.5-turbo", "name": "GPT-3.5 Turbo", "provider": "openai"},
                ])
            
            if "anthropic" in providers:
                models.extend([
                    {"id": "claude-3-opus", "name": "Claude 3 Opus", "provider": "anthropic"},
                    {"id": "claude-3-sonnet", "name": "Claude 3 Sonnet", "provider": "anthropic"},
                ])
            
            if "google" in providers:
                models.extend([
                    {"id": "gemini-pro", "name": "Gemini Pro", "provider": "google"},
                ])
            
            return jsonify({"models": models})
            
        except Exception as e:
            logger.error(f"Error getting models: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/chat', methods=['POST'])
    def chat():
        """Handle chat mode requests"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No data provided"}), 400
            
            message = data.get('message', '')
            model = data.get('model', 'gpt-3.5-turbo')
            conversation_id = data.get('conversation_id')
            
            if not message:
                return jsonify({"error": "No message provided"}), 400
            
            # Initialize chat mode
            config = current_app.config['NEUROCHAT_CONFIG']
            chat_mode = ChatMode(config)
            
            # Process message
            response = chat_mode.process_message(
                message=message,
                model=model,
                conversation_id=conversation_id
            )
            
            return jsonify(response)
            
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/agent', methods=['POST'])
    def agent():
        """Handle agent mode requests"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No data provided"}), 400
            
            task = data.get('task', '')
            models = data.get('models', [])
            workspace_id = data.get('workspace_id')
            
            if not task:
                return jsonify({"error": "No task provided"}), 400
            
            if not models:
                return jsonify({"error": "No models selected"}), 400
            
            # Initialize agent mode
            config = current_app.config['NEUROCHAT_CONFIG']
            agent_mode = AgentMode(config)
            
            # Process task
            response = agent_mode.process_task(
                task=task,
                models=models,
                workspace_id=workspace_id
            )
            
            return jsonify(response)
            
        except Exception as e:
            logger.error(f"Error in agent mode: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/workspace/create', methods=['POST'])
    def create_workspace():
        """Create a new workspace for agent mode"""
        try:
            config = current_app.config['NEUROCHAT_CONFIG']
            agent_mode = AgentMode(config)
            
            workspace = agent_mode.create_workspace()
            
            return jsonify(workspace)
            
        except Exception as e:
            logger.error(f"Error creating workspace: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/workspace/<workspace_id>/status', methods=['GET'])
    def get_workspace_status(workspace_id):
        """Get workspace status"""
        try:
            config = current_app.config['NEUROCHAT_CONFIG']
            agent_mode = AgentMode(config)
            
            status = agent_mode.get_workspace_status(workspace_id)
            
            return jsonify(status)
            
        except Exception as e:
            logger.error(f"Error getting workspace status: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/api-key', methods=['POST'])
    def save_api_key():
        """Save API key (in production, this should be encrypted)"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No data provided"}), 400
            
            api_key = data.get('api_key', '')
            
            if not api_key:
                return jsonify({"error": "No API key provided"}), 400
            
            # Validate and determine provider
            provider = None
            if api_key.startswith('sk-'):
                if 'ant-' in api_key:
                    provider = 'anthropic'
                elif 'or-' in api_key:
                    provider = 'openrouter'
                else:
                    provider = 'openai'
            elif len(api_key) == 39 and api_key.isalnum():
                provider = 'google'
            
            if not provider:
                return jsonify({"error": "Invalid API key format"}), 400
            
            # In production, store securely (encrypted)
            # For now, just validate format
            return jsonify({
                "success": True,
                "provider": provider,
                "message": f"API key for {provider} validated successfully"
            })
            
        except Exception as e:
            logger.error(f"Error saving API key: {e}")
            return jsonify({"error": str(e)}), 500
    
    @api.route('/conversations', methods=['GET'])
    def get_conversations():
        """Get conversation history"""
        try:
            # Mock conversation data - in production, load from database
            conversations = [
                {
                    "id": "conv_1",
                    "title": "Welcome to NeuroChat",
                    "timestamp": "2024-01-01T12:00:00Z",
                    "mode": "chat"
                }
            ]
            
            return jsonify({"conversations": conversations})
            
        except Exception as e:
            logger.error(f"Error getting conversations: {e}")
            return jsonify({"error": str(e)}), 500
    
    # Register blueprint
    app.register_blueprint(api)

