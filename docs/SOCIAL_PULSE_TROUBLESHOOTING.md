# คู่มือแก้ไขปัญหา Social Pulse ไม่แสดงข้อมูล Facebook

## 📋 ปัญหาที่เกิดขึ้น

Social Pulse ไม่แสดงโพสจาก Facebook Watchlist โดยมีอาการดังนี้:
- แสดง "ไม่พบข้อมูล" หรือ "กำลังรอข้อมูล"
- Database มี 0 posts ในตาราง `social_posts`
- Logs แสดง "Scraped 0 posts from [page_name]"

---

## 🔍 สาเหตุ

Facebook เปลี่ยนแปลงโครงสร้างหน้าเว็บ (layout) อยู่เสมอ ทำให้ตัวเลือก element (selector) เดิมไม่สามารถดึงข้อมูลได้ อีกทั้งต้องการการตั้งค่าเบราว์เซอร์ที่เหมาะสมเพื่อหลีกเลี่ยงการถูกตรวจจับว่าเป็น bot

---

## 🛠️ วิธีแก้ไข

### 1. ปรับปรุง `facebook_web_scraper.py`

#### 1.1 เพิ่ม Arguments สำหรับ Chromium

```python
browser = p.chromium.launch(
    headless=self.headless,
    args=[
        '--disable-blink-features=AutomationControlled',
        '--no-sandbox',
        '--disable-web-security',
        '--disable-features=IsolateOrigins,site-per-process'
    ]
)
```

**เหตุผล:**
- `--disable-blink-features=AutomationControlled` ป้องกันการตรวจจับ webdriver
- `--disable-web-security` ปิดการตรวจสอบ CORS
- `--disable-features=IsolateOrigins,site-per-process` ปิด site isolation

#### 1.2 ปรับ User-Agent

```python
context = browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    locale='th-TH',
    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)
```

#### 1.3 เพิ่ม Script ป้องกันการตรวจจับ

```python
context.add_init_script("""
    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
    Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
    window.chrome = {runtime: {}};
    window.Notification = undefined;
""")
```

#### 1.4 ปรับปรุง JavaScript ดึงข้อมูลโพส

**หลักการสำคัญ:** ต้องลองหลาย selectors เพราะ Facebook มีหลายรูปแบบ layout

```javascript
// ลองหาโพสจากหลาย selector
const postSelectors = [
    '[role="article"]',
    'div[data-pagelet="ProfileTimeline"] > div > div',
    'div[role="main"] [role="article"]',
    'div[data-testid="newsFeedStream"] > div'
];

// ลองหาเนื้อหาจากหลาย selector
const contentSelectors = [
    'span[dir="auto"]',
    'div[data-ad-preview="message"] span',
    'div[dir="auto"]',
    'div[data-testid="post_message"]',
    '.userContent',
    'div[class*="text"] span'
];

// ลองหาชื่อเพจจากหลาย selector
const authorSelectors = [
    'h3 a[role="link"]',
    'a[role="link"] strong',
    'span[id*="title"] a',
    'a[href*="/profile.php"] strong',
    'div[role="button"] span'
];
```

#### 1.5 ตรวจสอบ Redirect ไปหน้า Login

```python
current_url = page.url
if 'login' in current_url or 'checkpoint' in current_url:
    logger.warning(f"Redirected to login/checkpoint: {current_url}")
    browser.close()
    return []
```

#### 1.6 เพิ่มเวลารอ Content โหลด

```python
# รอ selector หลัก
try:
    page.wait_for_selector('[role="article"]', timeout=15000)
except:
    logger.warning("No [role='article'] found, trying alternative selectors...")
    # ลอง selectors อื่น

# รอเพิ่มสำหรับ dynamic content
page.wait_for_timeout(8000)

# Scroll หลายรอบเพื่อโหลด content
for i in range(min(limit + 3, 10)):
    page.evaluate('window.scrollBy(0, 800)')
    page.wait_for_timeout(2000)
```

---

## 📝 โครงสร้าง Code ที่ถูกต้อง

### ไฟล์: `backend/app/services/facebook_web_scraper.py`

