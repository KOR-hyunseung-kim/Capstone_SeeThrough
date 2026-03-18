# SeeThrough 🛡️

> WiFi 신호(CSI)로 벽 너머 사람을 인지하는 비카메라 감지 시스템

**침입자 감지 · 시니어 케어 · 베이비 케어**를 위한 프라이버시 우선 모니터링 솔루션.

---

## 시스템 구성

```
[WiFi 공유기]  →  신호 발신
[ESP32-S3 × 3~4개]  →  CSI 수집 → UDP:5005
[Raspberry Pi 5]  →  AI 추론(RuView) + GPIO(LED/Buzzer) + 텔레그램 봇
[웹 브라우저]  →  http://RPI_IP:3000  (실시간 Three.js 포즈 UI)
```

## 오픈소스 기반

- **[ruvnet/RuView](https://github.com/ruvnet/RuView)** — WiFi DensePose Edge AI
- ESP32-S3 사전빌드 펌웨어 활용 (별도 빌드 불필요)
- Docker 이미지: `ruvnet/wifi-densepose:latest`

---

## 빠른 시작

### 1. RPi5 — RuView 서버 실행
```bash
docker pull ruvnet/wifi-densepose:latest
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp \
  ruvnet/wifi-densepose:latest
```

### 2. ESP32-S3 — 펌웨어 플래싱
```bash
# hardware/esp32-flash-guide.md 참고
python -m esptool --chip esp32s3 --port /dev/ttyUSB0 \
  write_flash ... esp32-csi-node.bin
python firmware/esp32-csi-node/provision.py \
  --ssid "YourWiFi" --password "secret" --target-ip RPI_IP
```

### 3. 알림 브리지 실행 (RPi5)
```bash
cd backend
docker-compose up -d
```

### 4. 웹 UI 접속
```
http://RPI_IP:3000
```

---

## 디렉터리 구조

```
SeeThrough/
├── .agent/workflows/     # 에이전트 워크플로우 (슬래시 명령)
├── docs/                 # 기획·QA 문서
│   ├── spec/             # PRD, Use Cases
│   ├── planning/         # 시스템 블록도, BOM (기존)
│   └── qa/               # 테스트 플랜, 하드웨어 체크리스트
├── hardware/             # ESP32 플래싱 & RPi 셋업 가이드
├── backend/              # 알림 브리지 (텔레그램 봇, GPIO)
│   ├── alert/            # telegram_alert.py
│   ├── gpio/             # gpio_controller.py
│   └── config/           # modes.yaml (모드별 임계값)
└── tests/smoke/          # API 스모크 테스트
```

---

## 에이전트 워크플로우

| 명령 | 설명 |
|------|------|
| `/flash-firmware` | ESP32-S3 펌웨어 플래싱 |
| `/run-backend` | RPi5 RuView 서버 + 알림 브리지 실행 |
| `/run-tests` | API 스모크 테스트 실행 |
| `/pm-review` | 요구사항 & 로드맵 검토 |

---

## 감지 모드

| 모드 | 감지 이벤트 | 알림 |
|------|------------|------|
| **침입자 감지** | 야간 미인가 존재 감지 | 즉시 텔레그램 + Buzzer |
| **시니어 케어** | 낙상 감지, 장시간 무움직임 | 텔레그램 + LED |
| **베이비 케어** | 수면 중 무호흡, 이탈 감지 | 즉시 텔레그램 알림 |

---

## Fallback

RPi5 성능 부족 시 → Windows 노트북에서 동일 Docker 이미지 실행:
```bash
# Windows 노트북에서
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest
# ESP32 provision.py의 --target-ip를 노트북 IP로 변경
```

## 참고 문서

- [RuView GitHub](https://github.com/ruvnet/RuView)
- [WiFi DensePose 논문 (CMU)](https://arxiv.org/abs/2203.03100)
- `docs/spec/product-requirements.md`
- `hardware/setup-guide.md`
