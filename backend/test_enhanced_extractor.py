"""Test Enhanced Location Extractor"""

import sys
sys.path.insert(0, 'app')

from app.services.ai_location_extractor import EnhancedLocationExtractor

print("Testing Enhanced Location Extractor...")
print("=" * 60)

extractor = EnhancedLocationExtractor()

# Check PyThaiNLP
print(f"PyThaiNLP NER Engine: {'Available' if extractor.ner_engine else 'Not Available'}")
print("-" * 60)

# Test cases
tests = [
    "น้ำท่วมหนักที่ถนนนิมมานเหมินทร์ เชียงใหม่",
    "ไฟไหม้วัดพระธาตุดอยสุเทพ",
    "อุบัติเหตุที่อำเภอเมืองขอนแก่น",
    "หุ้นไทยปิดลบตามตลาดโลก",
    "น้ำท่วมประตูท่าแพ",
    "เหตุการณ์ที่เซ็นทรัลเฟสติวัลเชียงใหม่",
    "ดินถล่มที่แม่ริม",
    "รถชนที่ถนนห้วยแก้ว",
    "ข่าวทั่วไปไม่มีสถานที่",
]

print("\nTest Results:")
print("-" * 60)

for text in tests:
    should_mark, loc = extractor.should_create_marker(text)
    status = "[OK]" if should_mark else "[SKIP]"
    if should_mark:
        print(f"{status} {text[:40]}... -> {loc['name']} ({loc['confidence']:.2f})")
    else:
        print(f"{status} {text[:40]}... -> No marker")

print("-" * 60)
print("Test completed!")
