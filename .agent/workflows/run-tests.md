---
description: API 스모크 테스트 및 시스템 동작 검증
---

# /run-tests — 스모크 테스트 실행

## 사전 조건

- RuView 서버 실행 중 (`/run-backend` 먼저 실행)
- Python 3.8+ 설치

## Step 1: API 스모크 테스트

```bash
cd tests/smoke
pip install requests websockets
python api_test.py --host RPI_IP
```

## Step 2: GPIO 동작 테스트

```bash
# RPi5에서 실행
python backend/gpio/gpio_controller.py --test
# LED 점멸 3회 + Buzzer 1회 동작 확인
```

## Step 3: 텔레그램 봇 테스트

```bash
python backend/alert/telegram_alert.py --test
# 텔레그램 앱에서 테스트 메시지 수신 확인
```

## Step 4: E2E 시나리오 테스트

```bash
# 침입자 감지 시나리오
python tests/smoke/scenario_test.py --mode intruder

# 시니어 케어 시나리오 (낙상 감지)
python tests/smoke/scenario_test.py --mode senior

# 베이비 케어 시나리오
python tests/smoke/scenario_test.py --mode baby
```

## 예상 결과

| 테스트 | 성공 조건 |
|--------|----------|
| Health check | `{"status":"ok"}` |
| Sensing latest | JSON 응답 (presence 필드 포함) |
| WebSocket | 5초 내 첫 프레임 수신 |
| GPIO LED | 점멸 동작 확인 |
| Buzzer | 경보음 1회 |
| 텔레그램 | 메시지 수신 30초 내 |
