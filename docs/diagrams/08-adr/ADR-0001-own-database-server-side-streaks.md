# ADR-0001 — นิสัยแยกเป็นบริการเดี่ยว และคำนวณสถิติต่อเนื่องที่เซิร์ฟเวอร์

- Status: accepted (บันทึกย้อนหลัง 2026-12-31 จากโค้ดที่ใช้อยู่)
- Date of decision: 2026-10-10 (commit แรก `042bb6c`)

## Context

หลายหน้าจอและงานตั้งเวลาเขียนบันทึกชุดเดียวกัน ถ้าแต่ละที่นับวันต่อเนื่องเอง ตัวเลขจะไม่ตรงกัน

## Decision

- คำนวณ `current_streak` และ `best_streak` ใหม่ใน API ทุกครั้งที่บันทึกเปลี่ยน ตามเขตเวลา `HABITS_TIMEZONE`
- งานเติมบันทึกรายสัปดาห์เรียก API เหมือนผู้ใช้อื่น จึงได้ตรวจสิทธิ์และ audit ชุดเดียวกัน
- ส่ง token ของผู้เรียกไปถาม empire-platform ทุกครั้ง ถามไม่ได้ถือว่าไม่อนุญาต

## Consequences

- empire-platform ล่มแล้วบริการนี้ใช้ไม่ได้ แม้ฐานข้อมูลของตัวเองยังดี
- `best_streak` ไม่เคยลดลง แม้ลบบันทึกเก่า
- โค้ดพื้นฐานเป็นของ repo นี้เอง การแก้ใน `platform-cellkit` จึงไม่มาถึงเองที่นี่

## Alternatives considered

[ต้องยืนยัน] ไม่พบบันทึกทางเลือกอื่นใน repo นี้

## Evidence

`.railway/railway.ts`, `pyproject.toml`, `migrations/`, `src/solo_habits/app.py`, `platform.py`, `publisher.py`, `db.py`, `mcp_server.py`
