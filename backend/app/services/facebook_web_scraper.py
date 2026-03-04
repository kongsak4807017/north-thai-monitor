"""
Facebook Web Scraper - SYNC API
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass
from loguru import logger

try:
    from playwright.sync_api import sync_playwright
    WEB_SCRAPER_AVAILABLE = True
except ImportError:
    WEB_SCRAPER_AVAILABLE = False
    sync_playwright = None


@dataclass
class FacebookPost:
    post_id: str
    content: str
    author: str
    url: str
    posted_at: datetime
    likes: int
    shares: int
    comments: int
    platform: str = "facebook"
    
    def to_dict(self) -> Dict:
        return {
            "post_id": self.post_id,
            "content": self.content,
            "author": self.author,
            "url": self.url,
            "posted_at": self.posted_at.isoformat() if self.posted_at else None,
            "likes": self.likes,
            "shares": self.shares,
            "comments": self.comments,
            "interactions": self.likes + self.shares + self.comments,
            "platform": self.platform
        }


class FacebookWebScraper:
    def __init__(self, headless: bool = True, proxy: Optional[str] = None):
        self.headless = headless
        self.proxy = proxy
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        return False
        
    def get_page_posts(self, page_username: str, limit: int = 10) -> List[Dict]:
        if not WEB_SCRAPER_AVAILABLE:
            logger.error("Web Scraper not available - playwright not installed")
            return []
        
        posts = []
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=self.headless,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-web-security',
                        '--disable-features=IsolateOrigins,site-per-process'
                    ]
                )
                
                context = browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    locale='th-TH',
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                    window.chrome = {runtime: {}};
                    window.Notification = undefined;
                """)
                
                page = context.new_page()
                url = f"https://www.facebook.com/{page_username}"
                logger.info(f"Scraping: {url}")
                
                # Go to page and wait for content
                response = page.goto(url, wait_until='networkidle', timeout=90000)
                if not response or response.status >= 400:
                    logger.error(f"Failed to load page: {response.status if response else 'No response'}")
                    browser.close()
                    return []
                
                # Check if redirected to login
                current_url = page.url
                if 'login' in current_url or 'checkpoint' in current_url:
                    logger.warning(f"Redirected to login/checkpoint: {current_url}")
                    browser.close()
                    return []
                
                # Wait for posts to load - try multiple selectors
                try:
                    page.wait_for_selector('[role="article"]', timeout=15000)
                except:
                    logger.warning("No [role='article'] found, trying alternative selectors...")
                    try:
                        page.wait_for_selector('div[data-pagelet="ProfileTimeline"]', timeout=10000)
                    except:
                        pass
                
                # Additional wait for dynamic content
                page.wait_for_timeout(8000)
                
                posts = self._extract_posts(page, limit)
                logger.info(f"Scraped {len(posts)} posts from {page_username}")
                
                context.close()
                browser.close()
        except Exception as e:
            logger.error(f"Error scraping {page_username}: {e}")
            import traceback
            logger.error(traceback.format_exc())
        
        return [p.to_dict() for p in posts]
    
    def _extract_posts(self, page, limit: int) -> List[FacebookPost]:
        posts = []
        try:
            # Scroll multiple times to load more content
            for i in range(min(limit + 3, 10)):
                page.evaluate('window.scrollBy(0, 800)')
                page.wait_for_timeout(2000)
            
            # Wait a bit more for any lazy-loaded content
            page.wait_for_timeout(3000)
            
            js_code = '''(limit) => {
                const posts = [];
                const seen = new Set();
                
                const extractNumber = (text) => {
                    if (!text) return 0;
                    const clean = text.replace(/[^\\d.KkMm]/g, '');
                    if (clean.includes('K') || clean.includes('k')) {
                        return Math.floor(parseFloat(clean) * 1000);
                    }
                    if (clean.includes('M') || clean.includes('m')) {
                        return Math.floor(parseFloat(clean) * 1000000);
                    }
                    return parseInt(clean) || 0;
                };
                
                // Try multiple selectors for posts
                const postSelectors = [
                    '[role="article"]',
                    'div[data-pagelet="ProfileTimeline"] > div > div',
                    'div[role="main"] [role="article"]',
                    'div[data-testid="newsFeedStream"] > div'
                ];
                
                let articles = [];
                for (const selector of postSelectors) {
                    articles = document.querySelectorAll(selector);
                    if (articles.length > 0) break;
                }
                
                articles.forEach((article, index) => {
                    if (posts.length >= limit) return;
                    try {
                        // Try multiple content selectors
                        let content = '';
                        const contentSelectors = [
                            'span[dir="auto"]',
                            'div[data-ad-preview="message"] span',
                            'div[dir="auto"]',
                            'div[data-testid="post_message"]',
                            '.userContent',
                            'div[class*="text"] span'
                        ];
                        
                        for (const sel of contentSelectors) {
                            const els = article.querySelectorAll(sel);
                            for (const el of els) {
                                const text = el.textContent.trim();
                                if (text.length > 30 && !seen.has(text.substring(0, 50))) {
                                    content = text;
                                    seen.add(text.substring(0, 50));
                                    break;
                                }
                            }
                            if (content) break;
                        }
                        
                        if (!content || content.length < 30) return;
                        
                        // Get author
                        let author = 'Facebook';
                        const authorSelectors = [
                            'h3 a[role="link"]',
                            'a[role="link"] strong',
                            'span[id*="title"] a',
                            'a[href*="/profile.php"] strong',
                            'div[role="button"] span'
                        ];
                        for (const sel of authorSelectors) {
                            const el = article.querySelector(sel);
                            if (el && el.textContent.trim()) {
                                author = el.textContent.trim();
                                break;
                            }
                        }
                        
                        // Get post URL
                        let url = '';
                        const linkSelectors = [
                            'a[href*="/posts/"]',
                            'a[href*="/videos/"]',
                            'a[href*="/photos/"]',
                            'span a[role="link"]'
                        ];
                        for (const sel of linkSelectors) {
                            const el = article.querySelector(sel);
                            if (el && el.href) {
                                url = el.href;
                                break;
                            }
                        }
                        
                        // Get engagement
                        let likes = 0, shares = 0, comments = 0;
                        const allText = article.textContent;
                        
                        // Look for engagement patterns
                        const likeMatch = allText.match(/(\d+[\d,KMkm]*)\s*(ถูกใจ|Like)/);
                        const shareMatch = allText.match(/(\d+[\d,KMkm]*)\s*(แชร์|Share)/);
                        const commentMatch = allText.match(/(\d+[\d,KMkm]*)\s*(ความคิดเห็น|Comment)/);
                        
                        if (likeMatch) likes = extractNumber(likeMatch[1]);
                        if (shareMatch) shares = extractNumber(shareMatch[1]);
                        if (commentMatch) comments = extractNumber(commentMatch[1]);
                        
                        // Alternative: aria-label approach
                        const buttons = article.querySelectorAll('[role="button"]');
                        buttons.forEach(btn => {
                            const label = btn.getAttribute('aria-label') || '';
                            const text = btn.textContent || '';
                            
                            if (label.includes('ถูกใจ') || label.includes('Like')) {
                                likes = extractNumber(label) || likes;
                            }
                            if (label.includes('แชร์') || label.includes('Share')) {
                                shares = extractNumber(label) || shares;
                            }
                            if (label.includes('ความคิดเห็น') || label.includes('Comment')) {
                                comments = extractNumber(label) || comments;
                            }
                        });
                        
                        posts.push({
                            post_id: 'fb_' + Date.now() + '_' + index,
                            content: content.substring(0, 1500),
                            author: author,
                            url: url || window.location.href,
                            likes: likes,
                            shares: shares,
                            comments: comments
                        });
                    } catch (e) {
                        console.error('Error processing article:', e);
                    }
                });
                return posts;
            }'''
            
            post_data = page.evaluate(js_code, limit)
            logger.info(f"Extracted {len(post_data)} posts from page")
            
            for data in post_data[:limit]:
                posts.append(FacebookPost(
                    post_id=str(data['post_id']),
                    content=data['content'],
                    author=data['author'],
                    url=data['url'],
                    posted_at=datetime.utcnow(),
                    likes=data.get('likes', 0),
                    shares=data.get('shares', 0),
                    comments=data.get('comments', 0)
                ))
        except Exception as e:
            logger.error(f"Error extracting posts: {e}")
            import traceback
            logger.error(traceback.format_exc())
        return posts


class FacebookScraperManager:
    def __init__(self, use_scraper: bool = True, use_api: bool = False):
        self.use_scraper = use_scraper
        self.use_api = use_api
        self._executor = ThreadPoolExecutor(max_workers=2)
        
    async def get_page_posts(self, page_username: str, limit: int = 10) -> List[Dict]:
        if not WEB_SCRAPER_AVAILABLE:
            return []
        loop = asyncio.get_event_loop()
        scraper = FacebookWebScraper(headless=True)
        return await loop.run_in_executor(
            self._executor, scraper.get_page_posts, page_username, limit
        )


async def scrape_facebook_page(page_username: str, limit: int = 10) -> List[Dict]:
    if not WEB_SCRAPER_AVAILABLE:
        return []
    loop = asyncio.get_event_loop()
    scraper = FacebookWebScraper(headless=True)
    with ThreadPoolExecutor() as executor:
        return await loop.run_in_executor(
            executor, scraper.get_page_posts, page_username, limit
        )
