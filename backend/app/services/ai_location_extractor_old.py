"""
AI Location Extractor - วิเคราะห์เนื้อหาข่าวและระบุสถานที่เกิดเหตุ
ใช้ Pattern Matching + OpenAI (ถ้ามี API Key) เพื่อความแม่นยำ
"""

import re
import json
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
from loguru import logger

# Thailand provinces data with coordinates
THAI_PROVINCES = {
    # ภาคเหนือ
    'เชียงใหม่': (18.7883, 98.9853), 'เชียงราย': (19.9072, 99.8311),
    'ลำพูน': (18.5745, 99.0087), 'ลำปาง': (18.2916, 99.4877),
    'พะเยา': (19.1683, 99.9020), 'แพร่': (18.1446, 100.1403),
    'น่าน': (18.7757, 100.7731), 'แม่ฮ่องสอน': (19.2990, 97.9656),
    'อุตรดิตถ์': (17.6200, 100.1000), 'สุโขทัย': (17.0078, 99.8230),
    'พิษณุโลก': (16.8295, 100.2740), 'กำแพงเพชร': (16.4828, 99.5227),
    'ตาก': (16.8839, 99.1252), 'เพชรบูรณ์': (16.4135, 101.1577),
    'พิจิตร': (16.4394, 100.3485), 'นครสวรรค์': (15.6930, 100.1226),
    'อุทัยธานี': (15.3789, 100.0244),
    
    # ภาคอีสาน
    'ขอนแก่น': (16.4419, 102.8360), 'อุดรธานี': (17.4138, 102.7876),
    'นครราชสีมา': (14.9799, 102.0978), 'อุบลราชธานี': (15.2287, 104.8574),
    'บุรีรัมย์': (14.9930, 103.1029), 'ร้อยเอ็ด': (16.0538, 103.6520),
    'สุรินทร์': (14.8818, 103.4936), 'ศรีสะเกษ': (15.1185, 104.3229),
    'มหาสารคาม': (16.1971, 103.3017), 'ชัยภูมิ': (15.8068, 102.0315),
    'กาฬสินธุ์': (16.4316, 103.5057), 'หนองคาย': (17.8783, 102.7413),
    'เลย': (17.4858, 101.7223), 'หนองบัวลำภู': (17.2041, 102.4407),
    'สกลนคร': (17.1560, 104.1459), 'นครพนม': (17.3942, 104.7694),
    'มุกดาหาร': (16.5453, 104.7235), 'ยโสธร': (15.7926, 104.1451),
    'อำนาจเจริญ': (15.8657, 104.6258), 'บึงกาฬ': (18.3609, 103.6466),
    
    # ภาคกลาง
    'กรุงเทพ': (13.7563, 100.5018), 'กรุงเทพมหานคร': (13.7563, 100.5018),
    'นนทบุรี': (13.8621, 100.5144), 'สมุทรปราการ': (13.5991, 100.5998),
    'ปทุมธานี': (14.0208, 100.5250), 'สมุทรสาคร': (13.5479, 100.2744),
    'นครปฐม': (13.8199, 100.0622), 'พระนครศรีอยุธยา': (14.3532, 100.5680),
    'อ่างทอง': (14.5896, 100.4550), 'สระบุรี': (14.5289, 100.9100),
    'ลพบุรี': (14.7981, 100.6537), 'สิงห์บุรี': (14.8936, 100.3967),
    'ชัยนาท': (15.1851, 100.1255), 'สุพรรณบุรี': (14.4745, 100.1174),
    'นครนายก': (14.2069, 101.2131), 'ฉะเชิงเทรา': (13.6904, 101.0779),
    'ชลบุรี': (13.3611, 100.9847), 'ระยอง': (12.6833, 101.2379),
    'จันทบุรี': (12.6112, 102.1038), 'ตราด': (12.2430, 102.5153),
    'ปราจีนบุรี': (14.0509, 101.3720), 'สระแก้ว': (13.8240, 102.0645),
    'เพชรบุรี': (13.1111, 99.9391), 'ประจวบคีรีขันธ์': (11.8126, 99.7970),
    'สมุทรสงคราม': (13.4090, 100.0022),
    
    # ภาคใต้
    'ภูเก็ต': (7.8804, 98.3923), 'สุราษฎร์ธานี': (9.1347, 99.3331),
    'นครศรีธรรมราช': (8.4304, 99.9631), 'กระบี่': (8.0863, 98.9063),
    'พังงา': (8.4510, 98.5308), 'ตรัง': (7.5594, 99.6107),
    'สตูล': (6.6238, 100.0674), 'สงขลา': (7.1898, 100.5954),
    'ปัตตานี': (6.8690, 101.2501), 'ยะลา': (6.5411, 101.2812),
    'นราธิวาส': (6.4254, 101.8253), 'พัทลุง': (7.6167, 100.0830),
    'ชุมพร': (10.4930, 99.1800), 'ระนอง': (9.9529, 98.6085),
    
    # Common districts/areas in Chiang Mai
    'เมืองเชียงใหม่': (18.7883, 98.9853),
    'หางดง': (18.6746, 98.9197),
    'สันทราย': (18.9198, 98.9931),
    'แม่ริม': (18.9283, 98.9314),
    'แม่แตง': (19.1167, 98.9167),
    'สารภี': (18.7167, 99.0167),
    'ดอยสะเก็ด': (18.8167, 99.1167),
    'สันกำแพง': (18.7500, 99.1333),
    'หนองหอย': (18.7833, 99.0167),
    'ฟ้าฮ่าม': (18.8000, 98.9667),
    'ช้างเผือก': (18.8333, 98.9667),
    'สุเทพ': (18.8000, 98.9500),
    'นิมมาน': (18.8000, 98.9667),
    'ท่าแพ': (18.7875, 98.9931),
    'ช้างคลาน': (18.7833, 98.9833),
    'วัวลาย': (18.7750, 98.9833),
    'ป่าแดด': (18.7667, 98.9833),
    'ไชยสถาน': (18.7500, 98.9833),
}

