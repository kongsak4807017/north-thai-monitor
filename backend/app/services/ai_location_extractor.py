"""
Enhanced AI Location Extractor with PyThaiNLP and Transformers
ใช้ Deep Learning + Gazetteer + Context Analysis
"""

import re
import json
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
from collections import Counter
from loguru import logger

# Import PyThaiNLP for Thai NLP
try:
    from pythainlp.tag import NER
    from pythainlp.tokenize import word_tokenize, sent_tokenize
    from pythainlp.corpus.common import thai_stopwords
    PYTHAINLP_AVAILABLE = True
    logger.info("PyThaiNLP loaded successfully")
except ImportError:
    PYTHAINLP_AVAILABLE = False
    logger.warning("PyThaiNLP not available")

# Import Transformers for advanced NER
try:
    from transformers import AutoTokenizer, AutoModelForTokenClassification
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("Transformers not available")

# Import Google Gemini
try:
    import google.generativeai as genai
    from ..config import get_settings
    settings = get_settings()
    GEMINI_AVAILABLE = False
    if settings.GEMINI_API_KEY:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        GEMINI_AVAILABLE = True
        logger.info("Google Gemini AI API initialized for Location Extractor")
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed")

# Thailand Gazetteer - Extended with more locations
THAI_GAZETTEER = {
    'provinces': {
        'กรุงเทพมหานคร': {'lat': 13.7563, 'lng': 100.5018, 'region': 'central', 'alternate': ['กรุงเทพ', 'Bangkok', 'BKK']},
        'เชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'region': 'north', 'alternate': ['Chiang Mai', 'CNX']},
        'เชียงราย': {'lat': 19.9072, 'lng': 99.8311, 'region': 'north', 'alternate': ['Chiang Rai']},
        'ลำพูน': {'lat': 18.5745, 'lng': 99.0087, 'region': 'north', 'alternate': ['Lamphun']},
        'ลำปาง': {'lat': 18.2916, 'lng': 99.4877, 'region': 'north', 'alternate': ['Lampang']},
        'พะเยา': {'lat': 19.1683, 'lng': 99.9020, 'region': 'north', 'alternate': ['Phayao']},
        'แพร่': {'lat': 18.1446, 'lng': 100.1403, 'region': 'north', 'alternate': ['Phrae']},
        'น่าน': {'lat': 18.7757, 'lng': 100.7731, 'region': 'north', 'alternate': ['Nan']},
        'แม่ฮ่องสอน': {'lat': 19.2990, 'lng': 97.9656, 'region': 'north', 'alternate': ['Mae Hong Son']},
        'ขอนแก่น': {'lat': 16.4419, 'lng': 102.8360, 'region': 'northeast', 'alternate': ['Khon Kaen', 'KK']},
        'อุดรธานี': {'lat': 17.4138, 'lng': 102.7876, 'region': 'northeast', 'alternate': ['Udon Thani']},
        'นครราชสีมา': {'lat': 14.9799, 'lng': 102.0978, 'region': 'northeast', 'alternate': ['Nakhon Ratchasima', 'Korat']},
        'ภูเก็ต': {'lat': 7.8804, 'lng': 98.3923, 'region': 'south', 'alternate': ['Phuket', 'HKT']},
        'สุราษฎร์ธานี': {'lat': 9.1347, 'lng': 99.3331, 'region': 'south', 'alternate': ['Surat Thani']},
    },
    
    'districts': {
        # Chiang Mai
        'เมืองเชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่', 'alternate': ['Mueang Chiang Mai']},
        'หางดง': {'lat': 18.6746, 'lng': 98.9197, 'province': 'เชียงใหม่', 'alternate': ['Hang Dong']},
        'สันทราย': {'lat': 18.9198, 'lng': 98.9931, 'province': 'เชียงใหม่', 'alternate': ['San Sai']},
        'แม่ริม': {'lat': 18.9283, 'lng': 98.9314, 'province': 'เชียงใหม่', 'alternate': ['Mae Rim']},
        'แม่แตง': {'lat': 19.1167, 'lng': 98.9167, 'province': 'เชียงใหม่', 'alternate': ['Mae Taeng']},
        'สารภี': {'lat': 18.7167, 'lng': 99.0167, 'province': 'เชียงใหม่', 'alternate': ['Saraphi']},
        'ดอยสะเก็ด': {'lat': 18.8167, 'lng': 99.1167, 'province': 'เชียงใหม่', 'alternate': ['Doi Saket']},
        'สันกำแพง': {'lat': 18.7500, 'lng': 99.1333, 'province': 'เชียงใหม่', 'alternate': ['San Kamphaeng']},
        'หนองหอย': {'lat': 18.7833, 'lng': 99.0167, 'province': 'เชียงใหม่', 'alternate': ['Nong Hoi']},
        'ฟ้าฮ่าม': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่', 'alternate': ['Fa Ham']},
        'ช้างเผือก': {'lat': 18.8333, 'lng': 98.9667, 'province': 'เชียงใหม่', 'alternate': ['Chang Phueak']},
        'สุเทพ': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่', 'alternate': ['Suthep']},
        
        # Bangkok
        'เขตพระนคร': {'lat': 13.7563, 'lng': 100.5018, 'province': 'กรุงเทพมหานคร', 'alternate': ['Phra Nakhon']},
        'เขตดุสิต': {'lat': 13.7769, 'lng': 100.5226, 'province': 'กรุงเทพมหานคร', 'alternate': ['Dusit']},
        'เขตห้วยขวาง': {'lat': 13.7780, 'lng': 100.5830, 'province': 'กรุงเทพมหานคร', 'alternate': ['Huai Khwang']},
        'เขตราชเทวี': {'lat': 13.7510, 'lng': 100.5380, 'province': 'กรุงเทพมหานคร', 'alternate': ['Ratchathewi']},
    },
    
    'landmarks': {
        # Chiang Mai
        'ดอยสุเทพ': {'lat': 18.8048, 'lng': 98.9216, 'province': 'เชียงใหม่', 'alternate': ['Doi Suthep', 'วัดพระธาตุดอยสุเทพ']},
        'วัดพระธาตุดอยสุเทพ': {'lat': 18.8048, 'lng': 98.9216, 'province': 'เชียงใหม่', 'alternate': ['Wat Phra That Doi Suthep']},
        'วัดพระสิงห์': {'lat': 18.7883, 'lng': 98.9856, 'province': 'เชียงใหม่', 'alternate': ['Wat Phra Singh']},
        'วัดเจดีย์หลวง': {'lat': 18.7906, 'lng': 98.9850, 'province': 'เชียงใหม่', 'alternate': ['Wat Chedi Luang']},
        'ถนนคนเดินท่าแพ': {'lat': 18.7880, 'lng': 98.9930, 'province': 'เชียงใหม่', 'alternate': ['Walking Street', 'Sunday Market']},
        'ประตูท่าแพ': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่', 'alternate': ['Tha Pae Gate']},
        'นิมมานเหมินทร์': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่', 'alternate': ['Nimman', 'Nimmanhaemin']},
        'ถนนนิมมาน': {'lat': 18.8000, 'lng': 98.9667, 'province': 'เชียงใหม่', 'alternate': ['Nimman Road']},
        'เซ็นทรัลเฟสติวัลเชียงใหม่': {'lat': 18.8400, 'lng': 98.9700, 'province': 'เชียงใหม่', 'alternate': ['Central Festival']},
        'สนามบินเชียงใหม่': {'lat': 18.7667, 'lng': 98.9667, 'province': 'เชียงใหม่', 'alternate': ['CNX Airport', 'Chiang Mai Airport']},
        'มหาวิทยาลัยเชียงใหม่': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่', 'alternate': ['CMU', 'Chiang Mai University']},
        'โรงพยาบาลมหาราชนครเชียงใหม่': {'lat': 18.7900, 'lng': 98.9700, 'province': 'เชียงใหม่', 'alternate': ['Maharaj Hospital']},
        'ตลาดวโรรส': {'lat': 18.7850, 'lng': 98.9900, 'province': 'เชียงใหม่', 'alternate': ['Warorot Market', 'Kad Luang']},
        
        # Bangkok
        'สนามบินสุวรรณภูมิ': {'lat': 13.6900, 'lng': 100.7500, 'province': 'กรุงเทพมหานคร', 'alternate': ['Suvarnabhumi', 'BKK']},
        'สนามบินดอนเมือง': {'lat': 13.9125, 'lng': 100.6072, 'province': 'กรุงเทพมหานคร', 'alternate': ['Don Mueang', 'DMK']},
        'ห้างสรรพสินค้าเซ็นทรัลเวิลด์': {'lat': 13.7460, 'lng': 100.5390, 'province': 'กรุงเทพมหานคร', 'alternate': ['CentralWorld']},
        'สยามพารากอน': {'lat': 13.7460, 'lng': 100.5340, 'province': 'กรุงเทพมหานคร', 'alternate': ['Siam Paragon']},
        'วัดพระแก้ว': {'lat': 13.7510, 'lng': 100.4920, 'province': 'กรุงเทพมหานคร', 'alternate': ['Wat Phra Kaew', 'Temple of the Emerald Buddha']},
        'วัดโพธิ์': {'lat': 13.7460, 'lng': 100.4930, 'province': 'กรุงเทพมหานคร', 'alternate': ['Wat Pho']},
    },
    
    'roads': {
        # Chiang Mai
        'ถนนสุเทพ': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่', 'alternate': ['Suthep Road']},
        'ถนนห้วยแก้ว': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่', 'alternate': ['Huay Kaew Road']},
        'ถนนมหิดล': {'lat': 18.7800, 'lng': 98.9700, 'province': 'เชียงใหม่', 'alternate': ['Mahidol Road']},
        'ถนนเชียงใหม่-ลำปาง': {'lat': 18.8500, 'lng': 99.0000, 'province': 'เชียงใหม่', 'alternate': ['Chiang Mai-Lampang Road']},
        'ถนนรอบเมืองเชียงใหม่': {'lat': 18.8000, 'lng': 98.9500, 'province': 'เชียงใหม่', 'alternate': ['Super Highway']},
        'ถนนราชภาคินัย': {'lat': 18.7800, 'lng': 98.9800, 'province': 'เชียงใหม่', 'alternate': ['Ratchaphakhinai Road']},
        'ถนนเจริญประเทศ': {'lat': 18.7900, 'lng': 98.9900, 'province': 'เชียงใหม่', 'alternate': ['Charoen Prathet Road']},
    }
}


