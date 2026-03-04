/**
 * Alerts System - ระบบแจ้งเตือนแบบ Realtime
 */

// Current alerts state
let currentAlerts = [];
let alertListeners = [];

// Initialize alerts
function initAlerts() {
    // Load initial data from realtime
    const data = window.getRealtimeData ? window.getRealtimeData() : { alerts: [] };
    currentAlerts = data.alerts;
    
    // Subscribe to realtime updates
    if (window.addRealtimeListener) {
        window.addRealtimeListener((type, data) => {
            if (type === 'alert') {
                handleNewAlert(data);
            } else if (type === 'stats') {
                updateAlertStats(data);
            }
        });
    }
    
    // Initial render
    renderAlerts(currentAlerts);
}

// Handle new alert
function handleNewAlert(alert) {
    // Add to current alerts
    currentAlerts.unshift(alert);
    if (currentAlerts.length > 50) {
        currentAlerts.pop();
    }
    
    // Play sound for critical alerts
    if (alert.severity === 'critical') {
        playAlertSound();
    }
    
    // Show in-app notification
    showInAppAlert(alert);
    
    // Re-render if on alerts view
    const alertsView = document.getElementById('alerts-view');
    if (alertsView && alertsView.classList.contains('active')) {
        renderAlerts(currentAlerts);
    }
    
    // Notify listeners
    alertListeners.forEach(callback => callback(alert));
}

// Play alert sound
function playAlertSound() {
    const audio = new Audio('/assets/alert.mp3');
    audio.volume = 0.5;
    audio.play().catch(e => console.log('Audio play failed:', e));
}

// Show in-app notification
function showInAppAlert(alert) {
    const container = document.getElementById('alert-notifications') || document.body;
    
    const notification = document.createElement('div');
    notification.className = `alert-notification ${alert.severity}`;
    notification.innerHTML = `
        <div class="alert-notification-icon">
            <i class="fas fa-exclamation-triangle"></i>
        </div>
        <div class="alert-notification-content">
            <h4>${escapeHtml(alert.title)}</h4>
            <p>${escapeHtml(alert.description)}</p>
            <span class="alert-location">
                <i class="fas fa-map-marker-alt"></i> ${escapeHtml(alert.location)}
            </span>
        </div>
        <button class="alert-notification-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add click to view on map
    notification.addEventListener('click', (e) => {
        if (!e.target.closest('.alert-notification-close')) {
            switchView('map');
            // Center map on alert location
            if (window.map && alert.latitude && alert.longitude) {
                window.map.setView([alert.latitude, alert.longitude], 12);
            }
        }
    });
    
    container.appendChild(notification);
    
    // Auto remove after 10 seconds (except critical)
    if (alert.severity !== 'critical') {
        setTimeout(() => {
            notification.style.opacity = '0';
            setTimeout(() => notification.remove(), 300);
        }, 10000);
    }
}

// Render alerts list
function renderAlerts(alerts, filter = 'all') {
    const container = document.getElementById('alerts-list');
    if (!container) return;
    
    let filtered = alerts;
    if (filter !== 'all') {
        filtered = alerts.filter(a => a.severity === filter);
    }
    
    // Filter active alerts only
    filtered = filtered.filter(a => a.is_active);
    
    if (filtered.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-check-circle" style="font-size: 3rem; color: var(--accent-green); margin-bottom: 1rem;"></i>
                <p>ไม่มีการแจ้งเตือนที่ใช้งานอยู่</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = filtered.map(alert => `
        <div class="alert-item ${alert.severity}" data-id="${alert.id}">
            <div class="alert-icon">
                <i class="fas ${getAlertIcon(alert.alert_type)}"></i>
            </div>
            <div class="alert-content">
                <div class="alert-header">
                    <h4>${escapeHtml(alert.title)}</h4>
                    <span class="alert-time">${formatTime(alert.created_at)}</span>
                </div>
                <p>${escapeHtml(alert.description)}</p>
                <div class="alert-meta">
                    <span class="alert-location" onclick="showAlertOnMap('${alert.id}')">
                        <i class="fas fa-map-marker-alt"></i> ${escapeHtml(alert.location)}
                    </span>
                    <span class="severity-badge ${alert.severity}">${alert.severity}</span>
                    <button class="btn-resolve" onclick="resolveAlert('${alert.id}')">
                        <i class="fas fa-check"></i> เสร็จสิ้น
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

// Show alert on map
function showAlertOnMap(alertId) {
    const alert = currentAlerts.find(a => a.id == alertId);
    if (!alert) return;
    
    switchView('map');
    
    setTimeout(() => {
        if (window.map && alert.latitude && alert.longitude) {
            window.map.setView([alert.latitude, alert.longitude], 14);
            
            // Open popup
            const marker = L.marker([alert.latitude, alert.longitude]).addTo(window.map);
            marker.bindPopup(`
                <div class="alert-popup ${alert.severity}">
                    <h4>${escapeHtml(alert.title)}</h4>
                    <p>${escapeHtml(alert.description)}</p>
                    <span class="time">${formatTime(alert.created_at)}</span>
                </div>
            `).openPopup();
        }
    }, 500);
}

// Resolve alert
function resolveAlert(alertId) {
    const alert = currentAlerts.find(a => a.id == alertId);
    if (alert) {
        alert.is_active = false;
        renderAlerts(currentAlerts, getCurrentFilter());
    }
}

// Get current filter
function getCurrentFilter() {
    const activeBtn = document.querySelector('.alert-filter.active');
    return activeBtn ? activeBtn.dataset.severity : 'all';
}

// Get alert icon
function getAlertIcon(type) {
    const icons = {
        disaster: 'fa-house-damage',
        health: 'fa-heartbeat',
        security: 'fa-shield-alt',
        economy: 'fa-chart-line',
        social: 'fa-users',
        general: 'fa-bell'
    };
    return icons[type] || 'fa-bell';
}

// Update alert stats
function updateAlertStats(stats) {
    const el = document.getElementById('stat-active-alerts');
    if (el) {
        el.textContent = stats.activeAlerts || 0;
    }
}

// Add alert listener
function addAlertListener(callback) {
    alertListeners.push(callback);
}

// Filter handlers
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.alert-filter').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.alert-filter').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            renderAlerts(currentAlerts, btn.dataset.severity);
        });
    });
});

// Export
window.initAlerts = initAlerts;
window.renderAlerts = renderAlerts;
window.showAlertOnMap = showAlertOnMap;
window.resolveAlert = resolveAlert;
window.addAlertListener = addAlertListener;
