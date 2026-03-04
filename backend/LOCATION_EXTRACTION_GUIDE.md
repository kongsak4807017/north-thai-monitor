# คู่มือหลักการทำงาน AI Location Extraction

## 🔍 หลักการที่ใช้ในการหาตำแหน่งจากข้อความ

### 1. **Gazetteer-Based Matching (Dictionary Lookup)**
- ใช้ฐานข้อมูลสถานที่ (Gazetteer) ที่มีชื่อจังหวัด, อำเภอ, สถานที่สำคัญ
- ค้นหาตรงตัว (exact match) หรือ บางส่วน (partial match)
- ข้อดี: แม่นยำสูง, เร็ว
- ข้อเสีย: ต้องมีฐานข้อมูลครบถ้วน

```python
# ตัวอย่าง Gazetteer
THAI_GAZETTEER = {
    'provinces': {'เชียงใหม่': {'lat': 18.7883, 'lng': 98.9853}},
    'districts': {'เมืองเชียงใหม่': {'lat': 18.7883, 'lng': 98.9853, 'province': 'เชียงใหม่'}},
    'landmarks': {'ดอยสุเทพ': {'lat': 18.8048, 'lng': 98.9216, 'province': 'เชียงใหม่'}}
}
```

### 2. **NER (Named Entity Recognition)**
- ใช้โมเดล AI เช่น PyThaiNLP หรือ WangchanBERTa
- แยกแยก entity ประเภทต่างๆ (LOC = Location)
- ข้อดี: จับ context ได้ดี
- ข้อเสีย: ต้องใช้ GPU สำหรับโมเดลใหญ่

```python
# ตัวอย่าง NER output
[('เชียงใหม่', 'LOC'), ('น้ำท่วม', 'O'), ('หนัก', 'O')]
```

### 3. **Pattern Matching (Regex)**
- ใช้รูปแบบคำบ่งชี้สถานที่
- ตัวอย่าง patterns:
  - `น้ำท่วมที่(จังหวัด)XXX`
  - `อุบัติเหตุที่(อำเภอ)XXX`
  - `จังหวัด XXX`
  - `อ.XXX` (อำเภอ)

### 4. **Context-Aware Extraction**
- วิเคราะห์บริบทประโยค
- คำที่บ่งชี้สถานที่: "ที่", "บริเวณ", "เกิดที่", "พบที่"

### 5. **Ensemble Scoring**
- รวมผลจากหลายเทคนิค
- ให้คะแนนความน่าเชื่อถือ (Confidence Score)
- เลือกผลลัพธ์ที่ดีที่สุด

---

## 🧠 กระบวนการทำงานแบบ Step-by-Step

```
Input: ข้อความข่าว/โพสต์
    ↓
Step 1: Preprocessing (ลบ noise, แยกคำ)
    ↓
Step 2: Gazetteer Lookup (ค้นหาในฐานข้อมูล)
    ↓
Step 3: NER (ถ้ามีโมเดล)
    ↓
Step 4: Pattern Matching
    ↓
Step 5: Context Analysis
    ↓
Step 6: Merge & Deduplicate
    ↓
Step 7: Confidence Scoring
    ↓
Output: Location + Coordinates + Confidence
```

---

## 📊 การให้คะแนน Confidence

| เทคนิค | Confidence | เงื่อนไข |
|-------|-----------|----------|
| Gazetteer (Exact) | 0.95 | ชื่อตรงกับฐานข้อมูล |
| Gazetteer (Partial) | 0.75 | ชื่อคล้าย/เป็นส่วนหนึ่ง |
| NER | 0.80 | โมเดล NER ตรวจพบ |
| Pattern | 0.70 | ตรงกับรูปแบบ regex |
| Context | 0.60 | พบคำบ่งชี้สถานที่ |

**สร้าง Marker เมื่อ**: Confidence >= 0.5

---

## 🎯 การตัดสินใจไม่ลง Marker

AI จะไม่ลง Marker เมื่อ:
1. ไม่พบชื่อสถานที่ใดๆ
2. Confidence < 0.5
3. เป็นข่าวระดับประเทศ (ไม่มีสถานที่เฉพาะ)
4. เป็นข่าวเศรษฐกิจ/บันเทิง/กีฬา ที่ไม่เกี่ยวกับสถานที่

---

## 🔧 Libraries ที่แนะนำ (จาก GitHub)

### สำหรับภาษาไทย:
- **PyThaiNLP** (`pythainlp`): NER, Tokenization
- **Thai-NNER**: Nested NER ความละเอียดสูง
- **WangchanBERTa**: Transformer model สำหรับภาษาไทย

### สำหรับ Geoparsing (ภาษาอังกฤษ):
- **Mordecai**: Full-text geoparsing with neural network
- **GeoSpacy**: spaCy extension for geoparsing
- **geopy**: คำนวณระยะทาง พิกัด

### สำหรับ Image Location:
- **ExifRead**: อ่าน GPS metadata จากรูป
- **Google Vision API**: OCR + Location detection
- **Tesseract**: OCR สำหรับข้อความในภาพ

---

## 💡 Tips เพิ่มความแม่นยำ

1. **Multi-modal Analysis**: ใช้ทั้งข้อความ + ภาพ
2. **Cross-reference**: เช็คกับหลายแหล่งข้อมูล
3. **User Verification**: ให้ผู้ใช้ยืนยันตำแหน่ง
4. **Temporal Context**: พิจารณาเวลาที่โพสต์
5. **Social Context**: ดูจาก comments/shares

---

## 📈 การพัฒนาต่อไป

1. **Train Custom Model**: ใช้ข้อมูลข่าวไทย train โมเดล NER เฉพาะทาง
2. **Image Analysis**: OCR ข้อความในภาพแล้ว extract location
3. **Crowdsourcing**: ให้ผู้ใช้ช่วยกัน tag ตำแหน่ง
4. **Real-time Verification**: เชื่อมต่อกับ Google Maps API
