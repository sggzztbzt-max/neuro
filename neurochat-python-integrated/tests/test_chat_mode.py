"""
Unit tests for Chat Mode functionality
"""

import pytest
import json
from unittest.mock import Mock, patch

from src.modes.chat_mode import ChatMode
from src.core.config import Config

class TestChatMode:
    """Test cases for ChatMode class"""
    
    @pytest.fixture
    def config(self):
        """Create a test configuration"""
        return Config()
    
    @pytest.fixture
    def chat_mode(self, config):
        """Create a ChatMode instance for testing"""
        return ChatMode(config)
    
    def test_chat_mode_initialization(self, chat_mode):
        """Test ChatMode initialization"""
        assert chat_mode is not None
        assert chat_mode.conversations == {}
    
    def test_process_message_new_conversation(self, chat_mode):
        """Test processing a message in a new conversation"""
        message = "Hello, how are you?"
        model = "gpt-3.5-turbo"
        
        result = chat_mode.process_message(message=message, model=model)
        
        assert result["success"] is True
        assert "conversation_id" in result
        assert "response" in result
        assert result["model"] == model
        
        # Check conversation was created
        conversation_id = result["conversation_id"]
        assert conversation_id in chat_mode.conversations
        
        conversation = chat_mode.conversations[conversation_id]
        assert len(conversation["messages"]) == 2  # User + AI message
        assert conversation["messages"][0]["role"] == "user"
        assert conversation["messages"][0]["content"] == message
        assert conversation["messages"][1]["role"] == "assistant"
    
    def test_process_message_existing_conversation(self, chat_mode):
        """Test processing a message in an existing conversation"""
        # Create initial conversation
        first_message = "Hello"
        result1 = chat_mode.process_message(message=first_message, model="gpt-3.5-turbo")
        conversation_id = result1["conversation_id"]
        
        # Add second message
        second_message = "How are you?"
        result2 = chat_mode.process_message(
            message=second_message,
            model="gpt-3.5-turbo",
            conversation_id=conversation_id
        )
        
        assert result2["success"] is True
        assert result2["conversation_id"] == conversation_id
        
        # Check conversation has 4 messages (2 user + 2 AI)
        conversation = chat_mode.conversations[conversation_id]
        assert len(conversation["messages"]) == 4
    
    def test_process_message_empty_message(self, chat_mode):
        """Test processing an empty message"""
        result = chat_mode.process_message(message="", model="gpt-3.5-turbo")
        
        # Should still work but with empty content
        assert result["success"] is True
        assert "conversation_id" in result
    
    def test_process_message_invalid_conversation_id(self, chat_mode):
        """Test processing a message with invalid conversation ID"""
        result = chat_mode.process_message(
            message="Hello",
            model="gpt-3.5-turbo",
            conversation_id="invalid-id"
        )
        
        assert "error" in result
        assert result["error"] == "Conversation not found"
    
    def test_get_conversation(self, chat_mode):
        """Test getting a conversation by ID"""
        # Create a conversation
        result = chat_mode.process_message(message="Test", model="gpt-3.5-turbo")
        conversation_id = result["conversation_id"]
        
        # Get the conversation
        conversation = chat_mode.get_conversation(conversation_id)
        
        assert conversation is not None
        assert conversation["id"] == conversation_id
        assert len(conversation["messages"]) == 2
    
    def test_get_nonexistent_conversation(self, chat_mode):
        """Test getting a non-existent conversation"""
        conversation = chat_mode.get_conversation("nonexistent-id")
        assert conversation is None
    
    def test_list_conversations(self, chat_mode):
        """Test listing all conversations"""
        # Initially empty
        conversations = chat_mode.list_conversations()
        assert len(conversations) == 0
        
        # Create some conversations
        chat_mode.process_message(message="Test 1", model="gpt-3.5-turbo")
        chat_mode.process_message(message="Test 2", model="gpt-4")
        
        conversations = chat_mode.list_conversations()
        assert len(conversations) == 2
    
    def test_delete_conversation(self, chat_mode):
        """Test deleting a conversation"""
        # Create a conversation
        result = chat_mode.process_message(message="Test", model="gpt-3.5-turbo")
        conversation_id = result["conversation_id"]
        
        # Verify it exists
        assert conversation_id in chat_mode.conversations
        
        # Delete it
        deleted = chat_mode.delete_conversation(conversation_id)
        assert deleted is True
        assert conversation_id not in chat_mode.conversations
    
    def test_delete_nonexistent_conversation(self, chat_mode):
        """Test deleting a non-existent conversation"""
        deleted = chat_mode.delete_conversation("nonexistent-id")
        assert deleted is False
    
    def test_generate_response_hello(self, chat_mode):
        """Test response generation for hello message"""
        messages = [{"role": "user", "content": "hello"}]
        response = chat_mode._generate_response(messages, "gpt-3.5-turbo")
        
        assert "Hello" in response
        assert "NeuroChat" in response
    
    def test_generate_response_capabilities(self, chat_mode):
        """Test response generation for capabilities question"""
        messages = [{"role": "user", "content": "what can you do"}]
        response = chat_mode._generate_response(messages, "gpt-3.5-turbo")
        
        assert "help" in response.lower()
        assert "agent mode" in response.lower()
    
    def test_generate_response_generic(self, chat_mode):
        """Test response generation for generic message"""
        messages = [{"role": "user", "content": "Tell me about quantum physics"}]
        response = chat_mode._generate_response(messages, "gpt-3.5-turbo")
        
        assert "quantum physics" in response.lower()
        assert "mock response" in response.lower()
    
    @patch('src.modes.chat_mode.datetime')
    def test_message_timestamps(self, mock_datetime, chat_mode):
        """Test that messages have proper timestamps"""
        mock_datetime.utcnow.return_value.isoformat.return_value = "2024-01-01T12:00:00Z"
        
        result = chat_mode.process_message(message="Test", model="gpt-3.5-turbo")
        conversation_id = result["conversation_id"]
        conversation = chat_mode.conversations[conversation_id]
        
        for message in conversation["messages"]:
            assert message["timestamp"] == "2024-01-01T12:00:00Z"
    
    def test_conversation_model_tracking(self, chat_mode):
        """Test that conversations track the model used"""
        model = "gpt-4"
        result = chat_mode.process_message(message="Test", model=model)
        conversation_id = result["conversation_id"]
        conversation = chat_mode.conversations[conversation_id]
        
        assert conversation["model"] == model

