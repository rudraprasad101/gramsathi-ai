/**
 * GramSathi — In-App Notification System
 * =======================================
 * Renders a notification bell icon in the navbar with:
 * - Unread count badge
 * - Dropdown panel with notification list
 * - Auto-polling every 10 seconds
 * - Toast popup on new notifications
 * - Mark-as-read on click
 *
 * Phone number is stored in localStorage('gramsathi_notify_phone')
 * and set by track.html / apply.html when the user enters their phone.
 */

const NotifSystem = (() => {
    let pollInterval = null;
    let lastNotifIds = new Set();
    let isDropdownOpen = false;
    let isFirstPoll = true;

    const POLL_INTERVAL_MS = 10000; // 10 seconds
    const STORAGE_KEY = 'gramsathi_notify_phone';

    /**
     * Initialize the notification system.
     * Call this on DOMContentLoaded from any page.
     */
    function init() {
        const phone = localStorage.getItem(STORAGE_KEY);
        renderBellInNavbar();

        if (phone) {
            startPolling(phone);
        }
    }

    /**
     * Set the phone number for notifications and start polling.
     */
    function setPhone(phone) {
        if (!phone || phone.length !== 10) return;
        localStorage.setItem(STORAGE_KEY, phone);
        isFirstPoll = true;
        lastNotifIds.clear();
        startPolling(phone);
    }

    /**
     * Render the bell icon into the navbar (before lang-selector).
     */
    function renderBellInNavbar() {
        const navbar = document.querySelector('.navbar');
        if (!navbar || document.getElementById('notif-bell')) return;

        const bellWrapper = document.createElement('div');
        bellWrapper.id = 'notif-bell';
        bellWrapper.className = 'notif-bell-wrapper';
        bellWrapper.innerHTML = `
            <button class="notif-bell-btn" onclick="NotifSystem.toggleDropdown()" title="Notifications" id="notif-bell-btn">
                <span class="notif-bell-icon">🔔</span>
                <span class="notif-badge hidden" id="notif-badge">0</span>
            </button>
            <div class="notif-dropdown hidden" id="notif-dropdown">
                <div class="notif-dropdown-header">
                    <h4>Notifications</h4>
                    <button class="notif-mark-all" onclick="NotifSystem.markAllRead()" title="Mark all as read">✓ All</button>
                </div>
                <div class="notif-dropdown-body" id="notif-dropdown-body">
                    <div class="notif-empty">
                        <span>🔕</span>
                        <p>No notifications yet</p>
                    </div>
                </div>
            </div>
        `;

        // Insert before lang-selector but wrap them together to fix flex alignment
        const langSelector = navbar.querySelector('.lang-selector');
        if (langSelector) {
            const navActions = document.createElement('div');
            navActions.className = 'nav-actions';
            navActions.style.display = 'flex';
            navActions.style.alignItems = 'center';
            navActions.style.gap = 'var(--space-md)';
            
            navbar.insertBefore(navActions, langSelector);
            navActions.appendChild(bellWrapper);
            navActions.appendChild(langSelector);
        } else {
            navbar.appendChild(bellWrapper);
        }

        // Close dropdown on outside click
        document.addEventListener('click', (e) => {
            if (!bellWrapper.contains(e.target) && isDropdownOpen) {
                closeDropdown();
            }
        });
    }

    /**
     * Toggle the dropdown open/closed.
     */
    function toggleDropdown() {
        if (isDropdownOpen) {
            closeDropdown();
        } else {
            openDropdown();
        }
    }

    function openDropdown() {
        const dropdown = document.getElementById('notif-dropdown');
        if (dropdown) {
            dropdown.classList.remove('hidden');
            dropdown.classList.add('visible');
            isDropdownOpen = true;
        }
    }

    function closeDropdown() {
        const dropdown = document.getElementById('notif-dropdown');
        if (dropdown) {
            dropdown.classList.add('hidden');
            dropdown.classList.remove('visible');
            isDropdownOpen = false;
        }
    }

    /**
     * Start polling for notifications.
     */
    function startPolling(phone) {
        if (pollInterval) clearInterval(pollInterval);

        // Fetch immediately
        fetchNotifications(phone);

        // Then poll
        pollInterval = setInterval(() => {
            fetchNotifications(phone);
        }, POLL_INTERVAL_MS);
    }

    /**
     * Fetch notifications and update the UI.
     */
    async function fetchNotifications(phone) {
        try {
            const response = await getNotifications(phone);
            const notifications = response.data || [];

            // Detect new notifications (not on first load)
            if (!isFirstPoll) {
                const currentIds = new Set(notifications.map(n => n.id));
                for (const notif of notifications) {
                    if (!lastNotifIds.has(notif.id) && !notif.is_read) {
                        showNotifToast(notif);
                    }
                }
            }

            // Update tracked IDs
            lastNotifIds = new Set(notifications.map(n => n.id));
            isFirstPoll = false;

            // Update UI
            renderNotifications(notifications);
            updateBadge(notifications);
        } catch (e) {
            // Silently fail on polling errors
            console.warn('Notification poll failed:', e.message);
        }
    }

    /**
     * Render notifications in the dropdown.
     */
    function renderNotifications(notifications) {
        const body = document.getElementById('notif-dropdown-body');
        if (!body) return;

        if (!notifications || notifications.length === 0) {
            body.innerHTML = `
                <div class="notif-empty">
                    <span>🔕</span>
                    <p>No notifications yet</p>
                </div>
            `;
            return;
        }

        body.innerHTML = notifications.map(n => `
            <div class="notif-item ${n.is_read ? 'read' : 'unread'}" 
                 onclick="NotifSystem.markRead(${n.id}, this)" 
                 id="notif-item-${n.id}">
                <div class="notif-item-icon">${getChannelIcon(n.channel)}</div>
                <div class="notif-item-content">
                    <p class="notif-item-message">${n.message}</p>
                    <span class="notif-item-time">${timeAgo(n.timestamp)}</span>
                </div>
                ${!n.is_read ? '<div class="notif-unread-dot"></div>' : ''}
            </div>
        `).join('');
    }

    /**
     * Update the badge count.
     */
    function updateBadge(notifications) {
        const badge = document.getElementById('notif-badge');
        if (!badge) return;

        const unreadCount = notifications.filter(n => !n.is_read).length;

        if (unreadCount > 0) {
            badge.textContent = unreadCount > 9 ? '9+' : unreadCount;
            badge.classList.remove('hidden');
            // Add pulse animation
            const bellBtn = document.getElementById('notif-bell-btn');
            if (bellBtn) bellBtn.classList.add('has-unread');
        } else {
            badge.classList.add('hidden');
            const bellBtn = document.getElementById('notif-bell-btn');
            if (bellBtn) bellBtn.classList.remove('has-unread');
        }
    }

    /**
     * Mark a single notification as read.
     */
    async function markRead(id, element) {
        try {
            await markNotificationRead(id);
            if (element) {
                element.classList.remove('unread');
                element.classList.add('read');
                const dot = element.querySelector('.notif-unread-dot');
                if (dot) dot.remove();
            }
            // Update badge
            const phone = localStorage.getItem(STORAGE_KEY);
            if (phone) fetchNotifications(phone);
        } catch (e) {
            console.warn('Failed to mark notification as read:', e.message);
        }
    }

    /**
     * Mark all notifications as read.
     */
    async function markAllRead() {
        const items = document.querySelectorAll('.notif-item.unread');
        for (const item of items) {
            const id = item.id.replace('notif-item-', '');
            try {
                await markNotificationRead(parseInt(id));
            } catch (e) {
                console.warn('Failed to mark notification', id, 'as read');
            }
        }
        // Refresh
        const phone = localStorage.getItem(STORAGE_KEY);
        if (phone) fetchNotifications(phone);
    }

    /**
     * Show a toast for a new notification.
     */
    function showNotifToast(notif) {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.className = 'toast toast-notif';
        toast.innerHTML = `
            <span class="toast-icon">🔔</span>
            <div>
                <strong style="font-size: 0.85rem;">New Notification</strong>
                <p style="font-size: 0.85rem; margin-top: 4px; color: var(--text-muted);">${truncate(notif.message, 80)}</p>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">×</button>
        `;

        container.appendChild(toast);

        // Also pulse the bell
        const bellBtn = document.getElementById('notif-bell-btn');
        if (bellBtn) {
            bellBtn.classList.add('notif-pulse');
            setTimeout(() => bellBtn.classList.remove('notif-pulse'), 1000);
        }

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (toast.parentElement) toast.remove();
        }, 5000);
    }

    // ----- Helpers -----

    function getChannelIcon(channel) {
        const icons = { 'SMS': '📱', 'WhatsApp': '💬', 'InApp': '🔔' };
        return icons[channel] || '📩';
    }

    function timeAgo(isoString) {
        const now = new Date();
        const date = new Date(isoString);
        const seconds = Math.floor((now - date) / 1000);

        if (seconds < 60) return 'Just now';
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
        if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
        return `${Math.floor(seconds / 86400)}d ago`;
    }

    function truncate(str, len) {
        return str.length > len ? str.substring(0, len) + '...' : str;
    }

    // Public API
    return {
        init,
        setPhone,
        toggleDropdown,
        markRead,
        markAllRead,
    };
})();

// Auto-initialize on DOM ready
document.addEventListener('DOMContentLoaded', NotifSystem.init);
