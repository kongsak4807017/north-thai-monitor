/**
 * Memory Log Viewer - แสดงประวัติการ Crawl/Scrape
 */

// Log Viewer State
let logState = {
    logs: [],
    stats: null,
    filter: {
        source_type: '',
        source_name: '',
        status: '',
        hours: 24
    },
    autoRefresh: true
};

// Initialize Log Viewer
function initMemoryLog() {
    console.log('📋 Initializing Memory Log Viewer...');
    loadLogStats();
    loadLogs();
    
    // Auto refresh every 30 seconds
    if (logState.autoRefresh) {
        setInterval(() => {
            if (document.getElementById('log-viewer')?.classList.contains('active')) {
                loadLogs();
                loadLogStats();
            }
        }, 30000);
    }
}

// Load Log Statistics
async function loadLogStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/logs/crawl/stats?hours=${logState.filter.hours}`);
        if (response.ok) {
            const data = await response.json();
            logState.stats = data.stats;
            renderLogStats(data.stats);
        }
    } catch (error) {
        console.error('Error loading log stats:', error);
    }
}

// Load Logs
async function loadLogs() {
    try {
        const params = new URLSearchParams();
        if (logState.filter.source_type) params.append('source_type', logState.filter.source_type);
        if (logState.filter.source_name) params.append('source_name', logState.filter.source_name);
        if (logState.filter.status) params.append('status', logState.filter.status);
        params.append('hours', logState.filter.hours);
        params.append('limit', '100');
        
        const response = await fetch(`${API_BASE_URL}/logs/crawl?${params}`);
        if (response.ok) {
            const data = await response.json();
            logState.logs = data.logs;
            renderLogs(data.logs);
        }
    } catch (error) {
        console.error('Error loading logs:', error);
    }
}

// Render Statistics
function renderLogStats(stats) {
    const container = document.getElementById('log-stats');
    if (!container) return;
    
    container.innerHTML = `
        <div class="log-stats-grid">
            <div class="log-stat-card">
                <div class="stat-value">${stats.total_crawls || 0}</div>
                <div class="stat-label">Total Crawls</div>
            </div>
            <div class="log-stat-card success">
                <div class="stat-value">${stats.success_count || 0}</div>
                <div class="stat-label">Success</div>
            </div>
            <div class="log-stat-card error">
                <div class="stat-value">${stats.error_count || 0}</div>
                <div class="stat-label">Errors</div>
            </div>
            <div class="log-stat-card">
                <div class="stat-value">${stats.total_posts || 0}</div>
                <div class="stat-label">Posts</div>
            </div>
            <div class="log-stat-card">
                <div class="stat-value">${stats.success_rate || 0}%</div>
                <div class="stat-label">Success Rate</div>
            </div>
        </div>
        
        ${stats.sources ? `
        <div class="log-sources">
            <h4>Sources</h4>
            ${Object.entries(stats.sources).map(([key, data]) => `
                <div class="log-source-item">
                    <span class="source-name">${key}</span>
                    <span class="source-count">${data.count} crawls</span>
                    <span class="source-posts">${data.posts} posts</span>
                    ${data.errors > 0 ? `<span class="source-errors">${data.errors} errors</span>` : ''}
                </div>
            `).join('')}
        </div>
        ` : ''}
    `;
}

// Render Logs
function renderLogs(logs) {
    const container = document.getElementById('log-list');
    if (!container) return;
    
    if (logs.length === 0) {
        container.innerHTML = `
            <div class="log-empty">
                <i class="fas fa-inbox"></i>
                <p>No logs found</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = logs.map(log => {
        const time = new Date(log.timestamp).toLocaleTimeString('th-TH');
        const statusClass = log.status === 'success' ? 'success' : 
                          log.status === 'error' ? 'error' : 'warning';
        const icon = log.source_type === 'facebook' ? 'fab fa-facebook' : 
                    log.source_type === 'rss' ? 'fas fa-rss' : 'fas fa-globe';
        
        // Build posts preview
        let postsPreview = '';
        if (log.posts && log.posts.length > 0) {
            postsPreview = `
                <div class="log-posts-preview">
                    ${log.posts.slice(0, 3).map(post => `
                        <div class="log-post-item">
                            <div class="post-content">${escapeHtml(post.content?.substring(0, 80) || post.title || 'No content')}...</div>
                            ${post.url ? `<a href="${post.url}" target="_blank" class="post-link" onclick="event.stopPropagation()">
                                <i class="fas fa-external-link-alt"></i> Open
                            </a>` : ''}
                        </div>
                    `).join('')}
                    ${log.total_posts > 3 ? `<div class="more-posts">+${log.total_posts - 3} more posts</div>` : ''}
                </div>
            `;
        }
        
        return `
            <div class="log-item ${statusClass}" onclick="toggleLogDetail('${log.timestamp}')">
                <div class="log-header">
                    <div class="log-icon ${log.source_type}">
                        <i class="${icon}"></i>
                    </div>
                    <div class="log-info">
                        <div class="log-source">
                            <span class="source-type">${log.source_type.toUpperCase()}</span>
                            <span class="source-name">${log.source_name}</span>
                            <span class="log-status ${statusClass}">${log.status}</span>
                        </div>
                        <div class="log-message">${escapeHtml(log.message)}</div>
                    </div>
                    <div class="log-meta">
                        <span class="log-time">${time}</span>
                        ${log.posts_count > 0 ? `<span class="log-count">${log.posts_count} posts</span>` : ''}
                        ${log.duration_ms ? `<span class="log-duration">${Math.round(log.duration_ms)}ms</span>` : ''}
                    </div>
                </div>
                
                <div class="log-detail" id="log-detail-${log.timestamp}" style="display: none;">
                    ${postsPreview}
                    ${log.error_details ? `
                        <div class="log-error">
                            <strong>Error:</strong> ${escapeHtml(log.error_details)}
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    }).join('');
}

