/**
 * Thailand Intelligence Map - National CCTV & Intel Layers
 */

let map = null;
const layers = {
    news: null,
    social: null,
    cams: null,
    disaster: null
};

function initMap() {
    if (map) return;
    map = L.map('map', {
        center: [13.75, 100.5],
        zoom: 6,
        zoomControl: false,
        attributionControl: false
    });

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', { maxZoom: 19 }).addTo(map);
    L.control.zoom({ position: 'topright' }).addTo(map);

    layers.news = L.layerGroup().addTo(map);
    layers.social = L.layerGroup().addTo(map);
    layers.cams = L.layerGroup().addTo(map);
    layers.disaster = L.layerGroup().addTo(map);
}

function updateMapIntel(news, social, cams, activeLayerIds) {
    if (!map) return;
    const active = activeLayerIds || ['news', 'social', 'cams'];

    // 1. News
    layers.news.clearLayers();
    if (active.includes('news')) {
        news.forEach(item => {
            if (item.latitude && item.longitude) {
                const color = getSeverityColor(item.severity);
                const marker = L.circleMarker([item.latitude, item.longitude], {
                    radius: 6, fillColor: color, color: '#fff', weight: 1, fillOpacity: 0.8
                });
                marker.bindPopup(createHUDPopup(item, color));
                layers.news.addLayer(marker);
            }
        });
    }

    // 2. Social Pulse
    layers.social.clearLayers();
    if (active.includes('social')) {
        social.forEach(post => {
            const lat = post.latitude || (13.75 + (Math.random() - 0.5) * 10);
            const lng = post.longitude || (100.5 + (Math.random() - 0.5) * 10);
            const marker = L.circleMarker([lat, lng], {
                radius: 5, fillColor: '#ffaa00', color: '#fff', weight: 1, fillOpacity: 0.6
            });
            marker.bindPopup(createSocialPopup(post));
            layers.social.addLayer(marker);
        });
    }

    // 3. National CCTV Network (Categorized)
    layers.cams.clearLayers();
    if (active.includes('cams') && cams) {
        cams.forEach(cam => {
            const camColor = getCamColor(cam.category);
            const iconClass = (cam.category === 'news_live') ? 'fa-satellite-dish' : 'fa-video';
            const icon = L.divIcon({
                className: 'cam-marker',
                html: `<div style="color:${camColor}; font-size:24px; text-shadow: 0 0 10px ${camColor};"><i class="fas ${iconClass}"></i></div>`,
                iconSize: [24, 24],
                iconAnchor: [12, 12]
            });

            const marker = L.marker([cam.lat, cam.lng], { icon: icon });

            // Intelligence: Determine if it's an embeddable YouTube or a Web Portal
            let contentHtml = "";
            if (cam.url.includes('youtube.com/embed')) {
                contentHtml = `<iframe src="${cam.url}" style="width:100%; height:180px; border:none;" allow="autoplay; encrypted-media" allowfullscreen></iframe>`;
            } else {
                contentHtml = `
                    <div style="text-align:center; padding:20px; background:rgba(255,255,255,0.05);">
                        <i class="fas fa-external-link-alt" style="font-size:30px; margin-bottom:10px; color:${camColor};"></i>
                        <div style="font-size:12px; color:#fff; margin-bottom:15px;">EXTERNAL WEB PORTAL / DASHBOARD</div>
                        <a href="${cam.url}" target="_blank" style="background:${camColor}; color:#000; padding:8px 15px; border-radius:4px; font-weight:bold; text-decoration:none; font-size:11px;">PROCEED TO LIVE FEED</a>
                    </div>`;
            }

            marker.bindPopup(`
                <div class="cam-popup" style="width:300px; background:#05070c; padding:10px; border:1px solid ${camColor}; font-family:Kanit;">
                    <div style="color:${camColor}; font-size:11px; font-weight:800; margin-bottom:8px; text-transform:uppercase;">
                        LIVE NETWORK: ${cam.name}
                    </div>
                    ${contentHtml}
                </div>
            `, { minWidth: 320 });
            layers.cams.addLayer(marker);
        });
    }

    // 4. Disaster/Threats Layer - Shows critical severity items from news
    layers.disaster.clearLayers();
    if (active.includes('disaster')) {
        // Filter critical and high severity news
        const threats = news.filter(item => item.severity === 'critical' || item.severity === 'high');
        threats.forEach(item => {
            if (item.latitude && item.longitude) {
                const marker = L.circleMarker([item.latitude, item.longitude], {
                    radius: 10, 
                    fillColor: '#ff3e3e', 
                    color: '#ff0000', 
                    weight: 2, 
                    fillOpacity: 0.9,
                    pulse: true
                });
                marker.bindPopup(createHUDPopup(item, '#ff3e3e'));
                layers.disaster.addLayer(marker);
            }
        });
    }
}

