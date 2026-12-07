# 5일차 User API 설계

> 요구사항 정의서(4일차 - User 사용자 요구사항 정의서)를 바탕으로 설계한 User API 명세입니다.
> 각 API 명세는 담당 팀원이 작성했습니다.

## 0. 공통 규칙

| 항목 | 내용 |
| --- | --- |
| Base URL | `http://127.0.0.1:8000` (로컬) |
| 주소 규칙 | 인증은 `/api/v1/auth/...`, 회원은 `/api/v1/users/...` |
| 데이터 형식 | 요청·응답 모두 JSON (`Content-Type: application/json`) |
| 인증 방식 | JWT. 로그인 후 받은 access 토큰을 `Authorization: Bearer <토큰>` 헤더에 담아 요청 |
| 토큰 정책 | access 토큰 30분, refresh 토큰 7일 (HttpOnly 쿠키). payload 에는 `user_id` 만 저장 |
| 비밀번호 | Argon2 해시로 저장, 응답에 절대 포함하지 않음 |
| 성능 | 모든 User API 는 3초 이내 응답 (NFR-USER-003) |
| 오류 형식 | `{"detail": "오류 메시지"}` (입력 형식 오류 422 는 `detail` 이 목록) |

### 권한

| 권한 | 값 | 접근 범위 |
| --- | --- | --- |
| 대기자 | `PENDING` | 마이페이지 외 서비스 접근 불가 (회원가입 직후 기본값) |
| 스태프 | `STAFF` | 흉부 X-ray 관련 읽기·쓰기·수정 |
| 어드민 | `ADMIN` | 모든 데이터 접근, 회원 목록 조회·권한 변경 |

## API 목록

| # | 요구사항 ID | 기능 | Method | Endpoint | 인증 | 담당 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | REQ-USER-002, NFR-USER-001 | 로그인 | `POST` | `/api/v1/auth/login` | N | 팀원1 · 팀장 |
| 2 | REQ-USER-001 | 회원가입 | `POST` | `/api/v1/users/signup` | N | 팀원2 |
| 3 | REQ-USER-006 | 마이페이지 조회 | `GET` | `/api/v1/users/me` | Y (모든 로그인 유저) | 팀원2 |
| 4 | REQ-USER-009 | 회원 탈퇴 | `DELETE` | `/api/v1/users/me` | Y (모든 로그인 유저) | 팀원2 |
| 5 | NFR-USER-001 | access 토큰 재발급 | `POST` | `/api/v1/auth/token/refresh` | refresh 토큰 쿠키 | 팀원3 |
| 6 | REQ-USER-003 | 로그아웃 | `POST` | `/api/v1/auth/logout` | Y (모든 로그인 유저) | 팀원3 |
| 7 | REQ-USER-007 | 회원 정보 수정 | `PATCH` | `/api/v1/users/me` | Y (모든 로그인 유저) | 팀원4 |
| 8 | REQ-USER-008 | 비밀번호 변경 | `PATCH` | `/api/v1/users/me/password` | Y (모든 로그인 유저) | 팀원4 |
| 9 | REQ-USER-004 | 회원 목록 조회 | `GET` | `/api/v1/users` | Y (ADMIN 만) | 팀원5 |
| 10 | REQ-USER-005 | 회원 권한 변경 | `PATCH` | `/api/v1/users/{user_id}/role` | Y (ADMIN 만) | 팀원5 |


---

<!-- ▼▼▼ [팀원1 · 팀장] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 1. 로그인 (팀원1 · 팀장)

### 1. 로그인 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 로그인 API |
| 요구사항 ID | REQ-USER-002, NFR-USER-001 |
| 설명 | 이메일과 비밀번호로 로그인하고 JWT 토큰을 발급받는다. |
| 엔드포인트(Endpoint) | `/api/v1/auth/login` |
| 메서드(Method) | `POST` |
| 인증 필요 여부 | N |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Content-Type | application/json | 요청 본문 형식 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| email | string | Y | 가입한 이메일 |
| password | string | Y | 비밀번호 |

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 200 OK**

