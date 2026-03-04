# Quick Start Guide - North Thailand News Monitor

## 🚀 วิธีรันระบบอย่างง่าย (3 ขั้นตอน)

### ขั้นตอนที่ 1: ติดตั้ง (ทำครั้งแรกครั้งเดียว)
ดับเบิลคลิกไฟล์ **`setup.bat`**
- จะติดตั้ง Python dependencies อัตโนมัติ
- สร้าง shortcut บน Desktop

### ขั้นตอนที่ 2: รันระบบ
ดับเบิลคลิกไฟล์ **`run.bat`** หรือ **`start-server.bat`**

หรือใช้ไฟล์ PowerShell: `Run.ps1`

### ขั้นตอนที่ 3: เปิดเบราว์เซอร์
ไปที่: http://localhost:8000/static/index.html

---

## 📁 ไฟล์ที่ใช้รันระบบ

| ไฟล์ | ใช้ทำอะไร |
|------|-----------|
| `run.bat` | รันระบบหลัก (แนะนำ) |
| `start-server.bat` | รันระบบแบบสั้น |
| `Run.ps1` | รันด้วย PowerShell |
| `setup.bat` | ติดตั้งครั้งแรก |

---

## ⚠️ ข้อควรระวัง

1. **อย่าปิดหน้าต่างดำ (Command Prompt)** ขณะที่ระบบกำลังรัน
2. ถ้าต้องการหยุดระบบ ให้กด **Ctrl+C** แล้วกด Y
3. รอครั้งแรกอาจต้องรอติดตั้ง dependencies 5-10 นาที

---

## 🔧 แก้ไขปัญหา

### ปัญหา: "Python not found"
**แก้ไข:** ติดตั้ง Python จาก https://python.org/downloads

### ปัญหา: "Port 8000 already in use"
**แก้ไข:** ปิดโปรแกรมที่ใช้ port 8000 หรือแก้ไขไฟล์ `backend/app/config.py`

### ปัญหา: เปิดหน้าเว็บไม่ได้
**แก้ไข:** รอสักครู่ให้ server start เสร็จก่อน (ดูว่ามีข้อความ "Server is starting" หรือยัง)

---

## 🌐 URLs ที่ใช้งานได้

- **Dashboard**: http://localhost:8000/static/index.html
- **API Documentation**: http://localhost:8000/docs
- **API Endpoint**: http://localhost:8000/api/v1

---

## 📞 ติดต่อสอบถาม

หากมีปัญหา กรุณาตรวจสอบ:
1. Python ติดตั้งถูกต้องหรือไม่
2. Port 8000 ว่างหรือไม่
3. Firewall ไม่บล็อกการเชื่อมต่อ
