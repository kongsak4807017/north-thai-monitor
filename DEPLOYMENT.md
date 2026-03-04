# 🚀 คู่มือ Deploy ระบบ Thailand Intelligence Monitor ขึ้นออนไลน์

## 📋 สิ่งที่ต้องเตรียมก่อน Deploy

### 1. แก้ไขโค้ดให้พร้อมใช้งานบน Production

#### แก้ไข `backend/app/config.py`
```python
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # App
    APP_NAME: str = "Thailand News Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False  # ปิด debug mode
    
    # URLs for display
    PUBLIC_HOST: str = "your-app-name.onrender.com"  # เปลี่ยนตาม domain จริง
    
    # API
    API_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"  # เปลี่ยนเป็น 0.0.0.0 เพื่อรับ connection จากภายนอก
    PORT: int = 8000
    
    # Database - ใช้ PostgreSQL สำหรับ Production
    DATABASE_URL: str = "postgresql://user:pass@localhost/dbname"  # เปลี่ยนตาม hosting
    
    # CORS - ระบุ domain ที่อนุญาต
    CORS_ORIGINS: list = [
        "https://your-app-name.onrender.com",
        "https://your-custom-domain.com"
    ]
    
    # Crawler Settings
    CRAWLER_INTERVAL_MINUTES: int = 15  # เพิ่ม interval สำหรับ production
    MAX_NEWS_PER_SOURCE: int = 100
    NEWS_RETENTION_DAYS: int = 7
    
    # API Keys (ตั้งค่าใน Environment Variables ของ Hosting)
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    TWITTER_BEARER_TOKEN: str = ""
    FACEBOOK_ACCESS_TOKEN: str = ""
    YOUTUBE_API_KEY: str = ""
    
    # File paths - ใช้ /tmp สำหรับ cloud hosting
    DATA_DIR: str = "/tmp/data"
    LOG_DIR: str = "/tmp/logs"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

#### สร้างไฟล์ `backend/render.yaml` สำหรับ Render.com
```yaml
services:
  - type: web
    name: thailand-intel-monitor
    runtime: python
    buildCommand: |
      pip install -r requirements.txt
      playwright install chromium
      playwright install-deps chromium
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: DATABASE_URL
        fromDatabase:
          name: thai-intel-db
          property: connectionString
      - key: GEMINI_API_KEY
        sync: false  # ต้องใส่เองใน Dashboard
      - key: FACEBOOK_ACCESS_TOKEN
        sync: false
      - key: YOUTUBE_API_KEY
        sync: false
      - key: DEBUG
        value: "false"
      - key: CRAWLER_INTERVAL_MINUTES
        value: "15"
    autoDeploy: true
    plan: standard  # หรือ starter สำหรับฟรี

databases:
  - name: thai-intel-db
    databaseName: thai_intel
    user: thai_intel
    plan: starter  # หรือ standard
```

#### แก้ไข `backend/app/database.py` - รองรับ PostgreSQL
```python
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from .config import get_settings

settings = get_settings()

# Database setup - รองรับทั้ง SQLite และ PostgreSQL
database_url = settings.DATABASE_URL

if database_url.startswith("postgresql"):
    engine = create_engine(database_url)
else:
    # SQLite
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False}
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ... (models เหมือนเดิม)

# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### แก้ไข `backend/requirements.txt` เพิ่ม psycopg2
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-multipart>=0.0.6

# Database - เพิ่ม PostgreSQL support
psycopg2-binary>=2.9.9  # สำหรับ PostgreSQL
# หรือใช้ pg8000 ถ้า psycopg2 มีปัญหา
# pg8000>=1.30.0

# RSS Feed
feedparser>=6.0.11
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=4.9.0

# Async
aiohttp>=3.9.0
apscheduler>=3.10.0

# Utilities
python-dotenv>=1.0.0
loguru>=0.7.0
httpx>=0.25.0

# Facebook Web Scraping
playwright>=1.40.0
```

#### สร้างไฟล์ `backend/Procfile` (สำหรับ Heroku หรือ Render)
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## 🌐 ตัวเลือก Hosting ที่แนะนำ

### 1. Render.com (แนะนำ ⭐) - มีฟรีและจ่าย
**ข้อดี:**
- รองรับ Python + PostgreSQL
- Auto-deploy จาก GitHub
- SSL ฟรี
- ใช้งานง่าย

**ราคา:**
- Web Service: ฟรี (sleep หลังไม่ใช้ 15 นาที)
- PostgreSQL: ฟรี 90 วัน แล้วต้อง upgrade

**ขั้นตอน:**
1. สมัคร https://render.com
2. Create New → Blueprint
3. Connect GitHub repo
4. Render จะอ่าน `render.yaml` อัตโนมัติ
5. ใส่ Environment Variables ที่เหลือใน Dashboard

---

### 2. Railway.app - มีฟรี $5/เดือน
**ข้อดี:**
- ใช้งานง่าย
- รองรับ Python + PostgreSQL
- ไม่ sleep

**ราคา:**
- ฟรี $5 credit/เดือน (พอใช้งานเล็กๆ)
- จ่ายตาม usage

**ขั้นตอน:**
1. สมัคร https://railway.app
2. New Project → Deploy from GitHub
3. Add PostgreSQL database
4. ตั้งค่า Environment Variables

---

### 3. VPS (DigitalOcean, Linode, AWS EC2)
**ข้อดี:**
- ควบคุมเต็มที่
- ไม่มี limitation
- ราคาคงที่

**ราคา:**
- DigitalOcean: $6/เดือน ขึ้นไป
- Linode: $5/เดือน ขึ้นไป

**ขั้นตอน:**
1. สร้าง Droplet/Instance (Ubuntu 22.04)
2. ติดตั้ง Docker + Docker Compose (แนะนำ)
3. Deploy ผ่าน Docker

---

## 🐳 วิธี Deploy ด้วย Docker (แนะนำสำหรับ VPS)

สร้างไฟล์ `docker-compose.yml`:
```yaml
version: '3.8'

