#!/usr/bin/env python3
"""
NeuroChat Python Integrated - Main Application
A Python-based AI platform with chat and agent modes, integrating AutoGen and OpenHands
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.app_factory import create_app
from src.core.config import Config
from src.utils.logger import setup_logging

def main():
    """Main entry point for NeuroChat Python Integrated"""
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = Config()
        
        # Create the application
        app = create_app(config)
        
        logger.info("Starting NeuroChat Python Integrated...")
        logger.info(f"Chat Mode: Available")
        logger.info(f"Agent Mode: Available with AutoGen and OpenHands integration")
        logger.info(f"Running on: http://0.0.0.0:{config.PORT}")
        
        # Run the application
        app.run(
            host="0.0.0.0",
            port=config.PORT,
            debug=config.DEBUG,
            threaded=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

