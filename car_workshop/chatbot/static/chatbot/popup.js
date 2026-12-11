(function () {
    const widget = document.querySelector('[data-workshop-chat-widget]');
    if (!widget) return;

    const panel = widget.querySelector('[data-workshop-chat-panel]');
    const messages = widget.querySelector('[data-workshop-chat-messages]');
    const form = widget.querySelector('[data-workshop-chat-form]');
    const input = widget.querySelector('[data-workshop-chat-input]');
    const send = widget.querySelector('[data-workshop-chat-send]');
    const csrf = form.querySelector('[name="csrfmiddlewaretoken"]')?.value || '';
    let busy = false;
    let historyLoaded = false;

    function scrollDown() {
        messages.scrollTop = messages.scrollHeight;
    }

    function addMessage(role, content) {
        const item = document.createElement('div');
        item.className = 'workshop-chat-message ' + (role === 'user' ? 'is-user' : 'is-assistant');
        const label = document.createElement('span');
        label.className = 'workshop-chat-message-label';
        label.textContent = role === 'user' ? 'You' : 'Workshop AI';
        const bubble = document.createElement('div');
        bubble.className = 'workshop-chat-bubble';
        bubble.textContent = content;
        item.append(label, bubble);
        messages.appendChild(item);
        scrollDown();
        return item;
    }

    async function loadHistory() {
        if (historyLoaded || !window.workshopChatHistoryUrl) return;
        historyLoaded = true;
        try {
            const response = await fetch(window.workshopChatHistoryUrl, { credentials: 'same-origin' });
            if (!response.ok) return;
            const payload = await response.json();
            const history = payload.history || [];
            if (!history.length) return;
            messages.querySelector('.workshop-chat-welcome')?.remove();
            history.forEach((turn) => {
                if (turn.question) addMessage('user', turn.question);
                if (turn.answer) addMessage('assistant', turn.answer);
            });
        } catch (_) {
            // Chat remains usable even if previous history cannot be loaded.
        }
    }

    function openPanel() {
        panel.classList.add('is-open');
        panel.setAttribute('aria-hidden', 'false');
        widget.querySelector('.workshop-chat-launcher')?.setAttribute('aria-expanded', 'true');
        loadHistory();
        window.setTimeout(() => input.focus(), 100);
    }

    function closePanel() {
        panel.classList.remove('is-open');
        panel.setAttribute('aria-hidden', 'true');
        widget.querySelector('.workshop-chat-launcher')?.setAttribute('aria-expanded', 'false');
    }

    async function ask(question) {
        const text = (question || '').trim();
        if (!text || busy) return;

        const welcome = messages.querySelector('.workshop-chat-welcome');
        if (welcome) welcome.remove();
        addMessage('user', text);
        input.value = '';
        busy = true;
        input.disabled = true;
        send.disabled = true;

        const pending = addMessage('assistant', 'Thinking…');
        pending.classList.add('is-pending');

        try {
            const response = await fetch(window.workshopChatAskUrl, {
                method: 'POST',
                credentials: 'same-origin',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrf,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({ question: text })
            });
            const payload = await response.json();
            if (!response.ok) throw new Error(payload.error || 'The assistant could not answer right now.');
            pending.querySelector('.workshop-chat-bubble').textContent = payload.answer || 'I could not generate an answer.';
            pending.classList.remove('is-pending');
        } catch (error) {
            pending.querySelector('.workshop-chat-bubble').textContent = error.message || 'Something went wrong. Please try again.';
            pending.classList.remove('is-pending');
        } finally {
            busy = false;
            input.disabled = false;
            send.disabled = false;
            input.focus();
            scrollDown();
        }
    }

    document.addEventListener('click', (event) => {
        if (event.target.closest('[data-workshop-chat-open]')) openPanel();
        if (event.target.closest('[data-workshop-chat-close]')) closePanel();
        const prompt = event.target.closest('[data-workshop-prompt]');
        if (prompt) ask(prompt.getAttribute('data-workshop-prompt'));
    });

    form.addEventListener('submit', (event) => {
        event.preventDefault();
        ask(input.value);
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && panel.classList.contains('is-open')) closePanel();
    });
})();
