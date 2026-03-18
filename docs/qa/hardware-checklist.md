# SeeThrough — 하드웨어 동작 검증 체크리스트

> 작성일: 2026-03-18  
> 각 단계에서 [x]로 체크 후 진행하세요.

---

## Phase 1: Raspberry Pi 5 기본 동작

```
[ ] RPi5 전원 인가 — LED 점등 확인
[ ] SSH 접속 성공: ssh pi@RPI_IP
[ ] Docker 설치 확인: docker --version
[ ] RuView 이미지 pull: docker pull ruvnet/wifi-densepose:latest
[ ] RuView 서버 실행: docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest
[ ] 헬스체크: curl http://RPI_IP:3000/health → {"status":"ok"}
[ ] 웹 UI 접속: 브라우저에서 http://RPI_IP:3000 → Three.js UI 렌더링 확인
```

---

## Phase 2: ESP32-S3 플래싱 & 연결

```
[ ] esptool 설치: pip install esptool
[ ] ESP32-S3 USB 연결 — 포트 확인 (COM7 / /dev/ttyUSB0)
[ ] 펌웨어 플래싱 완료 (오류 없음)
[ ] WiFi SSID/PW 프로비저닝 완료
[ ] RPi5 target-ip 프로비저닝 완료
[ ] ESP32 재부팅 후 WiFi 연결 LED 확인 (파란 점멸)
[ ] RuView 서버 로그에 UDP 패킷 수신 확인:
    docker logs ruview | grep UDP
[ ] curl http://RPI_IP:3000/api/v1/sensing/latest → presence 필드 확인
```

---

## Phase 3: 멀티노드 TDM 설정

```
[ ] 2번째 ESP32 플래싱 및 node-id=1 프로비저닝
[ ] 3번째 ESP32 플래싱 및 node-id=2 프로비저닝
[ ] 3개 노드 동시 UDP 수신 확인
[ ] 웹 UI에서 포즈 렌더링 품질 향상 확인
```

---

## Phase 4: GPIO 동작 검증

```
[ ] 브레드보드 배선 완료 (gpio-wiring.md 참고)
[ ] RPi.GPIO 설치: pip3 install RPi.GPIO
[ ] GPIO Self-test 실행:
    python backend/gpio/gpio_controller.py --test
[ ] LED 빨강 점멸 확인 (GPIO 18)
[ ] LED 주황 점멸 확인 (GPIO 23)
[ ] LED 초록 점멸 확인 (GPIO 24)
[ ] Buzzer 경보음 확인 (GPIO 25)
```

---

## Phase 5: 텔레그램 봇 연동

```
[ ] @BotFather에서 봇 생성 및 토큰 확보
[ ] Chat ID 확인
[ ] modes.yaml에 bot_token, chat_id 입력
[ ] 텔레그램 테스트:
    python backend/alert/telegram_alert.py --test
[ ] 텔레그램 앱에서 메시지 수신 확인 (30초 이내)
```

---

## Phase 6: E2E 시나리오 검증

### 침입자 감지 (Mode: intruder)
```
[ ] modes.yaml에서 active_mode: "intruder" 설정
[ ] docker-compose up -d 실행
[ ] ESP32 감지 영역 내 움직임 발생
[ ] 5초 내 텔레그램 메시지 수신 확인: "⚠️ [침입 감지]"
[ ] LED 빨강 점멸 + Buzzer 3회 확인
```

### 낙상 감지 (Mode: senior)
```
[ ] modes.yaml에서 active_mode: "senior" 설정
[ ] 낙상 동작 시뮬레이션 (갑작스럽게 낮은 위치로 이동)
[ ] 텔레그램: "🚨 [낙상 감지]" 수신 확인
[ ] LED 빨강 + Buzzer 연속 동작 확인
```

### 베이비 케어 (Mode: baby)
```
[ ] modes.yaml에서 active_mode: "baby" 설정
[ ] 감지 영역 내 30초간 무호흡 시뮬레이션
[ ] 텔레그램: "🍼 [베이비 케어 — 무호흡]" 수신 확인
```

---

## Fallback 검증 (RPi → Windows 노트북)

```
[ ] RPi5에서 ruview 컨테이너 중지: docker stop ruview
[ ] Windows 노트북에서 Docker Desktop 실행
[ ] 동일 이미지 실행: docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest
[ ] ESP32 재프로비저닝: --target-ip LAPTOP_IP
[ ] 스모크 테스트: python tests/smoke/api_test.py --host LAPTOP_IP
```
