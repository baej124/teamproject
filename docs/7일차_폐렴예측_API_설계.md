# 7일차 AI 폐렴 예측 API 설계

> 7일차 AI 폐렴 예측 사용자 요구사항 정의서를 바탕으로 설계했습니다. 각 구역은 담당 팀원이 작성했습니다.

## 0. 공통 규칙

| 항목 | 내용 |
| --- | --- |
| Base URL | `http://127.0.0.1:8000` |
| 인증 | `Authorization: Bearer <access 토큰>` |
| 권한 | 승인된 사용자(의료진·개발팀·연구진, 스태프·어드민). 대기자 403 |
| 성능 | 모든 API 3초 이내 응답 (NFR-PRED-002) |
| 오류 형식 | `{"detail": "오류 메시지"}` |

## API 목록

| # | 요구사항 ID | 기능 | Method | Endpoint | 담당 |
| --- | --- | --- | --- | --- | --- |
| 1 | REQ-PRED-001 | AI 폐렴 예측 (저장된 결과 재사용) | `POST` | `/api/v1/medical-records/{record_id}/predictions` | 팀원3 |
| 2 | REQ-PRED-002 | AI 예측 결과 목록 조회 | `GET` | `/api/v1/medical-records/{record_id}/predictions` | 팀원2 |

| 담당 | 맡은 부분 |
| --- | --- |
| 팀원1 · 팀장 | 모델 연결(`worker/model.py`), 공통 코드, 이 문서 뼈대 |
| 팀원2 | 예측 결과 목록 API |
| 팀원3 | 예측 API |
| 팀원4 | Heatmap (Grad-CAM) |
| 팀원5 | 모델 평가 (Recall, Accuracy) |

---

<!-- ▼▼▼ [팀원1 · 팀장] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 1. 공통: 사용한 모델과 예측 흐름 (팀원1 · 팀장)

### 모델 정보

| 항목 | 내용 |
| --- | --- |
| 모델 | 노션 제공 샘플 `SimpleCNN` (합성곱 2층 + 출력층) |
| 파일 | `worker/models/model_state_dict.pth` (학습된 값만, `weights_only=True` 로 안전하게 불러옴) |
| 설계도 | `worker/model.py` 의 `SimpleCNN` 클래스 (샘플 `model.pth` 의 층 구성을 확인해 다시 작성) |
| 입력 | 흑백 1채널, 128 × 128, 픽셀 0~1 (`ToTensor`) |
| 출력 | 2개 점수 → softmax → 0 = 정상(NORMAL), 1 = 폐렴(PNEUMONIA) |
| 폐렴 판정 기준값 | 폐렴 확률 ≥ `0.5` (`PNEUMONIA_THRESHOLD`) |
| 모델 이름 (`ai_model`) | `SimpleCNN-sample-v1@0.5` (모델 버전@기준값). 기준값이나 모델을 바꾸면 이름이 바뀌어 새로 예측 |

### 예측 흐름

1. 진료기록 상세 화면에서 **AI 예측 결과보기** → `POST /api/v1/medical-records/{record_id}/predictions`
2. 같은 진료기록 + 같은 모델 이름으로 저장된 결과가 있으면 **AI 추론 없이** 그 결과를 응답 (`200`, `cached: true`)
3. 없으면 6일차 진료기록 등록 때 저장한 X-ray(`uploads/xray/...`)를 모델에 넣어 예측
4. Heatmap(Grad-CAM) 이미지를 `uploads/heatmap/` 에 저장
5. 결과를 `ai_analysis_results` 테이블에 저장하고 응답 (`201`, `cached: false`)

### 성능 (NFR-PRED-002: 3초 이내)

- 서버가 켜질 때 `get_predictor()` 로 모델을 **한 번만** 메모리에 올려 두고 재사용
- 모델 계산은 `run_in_threadpool` 로 별도 스레드에서 실행 (다른 요청을 막지 않음)
- 저장된 결과 재사용 시 DB 조회만 하므로 매우 빠름

### 저장 위치

| 데이터 | 위치 |
| --- | --- |
| 예측 결과 | `ai_analysis_results` (record_id, is_pneumonia, confidence, heatmap_url, ai_model, created_at) |
| Heatmap 이미지 | `uploads/heatmap/랜덤이름.png` (주소 `/uploads/heatmap/...`) |

<!-- ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원2] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 2. AI 예측 결과 목록 조회 (팀원2)

### 2. AI 폐렴 예측 결과 목록 조회 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | AI 폐렴 예측 결과 목록 조회 API |
| 요구사항 ID | REQ-PRED-002 |
| 설명 | 진료기록 상세 페이지의 AI 예측 결과 섹션에서 그 진료기록의 예측 결과를 목록으로 조회한다. |
| 엔드포인트(Endpoint) | `/api/v1/medical-records/{record_id}/predictions` |
| 메서드(Method) | `GET` |
| 인증 필요 여부 | Y (의료진·개발팀·연구진, 대기자 제외) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | `Bearer {access_token}` | 로그인 시 받은 access 토큰 |

