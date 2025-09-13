// NeuroChat Python Integrated - Frontend Application
// Main JavaScript file for handling UI interactions and API communication

class NeuroChatApp {
    constructor() {
        this.currentMode = 'chat';
        this.currentConversationId = null;
        this.currentWorkspaceId = null;
        this.selectedModels = [];
        this.availableModels = [];
        this.socket = null;
        
        this.init();
    }
    
    init() {
        this.initializeElements();
        this.setupEventListeners();
        this.initializeSocket();
        this.loadModels();
        this.hideLoadingScreen();
    }
    
    initializeElements() {
        // Core elements
        this.loadingScreen = document.getElementById('loadingScreen');
        this.sidebar = document.getElementById('sidebar');
        this.sidebarOverlay = document.getElementById('sidebarOverlay');
        this.menuButton = document.getElementById('menuButton');
        this.closeSidebar = document.getElementById('closeSidebar');
        
        // Mode elements
        this.chatModeBtn = document.getElementById('chatModeBtn');
        this.agentModeBtn = document.getElementById('agentModeBtn');
        this.chatMode = document.getElementById('chatMode');
        this.agentMode = document.getElementById('agentMode');
        
        // Chat elements
        this.welcomeState = document.getElementById('welcomeState');
        this.chatWindow = document.getElementById('chatWindow');
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.charCounter = document.getElementById('charCounter');
        
        // Agent elements
        this.agentWelcome = document.getElementById('agentWelcome');
        this.agentChat = document.getElementById('agentChat');
        this.agentMessages = document.getElementById('agentMessages');
        this.agentTaskInput = document.getElementById('agentTaskInput');
        this.agentSendButton = document.getElementById('agentSendButton');
        this.createWorkspaceBtn = document.getElementById('createWorkspaceBtn');
        this.workspaceSelect = document.getElementById('workspaceSelect');
        this.workspaceStatus = document.getElementById('workspaceStatus');
        
        // API Key elements
        this.apiKeyBtn = document.getElementById('apiKeyBtn');
        this.apiKeyModal = document.getElementById('apiKeyModal');
        this.closeApiKeyModal = document.getElementById('closeApiKeyModal');
        this.apiKeyInput = document.getElementById('apiKeyInput');
        this.apiKeySave = document.getElementById('apiKeySave');
        this.apiKeyCancel = document.getElementById('apiKeyCancel');
        
        // Model selector
        this.modelBtn = document.getElementById('modelBtn');
        this.modelDropdown = document.getElementById('modelDropdown');
        this.noModelsMessage = document.getElementById('noModelsMessage');
        
        // Workspace tabs
        this.workspaceTabs = document.querySelectorAll('.workspace-tab');
        this.tabPanels = document.querySelectorAll('.tab-panel');
        
        // Toast container
        this.toastContainer = document.getElementById('toastContainer');
    }
    
    setupEventListeners() {
        // Sidebar
        this.menuButton?.addEventListener('click', () => this.toggleSidebar());
        this.closeSidebar?.addEventListener('click', () => this.toggleSidebar());
        this.sidebarOverlay?.addEventListener('click', () => this.toggleSidebar());
        
        // Mode switching
        this.chatModeBtn?.addEventListener('click', () => this.switchMode('chat'));
        this.agentModeBtn?.addEventListener('click', () => this.switchMode('agent'));
        
        // Chat functionality
        this.messageInput?.addEventListener('input', () => this.updateCharCounter());
        this.messageInput?.addEventListener('keydown', (e) => this.handleChatKeydown(e));
        this.sendButton?.addEventListener('click', () => this.sendChatMessage());
        
        // Agent functionality
        this.agentTaskInput?.addEventListener('input', () => this.updateAgentInput());
        this.agentTaskInput?.addEventListener('keydown', (e) => this.handleAgentKeydown(e));
        this.agentSendButton?.addEventListener('click', () => this.sendAgentTask());
        this.createWorkspaceBtn?.addEventListener('click', () => this.createWorkspace());
        
        // API Key management
        this.apiKeyBtn?.addEventListener('click', () => this.openApiKeyModal());
        this.closeApiKeyModal?.addEventListener('click', () => this.closeApiKeyModal());
        this.apiKeyCancel?.addEventListener('click', () => this.closeApiKeyModal());
        this.apiKeySave?.addEventListener('click', () => this.saveApiKey());
        
        // Model selector
        this.modelBtn?.addEventListener('click', () => this.toggleModelDropdown());
        
        // Sample questions/tasks
        document.querySelectorAll('.question-card').forEach(card => {
            card.addEventListener('click', () => {
                const question = card.dataset.question;
                if (question) {
                    this.messageInput.value = question;
                    this.updateCharCounter();
                    this.sendChatMessage();
                }
            });
        });
        
        document.querySelectorAll('.task-card').forEach(card => {
            card.addEventListener('click', () => {
                const task = card.dataset.task;
                if (task) {
                    this.agentTaskInput.value = task;
                    this.updateAgentInput();
                }
            });
        });
        
        // Workspace tabs
        this.workspaceTabs.forEach(tab => {
            tab.addEventListener('click', () => {
                const tabName = tab.dataset.tab;
                this.switchWorkspaceTab(tabName);
            });
        });
        
        // Close dropdowns when clicking outside
        document.addEventListener('click', (e) => {
            if (!this.modelBtn?.contains(e.target) && !this.modelDropdown?.contains(e.target)) {
                this.modelDropdown?.classList.remove('open');
            }
        });
    }
    