class EnhancedLocationExtractor:
    """
    Enhanced Location Extractor ใช้ PyThaiNLP + Gazetteer + Pattern Matching
    """
    
    def __init__(self):
        self.gazetteer = THAI_GAZETTEER
        self.ner_engine = None
        self._init_ner()
        self.stopwords = set()
        if PYTHAINLP_AVAILABLE:
            try:
                self.stopwords = thai_stopwords()
            except:
                pass
    
    def _init_ner(self):
        """Initialize NER engine"""
        if PYTHAINLP_AVAILABLE:
            try:
                self.ner_engine = NER()
                logger.info("PyThaiNLP NER engine initialized")
            except Exception as e:
                logger.error(f"Failed to initialize NER: {e}")
                self.ner_engine = None
    
    def extract_with_pythainlp(self, text: str) -> List[Dict]:
        """Extract locations using PyThaiNLP NER"""
        locations = []
        
        if not self.ner_engine:
            return locations
        
        try:
            # Tokenize and tag
            ner_results = self.ner_engine.tag(text)
            
            # Extract consecutive location entities
            current_loc = []
            for token, tag in ner_results:
                if 'LOC' in tag or 'LOCATION' in tag:
                    current_loc.append(token)
                else:
                    if current_loc:
                        loc_name = ''.join(current_loc)
                        # Try to resolve to gazetteer
                        resolved = self._resolve_location(loc_name)
                        if resolved:
                            locations.append(resolved)
                        current_loc = []
            
            # Don't forget last entity
            if current_loc:
                loc_name = ''.join(current_loc)
                resolved = self._resolve_location(loc_name)
                if resolved:
                    locations.append(resolved)
                    
        except Exception as e:
            logger.error(f"NER extraction error: {e}")
        
        return locations
    
    def _resolve_location(self, name: str) -> Optional[Dict]:
        """Resolve location name to full details"""
        # Try exact match first
        for category in ['landmarks', 'districts', 'provinces', 'roads']:
            if name in self.gazetteer.get(category, {}):
                data = self.gazetteer[category][name]
                return {
                    'name': name,
                    'type': category[:-1],  # Remove 's'
                    'lat': data['lat'],
                    'lng': data['lng'],
                    'province': data.get('province', name),
                    'confidence': 0.95,
                    'source': 'gazetteer_exact'
                }
        
        # Try alternate names
        for category in ['landmarks', 'districts', 'provinces', 'roads']:
            for loc_name, data in self.gazetteer.get(category, {}).items():
                if name in data.get('alternate', []) or loc_name in name or name in loc_name:
                    return {
                        'name': loc_name,
                        'type': category[:-1],
                        'lat': data['lat'],
                        'lng': data['lng'],
                        'province': data.get('province', loc_name),
                        'confidence': 0.85,
                        'source': 'gazetteer_alternate'
                    }
        
        return None
    
    def extract_all(self, text: str) -> List[Dict]:
        """Extract all locations using all methods"""
        all_locations = []
        
        # Method 1: PyThaiNLP NER
        if PYTHAINLP_AVAILABLE:
            ner_locs = self.extract_with_pythainlp(text)
            all_locations.extend(ner_locs)
        
        # Method 2: Gazetteer exact matching
        gaz_locs = self._extract_from_gazetteer(text)
        all_locations.extend(gaz_locs)
        
        # Method 3: Pattern matching
        pattern_locs = self._extract_patterns(text)
        all_locations.extend(pattern_locs)
        
        # Deduplicate and sort by confidence
        return self._deduplicate_locations(all_locations)
    
    def _extract_from_gazetteer(self, text: str) -> List[Dict]:
        """Extract by searching in gazetteer"""
        locations = []
        
        for category in ['landmarks', 'roads', 'districts', 'provinces']:
            for name, data in self.gazetteer.get(category, {}).items():
                if name in text:
                    locations.append({
                        'name': name,
                        'type': category[:-1],
                        'lat': data['lat'],
                        'lng': data['lng'],
                        'province': data.get('province', name),
                        'confidence': 0.95,
                        'source': 'gazetteer'
                    })
                # Check alternate names
                for alt in data.get('alternate', []):
                    if alt in text:
                        locations.append({
                            'name': name,
                            'type': category[:-1],
                            'lat': data['lat'],
                            'lng': data['lng'],
                            'province': data.get('province', name),
                            'confidence': 0.90,
                            'source': 'gazetteer_alternate'
                        })
        
        return locations
    
    def _extract_patterns(self, text: str) -> List[Dict]:
        """Extract using regex patterns"""
        locations = []
        
        patterns = [
            (r'จังหวัด\s*([\u0E00-\u0E7F]+)', 'province'),
            (r'อำเภอ\s*([\u0E00-\u0E7F]+)', 'district'),
            (r'อ\.\s*([\u0E00-\u0E7F]+)', 'district'),
            (r'ตำบล\s*([\u0E00-\u0E7F]+)', 'subdistrict'),
            (r'ต\.\s*([\u0E00-\u0E7F]+)', 'subdistrict'),
            (r'ถนน\s*([\u0E00-\u0E7F]+)', 'road'),
        ]
        
        for pattern, loc_type in patterns:
            for match in re.finditer(pattern, text):
                name = match.group(1).strip()
                resolved = self._resolve_location(name)
                if resolved:
                    resolved['source'] = 'pattern'
                    resolved['confidence'] = 0.75
                    locations.append(resolved)
        
        return locations
    
    def _deduplicate_locations(self, locations: List[Dict]) -> List[Dict]:
        """Remove duplicates and keep highest confidence"""
        seen = {}
        for loc in locations:
            key = f"{loc['lat']:.4f},{loc['lng']:.4f}"
            if key not in seen or loc['confidence'] > seen[key]['confidence']:
                seen[key] = loc
        
        return sorted(seen.values(), key=lambda x: x['confidence'], reverse=True)
    
    def _extract_with_gemini(self, text: str, precision: str = 'precise') -> Optional[Dict]:
        """Use Gemini AI to extract most precise location"""
        if not GEMINI_AVAILABLE:
            return None
            
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            if precision == 'area':
                prompt_instruction = "ระบุสถานที่เกิดเหตุ (เลือกระดับ จังหวัด หรือ อำเภอ เท่านั้น ลึกที่สุดแค่อำเภอ)"
                prompt_details = """
                "name": "ชื่ออำเภอ หรือ ชื่อจังหวัด",
                "province": "จังหวัด", 
                "lat": ค่าละติจูดของอำเภอหรือจังหวัดนั้น (เป็นตัวเลขทศนิยม float), 
                "lng": ค่าลองจิจูดของอำเภอหรือจังหวัดนั้น (เป็นตัวเลขทศนิยม float),
                "found": true
                
                * ข้อกำหนดสำคัญ: ห้ามระบุพิกัดลึกถึงระดับตำบล ซอย หมู่บ้าน หรือ ถนน ให้ใช้พิกัดจุดศูนย์กลางของ "อำเภอ" หรือ "จังหวัด" เท่านั้น
                """
            else:
                prompt_instruction = "ระบุสถานที่เกิดเหตุที่ลึกและแม่นยำที่สุด (Landmark > ตำบล/ถนน > อำเภอ > จังหวัด)"
                prompt_details = """
                "name": "ชื่อสถานที่ระดับลึกที่สุดและแม่นยำที่สุด (เช่น ชื่อถนน, หมู่บ้าน, อาคาร, แลนด์มาร์ค, หรือ ระดับตำบล)",
                "province": "จังหวัด", 
                "lat": ค่าละติจูดของสถานที่นั้นๆ อย่างแม่นยำ (เป็นตัวเลขทศนิยม float), 
                "lng": ค่าลองจิจูดของสถานที่นั้นๆ อย่างแม่นยำ (เป็นตัวเลขทศนิยม float),
                "found": true
                
                * ข้อกำหนดสำคัญ: คุณต้องหาค่าพิกัดเสมือน (lat, lng) ที่ใกล้เคียงสถานที่เฉพาะเจาะจงนั้นที่สุดเท่าที่คุณรู้จัก
                """
                
            prompt = f"""
            อ่านเนื้อหาข่าวต่อไปนี้และ{prompt_instruction}:
            เนื้อหา: {text[:800]}
            
            ถ้าระบุสถานที่ได้ ตอบกลับเป็น JSON เท่านั้นในรูปแบบนี้:
            {{
                {prompt_details}
            }}
            
            ถ้าไม่สามารถระบุสถานที่เฉพาะเจาะจงได้ (เช่น ข่าวภาพรวม ทั่วประเทศ ไม่แน่ชัด):
            {{"found": false}}
            
            ตอบเฉพาะ JSON โครงสร้างตามด้านบนเท่านั้น ห้ามมีคำอธิบายอื่นๆ และห้ามครอบด้วย ```json
            """
            
            response = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(
                temperature=0.1,
            ))
            
            result_text = response.text.strip()
            # Clean up markdown if any
            if result_text.startswith("```json"):
                result_text = result_text.replace("```json", "").replace("```", "").strip()
            elif result_text.startswith("```"):
                result_text = result_text.replace("```", "").strip()
                
            data = json.loads(result_text)
            
            if data.get("found"):
                lat = data.get("lat")
                lng = data.get("lng")
                name = data.get("name")
                province = data.get("province")
                
                # If Gemini provided coordinates directly, use them immediately (Bypass Dictionary)
                if name and lat and lng:
                    return {
                        'name': name,
                        'type': 'gemini_extracted',
                        'lat': float(lat),
                        'lng': float(lng),
                        'province': province or name,
                        'confidence': 0.98,
                        'source': 'gemini_direct'
                    }
                    
                # Decide which level to use as fallback if coords are missing: landmark -> district -> province
                target_name = data.get("landmark") or data.get("district") or data.get("province") or name
                if target_name:
                    resolved = self._resolve_location(target_name)
                    if resolved:
                        resolved['source'] = 'gemini'
                        resolved['confidence'] = 0.98
                        return resolved
                    
                    # Fallbacks if the specific name isn't in DB but we know the province
                    if data.get("district"):
                        resolved_dist = self._resolve_location(data.get("district"))
                        if resolved_dist:
                            resolved_dist['source'] = 'gemini_district_fallback'
                            resolved_dist['confidence'] = 0.96
                            return resolved_dist
                            
                    if data.get("province"):
                        resolved_prov = self._resolve_location(data.get("province"))
                        if resolved_prov:
                            resolved_prov['source'] = 'gemini_prov_fallback'
                            resolved_prov['confidence'] = 0.95
                            return resolved_prov
        except Exception as e:
            logger.error(f"Gemini API location extraction error: {e}")
            
        return None

    def get_best_location(self, text: str, min_confidence: float = 0.6, precision: str = 'precise') -> Optional[Dict]:
        """Get best location from text"""
        # 1. Try AI First if available
        if GEMINI_AVAILABLE:
            ai_loc = self._extract_with_gemini(text, precision)
            if ai_loc:
                return ai_loc
                
        # 2. Fallback to NLP/Gazetteer Methods
        locations = self.extract_all(text)
        
        for loc in locations:
            if loc['confidence'] >= min_confidence:
                return loc
        
        return None
    
    def should_create_marker(self, text: str, min_confidence: float = 0.6, precision: str = 'precise') -> Tuple[bool, Optional[Dict]]:
        """Decide if marker should be created"""
        # Check for vague/national content
        vague_patterns = [
            r'ทั่วประเทศ', r'ทั่วโลก', r'ทุกจังหวัด', r'ตลาดหุ้น', r'หุ้นไทย',
            r'เศรษฐกิจ', r'บันเทิง', r'กีฬา', r'ฟุตบอล', r'บอล'
        ]
        
        for pattern in vague_patterns:
            if re.search(pattern, text):
                return False, None
        
        # Try to extract location
        best = self.get_best_location(text, min_confidence, precision)
        if best:
            return True, best
        
        return False, None


# Global instance
_enhanced_extractor = None

def get_enhanced_extractor() -> EnhancedLocationExtractor:
    """Get singleton instance"""
    global _enhanced_extractor
    if _enhanced_extractor is None:
        _enhanced_extractor = EnhancedLocationExtractor()
    return _enhanced_extractor


# Test
if __name__ == "__main__":
    extractor = EnhancedLocationExtractor()
    
    tests = [
        "น้ำท่วมหนักที่ถนนนิมมานเหมินทร์ เชียงใหม่",
        "ไฟไหม้วัดพระธาตุดอยสุเทพ",
        "อุบัติเหตุที่อำเภอเมืองขอนแก่น",
        "หุ้นไทยปิดลบตามตลาดโลก",
    ]
    
    for text in tests:
        should_mark, loc = extractor.should_create_marker(text)
        print(f"\n{text}")
        if should_mark:
            print(f"  -> {loc['name']} ({loc['province']}) [conf: {loc['confidence']:.2f}]")
        else:
            print(f"  -> No marker")
