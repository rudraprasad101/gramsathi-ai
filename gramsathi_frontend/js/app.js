/**
 * GramSathi — Application Logic (Optimized)
 * ========================================
 * Handles: language switching, toast notifications, loading spinners,
 * offline detection, and voice input.
 */

// 1. SAFE STATE INITIALIZATION
// Ensure window.appState is initialized (it should be if api.js loaded)
window.appState = window.appState || {
    language: localStorage.getItem('gramsathi_lang') || 'en',
    theme: localStorage.getItem('gramsathi_theme') || 'light',
    isOnline: navigator.onLine,
    offlineQueue: JSON.parse(localStorage.getItem('gramsathi_offline_queue')) || []
};

// Local alias for cleaner code
const appState = window.appState;

// Global translation cache
let translations = {};

// ----- Initialization -----

async function initApp() {
    // 1. Load Translations first
    await loadTranslations();

    // 2. Initial Render
    setLanguage(window.appState.language);
    setTheme(window.appState.theme);
    setupOfflineDetection();

    // Event Delegation for Language Switcher
    const langSelector = document.querySelector('.lang-selector');
    if (langSelector) {
        langSelector.addEventListener('click', (e) => {
            if (e.target.classList.contains('lang-btn')) {
                setLanguage(e.target.dataset.lang);
            }
        });
    }
}

/**
 * Fetch translations from JSON file
 */
async function loadTranslations() {
    try {
        const response = await fetch(`js/translations.json?v=${new Date().getTime()}`);
        if (!response.ok) throw new Error('Failed to load translations.json');
        translations = await response.json();
    } catch (error) {
        console.error('GramSathi: Translation system failure:', error);
        // Fallback or empty object to prevent crashes
        translations = { en: {} };
    }
}

// ----- Language System -----

function setLanguage(lang) {
    window.appState.language = lang;
    localStorage.setItem('gramsathi_lang', lang);

    // Apply language class to root for CSS targeting (e.g., lang-or)
    document.documentElement.setAttribute('lang', lang);
    document.documentElement.classList.remove('lang-en', 'lang-or', 'lang-sam');
    document.documentElement.classList.add(`lang-${lang}`);

    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.lang === lang);
    });

    const tData = translations[lang] || translations['en'] || {};

    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.dataset.i18n;
        const translatedValue = t(key);
        
        if (translatedValue && translatedValue !== key) {
            if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
                el.placeholder = translatedValue;
            } else {
                el.innerHTML = translatedValue;
            }
        }
    });

    // Dispatch custom event so dynamic components (like the Admin table or Scheme list) can re-render
    window.dispatchEvent(new CustomEvent('languageChanged', { detail: { lang } }));
}

