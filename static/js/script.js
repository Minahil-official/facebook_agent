document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatContainer = document.getElementById('chat-container');
    const sendBtn = document.getElementById('send-btn');

    function addMessage(text, isUser = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${isUser ? 'user-message' : 'system-message'}`;

        const avatar = document.createElement('div');
        avatar.className = 'avatar';
        avatar.textContent = isUser ? '👤' : '🤖';

        const content = document.createElement('div');
        content.className = 'content';
        content.innerHTML = `<p>${text.replace(/\n/g, '<br>')}</p>`; // Simple formatting

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function addLoading() {
        const loadingDiv = document.createElement('div');
        loadingDiv.id = 'loading-indicator';
        loadingDiv.className = 'message system-message';
        loadingDiv.innerHTML = `
            <div class="avatar">🤖</div>
            <div class="content" style="display: flex; gap: 5px; align-items: center;">
                <span style="animation: pulse 1s infinite">●</span>
                <span style="animation: pulse 1s infinite 0.2s">●</span>
                <span style="animation: pulse 1s infinite 0.4s">●</span>
            </div>
        `;
        chatContainer.appendChild(loadingDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function removeLoading() {
        const loading = document.getElementById('loading-indicator');
        if (loading) loading.remove();
    }

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = userInput.value.trim();
        if (!message) return;

        // Add user message
        addMessage(message, true);
        userInput.value = '';
        userInput.disabled = true;
        sendBtn.disabled = true;

        // Show loading
        addLoading();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message })
            });

            const data = await response.json();
            removeLoading();

            if (data.error) {
                addMessage(`Error: ${data.error}`);
            } else {
                addMessage(data.response);
            }

        } catch (error) {
            removeLoading();
            addMessage(`Network Error: ${error.message}`);
        } finally {
            userInput.disabled = false;
            sendBtn.disabled = false;
            userInput.focus();
        }
    });
});

// Add pulse animation for loading
const style = document.createElement('style');
style.textContent = `
@keyframes pulse {
    0% { opacity: 0.3; }
    50% { opacity: 1; }
    100% { opacity: 0.3; }
}
`;
document.head.appendChild(style);
