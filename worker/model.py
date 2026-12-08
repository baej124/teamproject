# =============================================================
# worker/model.py  →  AI 폐렴 예측 모델
#  - SimpleCNN: 노션 샘플 모델의 설계도 (model.pth 를 열어 확인한 구조와 같음)
#  - get_predictor(): 모델을 처음 한 번만 메모리에 올리고, 그다음부터는 재사용 (3초 이내 응답, NFR-PRED-002)
#  - predict(image_path): X-ray 이미지 → 폐렴 여부, Confidence, 사용한 모델 이름
# =============================================================
from functools import lru_cache
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_FILE = MODEL_DIR / "model_state_dict.pth"     # 구조 제외, 학습된 값만 있는 파일 (안전하게 열림)
MODEL_VERSION = "SimpleCNN-sample-v1"                # 모델 이름 (다른 모델로 바꾸면 이 이름도 바꾸기)
IMAGE_SIZE = 128                                    # 학습 때 입력 크기 (32768 = 32채널 x 32 x 32 에서 계산)
PNEUMONIA_INDEX = 1                                 # 출력 순서: 0 = 정상(NORMAL), 1 = 폐렴(PNEUMONIA)
PNEUMONIA_THRESHOLD = 0.5                           # 폐렴 확률이 이 값 이상이면 폐렴. 낮추면 Recall 이 올라가요
# DB(ai_analysis_results.ai_model)에 저장할 이름. 기준값을 바꾸면 이름도 바뀌어서, 예전 결과를 재사용하지 않고 새로 예측해요
MODEL_NAME = f"{MODEL_VERSION}@{PNEUMONIA_THRESHOLD}"


class SimpleCNN(nn.Module):
    """흑백 128x128 X-ray → [정상 점수, 폐렴 점수]"""

    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),    # conv.0  흑백 1채널 → 특징 16개
            nn.ReLU(),                                     # conv.1
            nn.MaxPool2d(2),                               # conv.2  128 → 64
            nn.Conv2d(16, 32, kernel_size=3, padding=1),   # conv.3  16 → 32
            nn.ReLU(),                                     # conv.4
            nn.MaxPool2d(2),                               # conv.5  64 → 32
        )
        self.fc = nn.Sequential(
            nn.Flatten(),                                  # fc.0  32 x 32 x 32 = 32768
            nn.Linear(32 * 32 * 32, 2),                    # fc.1  → 정상, 폐렴
        )

    def forward(self, x):
        return self.fc(self.conv(x))


# 학습 때와 같은 모양으로 이미지 바꾸기: 흑백 → 128x128 → 0~1 숫자 텐서
TRANSFORM = transforms.Compose([
    transforms.Grayscale(num_output_channels=1),
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
])


class PneumoniaPredictor:
    def __init__(self, model_file: Path = MODEL_FILE):
        self.model = SimpleCNN()
        state_dict = torch.load(model_file, map_location="cpu", weights_only=True)
        self.model.load_state_dict(state_dict)
        self.model.eval()                                  # 예측 모드 (학습 X)

    @torch.inference_mode()                                # 예측만 하니 기울기 계산 끄기 (빠르고 메모리 절약)
    def predict(self, image_path: str | Path) -> dict:
        with Image.open(image_path) as image:
            x = TRANSFORM(image.convert("L")).unsqueeze(0)    # (1, 1, 128, 128)
        probabilities = torch.softmax(self.model(x), dim=1)[0]
        pneumonia_probability = float(probabilities[PNEUMONIA_INDEX])
        is_pneumonia = pneumonia_probability >= PNEUMONIA_THRESHOLD
        confidence = pneumonia_probability if is_pneumonia else 1 - pneumonia_probability
        return {
            "is_pneumonia": is_pneumonia,                      # 폐렴 여부 (True / False)
            "confidence": round(confidence, 4),                # 예측한 쪽에 대한 확신 (0 ~ 1)
            "pneumonia_probability": round(pneumonia_probability, 4),
            "ai_model": MODEL_NAME,
        }


@lru_cache(maxsize=1)
def get_predictor() -> PneumoniaPredictor:
    """처음 부를 때만 모델을 불러오고, 그다음부터는 메모리에 있는 모델을 그대로 돌려줌"""
    return PneumoniaPredictor()
