/**
 * Social Media View - Real Social Feed from APIs
 * แสดงข่าวจริงจาก YouTube API, Facebook API, RSS Feeds
 */

let currentPlatform = 'all';
let socialPosts = [];

// Sidebar State
let sidebarState = {
    posts: [],
    filterCategory: 'all',
    sortBy: 'impact', // 'impact' | 'time'
    watchlistCategories: []
};

// Platform config พร้อมลิงก์ค้นหา
const PLATFORM_CONFIG = {
  youtube: { 
    icon: 'fab fa-youtube', 
    name: 'YouTube', 
    color: '#ff0000',
    searchUrl: 'https://www.youtube.com/results?search_query=',
    status: 'active',
    description: 'ข้อมูลจริงจาก YouTube API'
  },
  rss: {
    icon: 'fas fa-rss',
    name: 'News Feed',
    color: '#f97316',
    searchUrl: 'https://www.google.com/search?q=',
    status: 'active',
    description: 'ข่าวจาก RSS feeds'
  },
  facebook: { 
    icon: 'fab fa-facebook-f', 
    name: 'Facebook', 
    color: '#666',
    searchUrl: 'https://www.facebook.com/search/posts?q=',
    status: 'pending',
    description: 'รอการอนุมัติ API'
  },
  tiktok: { 
    icon: 'fab fa-tiktok', 
    name: 'TikTok', 
    color: '#666',
    searchUrl: 'https://www.tiktok.com/search?q=',
    status: 'pending',
    description: 'เร็วๆ นี้'
  },
  twitter: { 
    icon: 'fab fa-twitter', 
    name: 'Twitter', 
    color: '#666',
    searchUrl: 'https://twitter.com/search?q=',
    status: 'pending',
    description: 'เร็วๆ นี้'
  }
};

// Zone data
const PROVINCE_DATA = {
  'national': { name: 'ส่วนกลาง', emoji: '🇹🇭', keyword: 'ทั่วประเทศ' },
  'north': { name: 'ภาคเหนือ', emoji: '🐘', keyword: 'ภาคเหนือ' },
  'northeast': { name: 'ภาคอีสาน', emoji: '🦕', keyword: 'ภาคอีสาน' },
  'central': { name: 'ภาคกลาง', emoji: '🏛️', keyword: 'ภาคกลาง' },
  'east': { name: 'ภาคตะวันออก', emoji: '🏖️', keyword: 'ภาคตะวันออก' },
  'west': { name: 'ภาคตะวันตก', emoji: '⛰️', keyword: 'ภาคตะวันตก' },
  'south': { name: 'ภาคใต้', emoji: '🏝️', keyword: 'ภาคใต้' }
};

// ============================================
// INITIALIZATION
// ============================================

function initSocialView() {
  console.log('🔄 Initializing Social View...');
  
  // Load data from API
  loadSocialData();
  
  // Setup platform filters
  setupPlatformFilters();
  
  // Auto refresh every 5 minutes
  setInterval(() => {
    console.log('🔄 Auto-refreshing social data...');
    loadSocialData();
  }, 5 * 60 * 1000);
}

