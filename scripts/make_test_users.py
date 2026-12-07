# =============================================================
# [팀장 · 공통] scripts/make_test_users.py  (6일차: 계정 2개 추가)
#  Swagger 테스트용 계정을 내 컴퓨터 DB(ai_health.db)에 만들어요. 비밀번호는 모두 test1234!
#   - admin@test.com       어드민   (개발팀)
#   - staff@test.com       스태프   (의료진)   → 환자·진료기록 등록 가능
#   - researcher@test.com  스태프   (연구진)   → 조회·수정·삭제만, 등록은 403
#   - pending@test.com     대기자   (의료진)   → 환자 API 모두 403
#  이미 있으면 건너뛰어요. 실행: 프로젝트 맨 위 폴더에서  python scripts/make_test_users.py
# =============================================================
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.core.security import hash_password  # noqa: E402

DB_PATH = "ai_health.db"
USERS = [
    # email, name, phone_number, gender, department, role
    ("admin@test.com", "관리자", "010-0000-0001", "M", "DEV", "ADMIN"),
    ("staff@test.com", "스태프", "010-0000-0002", "F", "MEDICAL", "STAFF"),
    ("researcher@test.com", "연구원", "010-0000-0003", "M", "RESEARCH", "STAFF"),
    ("pending@test.com", "대기자", "010-0000-0004", "F", "MEDICAL", "PENDING"),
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
    print(f"만들었음: {email} / test1234! ({role}, {dept})")
conn.commit()
conn.close()