    initializeSocket() {
        try {
            this.socket = io();
            
            this.socket.on('connect', () => {
                console.log('Connected to server');
            });
            
            this.socket.on('disconnect', () => {
                console.log('Disconnected from server');
            });
            
            this.socket.on('agent_task_progress', (data) => {
                this.handleAgentProgress(data);
            });
            
            this.socket.on('agent_task_completed', (data) => {
                this.handleAgentCompletion(data);
            });
            
            this.socket.on('console_output', (data) => {
                this.handleConsoleOutput(data);
            });
            
        } catch (error) {
            console.error('Socket.IO initialization failed:', error);
        }
    }
    
    hideLoadingScreen() {
        setTimeout(() => {
            this.loadingScreen?.classList.add('hidden');
        }, 1000);
    }
    
    toggleSidebar() {
        this.sidebar?.classList.toggle('open');
        this.sidebarOverlay?.classList.toggle('active');
    }
    
    switchMode(mode) {
        this.currentMode = mode;
        
        // Update button states
        this.chatModeBtn?.classList.toggle('active', mode === 'chat');
        this.agentModeBtn?.classList.toggle('active', mode === 'agent');
        
        // Show/hide mode panels
        if (this.chatMode && this.agentMode) {
            this.chatMode.style.display = mode === 'chat' ? 'flex' : 'none';
            this.agentMode.style.display = mode === 'agent' ? 'flex' : 'none';
        }
        
        // Update model selector text
        if (this.modelBtn) {
            const span = this.modelBtn.querySelector('span');
            if (span) {
                span.textContent = mode === 'chat' ? 'Select Model' : 'Select Models';
            }
        }
    }
    
    updateCharCounter() {
        if (this.messageInput && this.charCounter) {
            const length = this.messageInput.value.length;
            this.charCounter.textContent = `${length}/4000`;
            
            // Enable/disable send button
            this.sendButton.disabled = length === 0;
        }
    }
    
    updateAgentInput() {
        if (this.agentTaskInput && this.agentSendButton) {
            const length = this.agentTaskInput.value.length;
            this.agentSendButton.disabled = length === 0 || this.selectedModels.length === 0;
        }
    }
    
