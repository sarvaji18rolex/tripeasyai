/* ====================================================
   WanderAI — Main JavaScript
   Global: nav, chat, currency, utilities
   ==================================================== */

// ---- NAV ----
window.addEventListener('scroll', () => {
  const nav = document.getElementById('mainNav');
  if (nav) nav.classList.toggle('scrolled', window.scrollY > 10);
});

function toggleMobileNav() {
  document.getElementById('mobileNav')?.classList.toggle('open');
}

// ---- TOAST ----
function showToast(msg, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  t.innerHTML = `<span>${icons[type] || 'ℹ'}</span><span>${msg}</span>`;
  container.appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transform = 'translateY(20px)'; setTimeout(() => t.remove(), 300); }, 3500);
}

// ---- API HELPER ----
async function apiGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function apiPost(url, data) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

// ---- CURRENCY MODAL ----
function openCurrencyModal() {
  document.getElementById('currencyModal')?.classList.add('open');
}
function closeCurrencyModal() {
  document.getElementById('currencyModal')?.classList.remove('open');
}

async function convertCurrency() {
  const amount = document.getElementById('currAmount').value;
  const from = document.getElementById('currFrom').value;
  const to = document.getElementById('currTo').value;
  const resultEl = document.getElementById('currResult');
  const rateEl = document.getElementById('currRate');

  try {
    resultEl.value = 'Converting...';
    const data = await apiGet(`/api/currency/convert?amount=${amount}&from=${from}&to=${to}`);
    if (data.success) {
      resultEl.value = `${data.converted} ${to}`;
      rateEl.textContent = `1 ${from} = ${data.rate} ${to} · Rate as of ${data.date || 'today'}`;
    } else {
      resultEl.value = 'Error';
      showToast('Conversion failed', 'error');
    }
  } catch (e) {
    resultEl.value = 'Error';
    showToast('Currency service unavailable', 'error');
  }
}

// ---- AI CHAT ----
let chatOpen = false;
let chatMessages = [];
let currentDestination = '';

function toggleChat() {
  chatOpen = !chatOpen;
  const body = document.getElementById('chatBody');
  if (body) body.classList.toggle('open', chatOpen);
  if (chatOpen) document.getElementById('chatInput')?.focus();
}

function handleChatKey(e) {
  if (e.key === 'Enter') sendChatMessage();
}

async function sendChatMessage() {
  const input = document.getElementById('chatInput');
  const msg = input?.value.trim();
  if (!msg) return;

  addChatMsg(msg, 'user');
  chatMessages.push({ role: 'user', content: msg });
  input.value = '';

  // Show typing
  const typingId = showTyping();

  try {
    const data = await apiPost('/api/ai/chat', {
      messages: chatMessages,
      destination: currentDestination
    });

    removeTyping(typingId);

    if (data.success) {
      const response = data.response;
      addChatMsg(formatChatMsg(response), 'ai');
      chatMessages.push({ role: 'assistant', content: response });
      // Keep history manageable
      if (chatMessages.length > 20) chatMessages = chatMessages.slice(-16);
    } else {
      addChatMsg('Sorry, I had trouble responding. Please try again.', 'ai');
    }
  } catch (e) {
    removeTyping(typingId);
    addChatMsg('⚠️ Connection error. Please check your API key and try again.', 'ai');
  }
}

function addChatMsg(text, role) {
  const container = document.getElementById('chatMessages');
  if (!container) return;
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  div.innerHTML = `<p>${text}</p>`;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function formatChatMsg(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/^• /gm, '&bull; ')
    .replace(/\n/g, '<br>');
}

function showTyping() {
  const id = 'typing-' + Date.now();
  const container = document.getElementById('chatMessages');
  if (!container) return id;
  const div = document.createElement('div');
  div.className = 'chat-msg typing'; div.id = id;
  div.innerHTML = '<div class="typing-dots"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div>';
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return id;
}

function removeTyping(id) {
  document.getElementById(id)?.remove();
}

// Auto-detect destination context from URL or page
document.addEventListener('DOMContentLoaded', () => {
  const destEl = document.querySelector('[data-destination]');
  if (destEl) {
    currentDestination = destEl.dataset.destination;
    const firstMsg = document.querySelector('.chat-msg.ai p');
    if (firstMsg && currentDestination) {
      firstMsg.innerHTML = `Hi! 👋 I'm your AI travel assistant. I see you're planning a trip to <strong>${currentDestination}</strong>! Ask me anything — visa info, best time to visit, budget tips, must-see spots, or anything else!`;
    }
  }
});

// ---- UTILITY ----
function goToDestination(name) {
  window.location.href = `/destination/${encodeURIComponent(name)}`;
}

function debounce(fn, delay = 300) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), delay); };
}

function formatMoney(val) {
  if (!val) return '';
  return val;
}

// Keyboard: close modals on Escape
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    closeCurrencyModal();
    closeQuickView?.();
  }
});