```python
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
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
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
            
            response = page.goto(url, wait_until='networkidle', timeout=90000)
            if not response or response.status >= 400:
                logger.error(f"Failed to load page")
                browser.close()
                return []
            
            # Check redirect
            current_url = page.url
            if 'login' in current_url or 'checkpoint' in current_url:
                logger.warning(f"Redirected to login: {current_url}")
                browser.close()
                return []
            
            # Wait for content
            try:
                page.wait_for_selector('[role="article"]', timeout=15000)
            except:
                pass
            
            page.wait_for_timeout(8000)
            posts = self._extract_posts(page, limit)
            
            context.close()
            browser.close()
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        logger.error(traceback.format_exc())
    
    return [p.to_dict() for p in posts]
```

---

## ✅ วิธีตรวจสอบว่าทำงานได้

### 1. ทดสอบผ่าน Script

สร้างไฟล์ `test_fb_crawl.py`:

```python
import sys
import asyncio
sys.path.insert(0, 'app')

from app.services.facebook_service import FacebookService

async def test():
    fb = FacebookService(use_web_scraper=True, use_graph_api=False)
    posts = await fb.get_page_posts_async('thairath', threshold=0, limit=3)
    print(f"Got {len(posts)} posts")
    for p in posts:
        print(f"- {p.get('content', 'NO CONTENT')[:50]}...")

asyncio.run(test())
```

รันคำสั่ง:
```bash
cd backend
python test_fb_crawl.py
```

**ผลลัพธ์ที่ถูกต้อง:**
```
Got 1 posts
- "อนุทิน" พูดชัด ไม่ควบ "กลาโหม"...
```

### 2. ตรวจสอบ Database

```bash
cd backend
python -c "
from app.database import SessionLocal, SocialMediaPost
db = SessionLocal()
count = db.query(SocialMediaPost).count()
print(f'Posts: {count}')
for p in db.query(SocialMediaPost).limit(3).all():
    print(f'- {p.author}: {p.content[:50]}...')
db.close()
"
```

### 3. ตรวจสอบ API

เปิด browser ไปที่:
```
http://localhost:8000/api/v1/social/feed
```

ควรเห็น JSON มีข้อมูล posts

### 4. ตรวจสอบ Logs

```bash
cd backend
python run.py
```

ดู log ต้องมี:
```
INFO - Scraped X posts from [page_name]
INFO - Intelligence Sync Completed. Added Y social pulse items
```

---

## 🔄 ขั้นตอนการ Crawl ข้อมูลใหม่

### วิธีที่ 1: Trigger ผ่าน API (แนะนำ)

```bash
curl -X POST http://localhost:8000/api/v1/crawl/trigger
```

หรือ PowerShell:
```powershell
Invoke-WebRequest -Uri http://localhost:8000/api/v1/crawl/trigger -Method POST
```

### วิธีที่ 2: รอ Auto Crawl

ระบบจะ crawl อัตโนมัติทุก 5 นาที (ตั้งค่าใน `config.py`)

### วิธีที่ 3: Crawl ผ่าน Script

```bash
cd backend
python crawl_now.py
```

---

## ⚠️ ข้อควรระวัง

1. **Facebook อาจ Block IP**: ถ้า crawl ถี่เกินไป อาจถูก block ชั่วคราว
2. **ต้องใช้ Headless Browser**: ไม่สามารถใช้ BeautifulSoup/Requests ได้เพราะ Facebook ใช้ JavaScript
3. **Selectors เปลี่ยนบ่อย**: ถ้าไม่ทำงานอีก ต้องมาอัพเดท selectors ใหม่
4. **ต้องใช้ UTF-8**: ตรวจสอบว่าไฟล์บันทึกเป็น UTF-8 เพื่อรองรับภาษาไทย

---

## 🆘 ถ้ายังไม่ทำงาน

1. ตรวจสอบว่า Playwright ติดตั้งถูกต้อง:
```bash
pip install playwright
playwright install chromium
```

2. ลองรันด้วย `headless=False` เพื่อดูว่า browser ทำอะไร:
```python
scraper = FacebookWebScraper(headless=False)
```

3. ตรวจสอบว่า page เป็น public:
- ลองเปิด `https://facebook.com/{page_id}` ใน browser
- ถ้าต้อง login แสดงว่า page เป็น private

4. ดู screenshot เพื่อ debug:
```python
page.screenshot(path='debug.png')
```

---

## 📚 References

- Facebook Page: ต้องเป็น Public Page เท่านั้น
- Selectors: ใช้ Chrome DevTools (F12) เพื่อหา selectors ใหม่
- Playwright Docs: https://playwright.dev/python/

---

**เขียนเมื่อ:** 2026-03-02
**แก้ไขล่าสุด:** 2026-03-02
**เวอร์ชัน:** 1.0
