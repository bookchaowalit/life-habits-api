# 06 — C4 Container

นิสัย กิจวัตร และบันทึกรายวัน มีฐานข้อมูลของตัวเอง ใช้โค้ดของ repo นี้เอง (`src/solo_habits/`) ไม่ได้ใช้แพ็กเกจ `platform-cellkit` ขั้นตอนธุรกิจอยู่ใน [01](01-business-process.md)

อ่านจาก commit `bb15b82188` เมื่อ 2026-12-31

```mermaid
flowchart TB
  CALLER["ผู้เรียก: เว็บ, MCP, งานอัตโนมัติ (ถือ token ของตัวเอง)"]
  subgraph RW["Railway project life-habits-api (Docker image เดียว)"]
    API["habits-api: FastAPI, /health, หลับเมื่อไม่มีคนใช้"]
    PUB["habits-publisher: cron 5 * * * * UTC"]
    AG["habits-autogrant: cron 15 17 * * 6 UTC (อาทิตย์ 00:15 เวลาไทย)"]
  end
  MCP["habits-mcp: stdio ในเครื่องของเจ้าของ"]
  DBT["habits-db: migrate, provision ในเครื่องของเจ้าของ"]
  DB[("Neon Postgres schema habits, RLS ต่อ workspace")]
  EP["empire-platform: สิทธิ์ การบันทึกการทำงาน audit, graph"]
  CALLER -->|HTTPS, Bearer JWT| API
  MCP -->|HTTPS, token ของผู้เรียก| API
  API -->|role habits_api| DB
  API -->|ถามสิทธิ์และบันทึกการเขียน| EP
  API -->|graph events ทันทีหลังเขียน เมื่อมี publisher token| EP
  PUB -->|role habits_publisher| DB
  PUB -->|graph events ที่ค้าง| EP
  DBT -->|role habits_migrator| DB
  AG -->|PUT วันที่ยังไม่สำเร็จ ผ่าน API| API
```

## ส่วนประกอบ

| ส่วน | รันที่ไหน | ทำอะไร |
|---|---|---|
| `habits-api` | Railway | API ตรวจ JWT เอง แล้วถามสิทธิ์ที่ empire-platform |
| `habits-publisher` | Railway cron ทุกชั่วโมง นาทีที่ 5 | ส่ง event ใน outbox ที่ค้าง เฉพาะ workspace ของ publisher token แถวที่เพิ่งพลาดต้องรอไม่เกิน 600 วินาทีก่อนลองได้อีก |
| `habits-autogrant` | Railway cron สัปดาห์ละครั้ง | สำหรับนิสัยที่ยังใช้งาน เติมว่าสำเร็จให้ทุกวันตามตารางใน 14 วันที่ผ่านมาที่ยังไม่มีบันทึกว่าสำเร็จ รวมวันที่บันทึกไว้ว่าไม่สำเร็จด้วย ผ่าน API ไม่เขียนฐานข้อมูลตรง |
| `habits-mcp` | เครื่องที่เปิด MCP | เรียก API ด้วย token ของผู้เรียก ไม่แตะฐานข้อมูล |
| `habits-db` | เครื่องของเจ้าของ | สร้างฐานข้อมูลและรัน migration ไม่ได้รันเองตอนปล่อย |

## ข้อมูล

- `habits.habits`, `habits.habit_logs` นิสัยและบันทึกรายวัน
- `habits.routines`, `habits.routine_logs` กิจวัตรและบันทึกรายวัน
- `habits.create_keys` กันสร้างซ้ำ
- `habits.outbox` event ที่รอส่ง

## เมื่อบางส่วนล่ม

| ล่ม | ผล |
|---|---|
| empire-platform | อ่านและเขียนไม่ได้ (503) ตั้งใจให้เป็นแบบนี้ เพราะไม่รู้สิทธิ์ก็ไม่ให้ผ่าน |
| ฐานข้อมูล Neon | อ่านและเขียนไม่ได้ แต่ `/health` ยังตอบปกติ เพราะบอกแค่ว่าโปรแกรมเปิดอยู่ |
| ปลายทาง graph | การเขียนสำเร็จตามปกติ event ค้างใน outbox แล้วส่งใหม่ตามรอบ cron ทุกชั่วโมง หรือหลังการเขียนครั้งถัดไป เฉพาะ workspace ของ publisher token |
| `habits-autogrant` ไม่รัน | ไม่เสียข้อมูล รอบถัดไปมองย้อนหลัง 14 วัน จึงเก็บตกได้ถ้าขาดไปหนึ่งรอบ |

## ปล่อยและย้อนกลับ

รวมเข้า `main` แล้ว Railway ปล่อยเองหลัง CI ผ่าน ย้อนกลับด้วยการ redeploy รุ่นก่อนใน Railway migration เพิ่มไฟล์ใหม่ต่อท้ายเท่านั้น

Sources: `.railway/railway.ts`, `pyproject.toml`, `migrations/`, `src/solo_habits/app.py`, `platform.py`, `publisher.py`, `db.py`, `mcp_server.py`