function getCamColor(category) {
    switch (category) {
        case 'traffic': return '#00ff88'; // Green
        case 'tourism': return '#00f2ff'; // Cyan
        case 'water': return '#ff3e3e';   // Red
        case 'news_live': return '#ff8c00'; // Dark Orange
        default: return '#00ff88';
    }
}

function createHUDPopup(item, color) {
    let url = item.url || '#';
    let titleStr = item.title || '';

    // Extract URL if hidden in title
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    const extractedUrls = titleStr.match(urlRegex);
    if ((url === '#' || url === '') && extractedUrls && extractedUrls.length > 0) {
        url = extractedUrls[0];
    }

    // Linkify title
    let displayTitle = titleStr.replace(urlRegex, function (matched) {
        return `<a href="${matched}" target="_blank" style="color:${color}; text-decoration:underline; word-break: break-all;">${matched}</a>`;
    });

    const hasValidUrl = url !== '#' && url !== '';

    return `
        <div style="background:#05070c; color:#fff; padding:10px; border:1px solid ${color}; min-width:200px; font-family:Kanit;">
            <div style="font-size:9px; color:${color}; font-weight:bold; text-transform:uppercase;">${item.source || 'INTEL'}</div>
            <div style="font-size:13px; font-weight:600; margin:5px 0; word-break: break-word;">${displayTitle}</div>
            ${hasValidUrl ? `<a href="${url}" target="_blank" style="color:${color}; text-decoration:none; font-size:10px; border:1px solid ${color}; padding:2px 5px; display:inline-block; margin-top:5px; transition: 0.2s;">OPEN INTEL →</a>` : ''}
        </div>
    `;
}

function createSocialPopup(post) {
    const author = post.author || 'Facebook';
    let url = post.url || post.sourceUrl || '#';
    let contentStr = post.content ? post.content : 'ไม่มีเนื้อหา';

    // Extract URL if hidden in content
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    const extractedUrls = contentStr.match(urlRegex);
    if ((url === '#' || url === '') && extractedUrls && extractedUrls.length > 0) {
        url = extractedUrls[0];
    }

    // Linkify content
    let displayContent = contentStr.substring(0, 200).replace(urlRegex, function (matched) {
        return `<a href="${matched}" target="_blank" style="color:#00f2ff; text-decoration:underline; word-break: break-all;">${matched}</a>`;
    });

    const hasUrl = url !== '#' && url !== '';

    return `
        <div style="background:#05070c; color:#fff; padding:12px; border:1px solid #ffaa00; min-width:220px; max-width:300px; font-family:Kanit;">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                <i class="fab fa-facebook" style="color:#1877f2; font-size:16px;"></i>
                <div style="font-size:10px; color:#ffaa00; font-weight:bold; text-transform:uppercase;">${author}</div>
            </div>
            <div style="font-size:12px; margin:8px 0; line-height:1.4; color:#eee; word-break: break-word;">${displayContent}${contentStr.length > 200 ? '...' : ''}</div>
            <div style="display:flex; gap:10px; margin-top:10px; font-size:10px; color:#888;">
                ${post.likes ? `<span><i class="fas fa-thumbs-up" style="color:#ffaa00;"></i> ${formatNumber(post.likes)}</span>` : ''}
                ${post.shares ? `<span><i class="fas fa-share" style="color:#ffaa00;"></i> ${formatNumber(post.shares)}</span>` : ''}
            </div>
            ${hasUrl ? `
            <a href="${url}" target="_blank" style="display:inline-block; margin-top:10px; color:#000; background:#ffaa00; text-decoration:none; font-size:11px; border:1px solid #ffaa00; padding:6px 15px; border-radius:3px; font-weight:bold; width:100%; text-align:center; transition:all 0.2s;">
                <i class="fas fa-external-link-alt" style="margin-right:5px;"></i> ดูบน Facebook / ต้นฉบับ
            </a>` : '<div style="margin-top:10px; font-size:10px; color:#666;"><i class="fas fa-unlink"></i> ไม่มีลิ้ง</div>'}
        </div>
    `;
}

function formatNumber(num) {
    if (!num) return '0';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
}

function getSeverityColor(severity) {
    const colors = { critical: '#ff3e3e', high: '#ffaa00', medium: '#ca8a04' };
    return colors[severity] || '#00f2ff';
}

window.initMap = initMap;
window.updateMapIntel = updateMapIntel;
window.focusMap = (coords) => { if (map && coords && coords[0]) map.setView(coords, 12, { animate: true }); };
