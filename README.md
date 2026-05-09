# show-money

ralph 하네스. 루트 `js-ralph/CLAUDE.md` 의 7원칙을 따른다.

## 빠른 시작

```bash
# 1. deploy smoke (원칙 6, 첫 그린 라이트)
bash bootstrap/deploy.sh
bash bootstrap/smoke-test.sh

# 2. ralph 루프 시작
/ralph-start
```

## 구조

자세한 7원칙 매핑은 `CLAUDE.md` 참조.

## 배포 — 5명 베타 초대 (cycle 3)

### Step 0: cloudflared 설치 (1회)
```bash
brew install cloudflared
```
설치 후 `cloudflared --version` 으로 검증.

### Step 1: 풀 스택 기동
```bash
make up
```
api(8000) + worker + db + web(5173) 4 컨테이너가 모두 healthy 가 될 때까지 대기.

### Step 2: 터널 발급
별도 터미널에서:
```bash
make tunnel
```
출력된 `https://<random>.trycloudflare.com` URL 을 복사.

### Step 3: ALLOWED_ORIGINS 갱신
`.env` 의 `ALLOWED_ORIGINS` 에 발급 URL 추가:
```
ALLOWED_ORIGINS=http://localhost:5173,https://<random>.trycloudflare.com
```
이후 `make down && make up` 으로 재기동.

### Step 4: 5명 베타 초대
발급 URL 을 친구에게 공유. 본인 + 4명 = 5명 트래픽 시작.

### 주의 사항
- DART API 키 (선택): `.env` 에 `DART_API_KEY=...` 설정 시 04:00 KST scheduler 가 DART 5-type 공시 카드를 자동 추가. 없으면 seed 카드 1건만 노출.
- 트래픽 폭증 시 `POST /api/events` 가 IP 당 60req/min 으로 제한됨 — 같은 NAT 5명은 안전.
