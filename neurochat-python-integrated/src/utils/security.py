"""
Security utilities for NeuroChat Python Integrated
Implements security measures for API keys, workspace isolation, and safe execution
"""

import os
import re
import hashlib
import secrets
from typing import Dict, Any, Optional, List
from pathlib import Path
import subprocess
import shlex

from src.utils.logger import get_logger

logger = get_logger(__name__)

class SecurityManager:
    """Security manager for handling API keys, workspace isolation, and safe execution"""
    
    def __init__(self, config):
        self.config = config
        self.api_keys = {}  # In production, use encrypted storage
        self.blocked_commands = {
            'rm', 'rmdir', 'del', 'delete', 'format', 'fdisk',
            'mkfs', 'dd', 'shutdown', 'reboot', 'halt', 'poweroff',
            'sudo', 'su', 'passwd', 'chown', 'chmod', 'chgrp',
            'mount', 'umount', 'crontab', 'at', 'batch',
            'nc', 'netcat', 'telnet', 'ssh', 'scp', 'rsync',
            'curl', 'wget', 'lynx', 'w3m'
        }
        self.allowed_file_extensions = {
            '.py', '.js', '.html', '.css', '.json', '.txt', '.md',
            '.yml', '.yaml', '.xml', '.csv', '.log', '.conf', '.cfg'
        }
    
    def validate_api_key(self, api_key: str) -> Dict[str, Any]:
        """Validate and determine the provider of an API key"""
        
        if not api_key or not isinstance(api_key, str):
            return {"valid": False, "error": "Invalid API key format"}
        
        # Remove whitespace
        api_key = api_key.strip()
        
        # Validate format and determine provider
        if api_key.startswith('sk-'):
            if 'ant-' in api_key:
                provider = 'anthropic'
                # Anthropic keys: sk-ant-api03-...
                if len(api_key) < 20:
                    return {"valid": False, "error": "Anthropic API key too short"}
            elif 'or-' in api_key:
                provider = 'openrouter'
                # OpenRouter keys: sk-or-...
                if len(api_key) < 20:
                    return {"valid": False, "error": "OpenRouter API key too short"}
            else:
                provider = 'openai'
                # OpenAI keys: sk-...
                if len(api_key) < 20:
                    return {"valid": False, "error": "OpenAI API key too short"}
        elif len(api_key) == 39 and api_key.replace('-', '').isalnum():
            provider = 'google'
            # Google AI keys: 39 characters, alphanumeric with dashes
        else:
            return {"valid": False, "error": "Unrecognized API key format"}
        
        return {
            "valid": True,
            "provider": provider,
            "key_hash": self._hash_api_key(api_key)
        }
    
    def store_api_key(self, api_key: str, provider: str) -> bool:
        """Store API key securely (in production, use proper encryption)"""
        
        try:
            # In production, encrypt the API key before storage
            key_hash = self._hash_api_key(api_key)
            
            # Store in memory (in production, use encrypted database)
            self.api_keys[provider] = {
                "key": api_key,  # In production, encrypt this
                "hash": key_hash,
                "created_at": "2024-01-01T00:00:00Z"  # Use actual timestamp
            }
            
            logger.info(f"API key stored for provider: {provider}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing API key: {e}")
            return False
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Retrieve API key for a provider"""
        
        key_data = self.api_keys.get(provider)
        if key_data:
            return key_data["key"]
        return None
    
    def _hash_api_key(self, api_key: str) -> str:
        """Create a hash of the API key for identification"""
        return hashlib.sha256(api_key.encode()).hexdigest()[:16]
    
    def validate_workspace_path(self, workspace_id: str, file_path: str) -> Dict[str, Any]:
        """Validate that a file path is within the workspace boundaries"""
        
        try:
            # Resolve workspace directory
            workspace_dir = self.config.workspace_dir / workspace_id
            workspace_dir = workspace_dir.resolve()
            
            # Resolve target path
            if file_path.startswith('/'):
                # Absolute path - make it relative to workspace
                file_path = file_path.lstrip('/')
            
            target_path = (workspace_dir / file_path).resolve()
            
            # Check if target is within workspace
            try:
                target_path.relative_to(workspace_dir)
            except ValueError:
                return {
                    "valid": False,
                    "error": "Path outside workspace boundaries"
                }
            
            # Check file extension
            if target_path.suffix and target_path.suffix not in self.allowed_file_extensions:
                return {
                    "valid": False,
                    "error": f"File extension {target_path.suffix} not allowed"
                }
            
            return {
                "valid": True,
                "workspace_path": str(workspace_dir),
                "target_path": str(target_path),
                "relative_path": str(target_path.relative_to(workspace_dir))
            }
            
        except Exception as e:
            logger.error(f"Error validating workspace path: {e}")
            return {"valid": False, "error": str(e)}
    
    def sanitize_command(self, command: str) -> Dict[str, Any]:
        """Sanitize and validate a command for safe execution"""
        
        if not command or not isinstance(command, str):
            return {"valid": False, "error": "Invalid command"}
        
        # Remove dangerous characters
        command = command.strip()
        
        # Check for dangerous patterns
        dangerous_patterns = [
            r'[;&|`$()]',  # Command injection characters
            r'\.\./',      # Directory traversal
            r'~/',         # Home directory access
            r'/etc/',      # System directory access
            r'/proc/',     # Process directory access
            r'/sys/',      # System directory access
            r'>/dev/',     # Device access
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, command):
                return {
                    "valid": False,
                    "error": f"Command contains dangerous pattern: {pattern}"
                }
        
        # Parse command to check first word
        try:
            parts = shlex.split(command)
            if not parts:
                return {"valid": False, "error": "Empty command"}
            
            base_command = parts[0].lower()
            
            # Check against blocked commands
            if base_command in self.blocked_commands:
                return {
                    "valid": False,
                    "error": f"Command '{base_command}' is not allowed"
                }
            
            # Allow only specific safe commands
            allowed_commands = {
                'ls', 'dir', 'cat', 'head', 'tail', 'grep', 'find',
                'echo', 'pwd', 'whoami', 'date', 'wc', 'sort', 'uniq',
                'python', 'python3', 'pip', 'pip3', 'node', 'npm',
                'git', 'make', 'gcc', 'javac', 'java', 'go', 'rust',
                'mkdir', 'touch', 'cp', 'mv', 'tree'
            }
            
            if base_command not in allowed_commands:
                return {
                    "valid": False,
                    "error": f"Command '{base_command}' is not in allowed list"
                }
            
            return {
                "valid": True,
                "command": command,
                "base_command": base_command,
                "args": parts[1:] if len(parts) > 1 else []
            }
            
        except ValueError as e:
            return {"valid": False, "error": f"Command parsing error: {e}"}
    
    def create_secure_environment(self, workspace_id: str) -> Dict[str, str]:
        """Create a secure environment for command execution"""
        
        workspace_dir = self.config.workspace_dir / workspace_id
        
        # Secure environment variables
        secure_env = {
            'PATH': '/usr/local/bin:/usr/bin:/bin',
            'HOME': str(workspace_dir),
            'USER': 'neurochat',
            'SHELL': '/bin/bash',
            'TERM': 'xterm',
            'LANG': 'en_US.UTF-8',
            'PWD': str(workspace_dir),
            'WORKSPACE_ID': workspace_id,
            'PYTHONPATH': str(workspace_dir),
            'NODE_PATH': str(workspace_dir / 'node_modules'),
        }
        
        # Remove potentially dangerous environment variables
        dangerous_vars = [
            'LD_PRELOAD', 'LD_LIBRARY_PATH', 'PYTHONSTARTUP',
            'BROWSER', 'EDITOR', 'VISUAL', 'PAGER'
        ]
        
        for var in dangerous_vars:
            secure_env.pop(var, None)
        
        return secure_env
    
    def validate_file_content(self, content: str, file_extension: str) -> Dict[str, Any]:
        """Validate file content for security issues"""
        
        if not isinstance(content, str):
            return {"valid": False, "error": "Content must be a string"}
        
        # Check file size (max 1MB)
        if len(content.encode('utf-8')) > 1024 * 1024:
            return {"valid": False, "error": "File content too large (max 1MB)"}
        
        # Check for dangerous patterns in code files
        if file_extension in ['.py', '.js', '.sh', '.bat']:
            dangerous_patterns = [
                r'import\s+os\s*;\s*os\.system',
                r'subprocess\.(call|run|Popen)',
                r'eval\s*\(',
                r'exec\s*\(',
                r'__import__\s*\(',
                r'open\s*\(\s*[\'"][/~]',  # Absolute path file access
                r'requests\.(get|post|put|delete)',  # Network requests
                r'urllib\.(request|urlopen)',
                r'socket\.',
                r'ftplib\.',
                r'smtplib\.',
            ]
            
            for pattern in dangerous_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    return {
                        "valid": False,
                        "error": f"Content contains potentially dangerous pattern: {pattern}"
                    }
        
        return {"valid": True}
    
    def get_resource_limits(self) -> Dict[str, Any]:
        """Get resource limits for safe execution"""
        
        return {
            "max_execution_time": 30,  # seconds
            "max_memory": 512 * 1024 * 1024,  # 512MB
            "max_file_size": 10 * 1024 * 1024,  # 10MB
            "max_processes": 10,
            "max_open_files": 100,
        }
    
    def audit_log(self, action: str, details: Dict[str, Any], user_id: str = "anonymous"):
        """Log security-relevant actions"""
        
        log_entry = {
            "timestamp": "2024-01-01T00:00:00Z",  # Use actual timestamp
            "user_id": user_id,
            "action": action,
            "details": details,
            "ip_address": "127.0.0.1",  # Get from request in production
        }
        
        logger.info(f"Security audit: {log_entry}")
    
    def generate_session_token(self) -> str:
        """Generate a secure session token"""
        return secrets.token_urlsafe(32)
    
    def validate_session_token(self, token: str) -> bool:
        """Validate a session token"""
        # In production, check against stored sessions
        return isinstance(token, str) and len(token) >= 32

