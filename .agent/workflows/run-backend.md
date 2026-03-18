---
description: RPi5에서 RuView AI 서버 & 알림 브리지 실행
---

# /run-backend — RuView 서버 & 알림 브리지 실행

## 사전 준비

- Raspberry Pi 5 (Ubuntu 22.04 또는 Raspberry Pi OS 64-bit)
- Docker 설치 완료 (setup-guide.md 참고)
- 텔레그램 봇 토큰 & Chat ID 설정 (modes.yaml 참고)

## Step 1: RuView 서버 단독 실행 (테스트용)

```bash
docker pull ruvnet/wifi-densepose:latest
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp \
  ruvnet/wifi-densepose:latest
```

접속:
- 웹 UI: `http://RPI_IP:3000`
- REST API: `http://RPI_IP:3000/api/v1/sensing/latest`
- WebSocket: `ws://RPI_IP:3001/ws/sensing`

## Step 2: 전체 스택 실행 (docker-compose)

```bash
cd /path/to/SeeThrough/backend
docker-compose up -d
```

포함 서비스:
- `ruview` — RuView AI 추론 서버
- `alert`  — 텔레그램 봇 + GPIO 제어 Python 서비스

## Step 3: 동작 확인

```bash
# 서버 헬스체크
curl http://localhost:3000/health

# 실시간 감지 결과
curl http://localhost:3000/api/v1/sensing/latest

# 바이탈 사인
curl http://localhost:3000/api/v1/vital-signs

# 텔레그램 봇 테스트
python backend/alert/telegram_alert.py --test

# GPIO LED/Buzzer 테스트
python backend/gpio/gpio_controller.py --test
```

## Step 4: 로그 확인

```bash
docker-compose logs -f ruview   # RuView 서버 로그
docker-compose logs -f alert    # 알림 브리지 로그
```

## Step 5: 중지

```bash
docker-compose down
```

## Fallback (Windows 노트북 연산)

```bash
# Windows 노트북에서 (WSL2 또는 Docker Desktop)
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp \
  ruvnet/wifi-densepose:latest

# ESP32 재프로비저닝 (target-ip를 노트북 IP로)
# → hardware/esp32-flash-guide.md 참고
```

## 참고

- [backend/config/modes.yaml](../backend/config/modes.yaml)
- [backend/alert/telegram_alert.py](../backend/alert/telegram_alert.py)
- [hardware/setup-guide.md](../hardware/setup-guide.md)
