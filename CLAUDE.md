# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**SeeThrough (시스루)**: WiFi CSI(Channel State Information) 기반 투과 인체 감지 시스템. 카메라 없이 WiFi 신호 왜곡을 분석해 벽 너머 인체의 존재·자세·활동을 감지하고 알림을 전송한다.

세 가지 운용 모드: **침입자 감지**, **고령자 케어**(낙상/장시간 미동), **아기 케어**(무호흡/수면존 이탈)

## Commands

### 전체 스택 실행 (docker-compose)
```bash
cd backend
cp config/modes.yaml.example config/modes.yaml  # 최초 1회, Telegram 토큰 설정 필요
docker-compose up -d
docker-compose logs -f alert                     # 로그 모니터링
```

### RuView AI 서버만 단독 실행
```bash
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest
```

### Python 서비스 단독 실행 (Docker 없이)
```bash
pip install -r backend/requirements.txt
python backend/alert/telegram_alert.py --host <RPI_IP>
python backend/gpio/gpio_controller.py --host <RPI_IP>
```

### 테스트
```bash
# 스모크 테스트 (RuView 실행 중이어야 함)
python tests/smoke/api_test.py --host <RPI_IP>

# 하드웨어 셀프 테스트
python backend/gpio/gpio_controller.py --test    # GPIO LED/버저 순환
python backend/alert/telegram_alert.py --test    # Telegram 연결 확인
```

### Agent 워크플로우 (Claude CLI)
```
/flash-firmware   # ESP32 펌웨어 플래시 + WiFi 프로비저닝
/run-backend      # docker-compose 스택 시작
/run-tests        # 스모크 테스트 실행
/pm-review        # PRD & 로드맵 검토
```

## Architecture

### 3계층 데이터 흐름

```
ESP32-S3 (×3-4 노드)
  → UDP:5005 → RuView Docker (Rust AI, RPi5)
                ├─ REST :3000  (pose/vital-signs JSON)
                ├─ WebSocket :3001  /ws/sensing
                └─ Web UI :3000 (Three.js 3D 시각화)
                        ↓ WebSocket 구독
          telegram_alert.py ──→ Telegram Bot API
          gpio_controller.py ──→ LED/Buzzer (GPIO)
```

- **Layer 1 – 신호 수집**: ESP32-S3 노드가 WiFi CSI를 캡처해 UDP로 RPi5에 전송
- **Layer 2 – 에지 처리**: RuView 컨테이너(외부 이미지 `ruvnet/wifi-densepose:latest`)가 DensePose 모델로 존재·자세·생체신호 추론
- **Layer 3 – 알림·시각화**: Python 서비스 2개가 WebSocket을 구독해 모드별 임계값을 평가, Telegram/GPIO로 알림 발송

### 핵심 파일

| 파일 | 역할 |
|------|------|
| `backend/alert/telegram_alert.py` | WebSocket 구독 → 모드별 이벤트 감지 → Telegram 알림 (쿨다운 30s) |
| `backend/gpio/gpio_controller.py` | WebSocket 구독 → GPIO 핀 제어 (LED 3색 + 버저, BCM 모드, RPi 외 환경에서는 시뮬레이션) |
| `backend/config/modes.yaml.example` | 운용 모드·임계값·GPIO 핀 설정 템플릿 |
| `backend/docker-compose.yml` | `ruview` + `alert` 두 서비스 오케스트레이션 (host 네트워크) |
| `tests/smoke/api_test.py` | REST 엔드포인트 + WebSocket 연결 스모크 테스트 |

### 설정 (modes.yaml)

- `active_mode`: `"intruder"` | `"senior"` | `"baby"`
- `telegram.bot_token` / `telegram.chat_id`: 필수 시크릿 (저장소에 커밋 금지)
- `gpio`: BCM 핀 번호 (기본값: 18/23/24/25)
- `alert_cooldown_seconds`: 알림 중복 방지 간격 (기본값: 30)

### 주의사항

- **Dockerfile.alert 누락**: `docker-compose.yml`에서 참조하지만 저장소에 없음. 생성 시 `backend/requirements.txt` 기반으로 Python 환경 구성 필요
- **RuView 소스 없음**: AI 추론 서버는 외부 Docker 이미지(`ruvnet/wifi-densepose:latest`)이며 이 저장소에 소스 없음
- **RPi 전용 라이브러리**: `RPi.GPIO`, `gpiozero`는 aarch64(RPi)에서만 실제 동작; 다른 환경에서는 gpio_controller가 시뮬레이션 모드로 동작
