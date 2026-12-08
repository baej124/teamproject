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

<!-- ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원5] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

<!-- ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲ -->