// Toggle Log Detail
function toggleLogDetail(timestamp) {
    const detail = document.getElementById(`log-detail-${timestamp}`);
    if (detail) {
        detail.style.display = detail.style.display === 'none' ? 'block' : 'none';
    }
}

// Filter Functions
function setLogFilter(key, value) {
    logState.filter[key] = value;
    loadLogs();
}

function clearLogFilters() {
    logState.filter = {
        source_type: '',
        source_name: '',
        status: '',
        hours: 24
    };
    document.getElementById('log-filter-type').value = '';
    document.getElementById('log-filter-status').value = '';
    document.getElementById('log-filter-hours').value = '24';
    loadLogs();
}

// Export Logs
async function exportLogs() {
    try {
        const response = await fetch(`${API_BASE_URL}/logs/crawl?hours=168&limit=1000`);  // 1 week
        if (response.ok) {
            const data = await response.json();
            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `crawl-logs-${new Date().toISOString().split('T')[0]}.json`;
            a.click();
            URL.revokeObjectURL(url);
        }
    } catch (error) {
        console.error('Error exporting logs:', error);
        alert('Failed to export logs');
    }
}

// Create Log Viewer HTML
function createLogViewerHTML() {
    return `
        <div id="log-viewer" class="log-viewer">
            <div class="log-viewer-header">
                <h3><i class="fas fa-history"></i> Crawl History Log</h3>
                <div class="log-actions">
                    <button onclick="exportLogs()" class="btn-icon" title="Export Logs">
                        <i class="fas fa-download"></i>
                    </button>
                    <button onclick="loadLogs(); loadLogStats();" class="btn-icon" title="Refresh">
                        <i class="fas fa-sync-alt"></i>
                    </button>
                </div>
            </div>
            
            <div class="log-filters">
                <select id="log-filter-type" onchange="setLogFilter('source_type', this.value)">
                    <option value="">All Types</option>
                    <option value="facebook">Facebook</option>
                    <option value="rss">RSS</option>
                </select>
                <select id="log-filter-status" onchange="setLogFilter('status', this.value)">
                    <option value="">All Status</option>
                    <option value="success">Success</option>
                    <option value="warning">Warning</option>
                    <option value="error">Error</option>
                </select>
                <select id="log-filter-hours" onchange="setLogFilter('hours', parseInt(this.value))">
                    <option value="1">Last 1 Hour</option>
                    <option value="6">Last 6 Hours</option>
                    <option value="24" selected>Last 24 Hours</option>
                    <option value="72">Last 3 Days</option>
                    <option value="168">Last 7 Days</option>
                </select>
                <button onclick="clearLogFilters()" class="btn-text">Clear</button>
            </div>
            
            <div id="log-stats" class="log-stats-container">
                <!-- Stats will be loaded here -->
            </div>
            
            <div id="log-list" class="log-list-container">
                <div class="log-loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading logs...
                </div>
            </div>
        </div>
    `;
}

