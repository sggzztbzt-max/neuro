"""
Flask application factory for NeuroChat Python Integrated
"""

import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO

from src.core.config import Config
from src.api.routes import register_routes
from src.api.websocket import register_websocket_handlers
from src.utils.logger import get_logger

logger = get_logger(__name__)

def create_app(config: Config = None) -> Flask:
    """Create and configure Flask application"""
    
    if config is None:
        config = Config()
    
    # Create Flask app
    app = Flask(
        __name__,
        template_folder=str(config.project_root / "templates"),
        static_folder=str(config.project_root / "static")
    )
    
    # Configure app
    app.config.update(
        SECRET_KEY=config.SECRET_KEY,
        MAX_CONTENT_LENGTH=config.MAX_CONTENT_LENGTH,
        UPLOAD_FOLDER=str(config.upload_dir),
    )
    
    # Store config in app
    app.config['NEUROCHAT_CONFIG'] = config
    
    # Setup CORS
    CORS(app, origins=config.CORS_ORIGINS)
    
    # Setup SocketIO
    socketio = SocketIO(
        app,
        cors_allowed_origins=config.CORS_ORIGINS,
        async_mode='threading'
    )
    app.socketio = socketio
    
    # Register routes
    register_routes(app)
    
    # Register WebSocket handlers
    register_websocket_handlers(socketio)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('index.html'), 200  # SPA routing
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}")
        return jsonify({"error": "Internal server error"}), 500
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            "status": "healthy",
            "app": config.APP_NAME,
            "version": config.VERSION,
            "modes": {
                "chat": config.ENABLE_CHAT_MODE,
                "agent": config.ENABLE_AGENT_MODE
            }
        })
    
    # Main route
    @app.route('/')
    def index():
        return render_template('index.html', config={
            "app_name": config.APP_NAME,
            "version": config.VERSION,
            "enable_chat_mode": config.ENABLE_CHAT_MODE,
            "enable_agent_mode": config.ENABLE_AGENT_MODE,
        })
    
    logger.info(f"Flask app created successfully")
    logger.info(f"Chat Mode: {'Enabled' if config.ENABLE_CHAT_MODE else 'Disabled'}")
    logger.info(f"Agent Mode: {'Enabled' if config.ENABLE_AGENT_MODE else 'Disabled'}")
    
    return app

