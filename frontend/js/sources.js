/**
 * Sources Management - จัดการแหล่งข่าว
 */

// Load sources data
async function loadSourcesData() {
    try {
        const response = await fetch('../data/sources_complete.json');
        if (!response.ok) throw new Error('Failed to load sources');
        return await response.json();
    } catch (error) {
        console.error('Error loading sources:', error);
        // Return sample data if file not found
        return getSampleSourcesData();
    }
}

function getSampleSourcesData() {
    return {
        provinces: {
            chiangmai: {
                name: 'เชียงใหม่',
                sources: {
                    rss: [
                        { name: 'เชียงใหม่นิวส์', url: 'https://www.chiangmainews.co.th/feed/', priority: 'high' }
                    ],
                    facebook: [
                        { name: 'เชียงใหม่นิวส์', page: 'chiangmainews', followers: '350K+' }
                    ]
                }
            }
        },
        national_sources: {
            rss: [
                { name: 'ไทยรัฐ', url: 'https://www.thairath.co.th/rss/news.xml' }
            ]
        }
    };
}

// Render sources dashboard
async function renderSourcesDashboard() {
    const data = await loadSourcesData();
    
    // Update stats
    updateSourcesStats(data);
    
    // Render province cards
    renderProvinceCards(data);
    
    // Render national sources
    renderNationalSources(data);
    
    // Render social media
    renderSocialMediaSources(data);
}

function updateSourcesStats(data) {
    const national = data.national_sources || {};
    const provinces = data.provinces || {};
    
    // Count sources
    let rssCount = (national.rss || []).length;
    let fbCount = (national.social_media?.facebook_public || []).length;
    let ytCount = (national.social_media?.youtube_channels || []).length;
    let tkCount = (national.social_media?.tiktok_accounts || []).length;
    let twCount = (national.social_media?.twitter_x || []).length;
    
    // Add provincial sources
    Object.values(provinces).forEach(prov => {
        const src = prov.sources || {};
        rssCount += (src.rss || []).length;
        fbCount += (src.facebook || []).length;
    });
    
    // Update UI
    document.getElementById('stat-total-sources').textContent = rssCount + fbCount + ytCount + tkCount;
    document.getElementById('stat-rss-feeds').textContent = rssCount;
    document.getElementById('stat-facebook').textContent = fbCount;
    document.getElementById('stat-youtube').textContent = ytCount;
    document.getElementById('stat-tiktok').textContent = tkCount;
    document.getElementById('stat-provinces').textContent = Object.keys(provinces).length;
}