**경로 파라미터**

| 이름 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| record_id | integer | Y | 진료기록 ID |

**본문 필드**

요청 본문을 사용하지 않음

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 200 OK**

```json
[
  {
    "id": 5,
    "record_id": 3,
    "is_pneumonia": true,
    "confidence": 0.93,
    "heatmap_url": "/uploads/heatmap/7c1e9a2b4d.png",
    "ai_model": "SimpleCNN-sample-v1@0.5",
    "created_at": "2026-12-08T16:00:00"
  }
]
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 예측 결과 고유 ID |
| record_id | integer | 진료기록 ID |
| is_pneumonia | boolean | 폐렴 여부 |
| confidence | number | 예측한 쪽에 대한 확신 (0~1, 소수 둘째 자리) |
| heatmap_url | string \| null | Heatmap 이미지 주소 (없으면 null) |
| ai_model | string | 사용한 모델 (이름@폐렴 판정 기준값) |
| created_at | string (datetime) | 예측 수행 일시 |

**실패**

- 401 Unauthorized: 토큰 없음·만료

```json
{
  "detail": "로그인이 필요합니다."
}
```

- 403 Forbidden: 대기자(PENDING)

```json
{
  "detail": "승인된 사용자만 접근할 수 있습니다. 관리자에게 권한 승인을 요청해 주세요."
}
```

- 404 Not Found: 없는 record_id

```json
{
  "detail": "진료기록을 찾을 수 없습니다."
}
```

#### 4) 비고

- 최근 예측 순 정렬
- 예측 결과가 없으면 `200` + `[]`
- X-ray 사진은 진료기록 상세 조회(`GET /api/v1/medical-records/{record_id}`)의 `xray_images` 로 함께 표시
<!-- ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원3] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 3. AI 폐렴 예측 (팀원3)

### 3. AI 폐렴 예측 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | AI 폐렴 예측 API |
| 요구사항 ID | REQ-PRED-001 |
| 설명 | 진료기록에 저장된 X-ray 이미지로 AI 폐렴 예측을 수행하고 결과를 응답한다. 같은 모델로 저장된 결과가 있으면 재사용한다. |
| 엔드포인트(Endpoint) | `/api/v1/medical-records/{record_id}/predictions` |
| 메서드(Method) | `POST` |
| 인증 필요 여부 | Y (의료진·개발팀·연구진, 대기자 제외) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | `Bearer {access_token}` | 로그인 시 받은 access 토큰 |

**경로 파라미터**

| 이름 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| record_id | integer | Y | 진료기록 ID |

**본문 필드**

요청 본문을 사용하지 않음

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 201 Created (새로 예측) / 200 OK (저장된 결과 재사용)**

```json
{
  "id": 5,
  "record_id": 3,
  "is_pneumonia": true,
  "confidence": 0.93,
  "heatmap_url": "/uploads/heatmap/7c1e9a2b4d.png",
  "ai_model": "SimpleCNN-sample-v1@0.5",
  "created_at": "2026-12-08T16:00:00",
  "cached": false
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 예측 결과 고유 ID |
| record_id | integer | 진료기록 ID |
| is_pneumonia | boolean | 폐렴 여부 |
| confidence | number | 예측한 쪽에 대한 확신 (0~1, 소수 둘째 자리) |
| heatmap_url | string \| null | Heatmap 이미지 주소 (없으면 null) |
| ai_model | string | 사용한 모델 (이름@폐렴 판정 기준값) |
| created_at | string (datetime) | 예측 수행 일시 |
| cached | boolean | `true` = 저장된 결과 재사용(AI 추론 안 함), `false` = 새로 예측 |

**실패**

- 401 Unauthorized: 토큰 없음·만료

```json
{
  "detail": "로그인이 필요합니다."
}
```

- 403 Forbidden: 대기자(PENDING)

```json
{
  "detail": "승인된 사용자만 접근할 수 있습니다. 관리자에게 권한 승인을 요청해 주세요."
}
```

- 404 Not Found: 없는 record_id

```json
{
  "detail": "진료기록을 찾을 수 없습니다."
}
```

- 404 Not Found: 진료기록에 X-ray 가 없거나 파일이 사라진 경우 ("X-ray 이미지 파일을 찾을 수 없습니다.")

```json
{
  "detail": "이 진료기록에는 X-ray 이미지가 없습니다."
}
```

#### 4) 비고

- 요청 본문 없음: 진료기록 저장 시 업로드한 X-ray 를 사용
- 재사용 기준: `record_id` + `ai_model` 이 같은 결과
- POST 인 이유: 결과를 새로 만들어 저장할 수 있는 요청이라서


<!-- ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원4] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

## 4. Heatmap (Grad-CAM) (팀원4)

### 무엇인가

모델이 X-ray 의 **어느 부분을 보고 폐렴이라고 판단했는지** 색으로 표시한 이미지예요. 요구사항(REQ-PRED-001)의 Hitmap Image URL (선택사항)에 해당해요.

