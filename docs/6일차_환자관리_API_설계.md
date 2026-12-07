# 6일차 환자 관리 · 진료기록 API 설계

> 6일차 진료기록 사용자 요구사항 정의서를 바탕으로 설계한 환자·진료기록 API 명세입니다. 각 API 명세는 담당 팀원이 작성했습니다.

## 0. 공통 규칙

| 항목 | 내용 |
| --- | --- |
| Base URL | `http://127.0.0.1:8000` (로컬) |
| 주소 규칙 | 환자 `/api/v1/patients/...`, 진료기록 `/api/v1/patients/{patient_id}/medical-records`, `/api/v1/medical-records/{record_id}` |
| 인증 | 5일차와 같음. `Authorization: Bearer <access 토큰>` |
| 데이터 형식 | JSON. 단, 진료기록 등록은 이미지 때문에 `multipart/form-data` |
| 연락처 형식 | 숫자만 10~11자리, `01`로 시작 (예: `01012345678`) |
| X-ray 이미지 | PNG/JPG, 10MB 이하, 서버 `uploads/xray/` 폴더에 저장, DB 에는 주소만 저장 |
| 성능 | 모든 API 3초 이내 응답 (NFR-PTNT-001, NFR-MDR-001) |
| 오류 형식 | `{"detail": "오류 메시지"}` (422 는 `detail` 이 목록) |

### 권한

| 사용자 | 환자 등록, 진료기록 등록 | 그 외 조회·수정·삭제 |
| --- | --- | --- |
| 대기자 (PENDING) | 403 | 403 |
| 스태프 (STAFF) + 의료진 (MEDICAL) | 가능 | 가능 |
| 스태프 (STAFF) + 개발팀·연구진 | 403 (의료진만) | 가능 |
| 어드민 (ADMIN) | 가능 | 가능 |

요구사항의 "사내 의료인 역할을 가진 유저"는 부서가 의료진(MEDICAL)인 승인된 사용자로 해석했습니다. 어드민은 모든 데이터에 접근할 수 있으므로 함께 허용합니다.

## API 목록

| # | 요구사항 ID | 기능 | Method | Endpoint | 인증 | 담당 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | REQ-PTNT-001 | 환자 정보 등록 | `POST` | `/api/v1/patients` | Y (의료진 또는 어드민) | 팀원1 · 팀장 |
| 2 | REQ-PTNT-002 | 환자 목록 조회 | `GET` | `/api/v1/patients` | Y (승인된 사용자) | 팀원2 |
| 3 | REQ-PTNT-003 | 환자 정보 상세 조회 | `GET` | `/api/v1/patients/{patient_id}` | Y (승인된 사용자) | 팀원2 |
| 4 | REQ-PTNT-004 | 환자 정보 수정 | `PATCH` | `/api/v1/patients/{patient_id}` | Y (승인된 사용자) | 팀원3 |
### 환자 정보 수정 (`PATCH /api/v1/patients/{patient_id}`)
- **개요**: 환자의 `name`, `phone`만 부분 수정합니다.
- **권한**: 승인된 사용자 (`staff@test.com`, `researcher@test.com`, `admin@test.com` 가능 / `PENDING` `403`)
- **요청**: Path `patient_id` (`int`), Body `{"name": "김수정", "phone": "01012345678"}` (수정할 항목 1개 이상 필수, `age`·`gender` 등 미허용 필드는 무시됨)
- **응답 / 오류**: `200 OK` (수정된 환자 정보, `updated_at` 갱신), `400` (`"수정할 항목을 1개 이상 입력해 주세요."`), `403`, `404`, `422`

### 환자 정보 삭제 (`DELETE /api/v1/patients/{patient_id}`)
- **개요**: 환자를 삭제하며 외래키 `CASCADE`로 진료기록·X-ray·AI 결과까지 함께 삭제하고, 업로드된 이미지 파일도 삭제합니다.
- **권한**: 승인된 사용자 (`PENDING` `403`)
- **요청**: Path `patient_id` (`int`)
- **응답 / 오류**: `204 No Content`, `403`, `404`
| 5 | REQ-PTNT-005 | 환자 정보 삭제 | `DELETE` | `/api/v1/patients/{patient_id}` | Y (승인된 사용자) | 팀원3 |
| 6 | REQ-MDR-002 | 진료기록 목록 조회 | `GET` | `/api/v1/patients/{patient_id}/medical-records` | Y (승인된 사용자) | 팀원4 |
| 7 | REQ-MDR-003 | 진료기록 상세 조회 | `GET` | `/api/v1/medical-records/{record_id}` | Y (승인된 사용자) | 팀원4 |
| 8 | REQ-MDR-001 | 진료기록 등록 | `POST` | `/api/v1/patients/{patient_id}/medical-records` | Y (의료진 또는 어드민) | 팀원5 |


---

<!-- ▼▼▼ [팀원1 · 팀장] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 1. 환자 정보 등록 (팀원1 · 팀장)

### 1. 환자 정보 등록 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 환자 정보 등록 API |
| 요구사항 ID | REQ-PTNT-001 |
| 설명 | 의료진이 환자 정보를 등록한다. |
| 엔드포인트(Endpoint) | `/api/v1/patients` |
| 메서드(Method) | `POST` |
| 인증 필요 여부 | Y (의료진 또는 어드민) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | `Bearer {access_token}` | 로그인 시 받은 access 토큰 |
| Content-Type | `application/json` | 요청 본문 형식 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| name | string | Y | 이름 (1~30자) |
| age | integer | Y | 나이 (0~150) |
| gender | string | Y | 성별: M / F |
| phone | string | Y | 휴대폰 번호, 숫자만 10~11자리 (예: 01012345678) |

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 201 Created**

```json
{
  "id": 1,
  "name": "홍길동",
  "age": 45,
  "gender": "M",
  "phone": "01012345678",
  "created_at": "2026-12-07T10:00:00",
  "updated_at": null
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 환자 고유 ID |
| name | string | 이름 |
| age | integer | 나이 |
| gender | string | 성별 (M / F) |
| phone | string | 연락처 (숫자만) |
| created_at | string (datetime) | 생성일시 |
| updated_at | string (datetime) \| null | 수정일시 (수정 전에는 null) |

**실패**

- 401 Unauthorized: access 토큰이 없거나 만료·위조된 경우

```json
{
  "detail": "로그인이 필요합니다."
}
```

- 403 Forbidden: 대기자(PENDING)인 경우

```json
{
  "detail": "승인된 사용자만 접근할 수 있습니다. 관리자에게 권한 승인을 요청해 주세요."
}
```

- 403 Forbidden: 승인된 사용자지만 의료진(MEDICAL)이 아닌 경우 (어드민은 통과). 대기자는 위 E403 메시지

```json
{
  "detail": "의료진만 등록할 수 있습니다."
}
```

- 422 Unprocessable Entity: 필수 값 누락 또는 형식 오류

```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "body",
        "phone"
      ],
      "msg": "String should match pattern ..."
    }
  ]
}
```

#### 4) 비고

- 연락처는 하이픈(-) 없이 저장 (DB 칸 11자)
- 같은 이름·연락처의 환자도 등록 가능 (동명이인)

<!-- ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원2] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

<!-- ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원3] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

<!-- ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원4] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

<!-- ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원5] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

<!-- ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲ -->
