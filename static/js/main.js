/*
 * QRVerse - "Scan & Go" JavaScript
 * Fast, Minimal, QR-First UI Interactions
 */

// Document Ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initTooltips();
    
    // Initialize auto-dismiss alerts
    initAlerts();
    
    // Initialize form validation
    initFormValidation();
    
    // Initialize confirmation dialogs
    initConfirmDialogs();
    
    // Initialize QR scan feedback
    initQRFeedback();
    
    // Initialize smooth transitions
    initSmoothTransitions();
    
    // Load unread notification count
    loadUnreadNotificationCount();
});

/**
 * Initialize Bootstrap tooltips
 */
function initTooltips() {
    var tooltipTriggerList = [].slice.call(
        document.querySelectorAll('[data-bs-toggle="tooltip"]')
    );
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Auto-dismiss alerts after 4 seconds
 */
function initAlerts() {
    var alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 4000);
    });
}

/**
 * Initialize smooth page transitions
 */
function initSmoothTransitions() {
    const elements = document.querySelectorAll('.card, .stat-card, .event-card');
    elements.forEach(el => {
        el.classList.add('fade-in');
    });
}

/**
 * QR Code Scan Feedback - Visual Indicators
 */
function initQRFeedback() {
    // Listen for successful QR scans (you'll need to update your QR scanner to dispatch these events)
    document.addEventListener('qr-scan-success', function(e) {
        showSuccessFeedback(e.detail?.message || 'QR Scanned!');
    });
    
    document.addEventListener('qr-scan-error', function(e) {
        showErrorFeedback(e.detail?.message || 'Invalid QR Code');
    });
}

/**
 * Show green success feedback (full screen, fast)
 */
function showSuccessFeedback(message) {
    const feedback = document.createElement('div');
    feedback.className = 'qr-success-feedback';
    feedback.innerHTML = `
        <div class="text-center">
            <i class="fas fa-check-circle" style="font-size: 4rem; color: #00ff41; margin-bottom: 1rem;"></i>
            <h3 style="color: #00ff41; margin: 1rem 0;">${message}</h3>
            <p style="color: #b0b8cc;">Attendance marked!</p>
        </div>
    `;
    document.body.appendChild(feedback);
    
    setTimeout(() => {
        feedback.style.opacity = '0';
        feedback.style.transition = 'opacity 0.3s ease';
        setTimeout(() => feedback.remove(), 300);
    }, 2000);
}

/**
 * Show red error feedback (full screen, fast shake)
 */
function showErrorFeedback(message) {
    const feedback = document.createElement('div');
    feedback.className = 'qr-error-feedback';
    feedback.innerHTML = `
        <div class="text-center">
            <i class="fas fa-times-circle" style="font-size: 4rem; color: #ff4444; margin-bottom: 1rem;"></i>
            <h3 style="color: #ff4444; margin: 1rem 0;">${message}</h3>
            <p style="color: #b0b8cc;">Please try again</p>
        </div>
    `;
    document.body.appendChild(feedback);
    
    setTimeout(() => {
        feedback.style.opacity = '0';
        feedback.style.transition = 'opacity 0.3s ease';
        setTimeout(() => feedback.remove(), 300);
    }, 2000);
}

/**
 * Initialize form validation
 */
function initFormValidation() {
    var forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * Initialize confirmation dialogs for delete actions
 */
function initConfirmDialogs() {
    var deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            var message = this.getAttribute('data-confirm') || 'Are you sure?';
            if (!confirm(message)) {
                event.preventDefault();
            }
        });
    });
}

/**
 * Show loading spinner with dark theme
 */
function showLoading() {
    var overlay = document.createElement('div');
    overlay.className = 'spinner-overlay';
    overlay.id = 'loading-overlay';
    overlay.innerHTML = `
        <div class="spinner-border" role="status" style="color: #ffd700;">
            <span class="visually-hidden">Loading...</span>
        </div>
    `;
    document.body.appendChild(overlay);
}

/**
 * Hide loading spinner
 */
function hideLoading() {
    var overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.remove();
    }
}

/**
 * Format date to locale string
 * @param {string} dateString - Date string to format
 * @returns {string} Formatted date
 */
function formatDate(dateString) {
    var options = { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Format time to locale string
 * @param {string} timeString - Time string to format
 * @returns {string} Formatted time
 */
function formatTime(timeString) {
    var options = { 
        hour: '2-digit', 
        minute: '2-digit' 
    };
    return new Date('1970-01-01T' + timeString).toLocaleTimeString('en-US', options);
}

/**
 * Copy text to clipboard with yellow feedback
 * @param {string} text - Text to copy
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('Copied to clipboard!', 'success');
    }).catch(function(err) {
        console.error('Failed to copy: ', err);
        showToast('Failed to copy', 'error');
    });
}

/**
 * Show toast notification with "Scan & Go" colors
 * @param {string} message - Toast message
 * @param {string} type - Toast type (success, error, warning, info)
 */
function showToast(message, type) {
    var toastContainer = document.getElementById('toast-container');
    
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'position-fixed bottom-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    var bgClass = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    }[type] || 'bg-warning';
    
    var toastId = 'toast-' + Date.now();
    var toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white ${bgClass} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    var toastElement = document.getElementById(toastId);
    var toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

/**
 * Initialize progress bars with data-width attribute
 */
function initProgressBars() {
    var progressBars = document.querySelectorAll('[data-width]');
    progressBars.forEach(function(bar) {
        var width = bar.getAttribute('data-width');
        bar.style.width = width + '%';
    });
}

/**
 * Debounce function for search inputs
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 * @returns {Function} Debounced function
 */
function debounce(func, wait) {
    var timeout;
    return function executedFunction(...args) {
        var later = function() {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Convert event code input to uppercase
 */
document.addEventListener('input', function(e) {
    if (e.target.name === 'event_code') {
        e.target.value = e.target.value.toUpperCase();
    }
});

// Export functions for use in other scripts
window.QRVerse = {
    showLoading: showLoading,
    hideLoading: hideLoading,
    formatDate: formatDate,
    formatTime: formatTime,
    copyToClipboard: copyToClipboard,
    showToast: showToast,
    debounce: debounce
};

/**
 * Load unread notification count via AJAX
 */
function loadUnreadNotificationCount() {
    // Check if user is authenticated by looking for unread-count element
    var unreadCountElement = document.getElementById('unread-count');
    if (!unreadCountElement) return;
    
    fetch('/notifications/unread-count/')
        .then(response => response.json())
        .then(data => {
            var count = data.unread_count;
            unreadCountElement.textContent = count;
            
            // Show/hide badge based on count
            var badge = document.getElementById('unread-badge');
            if (badge) {
                if (count > 0) {
                    badge.style.display = 'inline-block';
                } else {
                    badge.style.display = 'none';
                }
            }
        })
        .catch(error => console.log('Notification count fetch error:', error));
    
    // Refresh notification count every 30 seconds
    setInterval(function() {
        fetch('/notifications/unread-count/')
            .then(response => response.json())
            .then(data => {
                var count = data.unread_count;
                var countElement = document.getElementById('unread-count');
                if (countElement) {
                    countElement.textContent = count;
                    
                    var badge = document.getElementById('unread-badge');
                    if (badge) {
                        if (count > 0) {
                            badge.style.display = 'inline-block';
                        } else {
                            badge.style.display = 'none';
                        }
                    }
                }
            })
            .catch(error => console.log('Notification count refresh error:', error));
    }, 30000);
}
