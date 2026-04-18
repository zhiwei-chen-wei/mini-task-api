# Mini Task Management API

ระบบ REST API จัดการ Task พัฒนาด้วย Python Flask พร้อม JWT Authentication

## ภาพรวมระบบ

API ให้บริการ CRUD สำหรับ Task โดยมีระบบยืนยันตัวตนด้วย JWT และสามารถเชื่อมต่อ API ภายนอกได้

## วิธีติดตั้งและรัน

```bash
# 1. ติดตั้ง dependencies
pip install -r requirements.txt

# 2. รันโปรเจค
python app.py

# หรือใช้ gunicorn (production)
gunicorn app:app
```

ระบบจะรันที่ `http://localhost:5000`

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /login | ไม่ต้องการ | เข้าสู่ระบบและรับ JWT Token |
| GET | /tasks | Bearer Token | ดูรายการ Task ทั้งหมด |
| POST | /tasks | Bearer Token | สร้าง Task ใหม่ |
| GET | /external-tasks | Bearer Token | ดู Task ของตนเองรวมกับ API ภายนอก |

## ตัวอย่าง Request / Response

### POST /login

**Request:**
```json
{
  "username": "student",
  "password": "1234"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### GET /tasks

**Request Header:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "tasks": [
    {"id": 1, "title": "Do homework", "status": "pending"},
    {"id": 2, "title": "Read Flask docs", "status": "done"}
  ]
}
```

---

### POST /tasks

**Request Header:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Finish assignment",
  "status": "pending"
}
```

**Response (201):**
```json
{
  "message": "Task created",
  "task": {"id": 3, "title": "Finish assignment", "status": "pending"}
}
```

---

### GET /external-tasks

**Response:**
```json
{
  "my_tasks": [...],
  "external_tasks": [...]
}
```

## ตัวอย่าง Error Response

```json
{
  "error": {
    "code": 400,
    "message": "Title is required"
  }
}
```

| Code | ความหมาย |
|------|-----------|
| 400 | ข้อมูลไม่ครบ / ผิดรูปแบบ |
| 401 | ไม่มี Token หรือ Token ไม่ถูกต้อง |
| 415 | Content-Type ไม่ใช่ application/json |
| 502 | เรียก External API ไม่สำเร็จ |

## วิธีใช้งาน JWT Token

1. เรียก `POST /login` เพื่อรับ token
2. นำ token ใส่ใน Header ทุก request ที่ต้องการ auth:
   ```
   Authorization: Bearer <token_ที่ได้>
   ```
3. Token มีอายุ 1 ชั่วโมง

## URL ของระบบที่ Deploy แล้ว

```
https://your-group-api.onrender.com
```

> แก้ไข URL นี้หลังจาก Deploy จริง
