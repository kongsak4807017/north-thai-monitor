# 🚀 North Thailand News Monitor - Quick Start

## ✅ วิธีใช้งานที่ถูกต้อง

### 1. รัน Server
ดับเบิลคลิกไฟล์: **`run.bat`**

รอจนกว่าจะเห็นข้อความ:
```
==================================================
  North Thailand News Monitor v1.0.0
==================================================

  Server is running at: http://localhost:8000

  Dashboard:  http://localhost:8000/static/index.html
  API Docs:   http://localhost:8000/docs
  API:        http://localhost:8000/api/v1

  Press Ctrl+C to stop
==================================================
```

### 2. เปิด Dashboard
**เปิด Browser แล้วพิมพ์ URL นี้:**
```
http://localhost:8000/static/index.html
```

⚠️ **สำคัญ:** ใช้ `localhost` ไม่ใช่ `0.0.0.0`

---

## ❌ อย่าใช้ URL นี้

| ❌ ผิด | ✅ ถูกต้อง |
|--------|-----------|
| http://0.0.0.0:8000/ | http://localhost:8000/ |
| http://0.0.0.0:8000/static/index.html | http://localhost:8000/static/index.html |

---

## 🔧 ถ้าไม่สามารถเชื่อมต่อได้

### ตรวจสอบขั้นตอน:

1. **Server รันอยู่หรือไม่?**
   - ดูที่หน้าต่าง command prompt ต้องไม่ปิด
   - ต้องเห็นข้อความ "Server is running"

2. **ใช้ URL ถูกต้องหรือไม่?**
   - ต้องเป็น `localhost` เท่านั้น
   - ไม่ใช่ `0.0.0.0`

3. **Port ถูกต้องหรือไม่?**
   - ค่าเริ่มต้นคือ 8000
   - ถ้าเปลี่ยน port ต้องใช้ port นั้น

---

## 📋 URLs ที่ใช้ได้

| หน้า | URL |
|------|-----|
| Dashboard | http://localhost:8000/static/index.html |
| API Docs | http://localhost:8000/docs |
| Health Check | http://localhost:8000/ |

---

## 🆘 การแก้ไขปัญหา

ดูไฟล์: `แก้ไขปัญหา.md`

หรือรันไฟล์ทดสอบ: `test-server.bat`
