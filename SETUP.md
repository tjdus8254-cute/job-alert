# 설정 가이드

## 전체 흐름 요약

카카오 개발자 앱 등록 → 토큰 발급 → 남편 UUID 확인 → GitHub 세팅 → 완료

---

## 1단계: 카카오 개발자 앱 등록

1. https://developers.kakao.com 접속 → 로그인
2. **내 애플리케이션 → 애플리케이션 추가하기**
3. 앱 이름 자유롭게 입력 (예: `job-alert`) → 저장
4. 앱 페이지에서 **REST API 키** 복사해 두기

---

## 2단계: 카카오 로그인 및 메시지 권한 활성화

1. 앱 설정 → **카카오 로그인** → 활성화 ON
2. **Redirect URI** 등록: `https://localhost` (아무 주소나 가능)
3. **동의항목** 탭 → 아래 항목 **필수 동의** 설정:
   - `카카오톡 메시지 전송` (talk_message)
   - `친구 목록 가져오기` (friends) ← 남편에게 직접 보내기에 필요

---

## 3단계: 액세스 토큰 & 리프레시 토큰 발급

브라우저에서 아래 URL 접속 (REST_API_KEY, REDIRECT_URI를 실제 값으로 교체):

```
https://kauth.kakao.com/oauth/authorize?client_id=YOUR_REST_API_KEY&redirect_uri=https://localhost&response_type=code&scope=talk_message,friends
```

- 로그인 후 `https://localhost/?code=XXXXXX` 형태로 리다이렉트됨
- URL에서 `code=` 뒤의 값 복사

그 다음 터미널에서 토큰 교환:

```bash
curl -X POST https://kauth.kakao.com/oauth/token \
  -d "grant_type=authorization_code" \
  -d "client_id=YOUR_REST_API_KEY" \
  -d "redirect_uri=https://localhost" \
  -d "code=위에서_복사한_코드"
```

응답에서 `access_token`과 `refresh_token` 복사.

---

## 4단계: 남편 UUID 확인

> **남편도 같은 앱으로 카카오 로그인을 1회 해야 합니다.**
> 남편 폰에서 위 3단계 URL을 열고 로그인하면 됩니다 (토큰 저장 불필요).

그 후 본인 PC에서:

```bash
# 환경변수 설정
export KAKAO_REST_API_KEY=발급받은_REST_API_키
export KAKAO_REFRESH_TOKEN=발급받은_리프레시_토큰

# UUID 조회 스크립트 실행
python notifier.py
```

남편 닉네임 입력하면 UUID 출력됨. 복사해 두기.

---

## 5단계: GitHub 설정

1. GitHub에서 **새 Private 저장소** 생성
2. 이 폴더 전체를 저장소에 푸시:

```bash
cd job-alert
git init
git add .
git commit -m "init"
git remote add origin https://github.com/YOUR_USERNAME/job-alert.git
git push -u origin main
```

3. 저장소 **Settings → Secrets and variables → Actions** → **New repository secret** 으로 아래 4개 등록:

| Secret 이름 | 값 |
|---|---|
| `KAKAO_REST_API_KEY` | 1단계에서 복사한 REST API 키 |
| `KAKAO_REFRESH_TOKEN` | 3단계에서 발급받은 리프레시 토큰 |
| `KAKAO_FRIEND_UUID` | 4단계에서 확인한 남편 UUID |

---

## 6단계: 테스트 실행

GitHub 저장소 → **Actions 탭** → `환경 채용 공고 알림` → **Run workflow** 클릭

성공하면 남편 카카오톡으로 메시지 도착!

---

## 자동 실행 시간

매일 **오전 9시 KST** 자동 실행됩니다.
시간 변경은 `.github/workflows/job-alert.yml`의 `cron` 값 수정:
- `"0 0 * * *"` = 09:00 KST
- `"0 1 * * *"` = 10:00 KST
- `"30 22 * * *"` = 07:30 KST

---

## 주의사항

- 리프레시 토큰은 **매일 사용하면 자동 연장**되므로 별도 갱신 불필요
- 남편이 앱 권한을 취소하면 UUID가 무효화되어 4단계부터 재설정 필요
