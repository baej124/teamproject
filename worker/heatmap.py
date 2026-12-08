# =============================================================
# [팀장 · 공통] worker/heatmap.py  →  Grad-CAM Heatmap (모델이 X-ray 의 어디를 보고 판단했는지 색칠)
#  - make_heatmap(이미지 경로) → 원본 X-ray 위에 색을 겹친 그림 (PIL 이미지)
#  - 팀원4 가 구역을 채우기 전에는 None 을 돌려줘요 → API 는 heatmap_url 을 null 로 응답 (요구사항상 선택사항)
# =============================================================
import copy
from pathlib import Path

import torch
from PIL import Image, ImageOps
from torchvision.transforms.functional import to_pil_image

from worker.model import PNEUMONIA_INDEX, TRANSFORM, get_predictor


def make_heatmap(image_path: str | Path) -> Image.Image | None:
    # ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲
    return None
