"""
AI Location Extractor v2 - Advanced Multi-Technique Location Extraction
รวมเทคนิคระดับโลกสำหรับการ extract location จากข่าว/โพสต์

หลักการที่ใช้:
1. NER (Named Entity Recognition) - ใช้ PyThaiNLP/WangchanBERTa
2. Geoparsing - แปลงชื่อสถานที่เป็นพิกัด GPS
3. Pattern Matching - หารูปแบบคำบ่งชี้สถานที่
4. Context Analysis - วิเคราะห์บริบทประโยค
5. Gazetteer Lookup - ค้นหาในฐานข้อมูลสถานที่
6. Confidence Scoring - ให้คะแนนความน่าเชื่อถือ
"""

import re
import json
from typing import Dict, Optional, List, Tuple, Set
from dataclasses import dataclass, field
from collections import Counter
from loguru import logger

# Try to import PyThaiNLP for NER
try:
    from pythainlp.tag import NER
    from pythainlp.tokenize import word_tokenize
    PYTHAINLP_AVAILABLE = True
except ImportError:
    PYTHAINLP_AVAILABLE = False
    logger.warning("PyThaiNLP not available. Install: pip install pythainlp")

# Try to import transformers for advanced NER
try:
    from transformers import AutoTokenizer, AutoModelForTokenClassification
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("Transformers not available. Install: pip install transformers torch")


