# SeeThrough

> WiFi 신호(CSI)로 사람의 위치·활동·바이탈을 감지하는 비카메라 실시간 모니터링 시스템

**베이비/시니어 케어 · 차량 탑승객 감지**를 위한 프라이버시 우선 솔루션.

---

## 데모 시나리오

| 시나리오 | 감지 이벤트 | 알림 수단 |
|----------|------------|----------|
| **베이비 케어** | 위험 구역(주방·계단 등) 접근 및 진입 | 텔레그램 + 부저 + LED |
| **시니어 케어** | 치매 노인 안전 구역 이탈 | 텔레그램 + 부저 + LED |
| **차량 탑승객** | 탑승 인원 실시간 확인, 운전자 바이탈 이상, 잔류 인원 감지 | 텔레그램 + 부저 + LED |

---

## 시스템 구성

```
[WiFi 공유기]  →  신호 발신 (2.4/5GHz)
[ESP32-S3 × 3~4개]  →  CSI 수집 → UDP:5005
[Raspberry Pi 5]  →  AI 추론(RuView) + GPIO(LED/Buzzer) + 텔레그램 봇
[웹 브라우저]  →  http://RPI_IP:3000  (실시간 Three.js 포즈 + 구역 시각화)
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
cp config/modes.yaml.example config/modes.yaml  # 최초 1회, Telegram 토큰 설정 필요
docker-compose up -d
```

### 4. 웹 UI 접속 및 구역 설정
```
http://RPI_IP:3000
→ 구역 설정 메뉴에서 danger_zone / safe_zone / seat_zone 지정
```

---

## 디렉터리 구조

```
SeeThrough/
├── .agent/workflows/     # 에이전트 워크플로우 (슬래시 명령)
├── docs/
│   ├── spec/             # PRD (v2.0), Use Cases (v2.0)
│   ├── planning/         # 시스템 블록도
│   └── qa/               # 테스트 체크리스트
├── hardware/             # ESP32 플래싱 & RPi 셋업 가이드
├── backend/
│   ├── alert/            # telegram_alert.py
│   ├── gpio/             # gpio_controller.py
│   └── config/           # modes.yaml, zones.yaml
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

## Fallback

RPi5 성능 부족 시 → Windows 노트북에서 동일 Docker 이미지 실행:
```bash
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest
# ESP32 provision.py의 --target-ip를 노트북 IP로 변경
```

## 참고 문서

- [RuView GitHub](https://github.com/ruvnet/RuView)
- [WiFi DensePose 논문 (CMU)](https://arxiv.org/abs/2203.03100)
- [docs/spec/product-requirements.md](docs/spec/product-requirements.md)
- [docs/spec/use-cases.md](docs/spec/use-cases.md)
- [hardware/setup-guide.md](hardware/setup-guide.md)