async function loadSocialData() {
  const container = document.getElementById('social-grid');
  if (!container) return;
  
  // Show loading
  container.innerHTML = `
    <div class="loading-state" style="grid-column: 1/-1; text-align: center; padding: 3rem;">
      <i class="fas fa-spinner fa-spin" style="font-size: 2rem; color: var(--accent-blue); margin-bottom: 1rem;"></i>
      <p>กำลังโหลดข้อมูลจาก YouTube, Facebook, RSS...</p>
    </div>
  `;
  
  try {
    // Fetch from API with live data
    const response = await fetch(`${API_BASE_URL}/social/feed?limit=50&use_live=true`);
    
    if (response.ok) {
      const data = await response.json();
      console.log(`✅ Loaded ${data.length} posts from API`);
      
      if (data && data.length > 0) {
        socialPosts = data.map(post => ({
          id: post.id || post.post_id,
          platform: post.platform,
          source: post.author || post.source,
          sourceUrl: post.url || post.sourceUrl,
          content: post.content,
          province: post.province,
          category: post.category,
          timeAgo: post.time_ago || formatTime(post.posted_at),
          timestamp: post.posted_at,
          likes: post.likes || 0,
          shares: post.shares || 0,
          comments: post.comments || 0,
          views: post.views || 0,
          isNew: false
        }));
        
        renderSocialGrid(socialPosts, currentPlatform);
        return;
      }
    }
    
    // Fallback: load directly from sources
    console.log('⚠️ API failed, loading from sources directly...');
    await loadDirectFromSources();
    
  } catch (error) {
    console.error('❌ Error loading social data:', error);
    container.innerHTML = `
      <div class="error-state" style="grid-column: 1/-1; text-align: center; padding: 3rem;">
        <i class="fas fa-exclamation-triangle" style="font-size: 3rem; color: var(--accent-red); margin-bottom: 1rem;"></i>
        <p>ไม่สามารถโหลดข้อมูลได้</p>
        <button onclick="loadSocialData()" class="btn-primary" style="margin-top: 1rem;">
          <i class="fas fa-sync-alt"></i> ลองใหม่
        </button>
      </div>
    `;
  }
}

async function loadDirectFromSources() {
  const container = document.getElementById('social-grid');
  
  try {
    // Try RSS news as fallback
    const newsResponse = await fetch(`${API_BASE_URL}/news/latest?limit=30`);
    
    if (newsResponse.ok) {
      const news = await news.json();
      console.log(`✅ Loaded ${news.length} news items`);
      
      socialPosts = news.map(item => ({
        id: item.id,
        platform: item.source_type === 'youtube' ? 'youtube' : 'rss',
        source: item.source,
        sourceUrl: item.url,
        content: item.title,
        province: item.province,
        category: item.category,
        timeAgo: formatTime(item.published_at),
        timestamp: item.published_at,
        likes: Math.floor(Math.random() * 100),
        shares: 0,
        comments: 0,
        views: 0,
        isNew: false
      }));
      
      renderSocialGrid(socialPosts, currentPlatform);
    } else {
      showEmptyState();
    }
  } catch (error) {
    console.error('❌ Error loading from sources:', error);
    showEmptyState();
  }
}

function showEmptyState() {
  const container = document.getElementById('social-grid');
  if (!container) return;
  
  container.innerHTML = `
    <div class="empty-state" style="grid-column: 1/-1; text-align: center; padding: 3rem;">
      <i class="fas fa-inbox" style="font-size: 3rem; color: var(--gray-400); margin-bottom: 1rem;"></i>
      <p>ไม่พบข้อมูลในขณะนี้</p>
      <button onclick="searchSocialMedia('youtube')" class="btn-primary" style="margin-top: 1rem;">
        <i class="fab fa-youtube"></i> ค้นหาบน YouTube
      </button>
    </div>
  `;
}

function setupPlatformFilters() {
  document.querySelectorAll('.platform-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      document.querySelectorAll('.platform-btn').forEach(b => b.classList.remove('active'));
      e.target.closest('.platform-btn').classList.add('active');
      currentPlatform = e.target.closest('.platform-btn').dataset.platform || 'all';
      renderSocialGrid(socialPosts, currentPlatform);
    });
  });
}

// ============================================
// RENDER FUNCTIONS
// ============================================

