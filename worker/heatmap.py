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
    # 모델 복사본에 hook 을 걸어요 (동시에 들어온 예측 요청과 섞이지 않게. 작은 모델이라 복사가 빨라요)
    model = copy.deepcopy(get_predictor().model)
    target_layer = model.conv[3]                  # 두 번째 합성곱 층 (가장 깊은 특징)
    saved = {}

    def save_activation(_module, _inputs, output):
        saved["activation"] = output              # (1, 32, 64, 64) 층이 본 특징

    def save_gradient(_module, _grad_inputs, grad_outputs):
        saved["gradient"] = grad_outputs[0]       # 폐렴 점수가 각 특징에 얼마나 민감한지

    with Image.open(image_path) as image:
        original = image.convert("L")

    target_layer.register_forward_hook(save_activation)          # 앞으로 계산할 때 특징 저장
    target_layer.register_full_backward_hook(save_gradient)      # 거꾸로 계산할 때 기울기 저장
    x = TRANSFORM(original).unsqueeze(0)
    scores = model(x)
    scores[0, PNEUMONIA_INDEX].backward()                        # 폐렴 점수 기준으로 거꾸로 계산

    activation = saved["activation"][0].detach()              # (32, 64, 64)
    gradient = saved["gradient"][0].detach()                  # (32, 64, 64)
    weights = gradient.mean(dim=(1, 2))                       # 특징마다 중요도 하나 (32,)
    cam = torch.relu((weights[:, None, None] * activation).sum(dim=0))   # (64, 64) 중요한 곳일수록 큰 값
    if cam.max() > 0:
        cam = cam / cam.max()                                 # 0 ~ 1 로 맞추기

    cam_image = to_pil_image(cam.unsqueeze(0)).resize(original.size, Image.BILINEAR)   # 원본 크기로 키우기
    colored = ImageOps.colorize(cam_image, black="blue", mid="yellow", white="red")      # 파랑(낮음) → 빨강(높음)
    return Image.blend(original.convert("RGB"), colored, alpha=0.4)                     # 원본 위에 40% 겹치기
    # ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲
    return None