function renderProvinceCards(data) {
    const container = document.getElementById('sources-provinces-grid');
    if (!container) return;
    
    const provinces = data.zones || data.provinces || {}; // fallback to provinces if zones not found
    const provinceOrder = ['national', 'north', 'northeast', 'central', 'east', 'west', 'south'];
    
    let html = '';
    
    provinceOrder.forEach(code => {
        const prov = provinces[code];
        if (!prov) return;
        
        const src = prov.sources || {};
        const rssCount = (src.rss || []).length;
        const fbCount = (src.facebook || []).length;
        const webCount = (src.websites || []).length;
        const ytCount = (src.youtube || []).length;
        const total = rssCount + fbCount + webCount + ytCount;
        
        html += `
            <div class="province-source-card" onclick="showProvinceDetail('${code}')">
                <div class="province-icon">${getProvinceEmoji(code)}</div>
                <h4>${prov.name}</h4>
                <div class="source-counts">
                    <span class="count-badge rss" title="RSS Feeds"><i class="fas fa-rss"></i> ${rssCount}</span>
                    <span class="count-badge facebook" title="Facebook"><i class="fab fa-facebook"></i> ${fbCount}</span>
                    <span class="count-badge youtube" title="YouTube"><i class="fab fa-youtube"></i> ${ytCount}</span>
                    <span class="count-badge website" title="Websites"><i class="fas fa-globe"></i> ${webCount}</span>
                </div>
                <div class="total-sources">รวม ${total} แหล่ง</div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function renderNationalSources(data) {
    const container = document.getElementById('national-sources-list');
    if (!container) return;
    
    const national = data.national_sources || {};
    const rss = national.rss || [];
    
    let html = '<div class="sources-category">';
    html += '<h4><i class="fas fa-rss"></i> RSS Feeds ระดับประเทศ</h4>';
    html += '<div class="sources-list">';
    
    rss.forEach(feed => {
        html += `
            <div class="source-item">
                <span class="source-name">${feed.name}</span>
                <span class="source-category">${feed.category || 'general'}</span>
                <span class="source-priority ${feed.priority || 'medium'}">${feed.priority || 'medium'}</span>
                <a href="${feed.url}" target="_blank" class="source-link"><i class="fas fa-external-link-alt"></i></a>
            </div>
        `;
    });
    
    html += '</div></div>';
    container.innerHTML = html;
}

function renderSocialMediaSources(data) {
    const container = document.getElementById('social-sources-list');
    if (!container) return;
    
    const social = data.national_sources?.social_media || {};
    
    let html = '';
    
    // YouTube
    if (social.youtube_channels?.length > 0) {
        html += '<div class="sources-category">';
        html += '<h4><i class="fab fa-youtube"></i> YouTube Channels</h4>';
        html += '<div class="sources-list">';
        social.youtube_channels.forEach(ch => {
            html += `
                <div class="source-item">
                    <span class="source-name">${ch.name}</span>
                    <span class="source-followers">${ch.subscribers || ''}</span>
                    <span class="source-priority ${ch.priority || 'medium'}">${ch.priority || 'medium'}</span>
                </div>
            `;
        });
        html += '</div></div>';
    }
    
    // Facebook
    if (social.facebook_public?.length > 0) {
        html += '<div class="sources-category">';
        html += '<h4><i class="fab fa-facebook"></i> Facebook Pages</h4>';
        html += '<div class="sources-list">';
        social.facebook_public.forEach(page => {
            html += `
                <div class="source-item">
                    <span class="source-name">${page.name}</span>
                    <span class="source-followers">${page.followers || ''}</span>
                    <span class="source-priority ${page.priority || 'medium'}">${page.priority || 'medium'}</span>
                </div>
            `;
        });
        html += '</div></div>';
    }
    
    // TikTok
    if (social.tiktok_accounts?.length > 0) {
        html += '<div class="sources-category">';
        html += '<h4><i class="fab fa-tiktok"></i> TikTok Accounts</h4>';
        html += '<div class="sources-list">';
        social.tiktok_accounts.forEach(acc => {
            html += `
                <div class="source-item">
                    <span class="source-name">${acc.name}</span>
                    <span class="source-followers">${acc.followers || ''}</span>
                    <span class="source-priority ${acc.priority || 'medium'}">${acc.priority || 'medium'}</span>
                </div>
            `;
        });
        html += '</div></div>';
    }
    
    // Twitter/X
    if (social.twitter_x?.length > 0) {
        html += '<div class="sources-category">';
        html += '<h4><i class="fab fa-twitter"></i> Twitter/X</h4>';
        html += '<div class="sources-list">';
        social.twitter_x.forEach(tw => {
            html += `
                <div class="source-item">
                    <span class="source-name">${tw.name}</span>
                    <span class="source-handle">${tw.handle}</span>
                    <span class="source-priority ${tw.priority || 'medium'}">${tw.priority || 'medium'}</span>
                </div>
            `;
        });
        html += '</div></div>';
    }
    
    container.innerHTML = html;
}

function showProvinceDetail(provinceCode) {
    // Load data and show modal
    loadSourcesData().then(data => {
        const prov = data.provinces[provinceCode];
        if (!prov) return;
        
        const modal = document.getElementById('source-detail-modal');
        const title = document.getElementById('source-detail-title');
        const body = document.getElementById('source-detail-body');
        
        title.innerHTML = `${getProvinceEmoji(provinceCode)} ${prov.name}`;
        
        let html = '<div class="province-detail-content">';
        
        // Districts
        if (prov.districts) {
            html += '<div class="detail-section">';
            html += '<h5>อำเภอในจังหวัด (' + Object.keys(prov.districts).length + ' อำเภอ)</h5>';
            html += '<div class="districts-grid">';
            Object.entries(prov.districts).forEach(([code, dist]) => {
                html += `<span class="district-tag">${dist.name}</span>`;
            });
            html += '</div></div>';
        }
        
        // Sources
        const src = prov.sources || {};
        
        // RSS
        if (src.rss?.length > 0) {
            html += '<div class="detail-section">';
            html += '<h5><i class="fas fa-rss"></i> RSS Feeds</h5>';
            html += '<ul class="source-detail-list">';
            src.rss.forEach(r => {
                html += `<li><a href="${r.url}" target="_blank">${r.name}</a> <span class="priority-${r.priority}">${r.priority}</span></li>`;
            });
            html += '</ul></div>';
        }
        
        // Facebook
        if (src.facebook?.length > 0) {
            html += '<div class="detail-section">';
            html += '<h5><i class="fab fa-facebook"></i> Facebook Pages</h5>';
            html += '<ul class="source-detail-list">';
            src.facebook.forEach(fb => {
                html += `<li>${fb.name} ${fb.followers ? `<span class="followers">${fb.followers}</span>` : ''}</li>`;
            });
            html += '</ul></div>';
        }
        
        // Websites
        if (src.websites?.length > 0) {
            html += '<div class="detail-section">';
            html += '<h5><i class="fas fa-globe"></i> Websites</h5>';
            html += '<ul class="source-detail-list">';
            src.websites.forEach(web => {
                html += `<li><a href="${web.url}" target="_blank">${web.name}</a> <span class="type">${web.type}</span></li>`;
            });
            html += '</ul></div>';
        }
        
        html += '</div>';
        body.innerHTML = html;
        
        modal.classList.add('active');
    });
}

function getProvinceEmoji(code) {
    const emojis = {
        national: '🇹🇭',
        north: '🐘',
        northeast: '🦕',
        central: '🏛️',
        east: '🏖️',
        west: '⛰️',
        south: '🏝️'
    };
    return emojis[code] || '📍';
}

// Initialize when sources view is shown
function initSourcesView() {
    renderSourcesDashboard();
}

// Export for global access
window.initSourcesView = initSourcesView;
window.showProvinceDetail = showProvinceDetail;
