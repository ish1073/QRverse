/*
 * QRVerse Real-Time Updates Module
 * AJAX-based polling for live UI updates without WebSockets
 */

const QRVerseRealtime = (function() {
    'use strict';

    // Configuration
    const config = {
        dashboardPollInterval: 10000,  // 10 seconds for dashboard
        eventDetailPollInterval: 5000,  // 5 seconds for event detail
        scanFeedbackDuration: 3000,     // 3 seconds for scan feedback
    };

    // State
    let dashboardPollTimer = null;
    let eventDetailPollTimer = null;

    /**
     * Initialize real-time updates for dashboard
     */
    function initDashboard() {
        const dashboardStats = document.querySelector('[data-realtime="dashboard-stats"]');
        if (!dashboardStats) return;

        // Initial load
        refreshDashboardStats();

        // Start polling
        dashboardPollTimer = setInterval(refreshDashboardStats, config.dashboardPollInterval);

        // Show refresh indicator
        showRefreshIndicator();

        console.log('QRVerse Realtime: Dashboard polling started');
    }

    /**
     * Refresh dashboard statistics via AJAX
     */
    function refreshDashboardStats() {
        fetch('/events/api/dashboard-stats/', {
            method: 'GET',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateDashboardUI(data.stats);
                pulseRefreshIndicator();
            }
        })
        .catch(error => {
            console.log('Dashboard refresh error:', error);
        });
    }

    /**
     * Update dashboard UI with new stats
     */
    function updateDashboardUI(stats) {
        // Update stat cards with animation
        Object.keys(stats).forEach(key => {
            const element = document.querySelector(`[data-stat="${key}"]`);
            if (element) {
                const currentValue = parseInt(element.textContent) || 0;
                const newValue = stats[key];
                
                if (currentValue !== newValue) {
                    animateValue(element, currentValue, newValue);
                }
            }
        });
    }

    /**
     * Animate number change
     */
    function animateValue(element, start, end) {
        const duration = 500;
        const startTime = performance.now();
        
        element.style.transition = 'transform 0.2s, color 0.2s';
        element.style.transform = 'scale(1.1)';
        element.style.color = '#ffd700';

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const current = Math.floor(start + (end - start) * progress);
            element.textContent = current;

            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                element.style.transform = 'scale(1)';
                element.style.color = '';
            }
        }

        requestAnimationFrame(update);
    }

    /**
     * Initialize real-time updates for event detail page
     */
    function initEventDetail(eventId) {
        if (!eventId) return;

        // Initial load
        refreshEventStats(eventId);

        // Start polling
        eventDetailPollTimer = setInterval(() => {
            refreshEventStats(eventId);
        }, config.eventDetailPollInterval);

        console.log('QRVerse Realtime: Event detail polling started for event', eventId);
    }

    /**
     * Refresh event statistics via AJAX
     */
    function refreshEventStats(eventId) {
        fetch(`/events/api/event-stats/${eventId}/`, {
            method: 'GET',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateEventDetailUI(data);
            }
        })
        .catch(error => {
            console.log('Event stats refresh error:', error);
        });
    }

    /**
     * Update event detail UI with new stats
     */
    function updateEventDetailUI(data) {
        // Update registered count
        const registeredEl = document.querySelector('[data-stat="registered_count"]');
        if (registeredEl) {
            const current = parseInt(registeredEl.textContent) || 0;
            if (current !== data.registered_count) {
                animateValue(registeredEl, current, data.registered_count);
            }
        }

        // Update attendance count
        const attendanceEl = document.querySelector('[data-stat="attendance_count"]');
        if (attendanceEl) {
            const current = parseInt(attendanceEl.textContent) || 0;
            if (current !== data.attendance_count) {
                animateValue(attendanceEl, current, data.attendance_count);
            }
        }

        // Update progress bar
        const progressBar = document.querySelector('[data-stat="registration_progress"]');
        if (progressBar && data.registration_percent !== undefined) {
            progressBar.style.width = data.registration_percent + '%';
            const percentText = progressBar.querySelector('span');
            if (percentText) {
                percentText.textContent = data.registration_percent + '%';
            }
        }
    }

    /**
     * Show QR scan success feedback - full screen overlay
     */
    function showScanSuccess(message, eventTitle) {
        const overlay = document.createElement('div');
        overlay.className = 'realtime-feedback realtime-success';
        overlay.innerHTML = `
            <div class="feedback-content">
                <div class="feedback-icon">
                    <i class="fas fa-check-circle"></i>
                </div>
                <h2>Success!</h2>
                <p class="feedback-message">${message || 'Attendance marked successfully!'}</p>
                ${eventTitle ? `<p class="feedback-event">${eventTitle}</p>` : ''}
                <div class="feedback-progress"></div>
            </div>
        `;
        
        document.body.appendChild(overlay);
        
        // Trigger animation
        requestAnimationFrame(() => {
            overlay.classList.add('show');
        });

        // Dispatch custom event for other modules
        document.dispatchEvent(new CustomEvent('qr-scan-success', {
            detail: { message, eventTitle }
        }));

        // Auto-remove
        setTimeout(() => {
            overlay.classList.remove('show');
            setTimeout(() => overlay.remove(), 300);
        }, config.scanFeedbackDuration);
    }

    /**
     * Show QR scan failure feedback - full screen overlay
     */
    function showScanFailure(message) {
        const overlay = document.createElement('div');
        overlay.className = 'realtime-feedback realtime-error';
        overlay.innerHTML = `
            <div class="feedback-content">
                <div class="feedback-icon">
                    <i class="fas fa-times-circle"></i>
                </div>
                <h2>Error</h2>
                <p class="feedback-message">${message || 'Failed to mark attendance'}</p>
                <p class="feedback-hint">Please try again</p>
                <div class="feedback-progress"></div>
            </div>
        `;
        
        document.body.appendChild(overlay);
        
        // Trigger animation with shake
        requestAnimationFrame(() => {
            overlay.classList.add('show');
            overlay.querySelector('.feedback-content').classList.add('shake');
        });

        // Dispatch custom event
        document.dispatchEvent(new CustomEvent('qr-scan-error', {
            detail: { message }
        }));

        // Auto-remove
        setTimeout(() => {
            overlay.classList.remove('show');
            setTimeout(() => overlay.remove(), 300);
        }, config.scanFeedbackDuration);
    }

    /**
     * Show refresh indicator in corner
     */
    function showRefreshIndicator() {
        if (document.getElementById('realtime-indicator')) return;

        const indicator = document.createElement('div');
        indicator.id = 'realtime-indicator';
        indicator.innerHTML = `
            <i class="fas fa-sync-alt"></i>
            <span>Live</span>
        `;
        indicator.title = 'Auto-refreshing every ' + (config.dashboardPollInterval / 1000) + ' seconds';
        document.body.appendChild(indicator);
    }

    /**
     * Pulse the refresh indicator
     */
    function pulseRefreshIndicator() {
        const indicator = document.getElementById('realtime-indicator');
        if (indicator) {
            indicator.classList.add('pulse');
            setTimeout(() => indicator.classList.remove('pulse'), 500);
        }
    }

    /**
     * Stop all polling
     */
    function stopPolling() {
        if (dashboardPollTimer) {
            clearInterval(dashboardPollTimer);
            dashboardPollTimer = null;
        }
        if (eventDetailPollTimer) {
            clearInterval(eventDetailPollTimer);
            eventDetailPollTimer = null;
        }
        console.log('QRVerse Realtime: Polling stopped');
    }

    /**
     * Update configuration
     */
    function setConfig(key, value) {
        if (config.hasOwnProperty(key)) {
            config[key] = value;
        }
    }

    // Public API
    return {
        initDashboard: initDashboard,
        initEventDetail: initEventDetail,
        showScanSuccess: showScanSuccess,
        showScanFailure: showScanFailure,
        refreshDashboardStats: refreshDashboardStats,
        refreshEventStats: refreshEventStats,
        stopPolling: stopPolling,
        setConfig: setConfig
    };
})();

// Export for global access
window.QRVerseRealtime = QRVerseRealtime;