// Add CSS styles
const logStyles = `
    <style>
    .log-viewer {
        background: rgba(0, 0, 0, 0.8);
        border: 1px solid var(--accent-cyan);
        border-radius: 8px;
        padding: 20px;
        max-height: 80vh;
        overflow-y: auto;
    }
    
    .log-viewer-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
        padding-bottom: 15px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .log-viewer-header h3 {
        color: var(--accent-cyan);
        margin: 0;
    }
    
    .log-actions {
        display: flex;
        gap: 10px;
    }
    
    .log-filters {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
        flex-wrap: wrap;
    }
    
    .log-filters select {
        background: rgba(0, 0, 0, 0.5);
        border: 1px solid var(--accent-cyan);
        color: #fff;
        padding: 8px 12px;
        border-radius: 4px;
    }
    
    .log-stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        gap: 15px;
        margin-bottom: 20px;
    }
    
    .log-stat-card {
        background: rgba(0, 242, 255, 0.1);
        border: 1px solid rgba(0, 242, 255, 0.3);
        padding: 15px;
        border-radius: 8px;
        text-align: center;
    }
    
    .log-stat-card.success {
        background: rgba(0, 255, 136, 0.1);
        border-color: rgba(0, 255, 136, 0.3);
    }
    
    .log-stat-card.error {
        background: rgba(255, 62, 62, 0.1);
        border-color: rgba(255, 62, 62, 0.3);
    }
    
    .log-stat-card .stat-value {
        font-size: 24px;
        font-weight: bold;
        color: var(--accent-cyan);
    }
    
    .log-stat-card.success .stat-value {
        color: var(--accent-green);
    }
    
    .log-stat-card.error .stat-value {
        color: var(--accent-red);
    }
    
    .log-stat-card .stat-label {
        font-size: 11px;
        color: var(--text-dim);
        margin-top: 5px;
    }
    
    .log-list-container {
        display: flex;
        flex-direction: column;
        gap: 10px;
    }
    
    .log-item {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 15px;
        cursor: pointer;
        transition: all 0.2s;
        border-left: 3px solid transparent;
    }
    
    .log-item:hover {
        background: rgba(255, 255, 255, 0.08);
    }
    
    .log-item.success {
        border-left-color: var(--accent-green);
    }
    
    .log-item.error {
        border-left-color: var(--accent-red);
    }
    
    .log-item.warning {
        border-left-color: var(--accent-amber);
    }
    
    .log-header {
        display: flex;
        gap: 12px;
        align-items: flex-start;
    }
    
    .log-icon {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    
    .log-icon.facebook {
        background: rgba(24, 119, 242, 0.2);
        color: #1877f2;
    }
    
    .log-icon.rss {
        background: rgba(249, 115, 22, 0.2);
        color: #f97316;
    }
    
    .log-info {
        flex: 1;
        min-width: 0;
    }
    
    .log-source {
        display: flex;
        gap: 8px;
        align-items: center;
        margin-bottom: 5px;
    }
    
    .source-type {
        font-size: 10px;
        padding: 2px 6px;
        background: rgba(0, 242, 255, 0.2);
        border-radius: 4px;
    }
    
    .source-name {
        font-weight: 600;
    }
    
    .log-status {
        font-size: 10px;
        padding: 2px 6px;
        border-radius: 4px;
    }
    
    .log-status.success {
        background: rgba(0, 255, 136, 0.2);
        color: var(--accent-green);
    }
    
    .log-status.error {
        background: rgba(255, 62, 62, 0.2);
        color: var(--accent-red);
    }
    
    .log-status.warning {
        background: rgba(255, 170, 0, 0.2);
        color: var(--accent-amber);
    }
    
    .log-message {
        font-size: 13px;
        color: var(--text-dim);
    }
    
    .log-meta {
        text-align: right;
        font-size: 11px;
        color: var(--text-dim);
    }
    
    .log-time {
        display: block;
        margin-bottom: 4px;
    }
    
    .log-count {
        color: var(--accent-cyan);
    }
    
    .log-detail {
        margin-top: 15px;
        padding-top: 15px;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .log-posts-preview {
        display: flex;
        flex-direction: column;
        gap: 8px;
    }
    
    .log-post-item {
        background: rgba(0, 0, 0, 0.3);
        padding: 10px;
        border-radius: 6px;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
    }
    
    .log-post-item .post-content {
        flex: 1;
        font-size: 12px;
        color: var(--text-dim);
    }
    
    .log-post-item .post-link {
        color: var(--accent-cyan);
        font-size: 11px;
        text-decoration: none;
        margin-left: 10px;
        white-space: nowrap;
    }
    
    .more-posts {
        text-align: center;
        font-size: 11px;
        color: var(--text-dim);
        padding: 5px;
    }
    
    .log-error {
        background: rgba(255, 62, 62, 0.1);
        border: 1px solid rgba(255, 62, 62, 0.3);
        padding: 10px;
        border-radius: 6px;
        font-size: 12px;
        color: var(--accent-red);
        margin-top: 10px;
    }
    
    .log-empty {
        text-align: center;
        padding: 40px;
        color: var(--text-dim);
    }
    
    .log-loading {
        text-align: center;
        padding: 40px;
        color: var(--text-dim);
    }
    
    .log-sources {
        margin-top: 20px;
    }
    
    .log-sources h4 {
        color: var(--accent-cyan);
        margin-bottom: 10px;
    }
    
    .log-source-item {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        font-size: 13px;
    }
    
    .log-source-item .source-name {
        color: var(--text-main);
    }
    
    .log-source-item .source-count {
        color: var(--text-dim);
    }
    
    .log-source-item .source-posts {
        color: var(--accent-cyan);
    }
    
    .log-source-item .source-errors {
        color: var(--accent-red);
    }
    </style>
`;

// Inject styles
document.head.insertAdjacentHTML('beforeend', logStyles);

// Export functions
window.initMemoryLog = initMemoryLog;
window.loadLogs = loadLogs;
window.loadLogStats = loadLogStats;
window.setLogFilter = setLogFilter;
window.clearLogFilters = clearLogFilters;
window.toggleLogDetail = toggleLogDetail;
window.exportLogs = exportLogs;
window.createLogViewerHTML = createLogViewerHTML;
