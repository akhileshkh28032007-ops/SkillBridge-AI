// Floating AI Personal Assistant Chatbot
document.addEventListener('DOMContentLoaded', () => {
  const fab = document.getElementById('chatbotFab');
  const panel = document.getElementById('chatbotPanel');
  const closeBtn = document.getElementById('chatbotClose');
  const form = document.getElementById('chatbotForm');
  const input = document.getElementById('chatbotInput');
  const messagesBox = document.getElementById('chatbotMessages');

  if (!fab || !panel) return;

  let historyLoaded = false;

  function appendMsg(role, text) {
    const div = document.createElement('div');
    div.className = `chat-msg ${role}`;
    div.textContent = text;
    messagesBox.appendChild(div);
    messagesBox.scrollTop = messagesBox.scrollHeight;
  }

  async function loadHistory() {
    if (historyLoaded) return;
    historyLoaded = true;
    try {
      const res = await fetch('/api/chat/history');
      if (!res.ok) return;
      const data = await res.json();
      if (data.messages && data.messages.length > 0) {
        messagesBox.innerHTML = '';
        data.messages.forEach((m) => appendMsg(m.role, m.message));
      }
    } catch (_) {}
  }

  fab.addEventListener('click', () => {
    panel.classList.toggle('open');
    if (panel.classList.contains('open')) {
      loadHistory();
      input.focus();
    }
  });

  if (closeBtn) {
    closeBtn.addEventListener('click', () => panel.classList.remove('open'));
  }

  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;

      appendMsg('user', text);
      input.value = '';
      input.disabled = true;

      const thinking = document.createElement('div');
      thinking.className = 'chat-msg assistant';
      thinking.textContent = 'Thinking...';
      messagesBox.appendChild(thinking);
      messagesBox.scrollTop = messagesBox.scrollHeight;

      try {
        const res = await apiFetch('/api/chat', { message: text });
        thinking.textContent = res.reply;
      } catch (err) {
        thinking.textContent = 'Sorry, I could not process that right now. Please try again.';
      } finally {
        input.disabled = false;
        input.focus();
        messagesBox.scrollTop = messagesBox.scrollHeight;
      }
    });
  }
});
