# =============================================================
# [팀장 · 공통] scripts/make_test_data.py
#  테스트용 환자 1명 + 진료기록 2개 + X-ray 이미지를 내 DB 에 만들어요.
#  진료기록 등록 API(팀원5)가 아직 병합되지 않아도 조회 API(팀원4)를 테스트할 수 있게 해 줘요.
#  실행: 프로젝트 맨 위 폴더에서  python scripts/make_test_data.py  (여러 번 실행해도 안전)
# =============================================================
import sqlite3
import struct
import zlib
from datetime import datetime
from pathlib import Path

DB_PATH = "ai_health.db"
IMAGE_DIR = Path("uploads") / "xray"
IMAGE_NAME = "test_sample.png"
IMAGE_URL = f"/uploads/xray/{IMAGE_NAME}"
LONG_SYMPTOMS = "3일 전부터 38도 이상의 발열과 기침, 누런 가래가 있음. " * 4 + "흉부 청진 시 우하엽 수포음 확인."


def make_png(path: Path, size: int = 256) -> None:
    """회색 그라데이션 테스트 이미지 만들기 (진짜 X-ray 아님)"""
    rows = b"".join(b"\x00" + bytes(int(255 * (1 - abs(x - size / 2) / (size / 2)) * y / size) for x in range(size)) for y in range(size))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    path.write_bytes(png)


IMAGE_DIR.mkdir(parents=True, exist_ok=True)
if not (IMAGE_DIR / IMAGE_NAME).exists():
    make_png(IMAGE_DIR / IMAGE_NAME)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
row = conn.execute("SELECT id FROM patients WHERE phone = ?", ("01099998888",)).fetchone()
if row:
    patient_id = row[0]
    print(f"이미 있음: 테스트 환자 id={patient_id}")
else:
    patient_id = conn.execute(
        "INSERT INTO patients (name, age, gender, phone) VALUES (?, ?, ?, ?)", ("김테스트", 45, "M", "01099998888")
    ).lastrowid
    print(f"만들었음: 테스트 환자 김테스트 id={patient_id}")

now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for chart, symptoms in [("TEST-0001", LONG_SYMPTOMS), ("TEST-0002", "기침, 미열")]:
    found = conn.execute("SELECT id FROM medical_records WHERE chart_number = ?", (chart,)).fetchone()
    if found:
        print(f"이미 있음: 진료기록 {chart} id={found[0]}")
        continue
    record_id = conn.execute(
        "INSERT INTO medical_records (patient_id, chart_number, symptoms) VALUES (?, ?, ?)", (patient_id, chart, symptoms)
    ).lastrowid
    conn.execute(
        "INSERT INTO xray_images (record_id, uploader_id, image_url, shooting_datetime) VALUES (?, NULL, ?, ?)",
        (record_id, IMAGE_URL, now),
    )
    print(f"만들었음: 진료기록 {chart} id={record_id} (이미지 {IMAGE_URL})")
conn.commit()
conn.close()