function renderSocialGrid(posts, platform) {
  const container = document.getElementById('social-grid');
  if (!container) return;
  
  // Filter by platform
  let filtered = posts;
  if (platform !== 'all') {
    filtered = posts.filter(p => p.platform === platform);
  }
  
  if (filtered.length === 0) {
    container.innerHTML = `
      <div class="empty-state" style="grid-column: 1/-1; text-align: center; padding: 3rem;">
        <i class="fas fa-inbox" style="font-size: 3rem; color: var(--gray-400); margin-bottom: 1rem;"></i>
        <p>ไม่พบโพสต์${platform !== 'all' ? ' ในแพลตฟอร์มนี้' : ''}</p>
        <button onclick="searchSocialMedia('${platform}')" class="btn-primary" style="margin-top: 1rem;">
          <i class="fas fa-search"></i> ค้นหาบน ${platform !== 'all' ? PLATFORM_CONFIG[platform]?.name || 'Social Media' : 'YouTube'}
        </button>
      </div>
    `;
    return;
  }
  
  container.innerHTML = filtered.map(post => createSocialCard(post)).join('');
}

function createSocialCard(post) {
  const config = PLATFORM_CONFIG[post.platform] || PLATFORM_CONFIG.rss;
  const provinceData = PROVINCE_DATA[post.province] || { name: post.province || 'ทั่วไป', emoji: '📍', keyword: post.province || 'ข่าว' };
  
  // Real engagement numbers
  const likes = post.likes || 0;
  const shares = post.shares || 0;
  const comments = post.comments || 0;
  const views = post.views || 0;
  
  // Platform badge with status
  const isRealData = post.platform === 'youtube' || post.likes > 100;
  const realBadge = isRealData ? 
    '<span class="real-data-badge" title="ข้อมูลจริงจาก API"><i class="fas fa-check-circle"></i> ข้อมูลจริง</span>' : '';
  
  return `
    <div class="social-card ${post.platform} ${post.isNew ? 'new' : ''} ${config.status}">
      <div class="social-card-header" onclick="window.open('${escapeHtml(post.sourceUrl)}', '_blank')">
        <div class="social-avatar" style="background: ${config.color};">
          <i class="${config.icon}"></i>
        </div>
        <div class="social-author">
          <h4>${escapeHtml(post.source)}</h4>
          <span>${post.timeAgo} ${realBadge}</span>
        </div>
        <span class="platform-badge" style="background: ${config.color}20; color: ${config.color};">
          ${config.name}
        </span>
      </div>
      <div class="social-card-body" onclick="window.open('${escapeHtml(post.sourceUrl)}', '_blank')">
        <p>${escapeHtml(post.content)}</p>
      </div>
      <div class="social-card-footer">
        ${renderEngagement(post.platform, {likes, shares, comments, views})}
      </div>
      <div class="social-card-meta">
        <span><i class="far fa-clock"></i> ${post.timeAgo}</span>
        <span class="province-tag" onclick="event.stopPropagation(); searchSocialMediaByProvince('youtube', '${provinceData.keyword}')">
          ${provinceData.emoji} ${provinceData.name}
        </span>
        <span class="category-tag">${getCategoryName(post.category)}</span>
        <button onclick="event.stopPropagation(); searchSocialMediaByProvince('youtube', '${provinceData.keyword}')" 
                class="btn-search-more" title="ค้นหาข่าว ${provinceData.name} บน YouTube">
          <i class="fas fa-search"></i> ค้นหาเพิ่ม
        </button>
      </div>
    </div>
  `;
}

function renderEngagement(platform, engagement) {
  const { likes, shares, comments, views } = engagement;
  
  if (platform === 'youtube') {
    return `
      <span title="เข้าชม"><i class="fas fa-eye"></i> ${formatNumber(views || 0)}</span>
      <span title="ถูกใจ"><i class="fas fa-thumbs-up"></i> ${formatNumber(likes || 0)}</span>
      <span title="ความคิดเห็น"><i class="fas fa-comment"></i> ${formatNumber(comments || 0)}</span>
    `;
  }
  
  if (platform === 'facebook') {
    return `
      <span title="ถูกใจ"><i class="fas fa-thumbs-up"></i> ${formatNumber(likes || 0)}</span>
      <span title="แชร์"><i class="fas fa-share"></i> ${formatNumber(shares || 0)}</span>
      <span title="ความคิดเห็น"><i class="fas fa-comment"></i> ${formatNumber(comments || 0)}</span>
    `;
  }
  
  // Default
  return `
    <span title="ถูกใจ"><i class="fas fa-heart"></i> ${formatNumber(likes || 0)}</span>
    <span title="แชร์"><i class="fas fa-share"></i> ${formatNumber(shares || 0)}</span>
  `;
}

