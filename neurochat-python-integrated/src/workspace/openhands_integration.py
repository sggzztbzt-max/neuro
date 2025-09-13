"""
OpenHands integration for NeuroChat Python Integrated
Implements workspace management and agent execution environment
"""

import os
import uuid
import subprocess
import docker
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)

class OpenHandsIntegration:
    """OpenHands integration for workspace management"""
    
    def __init__(self, config):
        self.config = config
        self.workspaces = {}
        self.docker_client = None
        
        # Initialize Docker client
        try:
            self.docker_client = docker.from_env()
            logger.info("Docker client initialized successfully")
        except Exception as e:
            logger.warning(f"Docker not available: {e}")
    
    def create_workspace(
        self,
        name: Optional[str] = None,
        model: str = "gpt-4",
        use_docker: bool = True
    ) -> Dict[str, Any]:
        """Create a new workspace for agent operations"""
        
        try:
            workspace_id = str(uuid.uuid4())
            workspace_name = name or f"workspace_{workspace_id[:8]}"
            
            # Create workspace directory
            workspace_dir = self.config.workspace_dir / workspace_id
            workspace_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize workspace structure
            (workspace_dir / "code").mkdir(exist_ok=True)
            (workspace_dir / "data").mkdir(exist_ok=True)
            (workspace_dir / "output").mkdir(exist_ok=True)
            (workspace_dir / "logs").mkdir(exist_ok=True)
            
            # Create workspace configuration
            workspace_config = {
                "id": workspace_id,
                "name": workspace_name,
                "path": str(workspace_dir),
                "model": model,
                "use_docker": use_docker and self.docker_client is not None,
                "created_at": datetime.utcnow().isoformat(),
                "status": "active",
                "container_id": None,
                "processes": [],
                "files": [],
                "environment": {}
            }
            
            # Start Docker container if requested and available
            if use_docker and self.docker_client:
                container_result = self._start_container(workspace_id, workspace_dir)
                if container_result["success"]:
                    workspace_config["container_id"] = container_result["container_id"]
                    workspace_config["status"] = "running"
                else:
                    logger.warning(f"Failed to start container: {container_result['error']}")
            
            # Store workspace
            self.workspaces[workspace_id] = workspace_config
            
            logger.info(f"Created workspace: {workspace_name} ({workspace_id})")
            
            return {
                "success": True,
                "workspace_id": workspace_id,
                "name": workspace_name,
                "path": str(workspace_dir),
                "status": workspace_config["status"],
                "use_docker": workspace_config["use_docker"]
            }
            
        except Exception as e:
            logger.error(f"Error creating workspace: {e}")
            return {"error": str(e)}
    
    def _start_container(self, workspace_id: str, workspace_dir: Path) -> Dict[str, Any]:
        """Start Docker container for workspace"""
        
        try:
            if not self.docker_client:
                return {"error": "Docker not available"}
            
            # Container configuration
            container_config = {
                "image": self.config.OPENHANDS_DOCKER_IMAGE,
                "name": f"neurochat_workspace_{workspace_id}",
                "volumes": {
                    str(workspace_dir): {"bind": "/workspace", "mode": "rw"}
                },
                "working_dir": "/workspace",
                "environment": {
                    "WORKSPACE_ID": workspace_id,
                    "PYTHONPATH": "/workspace",
                },
                "detach": True,
                "remove": True,  # Auto-remove when stopped
                "network_mode": "bridge",
            }
            
            # Start container
            container = self.docker_client.containers.run(**container_config)
            
            logger.info(f"Started container for workspace {workspace_id}: {container.id}")
            
            return {
                "success": True,
                "container_id": container.id,
                "container_name": container.name
            }
            
        except Exception as e:
            logger.error(f"Error starting container: {e}")
            return {"error": str(e)}
    
    def execute_command(
        self,
        workspace_id: str,
        command: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """Execute a command in the workspace"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            timeout = timeout or self.config.OPENHANDS_SANDBOX_TIMEOUT
            
            # Execute in Docker container if available
            if workspace["container_id"] and self.docker_client:
                return self._execute_in_container(workspace, command, timeout)
            else:
                return self._execute_locally(workspace, command, timeout)
            
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            return {"error": str(e)}
    
    def _execute_in_container(
        self,
        workspace: Dict[str, Any],
        command: str,
        timeout: int
    ) -> Dict[str, Any]:
        """Execute command in Docker container"""
        
        try:
            container = self.docker_client.containers.get(workspace["container_id"])
            
            # Execute command
            result = container.exec_run(
                command,
                workdir="/workspace",
                timeout=timeout,
                demux=True
            )
            
            # Parse output
            stdout = result.output[0].decode() if result.output[0] else ""
            stderr = result.output[1].decode() if result.output[1] else ""
            
            execution_result = {
                "command": command,
                "exit_code": result.exit_code,
                "stdout": stdout,
                "stderr": stderr,
                "output": stdout + stderr,
                "timestamp": datetime.utcnow().isoformat(),
                "execution_method": "docker"
            }
            
            # Log execution
            workspace["processes"].append(execution_result)
            
            logger.info(f"Executed in container {workspace['container_id']}: {command}")
            
            return execution_result
            
        except Exception as e:
            logger.error(f"Error executing in container: {e}")
            return {"error": str(e)}
    
    def _execute_locally(
        self,
        workspace: Dict[str, Any],
        command: str,
        timeout: int
    ) -> Dict[str, Any]:
        """Execute command locally in workspace directory"""
        
        try:
            # Execute command
            result = subprocess.run(
                command,
                shell=True,
                cwd=workspace["path"],
                timeout=timeout,
                capture_output=True,
                text=True
            )
            
            execution_result = {
                "command": command,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "output": result.stdout + result.stderr,
                "timestamp": datetime.utcnow().isoformat(),
                "execution_method": "local"
            }
            
            # Log execution
            workspace["processes"].append(execution_result)
            
            logger.info(f"Executed locally in {workspace['path']}: {command}")
            
            return execution_result
            
        except subprocess.TimeoutExpired:
            return {"error": f"Command timed out after {timeout} seconds"}
        except Exception as e:
            logger.error(f"Error executing locally: {e}")
            return {"error": str(e)}
    
    def write_file(
        self,
        workspace_id: str,
        file_path: str,
        content: str
    ) -> Dict[str, Any]:
        """Write content to a file in the workspace"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            # Resolve file path
            workspace_dir = Path(workspace["path"])
            full_path = workspace_dir / file_path
            
            # Ensure directory exists
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            full_path.write_text(content, encoding="utf-8")
            
            # Update file list
            self._update_file_list(workspace_id)
            
            logger.info(f"Wrote file in workspace {workspace_id}: {file_path}")
            
            return {
                "success": True,
                "file_path": file_path,
                "size": len(content),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error writing file: {e}")
            return {"error": str(e)}
    
    def read_file(
        self,
        workspace_id: str,
        file_path: str
    ) -> Dict[str, Any]:
        """Read content from a file in the workspace"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            # Resolve file path
            workspace_dir = Path(workspace["path"])
            full_path = workspace_dir / file_path
            
            if not full_path.exists():
                return {"error": "File not found"}
            
            # Read file
            content = full_path.read_text(encoding="utf-8")
            
            return {
                "success": True,
                "file_path": file_path,
                "content": content,
                "size": len(content),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error reading file: {e}")
            return {"error": str(e)}
    
    def list_files(self, workspace_id: str) -> Dict[str, Any]:
        """List files in the workspace"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            self._update_file_list(workspace_id)
            
            return {
                "success": True,
                "files": workspace["files"],
                "workspace_id": workspace_id
            }
            
        except Exception as e:
            logger.error(f"Error listing files: {e}")
            return {"error": str(e)}
    
    def _update_file_list(self, workspace_id: str):
        """Update the file list for a workspace"""
        
        workspace = self.workspaces.get(workspace_id)
        if not workspace:
            return
        
        workspace_dir = Path(workspace["path"])
        files = []
        
        for file_path in workspace_dir.rglob("*"):
            if file_path.is_file():
                try:
                    stat = file_path.stat()
                    files.append({
                        "path": str(file_path.relative_to(workspace_dir)),
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "type": "file"
                    })
                except Exception:
                    continue
        
        workspace["files"] = files
    
    def get_workspace_status(self, workspace_id: str) -> Dict[str, Any]:
        """Get workspace status and information"""
        
        workspace = self.workspaces.get(workspace_id)
        if not workspace:
            return {"error": "Workspace not found"}
        
        # Update file list
        self._update_file_list(workspace_id)
        
        # Check container status if using Docker
        if workspace["container_id"] and self.docker_client:
            try:
                container = self.docker_client.containers.get(workspace["container_id"])
                workspace["status"] = container.status
            except Exception:
                workspace["status"] = "stopped"
                workspace["container_id"] = None
        
        return workspace
    
    def stop_workspace(self, workspace_id: str) -> Dict[str, Any]:
        """Stop a workspace and clean up resources"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            # Stop container if running
            if workspace["container_id"] and self.docker_client:
                try:
                    container = self.docker_client.containers.get(workspace["container_id"])
                    container.stop()
                    logger.info(f"Stopped container for workspace {workspace_id}")
                except Exception as e:
                    logger.warning(f"Error stopping container: {e}")
            
            # Update status
            workspace["status"] = "stopped"
            workspace["container_id"] = None
            
            return {
                "success": True,
                "workspace_id": workspace_id,
                "status": "stopped"
            }
            
        except Exception as e:
            logger.error(f"Error stopping workspace: {e}")
            return {"error": str(e)}
    
    def delete_workspace(self, workspace_id: str) -> Dict[str, Any]:
        """Delete a workspace and all its data"""
        
        try:
            workspace = self.workspaces.get(workspace_id)
            if not workspace:
                return {"error": "Workspace not found"}
            
            # Stop workspace first
            self.stop_workspace(workspace_id)
            
            # Remove workspace directory
            workspace_dir = Path(workspace["path"])
            if workspace_dir.exists():
                import shutil
                shutil.rmtree(workspace_dir)
            
            # Remove from memory
            del self.workspaces[workspace_id]
            
            logger.info(f"Deleted workspace: {workspace_id}")
            
            return {
                "success": True,
                "workspace_id": workspace_id,
                "status": "deleted"
            }
            
        except Exception as e:
            logger.error(f"Error deleting workspace: {e}")
            return {"error": str(e)}
    
    def list_workspaces(self) -> List[Dict[str, Any]]:
        """List all workspaces"""
        
        workspaces = []
        for workspace_id, workspace in self.workspaces.items():
            workspaces.append({
                "workspace_id": workspace_id,
                "name": workspace["name"],
                "status": workspace["status"],
                "created_at": workspace["created_at"],
                "files": len(workspace["files"]),
                "processes": len(workspace["processes"]),
                "use_docker": workspace["use_docker"]
            })
        
        return workspaces

