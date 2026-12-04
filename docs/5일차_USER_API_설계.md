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