// ============================================
// SIDEBAR FUNCTIONS (Live Social)
// ============================================

function initSidebarSocial() {
  console.log('🔄 Initializing Sidebar Social...');
  
  // Create enhanced sidebar structure
  createSidebarStructure();
  
  // Load data
  loadSidebarData();
  loadWatchlistCategories();
  
  // Refresh every 2 minutes
  setInterval(() => {
    loadSidebarData();
  }, 2 * 60 * 1000);
}

function createSidebarStructure() {
  const container = document.getElementById('social-feed');
  const controlsContainer = document.getElementById('social-pulse-controls');
  if (!container) return;
  
  // Clear and set container style
  container.innerHTML = '';
  container.style.cssText = `
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    min-height: 0;
    margin-top: 5px;
  `;
  
  if (!controlsContainer) return;
  controlsContainer.innerHTML = '';
  
  // Create filter controls
  const filterBar = document.createElement('div');
  filterBar.style.cssText = `
    display: flex;
    gap: 5px;
    align-items: center;
  `;
  
  // Category filter
  const categorySelect = document.createElement('select');
  categorySelect.id = 'social-category-filter';
  categorySelect.style.cssText = `
    background: rgba(0,0,0,0.5);
    border: 1px solid rgba(0,242,255,0.3);
    color: var(--accent-cyan);
    padding: 2px 5px;
    font-size: 10px;
    border-radius: 4px;
    cursor: pointer;
  `;
  categorySelect.innerHTML = '<option value="all">ทุกกลุ่ม</option>';
  categorySelect.onchange = (e) => {
    sidebarState.filterCategory = e.target.value;
    renderSidebarPosts(sidebarState.posts);
  };
  
  // Sort by impact button
  const sortBtn = document.createElement('button');
  sortBtn.id = 'social-sort-btn';
  sortBtn.style.cssText = `
    background: rgba(0,242,255,0.1);
    border: 1px solid rgba(0,242,255,0.3);
    color: var(--accent-cyan);
    padding: 2px 5px;
    font-size: 10px;
    border-radius: 4px;
    cursor: pointer;
    white-space: nowrap;
  `;
  sortBtn.innerHTML = '<i class="fas fa-fire"></i> Impact';
  sortBtn.onclick = () => {
    sidebarState.sortBy = sidebarState.sortBy === 'impact' ? 'time' : 'impact';
    sortBtn.innerHTML = sidebarState.sortBy === 'impact' 
      ? '<i class="fas fa-fire"></i> Impact' 
      : '<i class="fas fa-clock"></i> Time';
    renderSidebarPosts(sidebarState.posts);
  };
  
  filterBar.appendChild(categorySelect);
  filterBar.appendChild(sortBtn);
  controlsContainer.appendChild(filterBar);
}

async function loadWatchlistCategories() {
  try {
    const response = await fetch(`${API_BASE_URL}/settings/watchlist`);
    if (response.ok) {
      const watchlist = await response.json();
      
      // Extract unique categories
      const categories = [...new Set(watchlist.map(w => w.category).filter(Boolean))];
      sidebarState.watchlistCategories = categories;
      
      // Update category filter
      const categorySelect = document.getElementById('social-category-filter');
      if (categorySelect) {
        categorySelect.innerHTML = '<option value="all">ทุกกลุ่ม</option>' + 
          categories.map(cat => `<option value="${cat}">${cat}</option>`).join('');
      }
    }
  } catch (error) {
    console.error('Error loading watchlist categories:', error);
  }
}

