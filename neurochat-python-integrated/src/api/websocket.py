"""
WebSocket handlers for NeuroChat Python Integrated
"""

import json
import asyncio
from flask_socketio import emit, join_room, leave_room
from typing import Dict, Any

from src.utils.logger import get_logger

logger = get_logger(__name__)

def register_websocket_handlers(socketio):
    """Register WebSocket event handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        logger.info(f"Client connected")
        emit('connected', {'status': 'Connected to NeuroChat'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        logger.info(f"Client disconnected")
    
    @socketio.on('join_workspace')
    def handle_join_workspace(data):
        """Join a workspace room for real-time updates"""
        workspace_id = data.get('workspace_id')
        if workspace_id:
            join_room(workspace_id)
            emit('workspace_joined', {'workspace_id': workspace_id})
            logger.info(f"Client joined workspace: {workspace_id}")
    
    @socketio.on('leave_workspace')
    def handle_leave_workspace(data):
        """Leave a workspace room"""
        workspace_id = data.get('workspace_id')
        if workspace_id:
            leave_room(workspace_id)
            emit('workspace_left', {'workspace_id': workspace_id})
            logger.info(f"Client left workspace: {workspace_id}")
    
    @socketio.on('agent_task_start')
    def handle_agent_task_start(data):
        """Handle agent task start"""
        task_id = data.get('task_id')
        workspace_id = data.get('workspace_id')
        
        if workspace_id:
            # Emit to all clients in the workspace
            socketio.emit('agent_task_started', {
                'task_id': task_id,
                'status': 'started',
                'timestamp': data.get('timestamp')
            }, room=workspace_id)
    
    @socketio.on('agent_task_update')
    def handle_agent_task_update(data):
        """Handle agent task progress updates"""
        task_id = data.get('task_id')
        workspace_id = data.get('workspace_id')
        
        if workspace_id:
            # Emit to all clients in the workspace
            socketio.emit('agent_task_progress', {
                'task_id': task_id,
                'progress': data.get('progress'),
                'message': data.get('message'),
                'timestamp': data.get('timestamp')
            }, room=workspace_id)
    
    @socketio.on('agent_task_complete')
    def handle_agent_task_complete(data):
        """Handle agent task completion"""
        task_id = data.get('task_id')
        workspace_id = data.get('workspace_id')
        
        if workspace_id:
            # Emit to all clients in the workspace
            socketio.emit('agent_task_completed', {
                'task_id': task_id,
                'result': data.get('result'),
                'status': 'completed',
                'timestamp': data.get('timestamp')
            }, room=workspace_id)
    
    @socketio.on('console_command')
    def handle_console_command(data):
        """Handle console command execution"""
        command = data.get('command')
        workspace_id = data.get('workspace_id')
        
        if command and workspace_id:
            # In a real implementation, this would execute the command
            # in the workspace sandbox and return the result
            
            # Mock response for now
            result = {
                'command': command,
                'output': f"Mock output for: {command}",
                'exit_code': 0,
                'timestamp': data.get('timestamp')
            }
            
            socketio.emit('console_output', result, room=workspace_id)
    
    @socketio.on('file_change')
    def handle_file_change(data):
        """Handle file system changes in workspace"""
        workspace_id = data.get('workspace_id')
        
        if workspace_id:
            socketio.emit('workspace_file_changed', {
                'file_path': data.get('file_path'),
                'change_type': data.get('change_type'),  # 'created', 'modified', 'deleted'
                'timestamp': data.get('timestamp')
            }, room=workspace_id)