# Keywords indicating no specific location
VAGUE_KEYWORDS = [
    'ทั่วประเทศ', 'ทั่วโลก', 'ทั่วไป', 'ทุกที่', 'ทุกพื้นที่',
    'ไม่ระบุ', 'ไม่ทราบ', 'ไม่แน่ชัด', 'ไม่มีข้อมูล',
    'ออนไลน์', 'โซเชียล', 'โซเชียลมีเดีย', 'เฟซบุ๊ก', 'ทวิตเตอร์',
    'ทางการ', 'รัฐบาล', 'ประกาศ', 'มาตรการ', 'นโยบาย',
    'เศรษฐกิจ', 'ตลาดหุ้น', 'หุ้น', 'เงินบาท', 'ค่าเงิน',
    'กีฬา', 'ฟุตบอล', 'บอล', 'บาส', 'แข่งขัน',
    'บันเทิง', 'ดารา', 'นักร้อง', 'ซีรีส์', 'ภาพยนตร์',
]

@dataclass
class LocationResult:
    """ผลลัพธ์การระบุสถานที่"""
    province: Optional[str]
    district: Optional[str]
    lat: Optional[float]
    lng: Optional[float]
    confidence: float  # 0-1
    method: str  # 'pattern', 'ai', 'none'
    reason: str  # เหตุผลที่ระบุหรือไม่ระบุ