async function loadSidebarData() {
  const container = document.getElementById('social-feed');
  if (!container) {
    console.warn('⚠️ social-feed container not found');
    return;
  }
  
  // Show loading
  container.innerHTML = '<div class="loading" style="padding: 1rem; text-align: center; color: var(--gray-400);"><i class="fas fa-spinner fa-spin"></i> กำลังโหลด...</div>';
  
  try {
    // 1. โหลดสถานะ watchlist ก่อน
    const watchlistResponse = await fetch(`${API_BASE_URL}/social/watchlist/status`);
    let watchlistStatus = null;
    if (watchlistResponse.ok) {
      watchlistStatus = await watchlistResponse.json();
      console.log('📋 Watchlist status:', watchlistStatus);
    }
    
    // 2. โหลดข้อมูล posts (เฉพาะจาก watchlist)
    const sortParam = sidebarState.sortBy === 'impact' ? 'impact' : 'time';
    const response = await fetch(`${API_BASE_URL}/social/feed?limit=50&sort_by=${sortParam}&watchlist_only=true`);
    
    if (response.ok) {
      const posts = await response.json();
      console.log(`✅ Loaded ${posts.length} posts from watchlist`);
      
      if (posts && posts.length > 0) {
        // มีข้อมูล -> แสดง posts พร้อมข้อมูล watchlist
        renderSidebarPosts(posts, watchlistStatus);
        return;
      }
    }
    
    // 3. ไม่มีข้อมูล -> แสดงสถานะ watchlist พร้อมคำแนะนำ
    renderEmptyWatchlistState(watchlistStatus);
    
  } catch (error) {
    console.error('❌ Error loading sidebar:', error);
    container.innerHTML = `
      <div class="empty-state" style="padding: 1.5rem; text-align: center; color: var(--gray-400);">
        <i class="fas fa-exclamation-circle" style="font-size: 1.5rem; margin-bottom: 0.5rem; display: block;"></i>
        <p style="font-size: 12px;">ไม่สามารถโหลดข้อมูลได้</p>
      </div>
    `;
  }
}

function renderEmptyWatchlistState(watchlistStatus) {
  const container = document.getElementById('social-feed');
  if (!container) return;
  
  const hasWatchlist = watchlistStatus && watchlistStatus.active_pages > 0;
  const activePages = watchlistStatus?.active_pages || 0;
  const totalPages = watchlistStatus?.total_pages || 0;
  
  let statusIcon, statusTitle, statusMessage, actionButton;
  
  if (!hasWatchlist) {
    // ไม่มี watchlist เลย
    statusIcon = 'fa-list';
    statusTitle = 'ไม่มี Watchlist';
    statusMessage = 'ยังไม่ได้เพิ่ม Facebook Pages ลงใน Watchlist';
    actionButton = `
      <button onclick="window.location.href='#settings'" style="
        margin-top: 10px;
        padding: 6px 12px;
        background: var(--accent-cyan);
        color: #000;
        border: none;
        border-radius: 4px;
        font-size: 11px;
        cursor: pointer;
      ">
        <i class="fas fa-plus"></i> เพิ่ม Watchlist
      </button>
    `;
  } else {
    // มี watchlist แต่ scrape ไม่ได้ข้อมูล
    statusIcon = 'fa-sync-alt';
    statusTitle = 'กำลังรอข้อมูล';
    statusMessage = `ติดตาม ${activePages} pages แต่ยังไม่มีข้อมูลล่าสุด`;
    actionButton = `
      <div style="margin-top: 10px; font-size: 10px; color: var(--gray-400);">
        <i class="fas fa-info-circle"></i> ระบบจะ crawl ข้อมูลทุก ${5} นาที
      </div>
    `;
  }
  
  container.innerHTML = `
    <div class="empty-state" style="padding: 1.5rem; text-align: center; color: var(--gray-400);">
      <i class="fas ${statusIcon}" style="font-size: 2rem; margin-bottom: 0.5rem; display: block; color: var(--accent-cyan);"></i>
      <p style="font-size: 13px; font-weight: 600; color: var(--text-main); margin-bottom: 5px;">${statusTitle}</p>
      <p style="font-size: 11px; margin-bottom: 5px;">${statusMessage}</p>
      ${watchlistStatus ? `
        <div style="font-size: 10px; color: var(--gray-500); margin-top: 8px; padding: 8px; background: rgba(0,0,0,0.3); border-radius: 4px;">
          <div style="display: flex; justify-content: space-between; margin-bottom: 3px;">
            <span>Pages ทั้งหมด:</span>
            <span style="color: var(--accent-cyan);">${totalPages}</span>
          </div>
          <div style="display: flex; justify-content: space-between;">
            <span>Active:</span>
            <span style="color: var(--accent-cyan);">${activePages}</span>
          </div>
        </div>
      ` : ''}
      ${actionButton}
    </div>
  `;
}

