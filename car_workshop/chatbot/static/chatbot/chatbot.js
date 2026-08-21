(function () {
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');
    const chatWindow = document.getElementById('chat-window');
    const sendButton = document.getElementById('chat-send');

    if (!form || !input || !chatWindow || !sendButton) {
        return;
    }

    const csrfToken = document.querySelector('input[name="csrfmiddlewaretoken"]')?.value || '';

    function scrollToBottom() {
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    function escapeHtml(value) {
        return value
            .replaceAll('&', '&amp;')
            .replaceAll('<', '&lt;')
            .replaceAll('>', '&gt;')
            .replaceAll('"', '&quot;')
            .replaceAll("'", '&#039;');
    }

    function appendMessage(role, text) {
        const wrapper = document.createElement('div');
        wrapper.className = `message ${role === 'user' ? 'message-user' : 'message-bot'}`;
        wrapper.innerHTML = `
            <div class="message-bubble">
                <div class="message-label">${role === 'user' ? 'You' : 'Assistant'}</div>
                <div>${escapeHtml(text).replace(/\n/g, '<br>')}</div>
            </div>
        `;
        chatWindow.appendChild(wrapper);
        scrollToBottom();
    }

    scrollToBottom();

    form.addEventListener('submit', async (event) => {
        event.preventDefault();

        const question = input.value.trim();
        if (!question) {
            return;
        }

        input.value = '';
        sendButton.disabled = true;
        input.disabled = true;
        appendMessage('user', question);

        try {
            const response = await fetch(window.chatbotAskUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest',
                },
                body: JSON.stringify({ question }),
            });

            const payload = await response.json();
            if (!response.ok) {
                throw new Error(payload.error || 'Failed to get an answer.');
            }

            appendMessage('assistant', payload.answer);
        } catch (error) {
            appendMessage('assistant', error.message || 'Something went wrong while contacting the chatbot.');
        } finally {
            sendButton.disabled = false;
            input.disabled = false;
            input.focus();
        }
    });
})();
