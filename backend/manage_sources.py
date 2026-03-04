#!/usr/bin/env python3
"""
Source Management CLI
คำสั่งจัดการแหล่งข่าว

Usage:
    python manage_sources.py validate      # ตรวจสอบแหล่งข่าวทั้งหมด
    python manage_sources.py test <url>    # ทดสอบแหล่งข่าวเฉพาะ
    python manage_sources.py list          # แสดงรายการแหล่งข่าวทั้งหมด
    python manage_sources.py stats         # แสดงสถิติ
"""

import sys
import json
from pathlib import Path
from app.services.source_validator import SourceValidator


def print_header(text):
    print("=" * 60)
    print(text)
    print("=" * 60)


def cmd_validate():
    """Validate all sources"""
    import asyncio
    
    print_header("Validating All Sources...")
    
    validator = SourceValidator()
    results = asyncio.run(validator.validate_all_sources())
    
    print(validator.generate_report())
    
    # Save report
    report_path = Path("source_validation_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nReport saved to: {report_path.absolute()}")


def cmd_test(url: str):
    """Test specific source"""
    import asyncio
    
    print_header(f"Testing: {url}")
    
    validator = SourceValidator()
    result = asyncio.run(validator.test_specific_source(url))
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_list():
    """List all sources"""
    print_header("News Sources List")
    
    try:
        with open("../data/sources_complete.json", "r", encoding="utf-8") as f:
            sources = json.load(f)
    except FileNotFoundError:
        print("Error: sources_complete.json not found")
        return
    
    # National sources
    print("\n[National RSS Feeds]")
    for feed in sources.get("national_sources", {}).get("rss", []):
        print(f"  - {feed['name']}: {feed.get('url', 'N/A')}")
    
    # Social Media
    social = sources.get("national_sources", {}).get("social_media", {})
    print("\n[YouTube Channels]")
    for ch in social.get("youtube_channels", []):
        print(f"  - {ch['name']}: {ch.get('channel_id', 'N/A')}")
    
    print("\n[TikTok Accounts]")
    for acc in social.get("tiktok_accounts", []):
        print(f"  - {acc['name']}: {acc.get('account', 'N/A')}")
    
    # Provincial sources
    print("\n[Provincial Sources]")
    for code, data in sources.get("provinces", {}).items():
        print(f"\n  {data['name']} ({code}):")
        
        src = data.get("sources", {})
        
        # Facebook
        fb_count = len(src.get("facebook", []))
        if fb_count > 0:
            print(f"    Facebook: {fb_count} pages")
        
        # Websites
        web_count = len(src.get("websites", []))
        if web_count > 0:
            print(f"    Websites: {web_count} sites")


def cmd_stats():
    """Show statistics"""
    print_header("News Sources Statistics")
    
    try:
        with open("../data/sources_complete.json", "r", encoding="utf-8") as f:
            sources = json.load(f)
    except FileNotFoundError:
        print("Error: sources_complete.json not found")
        return
    
    # Count sources
    stats = {
        "national_rss": len(sources.get("national_sources", {}).get("rss", [])),
        "twitter": len(sources.get("national_sources", {}).get("social_media", {}).get("twitter_x", [])),
        "facebook": len(sources.get("national_sources", {}).get("social_media", {}).get("facebook_public", [])),
        "youtube": len(sources.get("national_sources", {}).get("social_media", {}).get("youtube_channels", [])),
        "tiktok": len(sources.get("national_sources", {}).get("social_media", {}).get("tiktok_accounts", [])),
        "provinces": len(sources.get("provinces", {})),
    }
    
    # Count provincial sources
    prov_stats = {
        "rss": 0,
        "facebook": 0,
        "websites": 0,
        "youtube": 0
    }
    
    for code, data in sources.get("provinces", {}).items():
        src = data.get("sources", {})
        prov_stats["rss"] += len(src.get("rss", []))
        prov_stats["facebook"] += len(src.get("facebook", []))
        prov_stats["websites"] += len(src.get("websites", []))
        prov_stats["youtube"] += len(src.get("youtube", []))
    
    print(f"\nNational Level:")
    print(f"  RSS Feeds: {stats['national_rss']}")
    print(f"  Twitter/X: {stats['twitter']}")
    print(f"  Facebook: {stats['facebook']}")
    print(f"  YouTube: {stats['youtube']}")
    print(f"  TikTok: {stats['tiktok']}")
    
    print(f"\nProvincial Level (8 provinces):")
    print(f"  RSS Feeds: {prov_stats['rss']}")
    print(f"  Facebook Pages: {prov_stats['facebook']}")
    print(f"  Websites: {prov_stats['websites']}")
    print(f"  YouTube Channels: {prov_stats['youtube']}")
    
    total = (stats['national_rss'] + stats['twitter'] + stats['facebook'] + 
             stats['youtube'] + stats['tiktok'] + prov_stats['rss'] + 
             prov_stats['facebook'] + prov_stats['websites'])
    
    print(f"\nTotal Sources: {total}")


def cmd_help():
    """Show help"""
    print(__doc__)


def main():
    if len(sys.argv) < 2:
        cmd_help()
        return
    
    command = sys.argv[1]
    
    if command == "validate":
        cmd_validate()
    elif command == "test":
        if len(sys.argv) < 3:
            print("Usage: python manage_sources.py test <url>")
            return
        cmd_test(sys.argv[2])
    elif command == "list":
        cmd_list()
    elif command == "stats":
        cmd_stats()
    elif command == "help":
        cmd_help()
    else:
        print(f"Unknown command: {command}")
        cmd_help()


if __name__ == "__main__":
    main()
