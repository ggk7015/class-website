const API_BASE = window.CLASS_API_BASE || '/api';
const tokenKey = 'class_platform_token';
let authMode = 'login';
let activeRoom = null;
let currentUser = null;
let chatRefreshTimer = null;

const token = () => sessionStorage.getItem(tokenKey);
async function api(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token()) headers.Authorization = `Token ${token()}`;
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const payload = response.status === 204 ? null : await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload?.detail || payload?.error || `請求失敗 (${response.status})`);
  return payload;
}
function escapeText(value = '') {
  const node = document.createElement('span');
  node.textContent = value;
  return node.innerHTML;
}
function setAuthVisible(visible) {
  document.getElementById('auth-dialog')?.classList.toggle('hidden', !visible);
  if (visible) document.querySelector('#auth-form [name="username"]')?.focus();
}
function updateAccount(user) {
  currentUser = user;
  const account = document.getElementById('account-summary');
  const openAuth = document.querySelector('[data-open-auth]');
  if (account) account.textContent = user ? `${user.display_name || user.username}（${user.role || 'member'}）` : '尚未登入';
  if (openAuth) openAuth.textContent = user ? '帳號已登入' : '登入 / 註冊';
  document.getElementById('logout-button')?.classList.toggle('hidden', !user);
  document.querySelectorAll('[data-target-view="view-admin"]').forEach(el => el.classList.toggle('hidden', user?.role !== 'admin'));
}
async function loadRooms() {
  const list = document.getElementById('room-list');
  if (!list || !token()) return;
  try {
    const rooms = await api('/chat/rooms/');
    list.innerHTML = rooms.length ? rooms.map(room => `<button class="room-item ${activeRoom === room.name ? 'selected' : ''}" data-room="${escapeText(room.name)}"><strong>${escapeText(room.name)}</strong><small>${Number(room.participants_count || 0)} 位成員</small></button>`).join('') : '<p class="muted">目前沒有聊天室，可建立一個。</p>';
    list.querySelectorAll('[data-room]').forEach(button => button.addEventListener('click', () => selectRoom(button.dataset.room)));
  } catch (error) { list.innerHTML = `<p class="form-error">${escapeText(error.message)}</p>`; }
}
function renderMessages(messages) {
  const box = document.getElementById('chat-messages');
  if (!messages.length) {
    box.innerHTML = '<div class="empty-state">這裡還沒有訊息。</div>';
    return;
  }
  box.innerHTML = messages.map(message => {
    const own = message.author === currentUser?.id ? ' own-message' : '';
    const timestamp = message.created_at ? new Date(message.created_at).toLocaleString('zh-TW') : '';
    return `<article class="message${own}"><strong>${escapeText(message.author_name || '班級成員')}</strong><p>${escapeText(message.content || '')}</p><small>${escapeText(timestamp)}</small></article>`;
  }).join('');
  box.scrollTop = box.scrollHeight;
}
async function refreshMessages(roomName = activeRoom) {
  if (!roomName || roomName !== activeRoom) return;
  const messages = await api(`/chat/rooms/${encodeURIComponent(roomName)}/messages/`);
  if (roomName === activeRoom) renderMessages(messages);
}
async function selectRoom(name) {
  activeRoom = name;
  window.clearInterval(chatRefreshTimer);
  document.getElementById('active-room-title').textContent = name;
  document.getElementById('chat-connection').textContent = '每 5 秒自動更新';
  document.getElementById('chat-form').classList.remove('disabled-composer');
  const box = document.getElementById('chat-messages');
  box.innerHTML = '<div class="empty-state">載入中…</div>';
  try {
    await refreshMessages(name);
    await loadRooms();
    chatRefreshTimer = window.setInterval(() => {
      refreshMessages(name).catch(() => {
        document.getElementById('chat-connection').textContent = '更新暫時失敗，稍後重試';
      });
    }, 5000);
  } catch (error) {
    document.getElementById('chat-form').classList.add('disabled-composer');
    box.innerHTML = `<div class="empty-state form-error">${escapeText(error.message)}</div>`;
  }
}
function initPlatform() {
  const form = document.getElementById('auth-form');
  if (!form) return;
  document.querySelectorAll('[data-open-auth]').forEach(button => button.addEventListener('click', () => setAuthVisible(true)));
  document.querySelectorAll('[data-close-auth]').forEach(button => button.addEventListener('click', () => setAuthVisible(false)));
  document.querySelectorAll('[data-auth-mode]').forEach(button => button.addEventListener('click', () => {
    authMode = button.dataset.authMode;
    document.querySelectorAll('[data-auth-mode]').forEach(tab => tab.classList.toggle('active', tab === button));
    document.getElementById('display-name-field').classList.toggle('hidden', authMode !== 'register');
    form.querySelector('[name="password"]').autocomplete = authMode === 'login' ? 'current-password' : 'new-password';
    form.querySelector('.auth-submit').textContent = authMode === 'login' ? '登入' : '建立帳號';
  }));
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    const errorEl = document.getElementById('auth-error');
    errorEl.textContent = '';
    try {
      const result = await api(`/auth/${authMode}/`, { method: 'POST', body: JSON.stringify(data) });
      sessionStorage.setItem(tokenKey, result.token);
      updateAccount(result.user);
      setAuthVisible(false);
      await loadRooms();
    } catch (error) { errorEl.textContent = error.message; }
  });
  document.getElementById('logout-button')?.addEventListener('click', () => {
    window.clearInterval(chatRefreshTimer);
    activeRoom = null;
    sessionStorage.removeItem(tokenKey);
    updateAccount(null);
    document.getElementById('room-list').innerHTML = '<p class="muted">登入後載入聊天室</p>';
    document.getElementById('chat-messages').innerHTML = '<div class="empty-state">登入並選擇聊天室，開始交流。</div>';
  });
  document.getElementById('room-create-form')?.addEventListener('submit', async event => {
    event.preventDefault();
    const input = event.currentTarget.elements.name;
    try { const room = await api('/chat/rooms/', { method: 'POST', body: JSON.stringify({ name: input.value }) }); input.value = ''; await loadRooms(); await selectRoom(room.name); }
    catch (error) { document.getElementById('room-list').insertAdjacentHTML('beforeend', `<p class="form-error">${escapeText(error.message)}</p>`); }
  });
  document.getElementById('chat-form')?.addEventListener('submit', async event => {
    event.preventDefault();
    const input = event.currentTarget.elements.content;
    const content = input.value.trim();
    if (!activeRoom || !content) return;
    const button = event.currentTarget.querySelector('button[type="submit"]');
    button.disabled = true;
    document.getElementById('chat-connection').textContent = '傳送中…';
    try {
      await api(`/chat/rooms/${encodeURIComponent(activeRoom)}/messages/`, {
        method: 'POST', body: JSON.stringify({ content })
      });
      input.value = '';
      await refreshMessages();
      document.getElementById('chat-connection').textContent = '已送出 · 每 5 秒自動更新';
    } catch (error) {
      document.getElementById('chat-connection').textContent = error.message;
    } finally {
      button.disabled = false;
      input.focus();
    }
  });
  const draftKey = 'class_cobuild_draft';
  const title = document.getElementById('cobuild-title');
  const content = document.getElementById('cobuild-content');
  try { const draft = JSON.parse(localStorage.getItem(draftKey) || '{}'); if (draft.title) title.value = draft.title; if (draft.content) content.value = draft.content; } catch { /* Ignore a malformed local draft. */ }
  document.getElementById('cobuild-save')?.addEventListener('click', () => {
    localStorage.setItem(draftKey, JSON.stringify({ title: title.value, content: content.value }));
    document.getElementById('cobuild-saved').textContent = `已儲存於本機 · ${new Date().toLocaleTimeString('zh-TW')}`;
  });
  document.getElementById('ai-form')?.addEventListener('submit', event => {
    event.preventDefault();
    document.getElementById('ai-status').textContent = 'AI 整合目前刻意留空；請由管理員先在後台自訂供應商、URL 與模型。此表單不會送出任何外部請求。';
  });
  if (token()) {
    api('/auth/me/').then(user => { updateAccount(user); return loadRooms(); }).catch(() => { sessionStorage.removeItem(tokenKey); updateAccount(null); });
  } else updateAccount(null);
}
document.addEventListener('DOMContentLoaded', initPlatform);
