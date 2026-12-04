
# [팀원3] ai_analysis_results
from app.models.ai_analysis_result import AiAnalysisResult  # noqa: F401
# 모든 모델을 여기서 import 해야 Alembic 이 테이블을 찾아요.
# ★ 팀원 규칙: 자기 줄의 맨 앞 '# ' 두 글자만 지우세요.
# ★ 모델 파일의 Base 는 from app.core.db.databases import Base 로 가져와요.

# [팀원1 · 팀장] users
# from app.models.user import User  # noqa: F401

# [팀원2] patients
from app.models.patient import Patient  # noqa: F401

# [팀원3] ai_analysis_results
from app.models.ai_analysis_result import AiAnalysisResult  # noqa: F401

# [팀원4] xray_images
from app.models.xray_image import XrayImage  # noqa: F401

# [팀원5] medical_records
from app.models.medical_record import MedicalRecord  # noqa: F401
