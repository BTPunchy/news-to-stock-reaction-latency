# วิธีรันโปรเจกต์ stock-latency-predictor

## เช็คก่อนรัน

ตรวจสอบว่าแต่ละ service มีไฟล์ครบตามนี้:

```
frontend/            → package.json, Dockerfile
backend/              → requirements.txt, Dockerfile, app/main.py
sentiment-service/    → requirements.txt, Dockerfile, app/main.py
ai-service/           → requirements.txt, Dockerfile, app/main.py
.env                  → อยู่ที่ root (ระดับเดียวกับ docker-compose.yml)
```

ถ้า service ไหนยังไม่มี `requirements.txt` ให้สร้างก่อน:

```bash
cd <service-folder>
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install fastapi uvicorn ...   # ติดตั้ง package ที่ใช้
pip freeze > requirements.txt
cd ..
```

## รันทั้งโปรเจกต์ (แนะนำ)

จาก root ของโปรเจกต์:

```bash
docker-compose up --build
```

- `--build` บังคับ build image ใหม่ (สำคัญตอนแก้ code หรือ requirements.txt)
- ถ้าเคย build แล้วไม่มีการเปลี่ยนแปลง ใช้แค่ `docker-compose up` ได้ (เร็วกว่า)

รันแบบ background (ไม่ค้าง terminal):

```bash
docker-compose up -d --build
```

## URL หลังรันสำเร็จ

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 (หรือ 5173 ถ้าใช้ Vite dev) |
| Backend API | http://localhost:8000 |
| Backend API Docs | http://localhost:8000/docs |
| Sentiment Service | http://localhost:8001 |
| Sentiment API Docs | http://localhost:8001/docs |
| AI Service | http://localhost:8002 |
| AI API Docs | http://localhost:8002/docs |
| PostgreSQL | localhost:5432 |

## คำสั่งที่ใช้บ่อย

```bash
# ดู log ทุก service
docker-compose logs -f

# ดู log service เดียว
docker-compose logs -f ai-service

# build ใหม่เฉพาะ service เดียว (ไม่ใช้ cache)
docker-compose build ai-service --no-cache

# หยุดทุก service
docker-compose down

# หยุดและลบ volume ด้วย (เช่น ล้างข้อมูลใน PostgreSQL)
docker-compose down -v

# เข้าไปดูข้างใน container
docker-compose exec backend bash
```

## รันแยกทีละ Service แบบ Dev (ไม่ผ่าน Docker)

ใช้เมื่อต้องการ hot-reload เร็วๆ หรือ debug เฉพาะ service เดียว

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Backend / Sentiment Service / AI Service (ทำแบบเดียวกันทั้ง 3):**
```bash
cd backend   # หรือ sentiment-service, ai-service
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000   # เปลี่ยน port ตาม service (8000/8001/8002)
```

> หมายเหตุ: ถ้ารันแบบนี้ ต้องแก้ URL ใน `.env` จากชื่อ service (เช่น `sentiment-service`) เป็น `localhost` เพราะไม่ได้อยู่ใน Docker network เดียวกัน

## แก้ปัญหาที่พบบ่อย

| ปัญหา | วิธีแก้ |
|-------|---------|
| `requirements.txt not found` | เช็คว่าไฟล์อยู่ใน folder ของ service นั้นจริง และ `build context` ใน `docker-compose.yml` ชี้ถูกที่ |
| `pip install` fail เพราะ version ไม่ตรงกับ Python | เช็คว่า Python version ใน Dockerfile ตรงกับตอน `pip freeze` (เช่นใช้ 3.12 ตอน freeze ต้องใช้ `python:3.12-slim`) |
| Port ชนกัน | เช็คว่า port 3000/5173, 8000-8002, 5432 ไม่ถูกใช้อยู่ก่อน (`docker ps` เพื่อดู container ที่รันอยู่) |
| Service เรียกกันไม่ได้ | ใน `.env` ต้องใช้ชื่อ service (เช่น `http://sentiment-service:8001`) ไม่ใช่ `localhost` เมื่อรันผ่าน docker-compose |
| แก้ code แล้วไม่เปลี่ยน | ต้อง `docker-compose up --build` ใหม่ (ไม่ใช่แค่ `up` เฉยๆ) หรือลบ cache ด้วย `--no-cache` ตอน build |
