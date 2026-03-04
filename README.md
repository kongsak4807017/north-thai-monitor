# Thailand News Monitor 🗺️📡

ระบบติดตามข่าวสารและข้อมูลโซเชียลมีเดียเรียลไทม์ ครอบคลุมทุกภูมิภาคทั่วประเทศไทย (ภาคเหนือ, ภาคอีสาน, ภาคกลาง, ภาคตะวันออก, ภาคตะวันตก, ภาคใต้ และส่วนกลาง)

ระบบนี้ได้รับแรงบันดาลใจจาก [World Monitor](https://worldmonitor.app/) - AI-powered global intelligence dashboard โดยนำมาปรับใช้เป็นเวอร์ชันระดับโซนภายในประเทศไทย

## ✨ ฟีเจอร์หลัก

### 📰 การรวบรวมข่าว (News Aggregation)
- **RSS Feeds**: รวบรวมข่าวจาก 50+ แหล่งข่าวทั่วประเทศและท้องถิ่น
- **AI Categorization**: จัดหมวดหมู่ข่าวอัตโนมัติ (ภัยพิบัติ, สาธารณสุข, ความมั่นคง, เศรษฐกิจ, สังคม)
- **Severity Detection**: ระบบระดับความสำคัญ (Critical, High, Medium, Low)
- **Province Detection**: ตรวจจับจังหวัดจากเนื้อหาข่าวอัตโนมัติ

### 📱 Social Media Monitor
- **YouTube**: ติดตาม Live streams และวิดีโอข่าว
- **Facebook**: ติดตามเพจข่าวสำคัญ
- **X (Twitter)**: ติดตามการทวีตจากหน่วยงานและสื่อ
- **TikTok**: ติดตามคลิปข่าวสั้น

### 🗺️ Interactive Map
- **Leaflet.js**: แผนที่โต้ตอบแสดงเหตุการณ์แยกตามจังหวัด
- **Heatmap Layer**: แสดงความหนาแน่นของข่าว
- **Real-time Markers**: มาร์กเกอร์อัปเดตแบบเรียลไทม์
- **Province Zoom**: ซูมเข้าดูรายละเอียดแต่ละจังหวัด

### 🚨 Alert System
- **Real-time Alerts**: แจ้งเตือนเหตุการณ์สำคัญ
- **Browser Notifications**: แจ้งเตือนผ่านเบราว์เซอร์
- **Severity-based Filtering**: กรองตามระดับความสำคัญ
- **Email/SMS Ready**: รองรับการส่งแจ้งเตือนผ่านช่องทางอื่น

### 📊 Dashboard & Analytics
- **Statistics Cards**: สถิติสรุปข่าวและแจ้งเตือน
- **Charts**: กราฟแสดงข่าวแยกตามจังหวัดและหมวดหมู่
- **Timeline**: ไทม์ไลน์ข่าว
- **Trending Keywords**: คำที่กำลังเป็นที่นิยม

## 🏗️ สถาปัตยกรรมระบบ

```
north-thai-monitor/
├── backend/
│   ├── app/
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # Business logic
│   │   │   ├── rss_crawler.py      # RSS feed crawler
│   │   │   ├── social_monitor.py   # Social media monitor
│   │   │   └── ai_summarizer.py    # AI summarization
│   │   ├── models/         # Database models
│   │   ├── database.py     # SQLAlchemy setup
│   │   ├── config.py       # Configuration
│   │   └── main.py         # FastAPI application
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html          # Main dashboard
│   ├── css/
│   │   └── style.css       # Styling
│   └── js/
│       ├── app.js          # Main application
│       ├── map.js          # Map functionality
│       └── dashboard.js    # Dashboard features
├── data/
│   └── sources.json        # News sources configuration
└── logs/                   # Application logs
```

## 🚀 การติดตั้งและใช้งาน

### ความต้องการเบื้องต้น
- Python 3.9+
- Node.js (optional, for frontend development)

### ขั้นตอนการติดตั้ง

1. **Clone หรือสร้างโปรเจกต์**:
```bash
cd north-thai-monitor
```

2. **ติดตั้ง Python dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

3. **รัน Backend Server**:
```bash
python run.py
```

หรือใช้ uvicorn โดยตรง:
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. **เปิด Frontend**:
เปิดไฟล์ `frontend/index.html` ในเบราว์เซอร์ หรือใช้ Live Server

### การเข้าถึง
- **Dashboard**: http://localhost:8000/static/index.html
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API**: http://localhost:8000/api/v1

## ⚙️ การตั้งค่า (Configuration)

สร้างไฟล์ `.env` ในโฟลเดอร์ `backend`:

```env
# API Keys (Optional - สำหรับฟีเจอร์เต็มรูปแบบ)
OPENAI_API_KEY=your_openai_key
YOUTUBE_API_KEY=your_youtube_api_key
TWITTER_BEARER_TOKEN=your_twitter_token
FACEBOOK_ACCESS_TOKEN=your_facebook_token

# App Settings
DEBUG=True
CRAWLER_INTERVAL_MINUTES=15
NEWS_RETENTION_DAYS=30
```

## 📡 API Endpoints

### News
- `GET /api/v1/news/` - ดึงรายการข่าว (รองรับ filters)
- `GET /api/v1/news/latest` - ข่าวล่าสุด
- `GET /api/v1/news/by-province/{province}` - ข่าวตามจังหวัด
- `GET /api/v1/news/map-markers` - มาร์กเกอร์สำหรับแผนที่
- `GET /api/v1/news/search?q={query}` - ค้นหาข่าว

### Alerts
- `GET /api/v1/alerts/` - รายการแจ้งเตือน
- `GET /api/v1/alerts/active` - แจ้งเตือนที่ใช้งานอยู่
- `GET /api/v1/alerts/critical` - แจ้งเตือนวิกฤติ
- `POST /api/v1/alerts/create` - สร้างแจ้งเตือนใหม่

### Statistics
- `GET /api/v1/stats/dashboard` - สถิติสำหรับ Dashboard
- `GET /api/v1/stats/by-province/{province}` - สถิติตามจังหวัด
- `GET /api/v1/stats/timeline` - ไทม์ไลน์ข่าว

## 🔧 การปรับแต่งแหล่งข่าว

แก้ไขไฟล์ `data/sources.json` เพื่อเพิ่ม/แก้ไขแหล่งข่าว:

```json
{
  "provinces": {
    "chiangmai": {
      "name": "เชียงใหม่",
      "sources": {
        "rss": ["https://example.com/feed.xml"],
        "facebook": ["page_id"],
        "youtube": ["channel_id"]
      }
    }
  }
}
```

## 📊 8 จังหวัดที่ติดตาม

| รหัส | จังหวัด | พิกัด |
|------|---------|-------|
| chiangrai | เชียงราย | 19.9072, 99.8311 |
| chiangmai | เชียงใหม่ | 18.7883, 98.9853 |
| phayao | พะเยา | 19.1683, 99.9020 |
| phrae | แพร่ | 18.1446, 100.1403 |
| nan | น่าน | 18.7757, 100.7731 |
| lamphun | ลำพูน | 18.5745, 99.0087 |
| lampang | ลำปาง | 18.2916, 99.4877 |
| maehongson | แม่ฮ่องสอน | 19.2990, 97.9656 |

## 🔮 แผนพัฒนาในอนาคต

- [ ] Machine Learning สำหรับการจัดหมวดหมู่ข่าว
- [ ] Predictive Analytics สำหรับคาดการณ์เหตุการณ์
- [ ] Multi-language Support (Thai/English)
- [ ] Mobile App (React Native/Flutter)
- [ ] Integration กับหน่วยงานราชการ
- [ ] Voice Alerts ผ่าน LINE/Google Assistant

## 🤝 การมีส่วนร่วม

ยินดีรับ Pull Requests และข้อเสนอแนะ! กรุณาทำตามขั้นตอน:
1. Fork โปรเจกต์
2. สร้าง Branch ใหม่ (`git checkout -b feature/AmazingFeature`)
3. Commit การเปลี่ยนแปลง (`git commit -m 'Add some AmazingFeature'`)
4. Push ไปยัง Branch (`git push origin feature/AmazingFeature`)
5. เปิด Pull Request

## 📄 License

MIT License - ดูไฟล์ [LICENSE](LICENSE) สำหรับรายละเอียด

## 🙏 ขอบคุณ

- [World Monitor](https://worldmonitor.app/) - แรงบันดาลใจในการออกแบบ
- [Leaflet](https://leafletjs.com/) - Interactive maps
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [Chart.js](https://www.chartjs.org/) - Data visualization

---

**North Thailand News Monitor** - พัฒนาด้วย ❤️ สำหรับภาคเหนือตอนบน
