/**
 * Thailand Intelligence Command Center - Total Sync Implementation
 */

const API_BASE_URL = 'http://localhost:8000/api/v1';

const appState = {
    news: [], social: [], cams: [], watchlist: [],
    currentRegion: 'all', activeLayers: ['news', 'social', 'cams'] // disaster/threats is off by default
};

document.addEventListener('DOMContentLoaded', () => {
    if (window.initMap) window.initMap();
    initUIEvents();
    syncIntel();
    setInterval(syncIntel, 30000);

    // Initialize Social Pulse sidebar
    if (window.initSidebarSocial) {
        window.initSidebarSocial();
    }
});

async function syncIntel() {
    try {
        const [news, social, cams, watchlist] = await Promise.all([
            fetch(`${API_BASE_URL}/news/latest?limit=50`).then(r => r.ok ? r.json() : []),
            fetch(`${API_BASE_URL}/social/feed`).then(r => r.ok ? r.json() : []),
            fetch(`${API_BASE_URL}/settings/webcams`).then(r => r.ok ? r.json() : []),
            fetch(`${API_BASE_URL}/settings/watchlist`).then(r => r.ok ? r.json() : [])
        ]);

        appState.news = news;
        appState.social = social;
        appState.cams = cams;
        appState.watchlist = watchlist;

        renderHUD();
        if (window.updateMapIntel) {
            window.updateMapIntel(appState.news, appState.social, appState.cams, appState.activeLayers);
        }
    } catch (error) {
        console.error('Link Error:', error);
    }
}

function renderHUD() {
    const filteredNews = appState.currentRegion === 'all' ? appState.news : appState.news.filter(i => i.province === appState.currentRegion);
    const feed = document.getElementById('news-feed');
    if (feed) {
        feed.innerHTML = filteredNews.map(item => `
            <div class="intel-card ${item.severity || 'low'}" onclick="focusOnMarker(${item.latitude}, ${item.longitude})">
                <div class="card-meta">
                    <span class="region-tag">${(item.province || 'NAT').toUpperCase()}</span>
                    <span class="card-time">${formatTime(item.published_at)}</span>
                </div>
                <div class="card-title">${item.title}</div>
                <a href="${item.url}" target="_blank" class="proceed-btn" onclick="event.stopPropagation()">VERIFY SOURCE</a>
            </div>`).join('');
    }

    // Social Pulse is now handled by social.js (initSidebarSocial)
    // This section is kept for backward compatibility but the main rendering is in social.js

    document.getElementById('total-objects').innerText = filteredNews.length;
    document.getElementById('critical-threats').innerText = filteredNews.filter(n => n.severity === 'critical').length;
}

function initUIEvents() {
    // Regional filter chips
    document.querySelectorAll('.filter-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            appState.currentRegion = chip.dataset.region;
            renderHUD();
        });
    });

    // Layer control buttons (NEWS, SOCIAL, LIVE CAMS, THREATS)
    document.querySelectorAll('.layer-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const layer = btn.dataset.layer;
            
            // Toggle active state
            btn.classList.toggle('active');
            
            // Update appState activeLayers
            if (btn.classList.contains('active')) {
                if (!appState.activeLayers.includes(layer)) {
                    appState.activeLayers.push(layer);
                }
            } else {
                appState.activeLayers = appState.activeLayers.filter(l => l !== layer);
            }
            
            // Update map with new active layers
            if (window.updateMapIntel) {
                window.updateMapIntel(
                    appState.news, 
                    appState.social, 
                    appState.cams, 
                    appState.activeLayers
                );
            }
        });
    });

    document.getElementById('open-settings').addEventListener('click', () => {
        document.getElementById('settings-ui').classList.add('active');
        renderSettingsTab('sources');
    });

    document.getElementById('close-settings').addEventListener('click', () => document.getElementById('settings-ui').classList.remove('active'));

    document.querySelectorAll('.s-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.s-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            renderSettingsTab(tab.dataset.tab);
        });
    });
}

