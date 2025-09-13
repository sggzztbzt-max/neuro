"""
Configuration management for NeuroChat Python Integrated
"""

import os
from pathlib import Path
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field

class Config(BaseSettings):
    """Application configuration"""
    
    # Application settings
    APP_NAME: str = "NeuroChat Python Integrated"
    VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    PORT: int = Field(default=8080, env="PORT")
    HOST: str = Field(default="0.0.0.0", env="HOST")
    
    # API Keys (will be managed through UI)
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    GOOGLE_API_KEY: Optional[str] = Field(default=None, env="GOOGLE_API_KEY")
    OPENROUTER_API_KEY: Optional[str] = Field(default=None, env="OPENROUTER_API_KEY")
    
    # AutoGen settings
    AUTOGEN_CACHE_SEED: int = Field(default=42, env="AUTOGEN_CACHE_SEED")
    AUTOGEN_MAX_ROUND: int = Field(default=10, env="AUTOGEN_MAX_ROUND")
    AUTOGEN_TIMEOUT: int = Field(default=300, env="AUTOGEN_TIMEOUT")
    
    # OpenHands settings
    OPENHANDS_WORKSPACE_DIR: str = Field(default="~/.neurochat/workspace", env="OPENHANDS_WORKSPACE_DIR")
    OPENHANDS_DOCKER_IMAGE: str = Field(default="ghcr.io/all-hands-ai/openhands:main", env="OPENHANDS_DOCKER_IMAGE")
    OPENHANDS_SANDBOX_TIMEOUT: int = Field(default=300, env="OPENHANDS_SANDBOX_TIMEOUT")
    
    # Security settings
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", env="SECRET_KEY")
    CORS_ORIGINS: List[str] = Field(default=["*"], env="CORS_ORIGINS")
    
    # File upload settings
    MAX_CONTENT_LENGTH: int = Field(default=16 * 1024 * 1024, env="MAX_CONTENT_LENGTH")  # 16MB
    UPLOAD_FOLDER: str = Field(default="uploads", env="UPLOAD_FOLDER")
    
    # Database settings (for conversation storage)
    DATABASE_URL: str = Field(default="sqlite:///neurochat.db", env="DATABASE_URL")
    
    # Logging settings
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: Optional[str] = Field(default=None, env="LOG_FILE")
    
    # Mode settings
    ENABLE_CHAT_MODE: bool = Field(default=True, env="ENABLE_CHAT_MODE")
    ENABLE_AGENT_MODE: bool = Field(default=True, env="ENABLE_AGENT_MODE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    @property
    def project_root(self) -> Path:
        """Get project root directory"""
        return Path(__file__).parent.parent.parent
    
    @property
    def workspace_dir(self) -> Path:
        """Get workspace directory for OpenHands"""
        workspace_path = Path(self.OPENHANDS_WORKSPACE_DIR).expanduser()
        workspace_path.mkdir(parents=True, exist_ok=True)
        return workspace_path
    
    @property
    def upload_dir(self) -> Path:
        """Get upload directory"""
        upload_path = self.project_root / self.UPLOAD_FOLDER
        upload_path.mkdir(parents=True, exist_ok=True)
        return upload_path
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a specific provider"""
        provider_map = {
            "openai": self.OPENAI_API_KEY,
            "anthropic": self.ANTHROPIC_API_KEY,
            "google": self.GOOGLE_API_KEY,
            "openrouter": self.OPENROUTER_API_KEY,
        }
        return provider_map.get(provider.lower())
    
    def has_api_keys(self) -> bool:
        """Check if any API keys are configured"""
        return any([
            self.OPENAI_API_KEY,
            self.ANTHROPIC_API_KEY,
            self.GOOGLE_API_KEY,
            self.OPENROUTER_API_KEY,
        ])
    
    def get_available_providers(self) -> List[str]:
        """Get list of providers with configured API keys"""
        providers = []
        if self.OPENAI_API_KEY:
            providers.append("openai")
        if self.ANTHROPIC_API_KEY:
            providers.append("anthropic")
        if self.GOOGLE_API_KEY:
            providers.append("google")
        if self.OPENROUTER_API_KEY:
            providers.append("openrouter")
        return providers