```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "hong@example.com",
    "name": "홍길동",
    "role": "STAFF"
  }
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| access_token | string | 30분 동안 유효한 JWT access 토큰 |
| token_type | string | 토큰 인증 방식, bearer |
| expires_in | integer | access 토큰 만료 시간, 1800초 |
| user | object | 로그인한 사용자 정보 |
| user.id | integer | 사용자 ID |
| user.email | string | 이메일 |
| user.name | string | 이름 |
| user.role | string | 권한 |

**응답 Headers**

| Key | 예시 값 | 설명 |
| --- | --- | --- |
| Set-Cookie | `refresh_token=<JWT>; HttpOnly; SameSite=Lax; Max-Age=604800` | 유효기간 7일의 JWT refresh 토큰 |

**실패**

- 401 Unauthorized: 이메일이 없거나 비밀번호가 틀린 경우 (어느 쪽인지 알려 주지 않음)

```json
{
  "detail": "이메일 또는 비밀번호가 일치하지 않습니다."
}
```

- 403 Forbidden: is_active 가 false 인 계정

```json
{
  "detail": "비활성화된 사용자입니다."
}
```

- 422 Unprocessable Entity: 필수 값 누락 또는 입력 형식 오류

```json
{
  "detail": [
    {
      "loc": [
        "body",
        "email"
      ],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

#### 4) 비고

- access 토큰 유효기간 30분, refresh 토큰 유효기간 7일
- JWT payload 에는 최소 식별 정보인 `user_id` 만 저장 (`exp` 만료 시각, `type` 토큰 종류는 토큰 동작에 필요한 정보)
- refresh 토큰은 클라이언트가 읽을 수 없도록 HttpOnly 쿠키로 전달

<!-- ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원2] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->

## 2. 회원가입 · 마이페이지 조회 · 회원 탈퇴 (팀원2)

### 2. 회원가입 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 회원가입 API |
| 요구사항 ID | REQ-USER-001 |
| 설명 | 사내 의료진·개발진·연구진이 서비스 이용을 위해 회원가입한다. |
| 엔드포인트(Endpoint) | `/api/v1/users/signup` |
| 메서드(Method) | `POST` |
| 인증 필요 여부 | N |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Content-Type | application/json | 요청 본문 형식 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| email | string | Y | 이메일 (형식 검사, 중복 불가) |
| password | string | Y | 비밀번호 (8~64자) |
| name | string | Y | 이름 (1~20자) |
| department | string | Y | 부서: MEDICAL / DEV / RESEARCH |
| gender | string | Y | 성별: M / F |
| phone_number | string | Y | 휴대폰 번호 (중복 불가) |

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 201 Created**

```json
{
  "id": 1,
  "email": "hong@example.com",
  "name": "홍길동",
  "department": "MEDICAL",
  "gender": "M",
  "phone_number": "010-1234-5678",
  "role": "PENDING",
  "is_active": true
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 회원 고유 ID |
| email | string | 이메일 |
| name | string | 이름 |
| department | string | 부서 (MEDICAL / DEV / RESEARCH) |
| gender | string | 성별 (M / F) |
| phone_number | string | 휴대폰 번호 |
| role | string | 권한 (PENDING / STAFF / ADMIN) |
| is_active | boolean | 계정 활성화 여부 |

**실패**

- 409 Conflict: 이메일 중복 (휴대폰 번호 중복이면 "이미 등록된 휴대폰 번호입니다.")

```json
{
  "detail": "이미 가입된 이메일입니다."
}
```

- 422 Unprocessable Entity: 필수 값 누락 또는 입력 형식 오류

```json
{
  "detail": [
    {
      "loc": [
        "body",
        "email"
      ],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

#### 4) 비고

- 가입 직후 권한은 `PENDING`(대기자), `is_active` 는 `true`
- 비밀번호는 Argon2 로 해시해서 저장 (평문 저장 금지)

### 3. 마이페이지 조회 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 마이페이지 조회 API |
| 요구사항 ID | REQ-USER-006 |
| 설명 | 로그인한 유저가 본인 정보를 조회한다. |
| 엔드포인트(Endpoint) | `/api/v1/users/me` |
| 메서드(Method) | `GET` |
| 인증 필요 여부 | Y (모든 로그인 유저) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | Bearer {access_token} | 로그인 시 받은 access 토큰 |

**본문 필드**

요청 본문을 사용하지 않음

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 200 OK**

```json
{
  "name": "홍길동",
  "email": "hong@example.com",
  "department": "MEDICAL",
  "gender": "M",
  "phone_number": "010-1234-5678",
  "role": "STAFF"
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| name | string | 이름 |
| email | string | 이메일 |
| department | string | 부서 (MEDICAL / DEV / RESEARCH) |
| gender | string | 성별 (M / F) |
| phone_number | string | 휴대폰 번호 |
| role | string | 권한 (PENDING / STAFF / ADMIN) |

**실패**

- 401 Unauthorized: access 토큰이 없거나, 만료·위조된 경우

```json
{
  "detail": "로그인이 필요합니다."
}
```

#### 4) 비고

- 대기자(PENDING)도 조회 가능

### 4. 회원 탈퇴 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 회원 탈퇴 API |
| 요구사항 ID | REQ-USER-009 |
| 설명 | 로그인한 유저가 본인 계정을 탈퇴한다. |
| 엔드포인트(Endpoint) | `/api/v1/users/me` |
| 메서드(Method) | `DELETE` |
| 인증 필요 여부 | Y (모든 로그인 유저) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | Bearer {access_token} | 로그인 시 받은 access 토큰 |

**본문 필드**

요청 본문을 사용하지 않음

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 204 No Content**

응답 본문 없음

**응답 Headers**

| Key | 예시 값 | 설명 |
| --- | --- | --- |
| Set-Cookie | `refresh_token=""; Max-Age=0` | refresh 토큰 쿠키 삭제 |

**실패**

- 401 Unauthorized: access 토큰이 없거나, 만료·위조된 경우

```json
{
  "detail": "로그인이 필요합니다."
}
```

#### 4) 비고

- 회원 정보는 DB 에서 즉시 삭제 (하드 삭제)
- 이 유저가 올린 X-ray 이미지 기록은 남고 `uploader_id` 만 NULL 로 바뀜 (FK `ON DELETE SET NULL`)

<!-- ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원3] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->


### NFR-USER-001. access 토큰 재발급 (`POST /api/v1/auth/token/refresh`)
- **인증/권한**: `refresh_token` 쿠키 필수 (로그인 시 발급된 `refresh` 타입 JWT 검증)
- **요청**: 쿠키 `refresh_token`
- **처리 로직**:
  1. `refresh_token` 쿠키 존재 여부 확인 (없으면 `401` `"다시 로그인해 주세요."`)
  2. `decode_token(refresh_token, expected_type="refresh")`로 토큰 검증 및 `user_id` 추출
  3. `UserService.get_user_for_refresh(user_id)`로 사용자 존재 및 `is_active` 확인 (비활성/미존재 시 `401` `"다시 로그인해 주세요."`)
  4. `make_token_response(user.id)`로 새 `access_token` 발급
- **응답**: `200 OK` (`TokenResponse`) / 실패 시 `401 Unauthorized`

### REQ-USER-003. 로그아웃 (`POST /api/v1/auth/logout`)
- **인증/권한**: 로그인 유저 (`get_current_user` 필수)
- **처리 로직**:
  1. `response.delete_cookie(REFRESH_COOKIE_NAME)`으로 `refresh_token` 쿠키 삭제
  2. 로그아웃 완료 메시지 반환
- **응답**: `200 OK` (`{"detail": "로그아웃되었습니다."}`)
<!-- ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원4] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 4. 회원 정보 수정 · 비밀번호 변경 (팀원4)

### 7. 회원 정보 수정 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 회원 정보 수정 API |
| 요구사항 ID | REQ-USER-007 |
| 설명 | 로그인한 유저가 마이페이지에서 본인의 부서, 휴대폰 번호를 수정한다. 보낸 항목만 수정하는 Partial 방식이다. |
| 엔드포인트(Endpoint) | `/api/v1/users/me` |
| 메서드(Method) | `PATCH` |
| 인증 필요 여부 | Y (모든 로그인 유저) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Content-Type | application/json | 요청 본문 형식 |
| Authorization | Bearer {access_token} | 로그인 시 발급받은 access 토큰 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| department | string | N | 부서. `MEDICAL`(의료), `DEV`(개발), `RESEARCH`(연구) 중 하나 |
| phone_number | string | N | 휴대폰 번호. 9~20자, 다른 회원과 중복 불가 |

> 두 필드 모두 선택이지만 **최소 1개 이상** 보내야 한다.

**쿼리 파라미터**

없음

**요청 예시**

```json
{
  "department": "DEV",
  "phone_number": "010-1234-5678"
}
```

#### 3) 응답(Response)

**성공: 200 OK** (수정된 내 정보, `MyPageResponse`)

```json
{
  "name": "스태프",
  "email": "staff@test.com",
  "department": "DEV",
  "gender": "M",
  "phone_number": "010-1234-5678",
  "role": "STAFF"
}
```

**실패**

| 상태 코드 | 상황 | 응답 예시 |
| --- | --- | --- |
| 400 Bad Request | 수정할 항목을 하나도 보내지 않음 (`{}`) | `{"detail": "수정할 항목을 1개 이상 입력해 주세요."}` |
| 401 Unauthorized | 토큰 없음 · 만료 · 위조 | `{"detail": "..."}` (공통 인증 오류) |
| 409 Conflict | 다른 회원이 이미 쓰는 휴대폰 번호 | `{"detail": "이미 등록된 휴대폰 번호입니다."}` |
| 422 Unprocessable Entity | 없는 부서 값, 휴대폰 번호 9자 미만 등 형식 오류 | FastAPI 기본 검증 오류 |

#### 4) 비고

- 수정 가능 항목은 **부서, 휴대폰 번호**뿐이다. 이메일 · 이름 · 성별 · 권한은 바꿀 수 없다 (권한은 어드민 전용 `PATCH /api/v1/users/{user_id}/role`).
- 보낸 필드만 반영하고(`exclude_unset`), 보내지 않은 항목은 기존 값을 유지한다.
- 본인의 기존 번호와 같은 번호를 보내면 중복 오류 없이 그대로 저장된다.
- 응답에 비밀번호(해시 포함)는 포함하지 않는다.
- NFR-USER-003: 3초 이내 응답.

---

### 8. 비밀번호 변경 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 비밀번호 변경 API |
| 요구사항 ID | REQ-USER-008, NFR-USER-002 |
| 설명 | 로그인한 유저가 기존 비밀번호를 확인받은 뒤 새 비밀번호로 변경한다. |
| 엔드포인트(Endpoint) | `/api/v1/users/me/password` |
| 메서드(Method) | `PATCH` |
| 인증 필요 여부 | Y (모든 로그인 유저) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Content-Type | application/json | 요청 본문 형식 |
| Authorization | Bearer {access_token} | 로그인 시 발급받은 access 토큰 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| old_password | string | Y | 기존 비밀번호 |
| new_password | string | Y | 새 비밀번호. 8~64자, 기존 비밀번호와 달라야 함 |

**쿼리 파라미터**

없음

**요청 예시**

```json
{
  "old_password": "test1234!",
  "new_password": "newpass1234"
}
```

#### 3) 응답(Response)

**성공: 200 OK** (`MessageResponse`)

```json
{
  "detail": "비밀번호가 변경되었습니다."
}
```

**실패**

| 상태 코드 | 상황 | 응답 예시 |
| --- | --- | --- |
| 400 Bad Request | 기존 비밀번호가 틀림 | `{"detail": "기존 비밀번호가 일치하지 않습니다."}` |
| 400 Bad Request | 새 비밀번호가 기존 비밀번호와 같음 | `{"detail": "새 비밀번호가 기존 비밀번호와 같습니다."}` |
| 401 Unauthorized | 토큰 없음 · 만료 · 위조 | `{"detail": "..."}` (공통 인증 오류) |
| 422 Unprocessable Entity | 필드 누락, 새 비밀번호 8자 미만 · 64자 초과 | FastAPI 기본 검증 오류 |

#### 4) 비고

- 새 비밀번호는 평문이 아니라 **해시**(`hash_password`)로 저장하고, 기존 비밀번호는 `verify_password`로 확인한다.
- 응답에 비밀번호 값은 절대 포함하지 않는다.
- NFR-USER-002: 프론트엔드의 비밀번호 입력칸은 마스킹 처리하고, 보기 아이콘으로 입력값을 확인할 수 있게 한다.
- 비밀번호를 바꿔도 이미 발급된 토큰은 만료 전까지 유효하다 (강제 만료는 이번 범위에 포함하지 않음).
- NFR-USER-003: 3초 이내 응답.

<!-- ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲ -->

---

<!-- ▼▼▼ [팀원5] 작성 구역 시작: 이 줄과 '끝' 줄 사이에만 붙여 넣기 ▼▼▼ -->
## 5. 회원 목록 조회 · 권한 변경 (어드민) (팀원5)

### 9. 회원 목록 조회 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 회원 목록 조회 API |
| 요구사항 ID | REQ-USER-004 |
| 설명 | 관리자가 전체 회원을 목록으로 조회한다. 이메일·이름 검색과 부서 필터를 지원한다. |
| 엔드포인트(Endpoint) | `/api/v1/users` |
| 메서드(Method) | `GET` |
| 인증 필요 여부 | Y (ADMIN 만) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | Bearer {access_token} | 로그인 시 받은 access 토큰 |

**본문 필드**

요청 본문을 사용하지 않음

**쿼리 파라미터**

| 쿼리 파라미터명 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| search | string | N | 이메일 또는 이름에 포함된 검색어 |
| department | string | N | 부서 필터: MEDICAL / DEV / RESEARCH |

#### 3) 응답(Response)

**성공: 200 OK**

```json
[
  {
    "id": 1,
    "email": "hong@example.com",
    "name": "홍길동",
    "department": "MEDICAL",
    "gender": "M",
    "phone_number": "010-1234-5678",
    "role": "PENDING",
    "is_active": true
  }
]
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 회원 고유 ID |
| email | string | 이메일 |
| name | string | 이름 |
| department | string | 부서 (MEDICAL / DEV / RESEARCH) |
| gender | string | 성별 (M / F) |
| phone_number | string | 휴대폰 번호 |
| role | string | 권한 (PENDING / STAFF / ADMIN) |
| is_active | boolean | 계정 활성화 여부 |

**실패**

- 401 Unauthorized: access 토큰이 없거나, 만료·위조된 경우

```json
{
  "detail": "로그인이 필요합니다."
}
```

- 403 Forbidden: 로그인한 유저가 ADMIN 이 아닌 경우

```json
{
  "detail": "관리자만 접근할 수 있습니다."
}
```

- 422 Unprocessable Entity: 필수 값 누락 또는 입력 형식 오류

```json
{
  "detail": [
    {
      "loc": [
        "body",
        "email"
      ],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

#### 4) 비고

- 요구사항의 조회 항목에 `role` 을 추가 (권한 변경 화면에서 현재 권한 확인용)
- 예: `/api/v1/users?search=hong&department=MEDICAL`

### 10. 회원 권한 변경 API

#### 1) API 개요

| 항목 | 내용 |
| --- | --- |
| API 이름 | 회원 권한 변경 API |
| 요구사항 ID | REQ-USER-005 |
| 설명 | 관리자가 선택한 회원 1명의 권한을 변경한다. |
| 엔드포인트(Endpoint) | `/api/v1/users/{user_id}/role` |
| 메서드(Method) | `PATCH` |
| 인증 필요 여부 | Y (ADMIN 만) |

#### 2) 요청(Request)

**Headers**

| Key | Value | 설명 |
| --- | --- | --- |
| Authorization | Bearer {access_token} | 로그인 시 받은 access 토큰 |
| Content-Type | application/json | 요청 본문 형식 |

**본문 필드**

| 파라미터명 | 타입 | 필수 (Y / N) | 설명 |
| --- | --- | --- | --- |
| role | string | Y | PENDING(대기자) / STAFF(스태프) / ADMIN(어드민) |

**쿼리 파라미터**

없음

#### 3) 응답(Response)

**성공: 200 OK**

```json
{
  "id": 1,
  "email": "hong@example.com",
  "name": "홍길동",
  "department": "MEDICAL",
  "gender": "M",
  "phone_number": "010-1234-5678",
  "role": "STAFF",
  "is_active": true
}
```

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| id | integer | 회원 고유 ID |
| email | string | 이메일 |
| name | string | 이름 |
| department | string | 부서 (MEDICAL / DEV / RESEARCH) |
| gender | string | 성별 (M / F) |
| phone_number | string | 휴대폰 번호 |
| role | string | 권한 (PENDING / STAFF / ADMIN) |
| is_active | boolean | 계정 활성화 여부 |

**실패**

- 404 Not Found: 없는 user_id

```json
{
  "detail": "회원을 찾을 수 없습니다."
}
```

- 401 Unauthorized: access 토큰이 없거나, 만료·위조된 경우

```json
{
  "detail": "로그인이 필요합니다."
}
```

- 403 Forbidden: 로그인한 유저가 ADMIN 이 아닌 경우

```json
{
  "detail": "관리자만 접근할 수 있습니다."
}
```

- 422 Unprocessable Entity: 필수 값 누락 또는 입력 형식 오류

```json
{
  "detail": [
    {
      "loc": [
        "body",
        "email"
      ],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

#### 4) 비고

- 경로 파라미터 `user_id`: 권한을 바꿀 회원의 ID
- 한 번에 1명씩 변경 (여러 명은 여러 번 요청)

<!-- ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲ -->
