const form = document.getElementById('chat-form');
const promptInput = document.getElementById('prompt');
const messagesEl = document.getElementById('messages');
const statusEl = document.getElementById('status');

const messages = [];

function renderMessage(role, content) {
  const item = document.createElement('div');
  item.className = `message ${role}`;
  item.textContent = content;
  messagesEl.appendChild(item);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const content = promptInput.value.trim();
  if (!content) {
    return;
  }

  messages.push({ role: 'user', content });
  renderMessage('user', content);
  promptInput.value = '';
  statusEl.textContent = 'Thinking...';

  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages }),
    });
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.error || 'Chat request failed.');
    }

    messages.push({ role: 'assistant', content: payload.answer });
    renderMessage('assistant', payload.answer);
    statusEl.textContent = payload.tool_events?.length
      ? `Used tools: ${payload.tool_events.map((event) => event.tool).join(', ')}`
      : 'No tool call needed.';
  } catch (error) {
    statusEl.textContent = error.message;
  }
});