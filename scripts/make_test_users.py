# =============================================================
# [팀장 · 공통] scripts/make_test_users.py
#  Swagger 테스트용 계정 2개를 내 컴퓨터 DB(ai_health.db)에 만들어요.
#   - admin@test.com / test1234!  (권한 ADMIN)
#   - staff@test.com / test1234!  (권한 STAFF)
#  이미 있으면 건너뛰어요. 실행: 프로젝트 맨 위 폴더에서  python scripts/make_test_users.py
#  ※ 내 컴퓨터 테스트 전용이에요. 실제 서비스 DB 에는 쓰지 마세요.
# =============================================================
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # app 폴더를 찾을 수 있게
from app.core.security import hash_password  # noqa: E402

DB_PATH = "ai_health.db"
USERS = [
    # email, name, phone_number, gender, department, role
    ("admin@test.com", "관리자", "010-0000-0001", "M", "DEV", "ADMIN"),
    ("staff@test.com", "스태프", "010-0000-0002", "F", "MEDICAL", "STAFF"),
]

conn = sqlite3.connect(DB_PATH)
for email, name, phone, gender, dept, role in USERS:
    if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        print(f"이미 있음: {email}")
        continue
    conn.execute(
        "INSERT INTO users (email, hashed_password, name, phone_number, gender, department, role, is_active) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
        (email, hash_password("test1234!"), name, phone, gender, dept, role),
    )
    print(f"만들었음: {email} / test1234! ({role})")
conn.commit()
conn.close()