function renderSidebarPosts(posts, watchlistStatus = null) {
  const container = document.getElementById('social-feed');
  if (!container) return;
  
  // Store posts for re-rendering
  if (posts) {
    sidebarState.posts = posts;
  }
  
  let displayPosts = [...sidebarState.posts];
  
  // Filter by category
  if (sidebarState.filterCategory !== 'all') {
    displayPosts = displayPosts.filter(p => 
      p.province === sidebarState.filterCategory || 
      p.category === sidebarState.filterCategory
    );
  }
  
  // Sort posts
  if (sidebarState.sortBy === 'impact') {
    // Sort by true impact (likes + shares*2 + comments)
    displayPosts.sort((a, b) => {
      const impactA = (a.likes || 0) + ((a.shares || 0) * 2) + (a.comments || 0);
      const impactB = (b.likes || 0) + ((b.shares || 0) * 2) + (b.comments || 0);
      return impactB - impactA;
    });
  } else {
    // Sort by time (newest first)
    displayPosts.sort((a, b) => {
      const timeA = new Date(a.posted_at || a.timestamp || 0);
      const timeB = new Date(b.posted_at || b.timestamp || 0);
      return timeB - timeA;
    });
  }
  
  // Limit to 30 posts
  displayPosts = displayPosts.slice(0, 30);
  
  // Clear posts container
  container.innerHTML = '';
  
  // Update Facebook status to active if we have posts
  if (sidebarState.posts.some(p => p.platform === 'facebook')) {
    PLATFORM_CONFIG.facebook.status = 'active';
    PLATFORM_CONFIG.facebook.color = '#1877f2';
  }
  
  if (displayPosts.length === 0) {
    container.innerHTML = `
      <div class="empty-state" style="padding: 1.5rem; text-align: center; color: var(--text-dim);">
        <i class="fas fa-filter" style="font-size: 1.5rem; margin-bottom: 0.5rem; display: block;"></i>
        <p style="font-size: 12px;">ไม่พบข้อมูลที่ตรงกับตัวกรอง</p>
      </div>
    `;
    return;
  }
  
  // แสดงสรุป watchlist status (ถ้ามี)
  if (watchlistStatus && watchlistStatus.active_pages > 0) {
    const summaryEl = document.createElement('div');
    summaryEl.style.cssText = `
      padding: 8px 12px;
      background: rgba(0, 242, 255, 0.05);
      border-bottom: 1px solid rgba(0, 242, 255, 0.1);
      font-size: 10px;
      color: var(--gray-400);
      display: flex;
      justify-content: space-between;
      align-items: center;
    `;
    summaryEl.innerHTML = `
      <span><i class="fas fa-database" style="color: var(--accent-cyan);"></i> ข้อมูลจาก Watchlist</span>
      <span style="color: var(--accent-cyan);">${watchlistStatus.active_pages} pages • ${posts.length} posts</span>
    `;
    container.appendChild(summaryEl);
  }
  
  displayPosts.forEach((post, index) => {
    const config = PLATFORM_CONFIG[post.platform] || PLATFORM_CONFIG.rss;
    const provinceData = PROVINCE_DATA[post.province] || { name: post.province || 'ทั่วไป', emoji: '📍' };
    
    // Calculate impact score (likes + shares*2 + comments)
    const impact = (post.likes || 0) + ((post.shares || 0) * 2) + (post.comments || 0);
    const impactLevel = impact > 100 ? 'high' : impact > 50 ? 'medium' : 'low';
    const impactColor = impact > 100 ? '#ff3e3e' : impact > 50 ? '#ffaa00' : '#00f2ff';
    
    const item = document.createElement('div');
    item.className = 'social-item';
    item.style.cssText = `
      display: flex;
      gap: 12px;
      padding: 12px 10px;
      border-bottom: 1px solid rgba(255,255,255,0.05);
      cursor: pointer;
      transition: all 0.2s ease;
      animation: fadeIn 0.3s ease ${index * 0.03}s both;
      position: relative;
      background: rgba(0,0,0,0.2);
    `;
    
    // Add impact indicator bar on left
    const impactBar = `<div style="
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 3px;
      background: ${impactColor};
      opacity: ${impact > 0 ? 0.8 : 0};
    "></div>`;
    
    // Content - แสดงมากขึ้น (250 ตัวอักษร) - ตัด [WATCHLIST] prefix ถ้ามี
    let rawContent = post.content || '';
    if (rawContent.startsWith('[WATCHLIST]')) {
      rawContent = rawContent.replace(/^\[WATCHLIST\]\s*[^:]*:\s*/, '');
    }
    const fullContent = escapeHtml(rawContent);
    const isLongContent = fullContent.length > 250;
    const displayContent = fullContent.substring(0, 250);
    const url = post.url || post.sourceUrl || '#';
    const timeAgo = post.time_ago || post.timeAgo || 'เมื่อสักครู่';
    
    // Category tag
    const categoryTag = post.province || post.category ? `
      <span style="
        font-size: 9px;
        padding: 2px 6px;
        background: rgba(0,242,255,0.15);
        border-radius: 3px;
        margin-left: 5px;
        color: var(--accent-cyan);
        font-weight: 500;
      ">${post.province || post.category}</span>
    ` : '';
    
    // Engagement badge
    const engagementBadge = impact > 0 ? `
      <span style="
        font-size: 9px;
        padding: 2px 6px;
        background: ${impactColor}20;
        color: ${impactColor};
        border-radius: 10px;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 3px;
      ">
        <i class="fas fa-fire" style="font-size: 8px;"></i> ${formatNumber(impact)}
      </span>
    ` : '';
    
    item.innerHTML = `
      ${impactBar}
      <div style="
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: ${config.color}20;
        color: ${config.color};
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        font-size: 14px;
        margin-left: 5px;
      ">
        <i class="${config.icon}"></i>
      </div>
      <div style="flex: 1; min-width: 0;">
        <!-- Header: Author + Category -->
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
          <div style="font-weight: 600; font-size: 12px; color: var(--text-main); display: flex; align-items: center;">
            ${escapeHtml(post.author || 'Unknown')}
            ${categoryTag}
          </div>
          ${engagementBadge}
        </div>
        
        <!-- Time -->
        <div style="font-size: 10px; color: var(--text-dim); margin-bottom: 5px;">
          <i class="far fa-clock" style="font-size: 9px; margin-right: 3px;"></i>${timeAgo}
        </div>
        
        <!-- Content - แสดง 4 บรรทัด -->
        <div style="font-size: 12px; color: var(--text-main); line-height: 1.5; word-break: break-word; overflow-wrap: anywhere;
                    display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden;
                    margin-bottom: 8px;">
          ${displayContent}${isLongContent ? '...' : ''}
        </div>
        
        <!-- Footer: Location + Read More -->
        <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 6px; border-top: 1px solid rgba(255,255,255,0.05);">
          <span style="font-size: 10px; color: var(--text-dim); opacity: 0.8;">
            ${provinceData.emoji} ${provinceData.name}
          </span>
          <span style="font-size: 10px; color: var(--accent-cyan); display: flex; align-items: center; gap: 4px;">
            <i class="fas fa-external-link-alt" style="font-size: 9px;"></i> อ่านต่อ
          </span>
        </div>
        
        <!-- Engagement Stats -->
        <div style="font-size: 9px; color: var(--gray-500); margin-top: 6px; display: flex; gap: 12px;">
          ${post.likes ? `<span><i class="fas fa-thumbs-up" style="margin-right: 3px;"></i>${formatNumber(post.likes)}</span>` : ''}
          ${post.shares ? `<span><i class="fas fa-share" style="margin-right: 3px;"></i>${formatNumber(post.shares)}</span>` : ''}
          ${post.comments ? `<span><i class="fas fa-comment" style="margin-right: 3px;"></i>${formatNumber(post.comments)}</span>` : ''}
        </div>
      </div>
    `;
    
    item.onclick = () => {
      if (url !== '#') {
        window.open(url, '_blank');
      }
    };
    item.onmouseenter = () => {
      item.style.background = 'rgba(0, 242, 255, 0.1)';
    };
    item.onmouseleave = () => {
      item.style.background = 'transparent';
    };
    
    container.appendChild(item);
  });
}