class LocationExtractor:
    """
    วิเคราะห์เนื้อหาข่าวและระบุสถานที่เกิดเหตุ
    ใช้ Pattern Matching เป็น primary method
    ใช้ OpenAI เป็น fallback (ถ้ามี API Key)
    """
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key
        self.provinces = THAI_PROVINCES
        self.vague_keywords = VAGUE_KEYWORDS
        
        # Compile regex patterns for efficiency
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for location detection"""
        # Pattern for "จังหวัด XXX" or just province name
        province_names = '|'.join(self.provinces.keys())
        self.province_pattern = re.compile(
            r'(จังหวัด\s*)?(' + province_names + ')',
            re.IGNORECASE
        )
        
        # Pattern for "อ.XXX" or "อำเภอ XXX"
        self.district_pattern = re.compile(
            r'(อ\.|อำเภอ|ต\.|ตำบล)\s*([\u0E00-\u0E7F]+)',
            re.IGNORECASE
        )
        
        # Pattern for coordinates (lat, lng)
        self.coord_pattern = re.compile(
            r'(\d+\.\d+)[°,\s]+(\d+\.\d+)',
            re.IGNORECASE
        )
    
    def extract_location(self, title: str, content: str = "") -> LocationResult:
        """
        วิเคราะห์เนื้อหาและระบุสถานที่
        
        Returns:
            LocationResult ที่มีข้อมูลสถานที่ หรือ None ถ้าไม่สามารถระบุได้
        """
        full_text = f"{title} {content}"
        
        # Step 1: Check for vague keywords (no specific location)
        if self._is_vague_content(full_text):
            return LocationResult(
                province=None,
                district=None,
                lat=None,
                lng=None,
                confidence=0.0,
                method='pattern',
                reason='เนื้อหาไม่ระบุสถานที่เฉพาะเจาะจง'
            )
        
        # Step 2: Pattern matching for coordinates
        coords = self._extract_coordinates(full_text)
        if coords:
            lat, lng = coords
            province = self._find_nearest_province(lat, lng)
            return LocationResult(
                province=province,
                district=None,
                lat=lat,
                lng=lng,
                confidence=0.9,
                method='pattern',
                reason='พบพิกัด GPS ในเนื้อหา'
            )
        
        # Step 3: Pattern matching for provinces
        province_match = self._extract_province(full_text)
        if province_match:
            province, confidence = province_match
            lat, lng = self.provinces.get(province, (None, None))
            
            # Also try to extract district
            district = self._extract_district(full_text)
            
            return LocationResult(
                province=province,
                district=district,
                lat=lat,
                lng=lng,
                confidence=confidence,
                method='pattern',
                reason=f'พบชื่อจังหวัด/อำเภอ: {province}'
            )
        
        # Step 4: If OpenAI API key is available, use AI
        if self.openai_api_key:
            return self._extract_with_ai(title, content)
        
        # No location found
        return LocationResult(
            province=None,
            district=None,
            lat=None,
            lng=None,
            confidence=0.0,
            method='none',
            reason='ไม่พบข้อมูลสถานที่ในเนื้อหา'
        )
    
    def _is_vague_content(self, text: str) -> bool:
        """Check if content is vague/national level"""
        text_lower = text.lower()
        for keyword in self.vague_keywords:
            if keyword in text_lower:
                return True
        
        # Check for patterns like "ทั่วประเทศ", "ทุกจังหวัด"
        if re.search(r'ทั่ว|ทุก.*จังหวัด|ทุก.*พื้นที่', text_lower):
            return True
        
        return False
    
    def _extract_coordinates(self, text: str) -> Optional[Tuple[float, float]]:
        """Extract GPS coordinates from text"""
        match = self.coord_pattern.search(text)
        if match:
            try:
                lat = float(match.group(1))
                lng = float(match.group(2))
                # Validate coordinates (Thailand range)
                if 5 <= lat <= 21 and 97 <= lng <= 106:
                    return (lat, lng)
            except ValueError:
                pass
        return None
    
    def _extract_province(self, text: str) -> Optional[Tuple[str, float]]:
        """Extract province name from text"""
        matches = self.province_pattern.findall(text)
        if matches:
            # Return the first match with high confidence
            # matches is list of tuples like ('จังหวัด ', 'เชียงใหม่')
            province = matches[0][1]
            confidence = 0.9 if matches[0][0] else 0.7  # Higher if "จังหวัด" prefix
            return (province, confidence)
        return None
    
    def _extract_district(self, text: str) -> Optional[str]:
        """Extract district name from text"""
        match = self.district_pattern.search(text)
        if match:
            return match.group(2)
        return None
    
    def _find_nearest_province(self, lat: float, lng: float) -> Optional[str]:
        """Find nearest province from coordinates"""
        nearest = None
        min_dist = float('inf')
        
        for province, (p_lat, p_lng) in self.provinces.items():
            dist = ((lat - p_lat) ** 2 + (lng - p_lng) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                nearest = province
        
        return nearest
    
    def _extract_with_ai(self, title: str, content: str) -> LocationResult:
        """Use OpenAI to extract location (fallback method)"""
        try:
            import openai
            openai.api_key = self.openai_api_key
            
            prompt = f"""
            วิเคราะห์ข่าวต่อไปนี้และระบุสถานที่เกิดเหตุ (จังหวัดและอำเภอ/ตำบล):
            
            หัวข้อ: {title}
            เนื้อหา: {content[:500]}
            
            ถ้าระบุสถานที่ได้ ให้ตอบในรูปแบบ JSON:
            {{
                "province": "ชื่อจังหวัด",
                "district": "ชื่ออำเภอ/ตำบล (ถ้ามี)",
                "found": true,
                "confidence": 0.95
            }}
            
            ถ้าไม่สามารถระบุสถานที่เฉพาะเจาะจงได้ (เช่น เป็นข่าวทั่วประเทศ ข่าวเศรษฐกิจ ข่าวบันเทิง):
            {{
                "province": null,
                "district": null,
                "found": false,
                "reason": "เหตุผลที่ไม่สามารถระบุได้"
            }}
            
            ตอบเฉพาะ JSON เท่านั้น:
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a location extraction assistant. Respond only in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{[^}]+\}', result_text)
            if json_match:
                result = json.loads(json_match.group())
                
                if result.get('found') and result.get('province'):
                    province = result['province']
                    lat, lng = self.provinces.get(province, (None, None))
                    
                    return LocationResult(
                        province=province,
                        district=result.get('district'),
                        lat=lat,
                        lng=lng,
                        confidence=result.get('confidence', 0.8),
                        method='ai',
                        reason='AI วิเคราะห์พบสถานที่'
                    )
                else:
                    return LocationResult(
                        province=None,
                        district=None,
                        lat=None,
                        lng=None,
                        confidence=0.0,
                        method='ai',
                        reason=result.get('reason', 'AI ไม่พบสถานที่เฉพาะเจาะจง')
                    )
                    
        except Exception as e:
            logger.error(f"AI extraction error: {e}")
        
        return LocationResult(
            province=None,
            district=None,
            lat=None,
            lng=None,
            confidence=0.0,
            method='none',
            reason='AI ไม่สามารถวิเคราะห์ได้'
        )
    
    def should_create_marker(self, result: LocationResult) -> bool:
        """ตัดสินใจว่าควรสร้าง marker บนแผนที่หรือไม่"""
        # สร้าง marker เฉพาะเมื่อ:
        # 1. มี province และมีพิกัด
        # 2. confidence >= 0.5
        return (
            result.province is not None and
            result.lat is not None and
            result.lng is not None and
            result.confidence >= 0.5
        )