# Thailand Gazetteer - ฐานข้อมูลสถานที่ละเอียด
THAI_GAZETTEER = {
    # จังหวัดและพิกัดศูนย์กลาง
    'provinces': {
        'เชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'region': 'north'},
        'เชียงราย': {'lat': 19.9072, 'lng': 99.8311, 'region': 'north'},
        'ลำพูน': {'lat': 18.5745, 'lng': 99.0087, 'region': 'north'},
        'ลำปาง': {'lat': 18.2916, 'lng': 99.4877, 'region': 'north'},
        'พะเยา': {'lat': 19.1683, 'lng': 99.9020, 'region': 'north'},
        'แพร่': {'lat': 18.1446, 'lng': 100.1403, 'region': 'north'},
        'น่าน': {'lat': 18.7757, 'lng': 100.7731, 'region': 'north'},
        'แม่ฮ่องสอน': {'lat': 19.2990, 'lng': 97.9656, 'region': 'north'},
        'ขอนแก่น': {'lat': 16.4419, 'lng': 102.8360, 'region': 'northeast'},
        'อุดรธานี': {'lat': 17.4138, 'lng': 102.7876, 'region': 'northeast'},
        'นครราชสีมา': {'lat': 14.9799, 'lng': 102.0978, 'region': 'northeast'},
        'กรุงเทพมหานคร': {'lat': 13.7563, 'lng': 100.5018, 'region': 'central'},
        'กรุงเทพ': {'lat': 13.7563, 'lng': 100.5018, 'region': 'central'},
        'นนทบุรี': {'lat': 13.8621, 'lng': 100.5144, 'region': 'central'},
        'สมุทรปราการ': {'lat': 13.5991, 'lng': 100.5998, 'region': 'central'},
        'ภูเก็ต': {'lat': 7.8804, 'lng': 98.3923, 'region': 'south'},
        'สุราษฎร์ธานี': {'lat': 9.1347, 'lng': 99.3331, 'region': 'south'},
        'นครศรีธรรมราช': {'lat': 8.4304, 'lng': 99.9631, 'region': 'south'},
    },
    
    # อำเภอ/เขตสำคัญในเชียงใหม่ (ตัวอย่าง)
    'districts': {
        'เมืองเชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่'},
        'หางดง': {'lat': 18.6746, 'lng': 98.9197, 'province': 'เชียงใหม่'},
        'สันทราย': {'lat': 18.9198, 'lng': 98.9931, 'province': 'เชียงใหม่'},
        'แม่ริม': {'lat': 18.9283, 'lng': 98.9314, 'province': 'เชียงใหม่'},
        'แม่แตง': {'lat': 19.1167, 'lng': 98.9167, 'province': 'เชียงใหม่'},
        'สารภี': {'lat': 18.7167, 'lng': 99.0167, 'province': 'เชียงใหม่'},
        'ดอยสะเก็ด': {'lat': 18.8167, 'lng': 99.1167, 'province': 'เชียงใหม่'},
        'สันกำแพง': {'lat': 18.7500, 'lng': 99.1333, 'province': 'เชียงใหม่'},
        'หนองหอย': {'lat': 18.7833, 'lng': 99.0167, 'province': 'เชียงใหม่'},
        'ฟ้าฮ่าม': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'ช้างเผือก': {'lat': 18.8333, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'สุเทพ': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่'},
        'นิมมาน': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'ท่าแพ': {'lat': 18.7875, 'lng': 98.9931, 'province': 'เชียงใหม่'},
        'ช้างคลาน': {'lat': 18.7833, 'lng': 98.9833, 'province': 'เชียงใหม่'},
        'วัวลาย': {'lat': 18.7750, 'lng': 98.9833, 'province': 'เชียงใหม่'},
        'ป่าแดด': {'lat': 18.7667, 'lng': 98.9833, 'province': 'เชียงใหม่'},
        'ไชยสถาน': {'lat': 18.7500, 'lng': 98.9833, 'province': 'เชียงใหม่'},
    },
    
    # สถานที่สำคัญในเชียงใหม่
    'landmarks': {
        'ดอยสุเทพ': {'lat': 18.8048, 'lng': 98.9216, 'province': 'เชียงใหม่'},
        'วัดพระธาตุดอยสุเทพ': {'lat': 18.8048, 'lng': 98.9216, 'province': 'เชียงใหม่'},
        'วัดพระสิงห์': {'lat': 18.7883, 'lng': 98.9856, 'province': 'เชียงใหม่'},
        'วัดเจดีย์หลวง': {'lat': 18.7906, 'lng': 98.9850, 'province': 'เชียงใหม่'},
        'วัดเจดีย์หลวงวรวิหาร': {'lat': 18.7906, 'lng': 98.9850, 'province': 'เชียงใหม่'},
        'ถนนคนเดินท่าแพ': {'lat': 18.7880, 'lng': 98.9930, 'province': 'เชียงใหม่'},
        'ถนนคนเดิน': {'lat': 18.7880, 'lng': 98.9930, 'province': 'เชียงใหม่'},
        'ประตูท่าแพ': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่'},
        'ประตูท่าแพเชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่'},
        'เซ็นทรัลเฟสติวัล': {'lat': 18.8400, 'lng': 98.9700, 'province': 'เชียงใหม่'},
        'เซ็นทรัลเฟสติวัลเชียงใหม่': {'lat': 18.8400, 'lng': 98.9700, 'province': 'เชียงใหม่'},
        'เซ็นทรัลแอร์พอร์ต': {'lat': 18.7750, 'lng': 98.9700, 'province': 'เชียงใหม่'},
        'เซ็นทรัลพลาซา': {'lat': 18.8400, 'lng': 98.9700, 'province': 'เชียงใหม่'},
        'สนามบินเชียงใหม่': {'lat': 18.7667, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'ท่าอากาศยานเชียงใหม่': {'lat': 18.7667, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'มหาวิทยาลัยเชียงใหม่': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่'},
        'มช': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่'},
        'นิมมานเหมินทร์': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่'},
        'ถนนนิมมาน': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่'},
    }
}


# Context patterns that indicate location
LOCATION_CONTEXT_PATTERNS = {
    'disaster': [
        r'น้ำท่วม\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'ดินถล่ม\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'ไฟป่า\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'แผ่นดินไหว\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'ภัยแล้ง\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'อุทกภัย\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
    ],
    'accident': [
        r'อุบัติเหตุ\s*(?:ที่|บน|ที่จังหวัด|จังหวัด)?\s*([\u0E00-\u0E7F]+)',
        r'รถชน\s*(?:ที่|บน|ที่จังหวัด|จังหวัด)?\s*([\u0E00-\u0E7F]+)',
        r'ไฟไหม้\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
    ],
    'crime': [
        r'จับกุม\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'เกิดเหตุ\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
        r'เหตุการณ์\s*(?:ที่|ที่จังหวัด|จังหวัด|อำเภอ|ตำบล)?\s*([\u0E00-\u0E7F]+)',
    ],
    'general': [
        r'ที่\s*([\u0E00-\u0E7F]{3,20})\s*(?:จังหวัด|อำเภอ|ตำบล|เขต|อ\.|ต\.)',
        r'จังหวัด\s*([\u0E00-\u0E7F]{3,20})',
        r'อำเภอ\s*([\u0E00-\u0E7F]{3,20})',
        r'ตำบล\s*([\u0E00-\u0E7F]{3,20})',
        r'อ\.(\s*[\u0E00-\u0E7F]{3,20})',
        r'ต\.(\s*[\u0E00-\u0E7F]{3,20})',
    ]
}


@dataclass
class LocationMatch:
    """ผลลัพธ์การค้นหาสถานที่"""
    name: str
    type: str  # 'province', 'district', 'landmark', 'unknown'
    lat: Optional[float]
    lng: Optional[float]
    province: Optional[str]
    confidence: float
    source: str  # 'gazetteer', 'ner', 'pattern', 'context'
    context: str = ""  # ข้อความรอบๆที่พบ


class AdvancedLocationExtractor:
    """
    Advanced Location Extractor ใช้หลายเทคนิคร่วมกัน
    
    Techniques:
    1. Gazetteer-based matching (Dictionary lookup)
    2. NER (Named Entity Recognition) with PyThaiNLP
    3. Pattern matching with regex
    4. Context-aware extraction
    5. Confidence scoring with ensemble method
    """
    
    def __init__(self):
        self.gazetteer = THAI_GAZETTEER
        self.ner_model = None
        self._init_ner()
        self._compile_patterns()
    
    def _init_ner(self):
        """Initialize NER model if available"""
        if PYTHAINLP_AVAILABLE:
            try:
                # Try to use Thai NER
                self.ner_model = NER()
                logger.info("PyThaiNLP NER model loaded")
            except Exception as e:
                logger.warning(f"Failed to load NER model: {e}")
                self.ner_model = None
    
    def _compile_patterns(self):
        """Compile regex patterns for efficiency"""
        self.compiled_patterns = {}
        for category, patterns in LOCATION_CONTEXT_PATTERNS.items():
            self.compiled_patterns[category] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]
    
    def extract_locations(self, text: str) -> List[LocationMatch]:
        """
        Extract all possible locations from text using multiple techniques
        """
        locations = []
        
        # Technique 1: Gazetteer Lookup (Dictionary matching)
        gazetteer_matches = self._extract_from_gazetteer(text)
        locations.extend(gazetteer_matches)
        
        # Technique 2: NER (if available)
        if self.ner_model:
            ner_matches = self._extract_with_ner(text)
            locations.extend(ner_matches)
        
        # Technique 3: Pattern Matching
        pattern_matches = self._extract_with_patterns(text)
        locations.extend(pattern_matches)
        
        # Technique 4: Context Analysis
        context_matches = self._extract_with_context(text)
        locations.extend(context_matches)
        
        # Merge and deduplicate results
        return self._merge_results(locations)
    
    def _extract_from_gazetteer(self, text: str) -> List[LocationMatch]:
        """Extract locations using gazetteer (dictionary) lookup"""
        matches = []
        
        # Check landmarks first (most specific)
        for name, data in self.gazetteer['landmarks'].items():
            if name in text:
                matches.append(LocationMatch(
                    name=name,
                    type='landmark',
                    lat=data['lat'],
                    lng=data['lng'],
                    province=data['province'],
                    confidence=0.95,  # High confidence for exact match
                    source='gazetteer'
                ))
        
        # Check districts
        for name, data in self.gazetteer['districts'].items():
            if name in text:
                matches.append(LocationMatch(
                    name=name,
                    type='district',
                    lat=data['lat'],
                    lng=data['lng'],
                    province=data['province'],
                    confidence=0.90,
                    source='gazetteer'
                ))
        
        # Check provinces
        for name, data in self.gazetteer['provinces'].items():
            if name in text:
                matches.append(LocationMatch(
                    name=name,
                    type='province',
                    lat=data['lat'],
                    lng=data['lng'],
                    province=name,
                    confidence=0.85,
                    source='gazetteer'
                ))
        
        return matches
    
    def _extract_with_ner(self, text: str) -> List[LocationMatch]:
        """Extract locations using NER (Named Entity Recognition)"""
        matches = []
        
        if not self.ner_model:
            return matches
        
        try:
            # Get NER tags
            ner_results = self.ner_model.tag(text)
            
            # Extract location entities (LOC tag)
            current_entity = []
            for token, tag in ner_results:
                if 'LOC' in tag or 'LOCATION' in tag:
                    current_entity.append(token)
                else:
                    if current_entity:
                        location_name = ''.join(current_entity)
                        # Try to resolve to gazetteer
                        resolved = self._resolve_to_gazetteer(location_name)
                        if resolved:
                            matches.append(resolved)
                        current_entity = []
            
            # Don't forget the last entity
            if current_entity:
                location_name = ''.join(current_entity)
                resolved = self._resolve_to_gazetteer(location_name)
                if resolved:
                    matches.append(resolved)
                    
        except Exception as e:
            logger.error(f"NER extraction error: {e}")
        
        return matches
    
    def _extract_with_patterns(self, text: str) -> List[LocationMatch]:
        """Extract locations using regex patterns"""
        matches = []
        
        for category, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    location_name = match.group(1).strip()
                    if len(location_name) >= 2:  # At least 2 characters
                        resolved = self._resolve_to_gazetteer(location_name)
                        if resolved:
                            resolved.context = category
                            matches.append(resolved)
        
        return matches
    
    def _extract_with_context(self, text: str) -> List[LocationMatch]:
        """
        Context-aware extraction
        วิเคราะห์บริบทประโยคเพื่อหาคำบ่งชี้สถานที่
        """
        matches = []
        
        # Keywords that often precede location
        context_keywords = [
            'ที่', 'บริเวณ', 'บริเวณ', 'บริเวณ', 'เขต', 'พื้นที่',
            'เกิดที่', 'เกิดขึ้นที่', 'เกิดเหตุที่', 'พบที่', 'พบเห็นที่'
        ]
        
        for keyword in context_keywords:
            # Pattern: keyword + location + province/district indicator
            pattern = rf'{keyword}\s*([\u0E00-\u0E7F]{{2,15}})(?:\s*(?:จังหวัด|อำเภอ|ตำบล|เขต|อ\.|ต\.))?\s*([\u0E00-\u0E7F]{{2,15}})?'
            for match in re.finditer(pattern, text):
                location_name = match.group(1)
                if match.group(2):
                    location_name += match.group(2)
                
                resolved = self._resolve_to_gazetteer(location_name)
                if resolved:
                    resolved.source = 'context'
                    matches.append(resolved)
        
        return matches
    
    def _resolve_to_gazetteer(self, name: str) -> Optional[LocationMatch]:
        """Resolve a location name to gazetteer entry"""
        # Try landmarks
        if name in self.gazetteer['landmarks']:
            data = self.gazetteer['landmarks'][name]
            return LocationMatch(
                name=name,
                type='landmark',
                lat=data['lat'],
                lng=data['lng'],
                province=data['province'],
                confidence=0.95,
                source='gazetteer'
            )
        
        # Try districts
        if name in self.gazetteer['districts']:
            data = self.gazetteer['districts'][name]
            return LocationMatch(
                name=name,
                type='district',
                lat=data['lat'],
                lng=data['lng'],
                province=data['province'],
                confidence=0.90,
                source='gazetteer'
            )
        
        # Try provinces
        if name in self.gazetteer['provinces']:
            data = self.gazetteer['provinces'][name]
            return LocationMatch(
                name=name,
                type='province',
                lat=data['lat'],
                lng=data['lng'],
                province=name,
                confidence=0.85,
                source='gazetteer'
            )
        
        # Try partial matching
        for gaz_name, data in self.gazetteer['landmarks'].items():
            if name in gaz_name or gaz_name in name:
                return LocationMatch(
                    name=gaz_name,
                    type='landmark',
                    lat=data['lat'],
                    lng=data['lng'],
                    province=data['province'],
                    confidence=0.75,  # Lower for partial match
                    source='gazetteer_partial'
                )
        
        return None
    
    def _merge_results(self, locations: List[LocationMatch]) -> List[LocationMatch]:
        """Merge and deduplicate location results"""
        # Group by coordinates (within small radius)
        unique_locations = {}
        
        for loc in locations:
            if loc.lat is None or loc.lng is None:
                continue
            
            # Create key based on rounded coordinates
            key = f"{round(loc.lat, 3)},{round(loc.lng, 3)}"
            
            if key in unique_locations:
                # Keep the one with higher confidence
                if loc.confidence > unique_locations[key].confidence:
                    unique_locations[key] = loc
            else:
                unique_locations[key] = loc
        
        # Sort by confidence (highest first)
        return sorted(unique_locations.values(), key=lambda x: x.confidence, reverse=True)
    
    def get_best_location(self, text: str, min_confidence: float = 0.5) -> Optional[LocationMatch]:
        """Get the best location match from text"""
        locations = self.extract_locations(text)
        
        if not locations:
            return None
        
        best = locations[0]
        if best.confidence >= min_confidence:
            return best
        
        return None
    
    def should_create_marker(self, text: str, min_confidence: float = 0.5) -> Tuple[bool, Optional[Dict]]:
        """Decide whether to create a map marker and return location data"""
        best_location = self.get_best_location(text, min_confidence)
        
        if best_location:
            return True, {
                'name': best_location.name,
                'type': best_location.type,
                'province': best_location.province,
                'lat': best_location.lat,
                'lng': best_location.lng,
                'confidence': best_location.confidence,
                'source': best_location.source
            }
        
        return False, None


# Test function
if __name__ == "__main__":
    extractor = AdvancedLocationExtractor()
    
    test_cases = [
        "น้ำท่วมหนักที่ถนนนิมมานเหมินทร์ เชียงใหม่",
        "อุบัติเหตุรถชนที่อำเภอเมืองขอนแก่น",
        "ไฟไหม้วัดพระธาตุดอยสุเทพ",
        "หุ้นไทยปิดลบตามตลาดโลก",
        "จับกุมผู้ต้องหาที่จังหวัดเชียงราย",
        "เกิดเหตุดินถล่มที่อำเภอแม่ริม",
    ]
    
    for text in test_cases:
        print(f"\nText: {text}")
        locations = extractor.extract_locations(text)
        if locations:
            for loc in locations[:2]:  # Show top 2
                print(f"  -> {loc.name} ({loc.type}) at ({loc.lat}, {loc.lng}) [conf: {loc.confidence:.2f}]")
        else:
            print("  -> No location found")
