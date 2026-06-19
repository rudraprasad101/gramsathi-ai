/**
 * GramSathi — API Integration Layer
 * ===================================
 * Centralized API calls with auth token management,
 * standardized error handling, and retry support.
 */

const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:8000/api'
    : 'https://your-production-backend-url.com/api';

/**
 * Global application state — attached to window for cross-file accessibility
 */
window.appState = {
    token: localStorage.getItem('gramsathi_token') || null,
    refreshToken: localStorage.getItem('gramsathi_refresh') || null,
    language: localStorage.getItem('gramsathi_lang') || 'en',
    theme: localStorage.getItem('gramsathi_theme') || 'light',
    user: JSON.parse(localStorage.getItem('gramsathi_user') || 'null'),
    isOnline: navigator.onLine,
    offlineQueue: JSON.parse(localStorage.getItem('gramsathi_offline_queue') || '[]'),
};

/**
 * Core fetch wrapper with auth headers and error handling.
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers,
    };

    // Add auth token ONLY for admin endpoints to prevent breakage in public flows
    if (window.appState.token && endpoint.startsWith('/admin/')) {
        headers['Authorization'] = `Bearer ${window.appState.token}`;
    }

    // Check offline
    if (!navigator.onLine) {
        throw new Error('OFFLINE');
    }

    try {
        const response = await fetch(url, {
            ...options,
            headers,
        });

        // Handle unauthorized globally
        if (response.status === 401 && endpoint.startsWith('/admin/')) {
            adminLogout();
            window.location.reload(); // Force re-login
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            const error = new Error(data.message || 'Request failed');
            error.status = response.status;
            error.data = data;
            throw error;
        }

        return data;
    } catch (err) {
        if (err.message === 'Failed to fetch' || err.message === 'OFFLINE') {
            throw new Error('Network error. Please check your connection.');
        }
        throw err;
    }
}

// ----- Public API Calls -----

/**
 * Ask GramSathi AI a question
 */
async function askSchemeBot(query) {
    return apiRequest('/schemes/ask/', {
        method: 'POST',
        body: JSON.stringify({ query }),
    });
}

/**
 * Generate a compassionate AI rejection explanation (Admin only)
 */
async function getAiRejectionExplanation(data) {
    return apiRequest('/schemes/generate-ai-rejection/', {
        method: 'POST',
        body: JSON.stringify(data),
    });
}


/**
 * Submit a new application (Sathi flow)
 */
async function submitApplication(formData) {
    return apiRequest('/apply/', {
        method: 'POST',
        body: JSON.stringify(formData),
    });
}

/**
 * Track application by tracking ID
 */
async function trackByTrackingId(trackingId) {
    return apiRequest(`/status/${trackingId}/`);
}

/**
 * Track applications by phone number
 */
async function trackByPhone(phone) {
    return apiRequest(`/status/phone/${phone}/`);
}

/**
 * Get list of active schemes
 */
async function getSchemes() {
    return apiRequest('/schemes/');
}

// ----- Auth API Calls -----

/**
 * Admin login — returns JWT tokens
 */
async function adminLogin(username, password) {
    const response = await fetch(`${API_BASE}/auth/login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
    }

    // Store tokens
    window.appState.token = data.access;
    window.appState.refreshToken = data.refresh;
    window.appState.user = { username };
    localStorage.setItem('gramsathi_token', data.access);
    localStorage.setItem('gramsathi_refresh', data.refresh);
    localStorage.setItem('gramsathi_user', JSON.stringify({ username }));

    return data;
}

/**
 * Admin logout — clear tokens
 */
function adminLogout() {
    window.appState.token = null;
    window.appState.refreshToken = null;
    window.appState.user = null;
    localStorage.removeItem('gramsathi_token');
    localStorage.removeItem('gramsathi_refresh');
    localStorage.removeItem('gramsathi_user');
}

// ----- Admin API Calls -----

/**
 * Get all applications (admin, with pagination/filter/search)
 */
async function getAdminApplications(params = {}) {
    const query = new URLSearchParams();
    if (params.status) query.set('status', params.status);
    if (params.search) query.set('search', params.search);
    if (params.page) query.set('page', params.page);
    if (params.page_size) query.set('page_size', params.page_size);

    const queryStr = query.toString();
    return apiRequest(`/admin/applications/${queryStr ? '?' + queryStr : ''}`);
}

/**
 * Update application status (admin)
 */
async function updateApplicationStatus(applicationId, status, remarks = '') {
    return apiRequest(`/admin/update-status/${applicationId}/`, {
        method: 'PUT',
        body: JSON.stringify({ status, remarks }),
    });
}

/**
 * Get audit logs (admin)
 */
async function getAuditLogs(applicationId = null) {
    const query = applicationId ? `?application_id=${applicationId}` : '';
    return apiRequest(`/admin/audit-logs/${query}`);
}

/**
 * Get notifications by phone (public, no auth)
 */
async function getNotifications(phone) {
    const response = await fetch(`${API_BASE}/notifications/${phone}/`, {
        headers: { 'Content-Type': 'application/json' },
    });
    const data = await response.json();
    if (!response.ok) {
        const error = new Error(data.message || 'Request failed');
        error.status = response.status;
        throw error;
    }
    return data;
}

/**
 * Mark a notification as read (public, no auth)
 */
async function markNotificationRead(notificationId) {
    const response = await fetch(`${API_BASE}/notifications/${notificationId}/read/`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
    });
    const data = await response.json();
    if (!response.ok) {
        const error = new Error(data.message || 'Request failed');
        error.status = response.status;
        throw error;
    }
    return data;
}

/**
 * Get unread notification count by phone (public, no auth)
 */
async function getUnreadCount(phone) {
    const response = await fetch(`${API_BASE}/notifications/${phone}/unread-count/`, {
        headers: { 'Content-Type': 'application/json' },
    });
    const data = await response.json();
    if (!response.ok) {
        const error = new Error(data.message || 'Request failed');
        error.status = response.status;
        throw error;
    }
    return data;
}
