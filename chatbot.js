class AdiChatbot {
    constructor() {
        this.messagesContainer = document.getElementById('chatMessages');
        this.chatInput = document.getElementById('chatInput');
        this.sendButton = document.getElementById('sendMessage');
        this.quickButtons = document.querySelectorAll('.quick-btn');
        this.socket = io();
        
        this.initialize();
    }
    
    initialize() {
        // Send message on button click
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        // Send message on Enter key
        this.chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Quick action buttons
        this.quickButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const query = e.target.dataset.query;
                this.addUserMessage(query);
                this.sendToBot(query);
            });
        });
        
        // Initialize WebSocket connection
        this.setupWebSocket();
    }
    
    addUserMessage(message) {
        const messageElement = this.createMessageElement('user', message);
        this.messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
        this.chatInput.value = '';
    }
    
    addBotMessage(message) {
        const messageElement = this.createMessageElement('bot', message);
        this.messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }
    
    createMessageElement(sender, content) {
        const now = new Date();
        const timeString = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        messageDiv.innerHTML = `
            <div class="message-content">
                <div class="message-header">
                    <span class="sender">${sender === 'bot' ? 'Adi' : 'You'}</span>
                    <span class="time">${timeString}</span>
                </div>
                <p>${content}</p>
            </div>
            <div class="message-avatar">
                <i class="fas fa-${sender === 'bot' ? 'robot' : 'user'}"></i>
            </div>
        `;
        
        return messageDiv;
    }
    
    async sendMessage() {
        const message = this.chatInput.value.trim();
        if (!message) return;
        
        this.addUserMessage(message);
        await this.sendToBot(message);
    }
    
    async sendToBot(message) {
        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            this.addBotMessage(data.response);
        } catch (error) {
            console.error('Chat error:', error);
            this.addBotMessage("Sorry, I'm having trouble connecting. Please try again later.");
        }
    }
    
    setupWebSocket() {
        this.socket.on('connect', () => {
            console.log('Connected to WebSocket');
            this.addBotMessage("🔗 WebSocket connected! Real-time updates are now active.");
        });
        
        this.socket.on('check_update', (data) => {
            // Handle real-time updates from bulk checking
            this.showNotification(`${data.result.email}: ${data.result.message}`, 
                data.result.status === 'hit' ? 'success' : 'info');
        });
        
        this.socket.on('connected', (data) => {
            console.log('Server connected:', data.message);
        });
    }
    
    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }
    
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
}

// Initialize chatbot when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.adiChatbot = new AdiChatbot();
});