function setTheme(theme) {
    appState.theme = theme;
    localStorage.setItem('gramsathi_theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
    
    const themeIcons = document.querySelectorAll('.theme-icon');
    themeIcons.forEach(icon => {
        icon.textContent = theme === 'dark' ? '☀️' : '🌙';
    });
}

function toggleTheme() {
    setTheme(appState.theme === 'dark' ? 'light' : 'dark');
}

// Optimized translation lookup using Optional Chaining
function t(key) {
    const lang = window.appState.language;
    const parts = key.split('.');
    let val = translations[lang] || translations['en'];
    
    for (const part of parts) {
        if (!val || !val[part]) return translations['en']?.[key] || key;
        val = val[part];
    }
    return val;
}

// ----- Toast Notifications -----

function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;

    // Safer DOM creation (avoids inline onclick scripts)
    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || icons.info}</span>
        <span>${message}</span>
        <button class="toast-close">&times;</button>
    `;

    toast.querySelector('.toast-close').addEventListener('click', () => toast.remove());
    container.appendChild(toast);

    setTimeout(() => {
        if (document.body.contains(toast)) toast.remove();
    }, 4000);
}

// ----- Loading Spinner -----

function showSpinner() {
    if (document.getElementById('spinner-overlay')) return;
    const overlay = document.createElement('div');
    overlay.id = 'spinner-overlay';
    overlay.className = 'spinner-overlay';
    overlay.innerHTML = '<div class="spinner"></div>';
    document.body.appendChild(overlay);
}

function hideSpinner() {
    document.getElementById('spinner-overlay')?.remove();
}

// ----- Offline Detection -----

function setupOfflineDetection() {
    const banner = document.getElementById('offline-banner');
    if (!banner) return;

    function updateOnlineStatus() {
        appState.isOnline = navigator.onLine;
        banner.classList.toggle('visible', !appState.isOnline);

        if (appState.isOnline) {
            banner.textContent = '';
            processOfflineQueue();
        } else {
            banner.textContent = t('offlineMsg');
        }
    }

    window.addEventListener('online', updateOnlineStatus);
    window.addEventListener('offline', updateOnlineStatus);
    updateOnlineStatus(); // Trigger check on load
}

function queueOfflineSubmission(data) {
    appState.offlineQueue.push(data);
    localStorage.setItem('gramsathi_offline_queue', JSON.stringify(appState.offlineQueue));
    showToast(t('offlineMsg'), 'warning');
}

async function processOfflineQueue() {
    if (!appState.offlineQueue || appState.offlineQueue.length === 0) return;

    // Process a copy of the queue to prevent loop mutation issues
    const queueToProcess = [...appState.offlineQueue];
    appState.offlineQueue = [];
    localStorage.removeItem('gramsathi_offline_queue');

    for (const item of queueToProcess) {
        try {
            await submitApplication(item); // Ensure this exists in your api.js
            showToast('Queued application submitted successfully!', 'success');
        } catch (e) {
            console.error('GramSathi: Failed to submit queued item:', e);
            // Re-queue the failed item
            queueOfflineSubmission(item);
        }
    }
}

// ----- Voice Input (Web Speech API) -----

function startVoiceInput(inputId, btn) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        showToast('Voice input is not supported in this browser.', 'warning');
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = appState.language === 'en' ? 'en-IN' : 'or-IN';
    recognition.interimResults = false;

    btn.classList.add('recording');

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        document.getElementById(inputId).value = transcript;
        btn.classList.remove('recording');
        showToast(`Voice captured: ${transcript}`, 'success');
    };

    recognition.onerror = (event) => {
        btn.classList.remove('recording');
        showToast(`Voice input failed: ${event.error}`, 'error');
    };

    recognition.onend = () => {
        btn.classList.remove('recording');
    };

    recognition.start();
}

// ----- Form Validation -----

function validateField(inputId, regex, errorKey) {
    const input = document.getElementById(inputId);
    if (!input) return false;

    const group = input.closest('.form-group');
    const value = input.value.trim();

    if (!regex.test(value)) {
        group?.classList.add('invalid');
        const errorEl = group?.querySelector('.error-text');
        if (errorEl) errorEl.textContent = t(errorKey);
        return false;
    }

    group?.classList.remove('invalid');
    return true;
}

function clearValidation(inputId) {
    document.getElementById(inputId)?.closest('.form-group')?.classList.remove('invalid');
}

// ----- Helpers -----

function formatDate(isoString) {
    if (!isoString) return '—';
    const date = new Date(isoString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric', month: 'short', day: 'numeric',
        hour: '2-digit', minute: '2-digit',
    });
}

function getStatusBadge(status) {
    const badges = {
        'Pending': { class: 'badge-pending', icon: '⏳' },
        'Approved': { class: 'badge-approved', icon: '✅' },
        'Rejected': { class: 'badge-rejected', icon: '❌' },
    };
    const config = badges[status] || { class: '', icon: '📌' };
    
    // Attempt to translate the status string (e.g., "Pending" -> t("pending"))
    const translatedStatus = t(status.toLowerCase()) || status;
    
    return `<span class="badge ${config.class}">${config.icon} ${translatedStatus}</span>`;
}

/**
 * Translates a scheme name from the backend into the localized regional name
 */
function translateScheme(name) {
    if (!name) return '';
    // Look up in the schemes nested object (e.g., schemes["PM Awas Yojana"].name)
    const translated = t(`schemes.${name}.name`);
    return (translated && translated !== `schemes.${name}.name`) ? translated : name;
}

async function withRetry(apiCall, retryBtn) {
    try {
        showSpinner();
        const result = await apiCall();
        hideSpinner();
        return result;
    } catch (err) {
        hideSpinner();
        const msg = err.message || '';

        if (msg.includes('Network') || msg.includes('OFFLINE')) {
            showToast(t('networkError'), 'error');
            if (retryBtn) retryBtn.classList.remove('hidden');
        } else if (err.status === 401) {
            showToast(t('error') + ': Unauthorized. Please login again.', 'error');
            if (typeof adminLogout === 'function') adminLogout();
        } else {
            showToast(msg || t('error'), 'error');
        }
        throw err;
    }
}

// ----- AI Chat Integration -----

function initChatBot() {
    const sendBtn = document.getElementById('chat-send-btn');
    const chatInput = document.getElementById('chat-input');
    const chatBox = document.getElementById('chat-box');

    if (!sendBtn || !chatInput || !chatBox) return;

    const appendMessage = (text, sender) => {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}`;

        const iconMap = {
            'user': `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`,
            'bot': `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>`
        };

        const iconHtml = `<div class="message-icon">${iconMap[sender.startsWith('bot') ? 'bot' : 'user']}</div>`;
        const bodyDiv = document.createElement('div');
        bodyDiv.className = 'message-body';

        if (sender.startsWith('bot')) {
            // Render markdown for bot responses
            if (typeof marked !== 'undefined') {
                marked.setOptions({ breaks: true, gfm: true });
                bodyDiv.innerHTML = marked.parse(text);
                // Open all links in a new tab safely
                bodyDiv.querySelectorAll('a').forEach(a => {
                    a.target = '_blank';
                    a.rel = 'noopener noreferrer';
                });
            } else {
                bodyDiv.textContent = text;
            }
        } else {
            // User messages: plain text only (XSS-safe)
            bodyDiv.textContent = text;
        }

        msgDiv.innerHTML = iconHtml;
        msgDiv.appendChild(bodyDiv);

        chatBox.appendChild(msgDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    };

    const handleSend = async () => {
        const query = chatInput.value.trim();
        if (!query) return;

        // User message
        appendMessage(query, 'user');
        chatInput.value = '';

        // Bot loading
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'message bot loading';
        loadingDiv.innerHTML = `
            <div class="message-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg></div>
            <div class="message-body">...</div>
        `;
        chatBox.appendChild(loadingDiv);
        chatBox.scrollTop = chatBox.scrollHeight;

        try {
            const response = await askSchemeBot(query);
            chatBox.removeChild(loadingDiv);
            appendMessage(response.data.answer, 'bot');
        } catch (error) {
            chatBox.removeChild(loadingDiv);
            appendMessage('Sorry, I am currently offline or unable to answer.', 'bot error');
            console.error('Chat error:', error);
        }
    };

    sendBtn.addEventListener('click', handleSend);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSend();
    });
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    initApp();
    initChatBot();
});