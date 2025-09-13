"""
Unit tests for Agent Mode functionality
"""

import pytest
import json
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch

from src.modes.agent_mode import AgentMode
from src.core.config import Config

class TestAgentMode:
    """Test cases for AgentMode class"""
    
    @pytest.fixture
    def temp_workspace_dir(self):
        """Create a temporary workspace directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def config(self, temp_workspace_dir):
        """Create a test configuration with temporary workspace"""
        config = Config()
        config.OPENHANDS_WORKSPACE_DIR = str(temp_workspace_dir)
        return config
    
    @pytest.fixture
    def agent_mode(self, config):
        """Create an AgentMode instance for testing"""
        return AgentMode(config)
    
    def test_agent_mode_initialization(self, agent_mode):
        """Test AgentMode initialization"""
        assert agent_mode is not None
        assert agent_mode.workspaces == {}
        assert agent_mode.active_tasks == {}
    
    def test_create_workspace(self, agent_mode):
        """Test workspace creation"""
        workspace = agent_mode.create_workspace()
        
        assert workspace["id"] is not None
        assert workspace["path"] is not None
        assert workspace["status"] == "active"
        assert "created_at" in workspace
        
        # Check workspace exists in memory
        workspace_id = workspace["id"]
        assert workspace_id in agent_mode.workspaces
        
        # Check workspace directory was created
        workspace_path = Path(workspace["path"])
        assert workspace_path.exists()
        assert workspace_path.is_dir()
    
    def test_get_workspace_status(self, agent_mode):
        """Test getting workspace status"""
        # Create workspace
        workspace = agent_mode.create_workspace()
        workspace_id = workspace["id"]
        
        # Get status
        status = agent_mode.get_workspace_status(workspace_id)
        
        assert status["id"] == workspace_id
        assert status["status"] == "active"
        assert "files" in status
        assert isinstance(status["files"], list)
    
    def test_get_workspace_status_nonexistent(self, agent_mode):
        """Test getting status of non-existent workspace"""
        status = agent_mode.get_workspace_status("nonexistent-id")
        assert "error" in status
        assert status["error"] == "Workspace not found"
    
    def test_process_task_new_workspace(self, agent_mode):
        """Test processing a task with automatic workspace creation"""
        task = "Create a simple Python script"
        models = ["gpt-4", "gpt-3.5-turbo"]
        
        result = agent_mode.process_task(task=task, models=models)
        
        assert result["success"] is True
        assert "task_id" in result
        assert "workspace_id" in result
        assert result["status"] == "completed"
        assert "result" in result
        
        # Check task was stored
        task_id = result["task_id"]
        assert task_id in agent_mode.active_tasks
        
        task_data = agent_mode.active_tasks[task_id]
        assert task_data["task"] == task
        assert task_data["models"] == models
        assert task_data["status"] == "completed"
    
    def test_process_task_existing_workspace(self, agent_mode):
        """Test processing a task with existing workspace"""
        # Create workspace first
        workspace = agent_mode.create_workspace()
        workspace_id = workspace["id"]
        
        task = "Analyze data"
        models = ["gpt-4"]
        
        result = agent_mode.process_task(
            task=task,
            models=models,
            workspace_id=workspace_id
        )
        
        assert result["success"] is True
        assert result["workspace_id"] == workspace_id
    
    def test_process_task_invalid_workspace(self, agent_mode):
        """Test processing a task with invalid workspace ID"""
        result = agent_mode.process_task(
            task="Test task",
            models=["gpt-4"],
            workspace_id="invalid-id"
        )
        
        assert "error" in result
        assert result["error"] == "Workspace not found"
    
    def test_process_task_empty_models(self, agent_mode):
        """Test processing a task with no models"""
        result = agent_mode.process_task(task="Test task", models=[])
        
        # Should still work, just with empty models list
        assert result["success"] is True
    
    def test_multi_agent_workflow_single_model(self, agent_mode):
        """Test multi-agent workflow with single model"""
        task_data = {
            "id": "test-task",
            "task": "Create a web page",
            "models": ["gpt-4"],
            "workspace_id": "test-workspace",
            "status": "started",
            "steps": []
        }
        
        result = agent_mode._run_multi_agent_workflow(task_data)
        
        assert "task_id" in result
        assert "steps" in result
        assert "final_output" in result
        assert "agents_used" in result
        assert "models_used" in result
        
        # Should have at least one step (planning)
        assert len(result["steps"]) >= 1
        assert result["steps"][0]["agent"] == "Planner"
    
    def test_multi_agent_workflow_multiple_models(self, agent_mode):
        """Test multi-agent workflow with multiple models"""
        task_data = {
            "id": "test-task",
            "task": "Build an application",
            "models": ["gpt-4", "gpt-3.5-turbo", "claude-3-opus"],
            "workspace_id": "test-workspace",
            "status": "started",
            "steps": []
        }
        
        result = agent_mode._run_multi_agent_workflow(task_data)
        
        # Should have multiple steps for multiple models
        assert len(result["steps"]) >= 2
        assert result["agents_used"] >= 2
        
        # Check different agent types
        agent_types = [step["agent"] for step in result["steps"]]
        assert "Planner" in agent_types
        assert "Executor" in agent_types
    
    def test_execute_command(self, agent_mode):
        """Test command execution in workspace"""
        # Create workspace
        workspace = agent_mode.create_workspace()
        workspace_id = workspace["id"]
        
        # Execute command
        result = agent_mode.execute_command(workspace_id, "echo 'Hello World'")
        
        assert "command" in result
        assert "output" in result
        assert "exit_code" in result
        assert "timestamp" in result
        assert result["command"] == "echo 'Hello World'"
    
    def test_execute_command_invalid_workspace(self, agent_mode):
        """Test command execution with invalid workspace"""
        result = agent_mode.execute_command("invalid-id", "echo test")
        
        assert "error" in result
        assert result["error"] == "Workspace not found"
    
    def test_get_task_status(self, agent_mode):
        """Test getting task status"""
        # Create a task
        result = agent_mode.process_task(task="Test task", models=["gpt-4"])
        task_id = result["task_id"]
        
        # Get task status
        status = agent_mode.get_task_status(task_id)
        
        assert status["id"] == task_id
        assert status["task"] == "Test task"
        assert status["status"] == "completed"
        assert "steps" in status
    
    def test_get_task_status_nonexistent(self, agent_mode):
        """Test getting status of non-existent task"""
        status = agent_mode.get_task_status("nonexistent-id")
        assert "error" in status
        assert status["error"] == "Task not found"
    
    def test_list_workspaces(self, agent_mode):
        """Test listing workspaces"""
        # Initially empty
        workspaces = agent_mode.list_workspaces()
        assert len(workspaces) == 0
        
        # Create some workspaces
        agent_mode.create_workspace()
        agent_mode.create_workspace()
        
        workspaces = agent_mode.list_workspaces()
        assert len(workspaces) == 2
        
        for workspace in workspaces:
            assert "id" in workspace
            assert "path" in workspace
            assert "status" in workspace
            assert "created_at" in workspace
    
    def test_delete_workspace(self, agent_mode):
        """Test deleting a workspace"""
        # Create workspace
        workspace = agent_mode.create_workspace()
        workspace_id = workspace["id"]
        workspace_path = Path(workspace["path"])
        
        # Verify it exists
        assert workspace_id in agent_mode.workspaces
        assert workspace_path.exists()
        
        # Delete it
        deleted = agent_mode.delete_workspace(workspace_id)
        assert deleted is True
        assert workspace_id not in agent_mode.workspaces
        assert not workspace_path.exists()
    
    def test_delete_nonexistent_workspace(self, agent_mode):
        """Test deleting a non-existent workspace"""
        deleted = agent_mode.delete_workspace("nonexistent-id")
        assert deleted is False
    
    @patch('src.modes.agent_mode.datetime')
    def test_task_timestamps(self, mock_datetime, agent_mode):
        """Test that tasks have proper timestamps"""
        mock_datetime.utcnow.return_value.isoformat.return_value = "2024-01-01T12:00:00Z"
        
        result = agent_mode.process_task(task="Test", models=["gpt-4"])
        task_id = result["task_id"]
        task_data = agent_mode.active_tasks[task_id]
        
        assert task_data["created_at"] == "2024-01-01T12:00:00Z"
        assert task_data["completed_at"] == "2024-01-01T12:00:00Z"
    
    def test_workspace_file_tracking(self, agent_mode, temp_workspace_dir):
        """Test that workspace tracks files correctly"""
        # Create workspace
        workspace = agent_mode.create_workspace()
        workspace_id = workspace["id"]
        workspace_path = Path(workspace["path"])
        
        # Create some test files
        (workspace_path / "test.txt").write_text("Hello World")
        (workspace_path / "subdir").mkdir()
        (workspace_path / "subdir" / "nested.py").write_text("print('Hello')")
        
        # Get workspace status (should update file list)
        status = agent_mode.get_workspace_status(workspace_id)
        
        assert len(status["files"]) >= 2
        file_paths = [f["path"] for f in status["files"]]
        assert "test.txt" in file_paths
        assert "subdir/nested.py" in file_paths
    
    def test_agent_workflow_step_structure(self, agent_mode):
        """Test that agent workflow steps have correct structure"""
        task_data = {
            "id": "test-task",
            "task": "Test task",
            "models": ["gpt-4"],
            "workspace_id": "test-workspace",
            "status": "started",
            "steps": []
        }
        
        result = agent_mode._run_multi_agent_workflow(task_data)
        
        for step in result["steps"]:
            assert "agent" in step
            assert "model" in step
            assert "action" in step
            assert "input" in step
            assert "output" in step
            assert "timestamp" in step