async function renderSettingsTab(tabName) {
    const container = document.getElementById('settings-tab-content');
    const saveBtn = document.getElementById('save-settings');
    saveBtn.style.display = 'none';

    if (tabName === 'logs') {
        // Memory Log Tab
        container.innerHTML = window.createLogViewerHTML ? window.createLogViewerHTML() : '<div>Loading...</div>';
        if (window.initMemoryLog) {
            window.initMemoryLog();
        }
    } else if (tabName === 'sources') {
        // RESOURCES: แสดงรายการแหล่งข่าว พร้อมเพิ่ม/ลบได้
        const res = await fetch(`${API_BASE_URL}/settings/sources`);
        const sources = await res.json();

        const sourcesList = sources.map(s => `
            <div class="source-toggle-card">
                <div style="flex:1;">
                    <div style="font-size:9px; color:var(--accent-cyan);">${s.source_type ? s.source_type.toUpperCase() : 'RSS'}</div>
                    <div style="font-size:12px;">${s.name}</div>
                    <div style="font-size:9px; color:var(--text-dim); text-overflow:ellipsis; overflow:hidden;">${s.url}</div>
                </div>
                <div style="display:flex; gap:10px; align-items:center;">
                    <label class="switch"><input type="checkbox" ${s.is_active ? 'checked' : ''} onchange="toggleSource(${s.id})"><span class="slider"></span></label>
                    <button onclick="deleteSource(${s.id})" style="background:none; border:none; color:var(--accent-red); cursor:pointer;" title="ลบแหล่งข่าว"><i class="fas fa-trash"></i></button>
                </div>
            </div>`).join('');

        container.innerHTML = `
            <div style="padding:10px;">
                <div class="panel-tag sub" style="margin-bottom:10px;">เพิ่มแหล่งข่าว RSS ใหม่</div>
                <div style="display:grid; grid-template-columns: 2fr 1fr 80px; gap:10px; margin-bottom:15px;">
                    <div class="form-group">
                        <label style="font-size:10px; color:var(--text-dim);">ชื่อแหล่งข่าว</label>
                        <input type="text" id="new-source-name" class="form-control" placeholder="เช่น Thairath News">
                    </div>
                    <div class="form-group">
                        <label style="font-size:10px; color:var(--text-dim);">Zone</label>
                        <select id="new-source-zone" class="form-control">
                            <option value="national">National</option>
                            <option value="north">North</option>
                            <option value="northeast">Northeast</option>
                            <option value="central">Central</option>
                            <option value="east">East</option>
                            <option value="west">West</option>
                            <option value="south">South</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label style="font-size:10px; color:var(--text-dim);">&nbsp;</label>
                        <button onclick="addNewSource()" class="action-btn" style="padding:5px 10px; font-size:11px;"><i class="fas fa-plus"></i> เพิ่ม</button>
                    </div>
                </div>
                <div class="form-group" style="margin-bottom:15px;">
                    <label style="font-size:10px; color:var(--text-dim);">RSS Feed URL</label>
                    <input type="text" id="new-source-url" class="form-control" placeholder="https://www.example.com/feed.xml">
                </div>
                
                <div class="panel-tag sub">รายการแหล่งข่าวปัจจุบัน (${sources.length})</div>
                <div class="sources-grid" style="margin-top:10px;">${sourcesList || '<div style="color:var(--text-dim); font-size:12px;">ไม่มีแหล่งข่าว</div>'}</div>
            </div>`;

    } else if (tabName === 'manage_cams') {
        // LIVE CAM CENTER - Active Implementation
        const listHtml = appState.cams.map(cam => `
            <div class="source-toggle-card">
                <div style="flex:1;">
                    <div style="font-size:9px; color:var(--accent-cyan);">${cam.category ? cam.category.toUpperCase() : 'CCTV'}</div>
                    <div style="font-size:12px;">${cam.name}</div>
                    <div style="font-size:9px; color:var(--text-dim); text-overflow:ellipsis; overflow:hidden;">Lat: ${cam.lat}, Lng: ${cam.lng}</div>
                </div>
                <div style="display:flex; gap:10px; align-items:center;">
                    <button onclick="deleteCam(${cam.id})" style="background:none; border:none; color:var(--accent-red); cursor:pointer;" title="ลบกล้อง"><i class="fas fa-trash"></i></button>
                </div>
            </div>`).join('');

        container.innerHTML = `
            <div style="padding:10px;">
                <div class="panel-tag sub" style="margin-bottom:10px;">เพิ่มกล้องสถานการณ์ (Youtube Live Embed)</div>
                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px; margin-bottom:10px;">
                    <div class="form-group">
                        <label style="font-size:10px;">ชื่อ/สถานที่ กล้อง</label>
                        <input type="text" id="new-cam-name" class="form-control" placeholder="เช่น กล้องจราจร เชียงใหม่">
                    </div>
                    <div class="form-group">
                        <label style="font-size:10px;">URL (Youtube Embed / หรือลิงก์เว็บ)</label>
                        <input type="text" id="new-cam-url" class="form-control" placeholder="https://www.youtube.com/embed/...">
                    </div>
                </div>
                <div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:10px; margin-bottom:15px;">
                    <div class="form-group">
                        <label style="font-size:10px;">ละติจูด (Lat)</label>
                        <input type="number" step="any" id="new-cam-lat" class="form-control" placeholder="เช่น 18.7883">
                    </div>
                    <div class="form-group">
                        <label style="font-size:10px;">ลองจิจูด (Lng)</label>
                        <input type="number" step="any" id="new-cam-lng" class="form-control" placeholder="เช่น 98.9853">
                    </div>
                    <div class="form-group">
                        <label style="font-size:10px;">หมวดหมู่</label>
                        <select id="new-cam-cat" class="form-control">
                            <option value="traffic">จราจร (Traffic)</option>
                            <option value="tourism">สถานที่ (Tourism)</option>
                            <option value="water">ระดับน้ำ (Water)</option>
                            <option value="news_live">ข่าวสารสด/ถ่ายทอดสด (News LIVE)</option>
                        </select>
                    </div>
                </div>
                <button onclick="addNewCam()" class="action-btn" style="width: 100%;"><i class="fas fa-plus"></i> เพิ่มกล้องใหม่ (ADD CAMERA)</button>
                
                <div class="panel-tag sub" style="margin-top:20px;">กล้องที่ออนไลน์อยู่ในระบบ (${appState.cams.length})</div>
                <div class="sources-grid" style="margin-top:10px;">${listHtml || '<div style="color:var(--text-dim); font-size:12px;">ไม่มีกล้องวงจรปิดในระบบ</div>'}</div>
            </div>`;
    } else if (tabName === 'watchlist') {
        saveBtn.style.display = 'block';
        saveBtn.innerText = 'ADD TO WATCHLIST';
        const listHtml = appState.watchlist.map(p => `
            <div class="source-toggle-card">
                <div style="flex:1;">
                    <div style="font-weight:bold; font-size:12px; color:var(--accent-amber);">${p.page_name}</div>
                    <div style="font-size:9px; color:var(--text-dim);">THR: >${p.min_share_threshold} | STATUS: ${p.is_active ? 'ACTIVE' : 'DISABLED'}</div>
                </div>
                <div style="display:flex; gap:10px; align-items:center;">
                    <label class="switch"><input type="checkbox" ${p.is_active ? 'checked' : ''} onchange="toggleWatchlist(${p.id})"><span class="slider"></span></label>
                    <button onclick="deleteWatchlist(${p.id})" style="background:none; border:none; color:var(--accent-red); cursor:pointer;"><i class="fas fa-trash"></i></button>
                </div>
            </div>`).join('');

        container.innerHTML = `
            <div style="padding:10px;">
                <div class="form-group"><label>FB PAGE ID / SLUG</label><input type="text" id="watch-id" class="form-control" placeholder="e.g. thairath"></div>
                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
                    <div class="form-group"><label>CATEGORY</label><input type="text" id="watch-cat" class="form-control" value="Emergency"></div>
                    <div class="form-group"><label>MIN SHARES</label><input type="number" id="watch-thr" class="form-control" value="10"></div>
                </div>
                <div class="panel-tag sub">CURRENT WATCHLIST</div>
                <div class="sources-grid" style="margin-top:10px;">${listHtml || 'EMPTY'}</div>
            </div>`;

        saveBtn.onclick = async () => {
            const pageIdInput = document.getElementById('watch-id').value.trim();
            if (!pageIdInput) {
                alert('กรุณากรอก Facebook Page ID หรือ URL');
                return;
            }
            const body = { page_id: pageIdInput, category: document.getElementById('watch-cat').value, threshold: parseInt(document.getElementById('watch-thr').value) };
            try {
                const postRes = await fetch(`${API_BASE_URL}/settings/watchlist/add`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
                if (postRes.ok) { 
                    syncIntel().then(() => renderSettingsTab('watchlist')); 
                    triggerCrawl(); 
                } else {
                    const errorData = await postRes.json().catch(() => ({ detail: 'Unknown error' }));
                    const errorMsg = errorData.detail || 'VERIFICATION FAILED';
                    if (errorMsg.includes('already exists')) {
                        alert('หน้าเพจนี้อยู่ในระบบแล้ว');
                    } else if (errorMsg.includes('Invalid')) {
                        alert('รูปแบบ URL ไม่ถูกต้อง กรุณาตรวจสอบลิงก์ Facebook');
                    } else {
                        alert('เพิ่มไม่สำเร็จ: ' + errorMsg);
                    }
                }
            } catch (e) {
                alert('เกิดข้อผิดพลาด: ' + e.message);
            }
        };
    }
}

window.toggleSource = async (id) => { await fetch(`${API_BASE_URL}/settings/sources/${id}/toggle`, { method: 'POST' }); triggerCrawl(); };
window.deleteSource = async (id) => {
    if (confirm('ยืนยันการลบแหล่งข่าวนี้?')) {
        await fetch(`${API_BASE_URL}/settings/sources/${id}`, { method: 'DELETE' });
        syncIntel().then(() => renderSettingsTab('sources'));
        triggerCrawl();
    }
};
window.addNewSource = async () => {
    const name = document.getElementById('new-source-name').value.trim();
    const url = document.getElementById('new-source-url').value.trim();
    const zone = document.getElementById('new-source-zone').value;

    if (!name || !url) {
        alert('กรุณากรอกชื่อและ URL');
        return;
    }
    if (!url.startsWith('http')) {
        alert('URL ต้องขึ้นต้นด้วย http:// หรือ https://');
        return;
    }

    const body = { name, url, zone, source_type: 'rss' };
    try {
        const res = await fetch(`${API_BASE_URL}/settings/sources/add`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (res.ok) {
            document.getElementById('new-source-name').value = '';
            document.getElementById('new-source-url').value = '';
            syncIntel().then(() => renderSettingsTab('sources'));
            triggerCrawl();
        } else {
            alert('เพิ่มแหล่งข่าวไม่สำเร็จ');
        }
    } catch (e) {
        alert('เกิดข้อผิดพลาด: ' + e.message);
    }
};

window.deleteCam = async (id) => {
    if (confirm('ยืนยันการลบกล้องนี้?')) {
        await fetch(`${API_BASE_URL}/settings/webcams/${id}`, { method: 'DELETE' });
        syncIntel().then(() => renderSettingsTab('manage_cams'));
    }
};
window.addNewCam = async () => {
    const name = document.getElementById('new-cam-name').value.trim();
    const url = document.getElementById('new-cam-url').value.trim();
    const lat = parseFloat(document.getElementById('new-cam-lat').value);
    const lng = parseFloat(document.getElementById('new-cam-lng').value);
    const category = document.getElementById('new-cam-cat').value;

    if (!name || !url || isNaN(lat) || isNaN(lng)) {
        alert('กรุณากรอกข้อมูลให้ครบถ้วนและถูกต้อง (Lat, Lng ต้องเป็นตัวเลข)');
        return;
    }

    const body = { name, url, lat, lng, category, zone: 'north', is_active: true };
    try {
        const res = await fetch(`${API_BASE_URL}/settings/webcams/add`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (res.ok) {
            syncIntel().then(() => renderSettingsTab('manage_cams'));
        } else {
            alert('เพิ่มกล้องไม่สำเร็จ');
        }
    } catch (e) {
        alert('เกิดข้อผิดพลาด: ' + e.message);
    }
};
window.toggleWatchlist = async (id) => { await fetch(`${API_BASE_URL}/settings/watchlist/${id}/toggle`, { method: 'POST' }); triggerCrawl(); };
window.deleteWatchlist = async (id) => { if (confirm('REMOVE?')) { await fetch(`${API_BASE_URL}/settings/watchlist/${id}`, { method: 'DELETE' }); syncIntel().then(() => renderSettingsTab('watchlist')); triggerCrawl(); } };
function triggerCrawl() { fetch(`${API_BASE_URL}/api/v1/crawl/trigger`, { method: 'POST' }); }
function formatTime(iso) { if (!iso) return '--:--'; const d = new Date(iso); return d.toLocaleTimeString('th-TH', { hour: '2-digit', minute: '2-digit' }); }
function focusOnMarker(lat, lng) { if (lat && lng && window.focusMap) window.focusMap([lat, lng]); }
