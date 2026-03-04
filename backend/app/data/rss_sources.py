"""
RSS Feed Sources for Northern Thailand News
แหล่งข่าว RSS ภาคเหนือที่ใช้งานได้จริง
"""

# RSS Feeds จากสื่อหลักที่รายงานข่าวภาคเหนือ
RSS_SOURCES = {
    "national": [
        {
            "name": "Thai PBS ข่าว",
            "url": "https://www.thaipbs.or.th/news/rss/",
            "category": "news",
            "priority": "high"
        },
        {
            "name": "Thai PBS ข่าวภูมิภาค",
            "url": "https://news.thaipbs.or.th/rss/regional",
            "category": "regional",
            "priority": "high"
        },
        {
            "name": "สำนักข่าวไทย",
            "url": "https://www.mcot.net/rss",
            "category": "news",
            "priority": "high"
        },
        {
            "name": "ไทยรัฐ",
            "url": "https://www.thairath.co.th/rss/news.xml",
            "category": "news",
            "priority": "high"
        },
        {
            "name": "ประชาไท",
            "url": "https://prachatai.com/rss.xml",
            "category": "news",
            "priority": "medium"
        }
    ],
    "chiangmai": [
        {
            "name": "Chiang Mai News",
            "url": "https://www.chiangmainews.co.th/feed/",
            "province": "chiangmai",
            "category": "local",
            "priority": "high"
        }
    ],
    "other_sources": [
        {
            "name": "Khaosod",
            "url": "https://www.khaosod.co.th/rss.xml",
            "category": "news",
            "priority": "medium"
        }
    ]
}

# YouTube Channel IDs สำหรับดึงข้อมูล
YOUTUBE_CHANNELS = {
    "nbt_north": {
        "channel_id": "UCy1_9rCy5qP2OwaNHIFHnDQ",
        "name": "NBT ภาคเหนือ",
        "province": "chiangmai",
        "priority": "high"
    },
    "thaipbs": {
        "channel_id": "UCYy8yYa1Y2EtP5J4u2W4czw",
        "name": "Thai PBS",
        "province": None,
        "priority": "high"
    },
    "mcot": {
        "channel_id": "UCIo6g27IVCZZeb5uX29XXjA",
        "name": "สำนักข่าวไทย อสมท",
        "province": None,
        "priority": "high"
    },
    "thairath": {
        "channel_id": "UCr1ttPH1oCvIBFz-GzW1VGw",
        "name": "ไทยรัฐ",
        "province": None,
        "priority": "high"
    }
}

# คำค้นหาภาคเหนือสำหรับกรองข่าว
NORTH_KEYWORDS = {
    "provinces": [
        "เชียงใหม่", "เชียงราย", "ลำพูน", "ลำปาง",
        "พะเยา", "แพร่", "น่าน", "แม่ฮ่องสอน"
    ],
    "districts": [
        "เมืองเชียงใหม่", "หางดง", "แม่ริม", "สันทราย",
        "เมืองเชียงราย", "แม่สาย", "เชียงแสน",
        "กว๊านพะเยา", "ปาย", "ถนนคนเดิน"
    ],
    "topics": [
        "ไฟป่า", "หมอกควัน", "PM2.5", "ฝุ่นภาคเหนือ",
        "น้ำท่วมภาคเหนือ", "ดินถล่มภาคเหนือ"
    ]
}

# หมวดหมู่ข่าว
NEWS_CATEGORIES = {
    "disaster": {
        "keywords": ["น้ำท่วม", "ดินถล่ม", "ไฟป่า", "แผ่นดินไหว", "พายุ"],
        "severity": "high"
    },
    "health": {
        "keywords": ["PM2.5", "ฝุ่น", "ไข้เลือดออก", "โรคระบาด", "หมอกควัน"],
        "severity": "medium"
    },
    "security": {
        "keywords": ["อุบัติเหตุ", "ยาเสพติด", "จราจร", "ไฟไหม้"],
        "severity": "medium"
    },
    "economy": {
        "keywords": ["การเกษตร", "ท่องเที่ยว", "ราคาสินค้า", "ธุรกิจ"],
        "severity": "low"
    },
    "social": {
        "keywords": ["การศึกษา", "วัฒนธรรม", "ประเพณี", "งานบุญ"],
        "severity": "low"
    }
}
