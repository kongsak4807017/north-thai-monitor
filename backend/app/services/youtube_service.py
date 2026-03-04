"""
YouTube Data API Service
ดึงข้อมูลวิดีโอจากช่องข่าวภาคเหนือแบบ Real-time
ใช้ API Key: AIzaSyDtZIVY3lnBiS2muwVZurY8ToaLeO2zMtM
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger


class YouTubeService:
    """YouTube Data API v3 Service"""
    
    API_KEY = "AIzaSyDtZIVY3lnBiS2muwVZurY8ToaLeO2zMtM"
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    # ช่องข่าวภาคเหนือและช่องข่าวระดับประเทศที่เกี่ยวข้อง
    CHANNELS = {
        # ช่อง NBT ภาคเหนือ
        "UCy1_9rCy5qP2OwaNHIFHnDQ": {
            "name": "NBT - ภาคเหนือ",
            "handle": "@nbtchiangmai5921",
            "province": "chiangmai",
            "category": "news"
        },
        # Thai PBS
        "UCYy8yYa1Y2EtP5J4u2W4czw": {
            "name": "Thai PBS",
            "handle": "@ThaiPBS",
            "province": None,  # ระดับประเทศ แต่มีข่าวภาคเหนือ
            "category": "news"
        },
        # สำนักข่าวไทย
        "UCIo6g27IVCZZeb5uX29XXjA": {
            "name": "สำนักข่าวไทย อสมท",
            "handle": "@MCOTThaiNewsAgency",
            "province": None,
            "category": "news"
        },
        # ไทยรัฐ
        "UCr1ttPH1oCvIBFz-GzW1VGw": {
            "name": "Thairath Online",
            "handle": "@ThairathOnline",
            "province": None,
            "category": "news"
        },
        # ประชาไท
        "UCK3RGFIOpCjiWkmnmjC3oWA": {
            "name": "Prachatai",
            "handle": "@prachatai",
            "province": None,
            "category": "news"
        },
        # The Reporters
        "UCkCwn05r8fZuyPhRWhc1wfg": {
            "name": "The Reporters",
            "handle": "@TheReportersTH",
            "province": None,
            "category": "news"
        },
        # Voice TV
        "UC5wHhXshb0w8eT1-Zl2iSMw": {
            "name": "Voice TV",
            "handle": "@VoiceTV",
            "province": None,
            "category": "news"
        },
        # สถานีประชาชน
        "UCx2E8M4HDL8A1Hpa4LKzaWQ": {
            "name": "สถานีประชาชน",
            "handle": "@PeopleStationTV",
            "province": None,
            "category": "news"
        }
    }
    
    # คำค้นหาที่เกี่ยวข้องกับประเทศไทย (คงชื่อตัวแปรไว้เพื่อความเข้ากันได้)
    NORTH_KEYWORDS = [
        "เชียงใหม่", "เชียงราย", "ขอนแก่น", "นครราชสีมา", "ชลบุรี", "ภูเก็ต", "สงขลา",
        "กรุงเทพ", "กทม", "ประเทศไทย", "ภาคเหนือ", "ภาคอีสาน", "ภาคกลาง", "ภาคใต้", "ภาคตะวันออก"
    ]
    
    def __init__(self):
        self.session = requests.Session()
        logger.info("✅ YouTube Service initialized")
    
    def _make_request(self, endpoint: str, params: Dict) -> Optional[Dict]:
        """Make API request to YouTube Data API"""
        url = f"{self.BASE_URL}/{endpoint}"
        params["key"] = self.API_KEY
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ YouTube API error: {e}")
            return None
            
    def search_live_streams(self) -> List[Dict]:
        """Search for active LIVE streams from the registered news channels."""
        live_streams = []
        for channel_id, info in self.CHANNELS.items():
            try:
                data = self._make_request("search", {
                    "part": "snippet",
                    "channelId": channel_id,
                    "eventType": "live",
                    "type": "video",
                    "maxResults": 3
                })
                
                if data and data.get("items"):
                    for item in data["items"]:
                        video_id = item["id"]["videoId"]
                        snippet = item["snippet"]
                        
                        stream = {
                            "video_id": video_id,
                            "title": snippet["title"],
                            "description": snippet.get("description", ""),
                            "channel_id": channel_id,
                            "channel_title": snippet["channelTitle"],
                            "url": f"https://www.youtube.com/embed/{video_id}?autoplay=1",
                            "is_live": True,
                            "category": "news_live",
                            "province": info["province"] or "national"
                        }
                        live_streams.append(stream)
            except Exception as e:
                logger.error(f"  ❌ Error fetching LIVE for {info['name']}: {e}")
                
        return live_streams
    
    def get_channel_videos(self, channel_id: str, max_results: int = 10) -> List[Dict]:
        """Get recent videos from a channel"""
        # 1. หา Upload Playlist ID ของช่อง
        channel_data = self._make_request("channels", {
            "part": "contentDetails",
            "id": channel_id
        })
        
        if not channel_data or not channel_data.get("items"):
            logger.warning(f"⚠️ Channel not found: {channel_id}")
            return []
        
        uploads_playlist_id = channel_data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        
        # 2. ดึงวิดีโอจาก Playlist
        playlist_data = self._make_request("playlistItems", {
            "part": "snippet",
            "playlistId": uploads_playlist_id,
            "maxResults": max_results
        })
        
        if not playlist_data or not playlist_data.get("items"):
            return []
        
        videos = []
        for item in playlist_data["items"]:
            snippet = item["snippet"]
            video_id = snippet["resourceId"]["videoId"]
            
            video = {
                "video_id": video_id,
                "title": snippet["title"],
                "description": snippet.get("description", ""),
                "published_at": snippet["publishedAt"],
                "channel_id": channel_id,
                "channel_title": snippet["channelTitle"],
                "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                "url": f"https://www.youtube.com/watch?v={video_id}"
            }
            videos.append(video)
        
        # 3. ดึงสถิติ (views, likes, comments) ของแต่ละวิดีโอ
        video_ids = [v["video_id"] for v in videos]
        if video_ids:
            stats = self.get_videos_stats(video_ids)
            for video in videos:
                if video["video_id"] in stats:
                    video.update(stats[video["video_id"]])
        
        return videos
    
    def get_videos_stats(self, video_ids: List[str]) -> Dict[str, Dict]:
        """Get statistics for multiple videos"""
        stats = {}
        
        # YouTube API รับได้สูงสุด 50 video IDs ต่อครั้ง
        for i in range(0, len(video_ids), 50):
            batch = video_ids[i:i+50]
            
            data = self._make_request("videos", {
                "part": "statistics",
                "id": ",".join(batch)
            })
            
            if data and data.get("items"):
                for item in data["items"]:
                    stats[item["id"]] = {
                        "views": int(item["statistics"].get("viewCount", 0)),
                        "likes": int(item["statistics"].get("likeCount", 0)),
                        "comments": int(item["statistics"].get("commentCount", 0))
                    }
        
        return stats
    
    def search_northern_videos(self, max_results: int = 20) -> List[Dict]:
        """Search for videos about Northern Thailand"""
        all_videos = []
        
        # ค้นหาด้วยคำว่า "ข่าว ภาคเหนือ"
        search_query = "ข่าว ภาคเหนือ เชียงใหม่"
        
        data = self._make_request("search", {
            "part": "snippet",
            "q": search_query,
            "type": "video",
            "order": "date",  # เรียงตามวันที่ล่าสุด
            "regionCode": "TH",
            "relevanceLanguage": "th",
            "maxResults": max_results
        })
        
        if not data or not data.get("items"):
            return []
        
        video_ids = []
        for item in data["items"]:
            video_id = item["id"]["videoId"]
            snippet = item["snippet"]
            
            video = {
                "video_id": video_id,
                "title": snippet["title"],
                "description": snippet.get("description", ""),
                "published_at": snippet["publishedAt"],
                "channel_id": snippet["channelId"],
                "channel_title": snippet["channelTitle"],
                "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "search_match": True  # จากการค้นหา
            }
            all_videos.append(video)
            video_ids.append(video_id)
        
        # ดึงสถิติ
        if video_ids:
            stats = self.get_videos_stats(video_ids)
            for video in all_videos:
                if video["video_id"] in stats:
                    video.update(stats[video["video_id"]])
        
        return all_videos
    
    def is_northern_related(self, title: str, description: str = "") -> tuple:
        """Check if video is related to Northern Thailand and identify province"""
        text = f"{title} {description}".lower()
        
        province_mapping = {
            "กรุงเทพ": "national",
            "กทม": "national",
            "ประเทศไทย": "national",
            "เชียงใหม่": "north",
            "เชียงราย": "north",
            "ขอนแก่น": "northeast",
            "นครราชสีมา": "northeast",
            "อยุธยา": "central",
            "ชลบุรี": "east",
            "กาญจนบุรี": "west",
            "ภูเก็ต": "south",
            "สงขลา": "south"
        }
        
        # ตรวจสอบจังหวัด
        for thai_name, code in province_mapping.items():
            if thai_name in text:
                return True, code
        
        # ตรวจสอบคำทั่วไปของภาคเหนือ
        for keyword in self.NORTH_KEYWORDS:
            if keyword in text:
                return True, None
        
        return False, None
    
    def categorize_video(self, title: str, description: str = "") -> str:
        """Categorize video content"""
        text = f"{title} {description}".lower()
        
        categories = {
            "disaster": ["น้ำท่วม", "ดินถล่ม", "ไฟป่า", "แผ่นดินไหว", "ภัยแล้ง", "flood", "landslide"],
            "health": ["pm2.5", "ฝุ่น", "ไข้เลือดออก", "โรค", "covid", "หมอกควัน", "dengue"],
            "security": ["อุบัติเหตุ", "ยาเสพติด", "accident", "drug", "จราจร"],
            "economy": ["การเกษตร", "ท่องเที่ยว", "agriculture", "tourism", "ราคา"],
            "social": ["การศึกษา", "วัฒนธรรม", "education", "culture", "ประเพณี"]
        }
        
        for category, keywords in categories.items():
            if any(kw in text for kw in keywords):
                return category
        
        return "general"
    
    def get_all_northern_videos(self, max_per_channel: int = 5) -> List[Dict]:
        """Get all videos from Northern Thailand channels and search"""
        all_videos = []
        
        # 1. ดึงจากช่องข่าวที่กำหนดไว้
        logger.info(f"📺 Fetching from {len(self.CHANNELS)} channels...")
        for channel_id, info in self.CHANNELS.items():
            try:
                videos = self.get_channel_videos(channel_id, max_per_channel)
                for video in videos:
                    video["source_channel"] = info["name"]
                    video["assigned_province"] = info["province"]
                    video["category"] = self.categorize_video(video["title"], video["description"])
                    
                    # ถ้าเป็นช่องภาคเหนือ ให้กำหนดจังหวัดเลย
                    if info["province"]:
                        video["province"] = info["province"]
                        video["is_northern"] = True
                    else:
                        # ตรวจสอบจากเนื้อหา
                        is_north, province = self.is_northern_related(video["title"], video["description"])
                        video["is_northern"] = is_north
                        video["province"] = province
                
                all_videos.extend(videos)
                logger.info(f"  ✅ {info['name']}: {len(videos)} videos")
                
            except Exception as e:
                logger.error(f"  ❌ Error fetching {info['name']}: {e}")
        
        # 2. ค้นหาเพิ่มเติม
        logger.info("🔍 Searching for Northern Thailand videos...")
        try:
            search_videos = self.search_northern_videos(15)
            for video in search_videos:
                is_north, province = self.is_northern_related(video["title"], video["description"])
                video["is_northern"] = is_north
                video["province"] = province
                video["category"] = self.categorize_video(video["title"], video["description"])
            
            # กรองเฉพาะที่เกี่ยวกับภาคเหนือ
            northern_search = [v for v in search_videos if v.get("is_northern")]
            all_videos.extend(northern_search)
            logger.info(f"  ✅ Found {len(northern_search)} northern videos from search")
            
        except Exception as e:
            logger.error(f"  ❌ Error searching: {e}")
        
        # 3. เรียงตามวันที่ล่าสุด
        all_videos.sort(key=lambda x: x.get("published_at", ""), reverse=True)
        
        logger.info(f"🎉 Total videos fetched: {len(all_videos)}")
        return all_videos
    
    def convert_to_social_posts(self, videos: List[Dict]) -> List[Dict]:
        """Convert YouTube videos to social post format"""
        posts = []
        
        for video in videos:
            if not video.get("is_northern"):
                continue
            
            post = {
                "platform": "youtube",
                "post_id": video["video_id"],
                "author": video.get("source_channel") or video["channel_title"],
                "content": video["title"],
                "description": video.get("description", "")[:500],
                "url": video["url"],
                "thumbnail": video.get("thumbnail", ""),
                "views": video.get("views", 0),
                "likes": video.get("likes", 0),
                "comments": video.get("comments", 0),
                "province": video.get("province"),
                "category": video.get("category", "general"),
                "posted_at": video.get("published_at"),
                "is_northern": True
            }
            posts.append(post)
        
        return posts


# Test function
if __name__ == "__main__":
    import json
    
    print("🧪 Testing YouTube Service...")
    yt = YouTubeService()
    
    # Test get videos from NBT Chiangmai
    print("\n📺 Testing: NBT - ภาคเหนือ")
    videos = yt.get_channel_videos("UCy1_9rCy5qP2OwaNHIFHnDQ", max_results=3)
    print(f"Found {len(videos)} videos")
    
    for v in videos[:2]:
        is_north, prov = yt.is_northern_related(v["title"], v["description"])
        print(f"  - {v['title'][:60]}...")
        print(f"    Views: {v.get('views', 0):,} | Northern: {is_north} | Province: {prov}")
    
    print("\n✅ Test completed!")