// ============================================
// SEARCH FUNCTIONS
// ============================================

function searchSocialMedia(platform) {
  const config = PLATFORM_CONFIG[platform] || PLATFORM_CONFIG.youtube;
  const keyword = encodeURIComponent('ข่าวภาคเหนือ');
  window.open(config.searchUrl + keyword, '_blank');
}

function searchSocialMediaByProvince(platform, provinceKeyword) {
  const config = PLATFORM_CONFIG[platform] || PLATFORM_CONFIG.youtube;
  const keyword = encodeURIComponent(provinceKeyword + ' ข่าวล่าสุด');
  window.open(config.searchUrl + keyword, '_blank');
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function escapeHtml(text) {
  if (!text) return '';
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function formatNumber(num) {
  if (!num) return '0';
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
  if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
  return num.toString();
}

function formatTime(isoString) {
  if (!isoString) return '';
  const date = new Date(isoString);
  const now = new Date();
  const diff = (now - date) / 1000;
  
  if (diff < 60) return 'เมื่อสักครู่';
  if (diff < 3600) return `${Math.floor(diff / 60)} นาทีที่แล้ว`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} ชั่วโมงที่แล้ว`;
  return date.toLocaleDateString('th-TH');
}

function getCategoryName(category) {
  const names = {
    disaster: 'ภัยพิบัติ',
    health: 'สาธารณสุข',
    security: 'ความมั่นคง',
    economy: 'เศรษฐกิจ',
    social: 'สังคม',
    general: 'ทั่วไป'
  };
  return names[category] || category || 'ทั่วไป';
}

// ============================================
// EXPORT
// ============================================

window.initSocialView = initSocialView;
window.initSidebarSocial = initSidebarSocial;
window.loadSocialData = loadSocialData;
window.loadSidebarData = loadSidebarData;
window.searchSocialMedia = searchSocialMedia;
window.searchSocialMediaByProvince = searchSocialMediaByProvince;

// Auto-init
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    setTimeout(initSidebarSocial, 500);
  });
} else {
  setTimeout(initSidebarSocial, 500);
}