    handleChatKeydown(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.sendChatMessage();
        }
    }
    
    handleAgentKeydown(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.sendAgentTask();
        }
    }
    
    async sendChatMessage() {
        const message = this.messageInput?.value.trim();
        if (!message) return;
        
        // Show chat window if hidden
        if (this.welcomeState && this.chatWindow) {
            this.welcomeState.style.display = 'none';
            this.chatWindow.style.display = 'flex';
        }
        
        // Add user message to chat
        this.addChatMessage('user', message);
        
        // Clear input
        this.messageInput.value = '';
        this.updateCharCounter();
        
        // Show typing indicator
        const typingId = this.addChatMessage('assistant', '', true);
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    model: this.selectedModels[0] || 'gpt-3.5-turbo',
                    conversation_id: this.currentConversationId
                })
            });
            
            const data = await response.json();
            
            // Remove typing indicator
            this.removeChatMessage(typingId);
            
            if (data.success) {
                this.currentConversationId = data.conversation_id;
                this.addChatMessage('assistant', data.response);
            } else {
                this.addChatMessage('assistant', `Error: ${data.error}`);
            }
            
        } catch (error) {
            this.removeChatMessage(typingId);
            this.addChatMessage('assistant', `Error: ${error.message}`);
        }
    }
    
    async sendAgentTask() {
        const task = this.agentTaskInput?.value.trim();
        if (!task || this.selectedModels.length === 0) return;
        
        // Show agent chat if hidden
        if (this.agentWelcome && this.agentChat) {
            this.agentWelcome.style.display = 'none';
            this.agentChat.style.display = 'flex';
        }
        
        // Add task to agent chat
        this.addAgentMessage('user', task);
        
        // Clear input
        this.agentTaskInput.value = '';
        this.updateAgentInput();
        
        // Show processing indicator
        const processingId = this.addAgentMessage('system', 'Starting multi-agent workflow...', true);
        
        try {
            const response = await fetch('/api/agent', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    task: task,
                    models: this.selectedModels,
                    workspace_id: this.currentWorkspaceId
                })
            });
            
            const data = await response.json();
            
            // Remove processing indicator
            this.removeAgentMessage(processingId);
            
            if (data.success) {
                this.currentWorkspaceId = data.workspace_id;
                this.addAgentMessage('system', `Task completed successfully!`);
                this.addAgentMessage('assistant', JSON.stringify(data.result, null, 2));
                
                // Update workspace status
                this.updateWorkspaceStatus();
            } else {
                this.addAgentMessage('system', `Error: ${data.error}`);
            }
            
        } catch (error) {
            this.removeAgentMessage(processingId);
            this.addAgentMessage('system', `Error: ${error.message}`);
        }
    }
    
    addChatMessage(role, content, isTyping = false) {
        if (!this.chatMessages) return null;
        
        const messageId = `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        messageDiv.id = messageId;
        
        if (isTyping) {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="typing-indicator">
                        <div class="dot"></div>
                        <div class="dot"></div>
                        <div class="dot"></div>
                    </div>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="message-text">${this.formatMessage(content)}</div>
                    <div class="message-time">${new Date().toLocaleTimeString()}</div>
                </div>
            `;
        }
        
        this.chatMessages.appendChild(messageDiv);
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        
        return messageId;
    }
    
    addAgentMessage(role, content, isProcessing = false) {
        if (!this.agentMessages) return null;
        
        const messageId = `agent_msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        messageDiv.id = messageId;
        
        if (isProcessing) {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="processing-indicator">
                        <div class="spinner"></div>
                        <span>${content}</span>
                    </div>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="message-text">${this.formatMessage(content)}</div>
                    <div class="message-time">${new Date().toLocaleTimeString()}</div>
                </div>
            `;
        }
        
        this.agentMessages.appendChild(messageDiv);
        this.agentMessages.scrollTop = this.agentMessages.scrollHeight;
        
        return messageId;
    }
    
    removeChatMessage(messageId) {
        const message = document.getElementById(messageId);
        if (message) {
            message.remove();
        }
    }
    
    removeAgentMessage(messageId) {
        const message = document.getElementById(messageId);
        if (message) {
            message.remove();
        }
    }
    
    formatMessage(content) {
        // Basic message formatting
        return content
            .replace(/\n/g, '<br>')
            .replace(/`([^`]+)`/g, '<code>$1</code>')
            .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
            .replace(/\*([^*]+)\*/g, '<em>$1</em>');
    }
    
    async loadModels() {
        try {
            const response = await fetch('/api/models');
            const data = await response.json();
            
            if (data.models) {
                this.availableModels = data.models;
                this.updateModelDropdown();
            }
            
        } catch (error) {
            console.error('Failed to load models:', error);
        }
    }
    
    updateModelDropdown() {
        if (!this.modelDropdown || !this.noModelsMessage) return;
        
        if (this.availableModels.length === 0) {
            this.noModelsMessage.style.display = 'block';
            return;
        }
        
        this.noModelsMessage.style.display = 'none';
        
        // Clear existing models
        const existingModels = this.modelDropdown.querySelectorAll('.model-option');
        existingModels.forEach(option => option.remove());
        
        // Add models
        this.availableModels.forEach(model => {
            const modelDiv = document.createElement('div');
            modelDiv.className = 'model-option';
            modelDiv.innerHTML = `
                <label class="model-checkbox">
                    <input type="checkbox" value="${model.id}" ${this.selectedModels.includes(model.id) ? 'checked' : ''}>
                    <div class="model-info">
                        <span class="model-name">${model.name}</span>
                        <span class="model-provider">${model.provider}</span>
                    </div>
                </label>
            `;
            
            const checkbox = modelDiv.querySelector('input');
            checkbox.addEventListener('change', () => {
                if (checkbox.checked) {
                    if (this.currentMode === 'chat') {
                        // Chat mode: only one model
                        this.selectedModels = [model.id];
                        // Uncheck other checkboxes
                        this.modelDropdown.querySelectorAll('input[type="checkbox"]').forEach(cb => {
                            if (cb !== checkbox) cb.checked = false;
                        });
                    } else {
                        // Agent mode: multiple models
                        this.selectedModels.push(model.id);
                    }
                } else {
                    this.selectedModels = this.selectedModels.filter(id => id !== model.id);
                }
                this.updateModelButton();
                this.updateAgentInput();
            });
            
            this.modelDropdown.insertBefore(modelDiv, this.noModelsMessage);
        });
    }
    
    updateModelButton() {
        if (!this.modelBtn) return;
        
        const span = this.modelBtn.querySelector('span');
        if (!span) return;
        
        if (this.selectedModels.length === 0) {
            span.textContent = this.currentMode === 'chat' ? 'Select Model' : 'Select Models';
        } else if (this.selectedModels.length === 1) {
            const model = this.availableModels.find(m => m.id === this.selectedModels[0]);
            span.textContent = model ? model.name : 'Selected Model';
        } else {
            span.textContent = `${this.selectedModels.length} Models Selected`;
        }
    }
    
    toggleModelDropdown() {
        this.modelDropdown?.classList.toggle('open');
    }
    
    openApiKeyModal() {
        this.apiKeyModal?.classList.add('open');
    }
    
    closeApiKeyModal() {
        this.apiKeyModal?.classList.remove('open');
        if (this.apiKeyInput) {
            this.apiKeyInput.value = '';
        }
    }
    
    async saveApiKey() {
        const apiKey = this.apiKeyInput?.value.trim();
        if (!apiKey) {
            this.showToast('Please enter an API key', 'error');
            return;
        }
        
        try {
            const response = await fetch('/api/api-key', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ api_key: apiKey })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showToast(`API key for ${data.provider} saved successfully`, 'success');
                this.closeApiKeyModal();
                this.loadModels(); // Reload models
            } else {
                this.showToast(data.error || 'Failed to save API key', 'error');
            }
            
        } catch (error) {
            this.showToast(`Error: ${error.message}`, 'error');
        }
    }
    
    async createWorkspace() {
        try {
            const response = await fetch('/api/workspace/create', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.currentWorkspaceId = data.workspace_id;
                this.showToast('Workspace created successfully', 'success');
                this.updateWorkspaceStatus();
                
                // Join workspace room for real-time updates
                if (this.socket) {
                    this.socket.emit('join_workspace', { workspace_id: this.currentWorkspaceId });
                }
            } else {
                this.showToast(data.error || 'Failed to create workspace', 'error');
            }
            
        } catch (error) {
            this.showToast(`Error: ${error.message}`, 'error');
        }
    }
    
    async updateWorkspaceStatus() {
        if (!this.currentWorkspaceId || !this.workspaceStatus) return;
        
        try {
            const response = await fetch(`/api/workspace/${this.currentWorkspaceId}/status`);
            const data = await response.json();
            
            if (data.id) {
                const statusIndicator = this.workspaceStatus.querySelector('.status-indicator');
                const statusText = this.workspaceStatus.querySelector('.status-text');
                
                if (statusIndicator && statusText) {
                    statusIndicator.classList.add('active');
                    statusText.textContent = `Active (${data.files?.length || 0} files)`;
                }
            }
            
        } catch (error) {
            console.error('Failed to update workspace status:', error);
        }
    }
    
    switchWorkspaceTab(tabName) {
        // Update tab buttons
        this.workspaceTabs.forEach(tab => {
            tab.classList.toggle('active', tab.dataset.tab === tabName);
        });
        
        // Update tab panels
        this.tabPanels.forEach(panel => {
            panel.classList.toggle('active', panel.id === `${tabName}Panel`);
        });
    }
    
    handleAgentProgress(data) {
        this.addAgentMessage('system', `Progress: ${data.message}`);
    }
    
    handleAgentCompletion(data) {
        this.addAgentMessage('system', `Task completed: ${data.result}`);
    }
    
    handleConsoleOutput(data) {
        const consoleOutput = document.getElementById('consoleOutput');
        if (consoleOutput) {
            const outputDiv = document.createElement('div');
            outputDiv.className = 'console-line';
            outputDiv.innerHTML = `
                <span class="console-prompt">$ ${data.command}</span>
                <pre class="console-result">${data.output}</pre>
            `;
            consoleOutput.appendChild(outputDiv);
            consoleOutput.scrollTop = consoleOutput.scrollHeight;
        }
    }
    
    showToast(message, type = 'info') {
        if (!this.toastContainer) return;
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        this.toastContainer.appendChild(toast);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            toast.remove();
        }, 5000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.neuroChatApp = new NeuroChatApp();
});