| 항목 | 내용 |
| --- | --- |
| 방법 | Grad-CAM: 마지막 합성곱 층(`conv.3`)의 특징 × 폐렴 점수에 대한 기울기 평균 → 중요한 위치일수록 큰 값 |
| 코드 | `worker/heatmap.py` 의 `make_heatmap(이미지 경로)` → PIL 이미지 |
| 색 | 파랑(낮음) → 노랑 → 빨강(높음), 원본 X-ray 위에 40% 겹침 |
| 크기 | 원본 X-ray 와 같은 크기 |
| 저장 | `uploads/heatmap/랜덤이름.png`, API 응답의 `heatmap_url` 로 접근 |
| 없을 때 | `heatmap_url: null` (DB 에는 빈 문자열) |
| 만드는 때 | 새로 예측할 때(201)만 만들어 저장. 재사용(200, cached)과 목록 조회(GET)는 저장된 주소를 그대로 돌려줌 |
| 기준 점수 | 예측 결과와 관계없이 항상 '폐렴 점수' 기준 → 정상으로 나온 사진은 색이 거의 없거나 전체가 파랗게 보일 수 있음 |

### 확인 방법

`python scripts/check_model.py --heatmap 사진.jpeg` → `uploads/heatmap/check_사진.png` 생성

### 한계

- 128 × 128 로 줄인 입력의 64 × 64 특징을 키운 그림이라 위치가 대략적이에요.
- 진단 근거가 아니라 **참고용 시각화**예요.
- 환자를 삭제하면 예측 결과(DB)는 함께 지워지지만, Heatmap 이미지 파일은 `uploads/heatmap/`에 남아요.
- 샘플 모델로 해커톤 train 사진(정상 2장·폐렴 2장)을 확인해 보니 예측은 4장 모두 맞았지만, Heatmap 의 빨간 부분은 폐가 아니라 사진 가장자리·뼈 쪽에 몰렸어요. 모델이 폐 병변보다 다른 단서를 보고 있을 수 있다는 뜻이라, 팀 모델로 바꾸면 다시 확인이 필요해요.

<!-- ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원5] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 5. 모델 평가 (NFR-PRED-001) (팀원5)

### 기준

| 지표 | 계산 | 목표 |
| --- | --- | --- |
| Recall (민감도) | TP / (TP + FN) | **≥ 0.90** (실제 폐렴 환자를 놓치지 않기) |
| Accuracy | (TP + TN) / 전체 | ≥ 0.80 (보조 지표) |

### 평가 방법

- 스크립트: `scripts/evaluate_model.py`
- 데이터: 해커톤 테스트 셋 (`NORMAL`, `PNEUMONIA` 폴더)
- 실행: `python scripts/evaluate_model.py 테스트폴더경로 --thresholds 0.3 0.4 0.5 0.6 0.7`

### 결과

| 기준값 | TP | FP | FN | TN | Recall | Accuracy | Precision | 목표 충족 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3 | 389 | 170 | 1 | 64 | 0.997 | 0.726 | 0.696 | ✖ |
| 0.4 | 386 | 162 | 4 | 72 | 0.990 | 0.734 | 0.704 | ✖ |
| 0.5 | 383 | 144 | 7 | 90 | 0.982 | 0.758 | 0.727 | ✖ |
| 0.6 | 381 | 131 | 9 | 103 | 0.977 | 0.776 | 0.744 | ✖ |
| 0.7 | 373 | 122 | 17 | 112 | 0.956 | 0.777 | 0.754 | ✖ |
| 0.75 | 370 | 116 | 20 | 118 | 0.949 | 0.782 | 0.761 | ✖ |
| 0.8 | 363 | 106 | 27 | 128 | 0.931 | 0.787 | 0.774 | ✖ |
| 0.85 | 356 | 101 | 34 | 133 | 0.913 | 0.784 | 0.779 | ✖ |
| 0.9 | 332 | 91 | 58 | 143 | 0.851 | 0.761 | 0.785 | ✖ |

- 데이터: 정상 234장, 폐렴 390장 (합계 624장, 테스트 셋)
- 한 장 평균 예측 시간: 1.4ms (NFR-PRED-002 3초 기준 충족)

### 결론

- 목표를 충족하는 기준값: 없음. Recall은 0.85 이하에서 0.90 이상이지만, Accuracy는 0.8에서 가장 높아도 0.787로 0.80에 못 미침.
- 기준값을 0.9까지 올려도 Accuracy가 오히려 내려가 기준값 조정만으로는 해결되지 않음.
- 샘플 모델은 목표 미달, 팀 모델로 교체 필요.
- 기준값을 바꾸려면 `worker/model.py` 의 `PNEUMONIA_THRESHOLD` 를 바꾸면 돼요. 모델 이름(`ai_model`)도 함께 바뀌어 새로 예측해요.

<!-- ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲ -->