services:
  app:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/thai_intel
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - FACEBOOK_ACCESS_TOKEN=${FACEBOOK_ACCESS_TOKEN}
      - DEBUG=false
    depends_on:
      - db
    volumes:
      - ./logs:/tmp/logs
    restart: unless-stopped

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=thai_intel
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./frontend:/usr/share/nginx/html:ro
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - app
    restart: unless-stopped

volumes:
  postgres_data:
```

สร้างไฟล์ `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# ติดตั้ง system dependencies สำหรับ Playwright
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    libgconf-2-4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libgdk-pixbuf2.0-0 \
    libgtk-3-0 \
    libgbm1 \
    libnss3 \
    libxss1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ติดตั้ง Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

สร้างไฟล์ `nginx.conf`:
```nginx
events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    server {
        listen 80;
        server_name _;

        # Frontend static files
        location / {
            root /usr/share/nginx/html;
            index index.html;
            try_files $uri $uri/ /index.html;
        }

        # API proxy
        location /api/ {
            proxy_pass http://app:8000/api/;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
        }
    }
}
```

**คำสั่ง Deploy:**
```bash
# บน VPS
git clone <your-repo>
cd north-thai-monitor

# สร้าง .env ไฟล์
echo "GEMINI_API_KEY=your_key" > .env
echo "FACEBOOK_ACCESS_TOKEN=your_token" >> .env

# Run
docker-compose up -d

# ดู logs
docker-compose logs -f app
```

---

## ⚠️ ปัญหาที่มักเจอและวิธีแก้

### 1. Playwright ไม่ทำงานบน Render/Railway
**แก้ไข:**
- ใช้ `playwright install-deps` ใน build command
- หรือใช้ Docker แทน

### 2. SQLite ไม่ทำงานบน Cloud
**แก้ไข:**
- เปลี่ยนเป็น PostgreSQL
- หรือใช้ External SQLite (ไม่แนะนำ)

### 3. CORS Error
**แก้ไข:**
```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # ระบุ domain จริง
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. Static Files ไม่โหลด
**แก้ไข:**
```python
# backend/app/main.py
# เพิ่ม route สำหรับ serve frontend
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app.mount("/static", StaticFiles(directory="../frontend"), name="static")

@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")
```

---

## 🔐 สิ่งที่ต้องทำก่อน Deploy จริง

### 1. Security Checklist
- [ ] เปลี่ยน SECRET_KEY (ถ้ามี)
- [ ] ปิด DEBUG mode
- [ ] ตั้งค่า CORS อย่างเคร่งครัด
- [ ] ใช้ HTTPS only
- [ ] ซ่อน API Keys ใน Environment Variables

### 2. Performance Checklist
- [ ] เพิ่ม Caching
- [ ] ใช้ CDN สำหรับ static files (ถ้ามี)
- [ ] ตั้งค่า Database connection pooling
- [ ] Monitor memory usage (Playwright ใช้ RAM สูง)

### 3. Backup Strategy
- [ ] ตั้งค่า Database backup อัตโนมัติ
- [ ] เก็บ logs ไว้นานอย่างน้อย 7 วัน

---

## 📞 ตัวอย่างคำสั่งสำหรับ Render.com

```bash
# 1. Push code ขึ้น GitHub
git add .
git commit -m "Prepare for deployment"
git push origin main

# 2. ที่ Render Dashboard
# - New → Blueprint
# - Connect GitHub
# - Render จะสร้าง service อัตโนมัติจาก render.yaml

# 3. ใส่ Environment Variables ที่เหลือ:
# - GEMINI_API_KEY
# - FACEBOOK_ACCESS_TOKEN  
# - YOUTUBE_API_KEY

# 4. Deploy!
```

---

## 💰 ค่าใช้จ่ายโดยประมาณต่อเดือน

| Hosting | Database | ราคา/เดือน | เหมาะกับ |
|---------|----------|------------|----------|
| Render Free | PostgreSQL Free | $0 | ทดสอบ |
| Render Starter | PostgreSQL Starter | $7 + $15 | ใช้งานจริงเล็กๆ |
| Railway | รวมใน credit | $5 (ฟรี) | ใช้งานเล็กๆ |
| DigitalOcean | PostgreSQL | $6 + $15 | ใช้งานจริง |
| AWS EC2 | RDS | ~$20-30 | Enterprise |

---

**แนะนำสำหรับเริ่มต้น:** Render.com Starter ($22/เดือน) หรือ Railway ($5/เดือน)

**แนะนำสำหรับ Production:** VPS + Docker ควบคุมเต็มที่และคุ้มค่ากว่าในระยะยาว