# Global instance
_location_extractor = None

def get_location_extractor(openai_api_key: Optional[str] = None) -> LocationExtractor:
    """Get or create LocationExtractor instance"""
    global _location_extractor
    if _location_extractor is None:
        _location_extractor = LocationExtractor(openai_api_key)
    return _location_extractor


def extract_location(title: str, content: str = "", openai_api_key: Optional[str] = None) -> LocationResult:
    """Convenience function to extract location"""
    extractor = get_location_extractor(openai_api_key)
    return extractor.extract_location(title, content)


def should_create_marker(title: str, content: str = "") -> Tuple[bool, Optional[Dict]]:
    """
    ตัดสินใจว่าควรสร้าง marker และส่งคืนข้อมูลที่จำเป็น
    
    Returns:
        (should_create, location_data)
    """
    extractor = get_location_extractor()
    result = extractor.extract_location(title, content)
    
    should_create = extractor.should_create_marker(result)
    
    if should_create:
        location_data = {
            'province': result.province,
            'district': result.district,
            'lat': result.lat,
            'lng': result.lng,
            'confidence': result.confidence,
            'method': result.method
        }
    else:
        location_data = None
        logger.info(f"[Location] Skip marker: {result.reason}")
    
    return (should_create, location_data)


# Test function
if __name__ == "__main__":
    # Test cases
    test_cases = [
        ("น้ำท่วมเชียงใหม่ หนักที่สุดในรอบ 10 ปี", "น้ำท่วมเขตเทศบาลนครเชียงใหม่ บริเวณถนนนิมมานเหมินท์"),
        ("หุ้นไทยปิดลบ ตามตลาดโลก", "ดัชนี SET ปรับตัวลงตามตลาดหุ้นทั่วโลก"),
        ("อุบัติเหตุบนถนนมิตรภาพ จ.ขอนแก่น", "รถชนกันบนถนนมิตรภาพ อ.เมืองขอนแก่น"),
        ("รัฐบาลประกาศมาตรการเยียวยา", "มาตรการช่วยเหลือประชาชนทั่วประเทศ"),
    ]
    
    extractor = LocationExtractor()
    
    for title, content in test_cases:
        result = extractor.extract_location(title, content)
        should_mark = extractor.should_create_marker(result)
        print(f"\nTitle: {title}")
        print(f"  Location: {result.province or 'None'}")
        print(f"  Confidence: {result.confidence}")
        print(f"  Create Marker: {should_mark}")
        print(f"  Reason: {result.reason}")
