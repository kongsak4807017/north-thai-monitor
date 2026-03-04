/**
 * North Thailand News Monitor - Dashboard Specific Functions
 */

// Initialize dashboard-specific features
document.addEventListener('DOMContentLoaded', () => {
    initAlertFilters();
    initSocialPlatformFilters();
});

// Alert Filters
function initAlertFilters() {
    const filters = document.querySelectorAll('.alert-filter');
    
    filters.forEach(filter => {
        filter.addEventListener('click', () => {
            // Update active state
            filters.forEach(f => f.classList.remove('active'));
            filter.classList.add('active');
            
            // Filter alerts
            const severity = filter.dataset.severity;
            filterAlerts(severity);
        });
    });
}

function filterAlerts(severity) {
    const container = document.getElementById('alerts-list');
    if (!container) return;
    
    let filtered = appState.alerts;
    
    if (severity !== 'all') {
        filtered = appState.alerts.filter(a => a.severity === severity);
    }
    
    renderAlerts(filtered);
}

// Social Platform Filters
function initSocialPlatformFilters() {
    const buttons = document.querySelectorAll('.platform-btn');
    
    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            buttons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            const platform = btn.dataset.platform;
            filterSocialPosts(platform);
        });
    });
    
    // Sidebar social tabs
    const tabs = document.querySelectorAll('.social-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            
            const platform = tab.dataset.platform;
            filterSocialSidebar(platform);
        });
    });
}

function filterSocialPosts(platform) {
    const container = document.getElementById('social-grid');
    if (!container) return;
    
    // In a real app, this would filter actual data
    // For demo, we'll just reload with platform parameter
    loadSocialFeed();
}

function filterSocialSidebar(platform) {
    const container = document.getElementById('social-feed');
    if (!container) return;
    
    // Update the sidebar feed based on platform
    loadSocialFeedPreview();
}

// Real-time updates simulation
function simulateRealtimeUpdates() {
    // Simulate new alerts coming in
    setInterval(() => {
        const shouldAdd = Math.random() > 0.9; // 10% chance every interval
        
        if (shouldAdd && appState.alerts) {
            const newAlert = generateRandomAlert();
            appState.alerts.unshift(newAlert);
            
            // Show notification
            showNotification(newAlert);
            
            // Update UI if on alerts view
            if (appState.currentView === 'alerts') {
                renderAlerts(appState.alerts);
            }
        }
    }, 30000); // Check every 30 seconds
}

function generateRandomAlert() {
    const provinces = Object.keys(PROVINCE_COORDS);
    const types = ['disaster', 'health', 'security'];
    const severities = ['critical', 'high', 'medium'];
    
    const templates = [
        { type: 'disaster', title: 'เตือนภัยน้ำท่วม', desc: 'ระดับน้ำในแม่น้ำเพิ่มสูงขึ้น' },
        { type: 'disaster', title: 'แจ้งเหตุดินถล่ม', desc: 'เกิดดินถล่มบริเวณภูเขา' },
        { type: 'health', title: 'เตือน PM2.5', desc: 'ค่าฝุ่นเกินมาตรฐาน' },
        { type: 'security', title: 'อุบัติเหตุรถยนต์', desc: 'รถเสียหลักตกข้างทาง' }
    ];
    
    const template = templates[Math.floor(Math.random() * templates.length)];
    const province = provinces[Math.floor(Math.random() * provinces.length)];
    
    return {
        id: Date.now(),
        title: `${template.title} - ${getProvinceName(province)}`,
        description: template.desc,
        alert_type: template.type,
        severity: severities[Math.floor(Math.random() * severities.length)],
        province: province,
        created_at: new Date().toISOString(),
        is_active: true
    };
}

function showNotification(alert) {
    // Browser notification
    if (Notification.permission === 'granted') {
        new Notification('North Thai Monitor Alert', {
            body: alert.title,
            icon: '/assets/icon.png'
        });
    }
    
    // In-app notification
    const notification = document.createElement('div');
    notification.className = `notification ${alert.severity}`;
    notification.innerHTML = `
        <i class="fas fa-bell"></i>
        <span>${escapeHtml(alert.title)}</span>
        <button onclick="this.parentElement.remove()"><i class="fas fa-times"></i></button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Request notification permission
document.addEventListener('DOMContentLoaded', () => {
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
    
    // Start realtime simulation
    simulateRealtimeUpdates();
});

// Export functions
window.filterAlerts = filterAlerts;
window.filterSocialPosts = filterSocialPosts;

// Add notification styles
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    .notification {
        position: fixed;
        top: 80px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        z-index: 3000;
        animation: slideIn 0.3s ease;
        max-width: 400px;
    }
    
    .notification.critical {
        background: rgba(220, 38, 38, 0.95);
        color: white;
        border: 1px solid #f87171;
    }
    
    .notification.high {
        background: rgba(234, 88, 12, 0.95);
        color: white;
        border: 1px solid #fb923c;
    }
    
    .notification.medium {
        background: rgba(202, 138, 4, 0.95);
        color: white;
        border: 1px solid #facc15;
    }
    
    .notification button {
        background: none;
        border: none;
        color: inherit;
        cursor: pointer;
        margin-left: 0.5rem;
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    /* Map custom styles */
    .leaflet-popup-content-wrapper {
        border-radius: 8px;
        padding: 0;
    }
    
    .leaflet-popup-content {
        margin: 0;
        padding: 10px;
    }
    
    .leaflet-container {
        font-family: 'Kanit', sans-serif;
    }
    
    .current-location {
        animation: pulse 2s infinite;
    }
`;
document.head.appendChild(notificationStyles);
