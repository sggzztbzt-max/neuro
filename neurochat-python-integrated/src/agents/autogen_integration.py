"""
AutoGen integration for NeuroChat Python Integrated
Implements multi-agent workflows using Microsoft AutoGen
"""

import os
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
    from autogen.agentchat.contrib.capabilities.teachability import Teachability
    AUTOGEN_AVAILABLE = True
except ImportError:
    AUTOGEN_AVAILABLE = False

from src.utils.logger import get_logger

logger = get_logger(__name__)

class AutoGenIntegration:
    """AutoGen integration for multi-agent workflows"""
    
    def __init__(self, config):
        self.config = config
        self.agents = {}
        self.group_chats = {}
        
        if not AUTOGEN_AVAILABLE:
            logger.warning("AutoGen not available. Install with: pip install autogen-agentchat")
    
    def create_agent(
        self,
        name: str,
        role: str,
        model: str,
        system_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new AutoGen agent"""
        
        if not AUTOGEN_AVAILABLE:
            return {"error": "AutoGen not available"}
        
        try:
            # Get API key for the model's provider
            provider = self._get_provider_from_model(model)
            api_key = self.config.get_api_key(provider)
            
            if not api_key:
                return {"error": f"No API key configured for {provider}"}
            
            # Configure LLM
            llm_config = {
                "model": model,
                "api_key": api_key,
                "temperature": 0.7,
                "timeout": self.config.AUTOGEN_TIMEOUT,
                "cache_seed": self.config.AUTOGEN_CACHE_SEED,
            }
            
            # Set API base for different providers
            if provider == "openai":
                llm_config["api_base"] = "https://api.openai.com/v1"
            elif provider == "anthropic":
                llm_config["api_base"] = "https://api.anthropic.com"
            elif provider == "google":
                llm_config["api_base"] = "https://generativelanguage.googleapis.com/v1beta"
            
            # Default system message based on role
            if not system_message:
                system_message = self._get_default_system_message(role)
            
            # Create agent based on role
            if role.lower() == "user_proxy":
                agent = UserProxyAgent(
                    name=name,
                    system_message=system_message,
                    code_execution_config={
                        "work_dir": str(self.config.workspace_dir),
                        "use_docker": False,  # Set to True in production
                    },
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=self.config.AUTOGEN_MAX_ROUND,
                )
            else:
                agent = AssistantAgent(
                    name=name,
                    system_message=system_message,
                    llm_config=llm_config,
                    max_consecutive_auto_reply=self.config.AUTOGEN_MAX_ROUND,
                )
            
            # Store agent
            agent_id = f"{name}_{role}_{model}"
            self.agents[agent_id] = {
                "agent": agent,
                "name": name,
                "role": role,
                "model": model,
                "created_at": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Created AutoGen agent: {name} ({role}) with {model}")
            
            return {
                "success": True,
                "agent_id": agent_id,
                "name": name,
                "role": role,
                "model": model
            }
            
        except Exception as e:
            logger.error(f"Error creating AutoGen agent: {e}")
            return {"error": str(e)}
    
    def create_group_chat(
        self,
        name: str,
        agent_ids: List[str],
        max_round: Optional[int] = None
    ) -> Dict[str, Any]:
        """Create a group chat with multiple agents"""
        
        if not AUTOGEN_AVAILABLE:
            return {"error": "AutoGen not available"}
        
        try:
            # Get agents
            agents = []
            for agent_id in agent_ids:
                if agent_id in self.agents:
                    agents.append(self.agents[agent_id]["agent"])
                else:
                    return {"error": f"Agent not found: {agent_id}"}
            
            if len(agents) < 2:
                return {"error": "At least 2 agents required for group chat"}
            
            # Create group chat
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=max_round or self.config.AUTOGEN_MAX_ROUND,
                speaker_selection_method="auto",
            )
            
            # Create group chat manager
            manager_llm_config = {
                "model": "gpt-3.5-turbo",  # Default model for manager
                "api_key": self.config.get_api_key("openai"),
                "temperature": 0.3,
            }
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=manager_llm_config,
                system_message="You are a group chat manager. Coordinate the conversation between agents to solve the given task efficiently."
            )
            
            # Store group chat
            group_chat_id = f"group_{name}_{len(self.group_chats)}"
            self.group_chats[group_chat_id] = {
                "group_chat": group_chat,
                "manager": manager,
                "name": name,
                "agent_ids": agent_ids,
                "created_at": datetime.utcnow().isoformat(),
                "messages": []
            }
            
            logger.info(f"Created group chat: {name} with {len(agents)} agents")
            
            return {
                "success": True,
                "group_chat_id": group_chat_id,
                "name": name,
                "agents": len(agents)
            }
            
        except Exception as e:
            logger.error(f"Error creating group chat: {e}")
            return {"error": str(e)}
    
    def run_group_chat(
        self,
        group_chat_id: str,
        initial_message: str,
        max_round: Optional[int] = None
    ) -> Dict[str, Any]:
        """Run a group chat conversation"""
        
        if not AUTOGEN_AVAILABLE:
            return {"error": "AutoGen not available"}
        
        try:
            if group_chat_id not in self.group_chats:
                return {"error": "Group chat not found"}
            
            group_chat_data = self.group_chats[group_chat_id]
            group_chat = group_chat_data["group_chat"]
            manager = group_chat_data["manager"]
            
            # Start the conversation
            user_proxy = group_chat.agents[0]  # Assume first agent is user proxy
            
            # Initiate chat
            chat_result = user_proxy.initiate_chat(
                manager,
                message=initial_message,
                max_turns=max_round or self.config.AUTOGEN_MAX_ROUND
            )
            
            # Extract messages
            messages = []
            for message in group_chat.messages:
                messages.append({
                    "role": message.get("role", "unknown"),
                    "name": message.get("name", "unknown"),
                    "content": message.get("content", ""),
                    "timestamp": datetime.utcnow().isoformat()
                })
            
            # Store messages
            group_chat_data["messages"].extend(messages)
            
            return {
                "success": True,
                "group_chat_id": group_chat_id,
                "messages": messages,
                "summary": chat_result.summary if hasattr(chat_result, 'summary') else "Conversation completed",
                "cost": chat_result.cost if hasattr(chat_result, 'cost') else None
            }
            
        except Exception as e:
            logger.error(f"Error running group chat: {e}")
            return {"error": str(e)}
    
    def _get_provider_from_model(self, model: str) -> str:
        """Determine provider from model name"""
        
        if model.startswith("gpt-"):
            return "openai"
        elif model.startswith("claude-"):
            return "anthropic"
        elif model.startswith("gemini-"):
            return "google"
        elif "openrouter" in model:
            return "openrouter"
        else:
            return "openai"  # Default
    
    def _get_default_system_message(self, role: str) -> str:
        """Get default system message for a role"""
        
        messages = {
            "planner": "You are a planning agent. Your role is to analyze tasks, break them down into steps, and create execution plans. Be thorough and consider edge cases.",
            "executor": "You are an execution agent. Your role is to implement plans, write code, and perform tasks. Focus on practical implementation and provide working solutions.",
            "reviewer": "You are a review agent. Your role is to review work, check for errors, suggest improvements, and ensure quality. Be critical but constructive.",
            "researcher": "You are a research agent. Your role is to gather information, analyze data, and provide insights. Be thorough and cite sources when possible.",
            "user_proxy": "You are a user proxy agent. You represent the user and can execute code, run commands, and interact with the environment.",
        }
        
        return messages.get(role.lower(), "You are a helpful AI assistant.")
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all created agents"""
        
        agents = []
        for agent_id, agent_data in self.agents.items():
            agents.append({
                "agent_id": agent_id,
                "name": agent_data["name"],
                "role": agent_data["role"],
                "model": agent_data["model"],
                "created_at": agent_data["created_at"]
            })
        
        return agents
    
    def list_group_chats(self) -> List[Dict[str, Any]]:
        """List all group chats"""
        
        chats = []
        for chat_id, chat_data in self.group_chats.items():
            chats.append({
                "group_chat_id": chat_id,
                "name": chat_data["name"],
                "agents": len(chat_data["agent_ids"]),
                "messages": len(chat_data["messages"]),
                "created_at": chat_data["created_at"]
            })
        
        return chats
    
    def delete_agent(self, agent_id: str) -> bool:
        """Delete an agent"""
        
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Deleted agent: {agent_id}")
            return True
        
        return False
    
    def delete_group_chat(self, group_chat_id: str) -> bool:
        """Delete a group chat"""
        
        if group_chat_id in self.group_chats:
            del self.group_chats[group_chat_id]
            logger.info(f"Deleted group chat: {group_chat_id}")
            return True
        
        return False

