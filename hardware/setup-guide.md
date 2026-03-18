# SeeThrough — Raspberry Pi 5 셋업 가이드

> 작성일: 2026-03-18  
> 참고: [RuView GitHub](https://github.com/ruvnet/RuView)

---

## 1. RPi5 OS 설치

**권장 OS**: Ubuntu Server 22.04 LTS 64-bit (또는 Raspberry Pi OS Lite 64-bit)

```bash
# Raspberry Pi Imager 사용
# → Ubuntu Server 22.04 (64-bit) 선택
# → Advanced Options: SSH 활성화, WiFi 설정
```

---

## 2. 기본 설정

```bash
# SSH 접속 후
sudo apt update && sudo apt upgrade -y

# 시간대 설정 (한국)
sudo timedatectl set-timezone Asia/Seoul

# 고정 IP 설정 (선택사항 — 권장)
# /etc/netplan/01-network.yaml 편집
sudo nano /etc/netplan/01-network.yaml
```

```yaml
# /etc/netplan/01-network.yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: false
      addresses: [192.168.1.100/24]
      gateway4: 192.168.1.1
      nameservers:
        addresses: [8.8.8.8]
```

```bash
sudo netplan apply
```

---

## 3. Docker 설치

```bash
# Docker 공식 설치 스크립트
curl -fsSL https://get.docker.com | sh

# 현재 사용자를 docker 그룹에 추가
sudo usermod -aG docker $USER
newgrp docker

# 설치 확인
docker --version
docker run hello-world
```

---

## 4. RuView Docker 설치 & 기동

```bash
# 이미지 다운로드 (132MB Rust 버전 — 권장)
docker pull ruvnet/wifi-densepose:latest

# 서버 실행 (포트: 3000 REST, 3001 WS, 5005 UDP)
docker run -d \
  --name ruview \
  --restart unless-stopped \
  -p 3000:3000 \
  -p 3001:3001 \
  -p 5005:5005/udp \
  ruvnet/wifi-densepose:latest

# 동작 확인
curl http://localhost:3000/health
# → {"status":"ok",...}

# 웹 UI 접속
# 브라우저에서: http://RPI_IP:3000
```

---

## 5. GPIO 핀 설정 (LED / Buzzer)

```bash
# RPi.GPIO 또는 gpiozero 설치
pip3 install RPi.GPIO gpiozero
```

### 배선 (hardware/gpio-wiring.md 참고)

```
RPi5 핀 배치:
  GPIO 18 (Pin 12) → LED 침입 감지 (빨강)
  GPIO 23 (Pin 16) → LED 시니어/베이비 케어 (주황)
  GPIO 24 (Pin 18) → LED 정상 상태 (초록)
  GPIO 25 (Pin 22) → Buzzer (+)
  GND    (Pin 20)  → 공통 GND
  
저항: LED 각각 220Ω 직렬 연결
Buzzer: 능동 부저 (3.3V 동작)
```

---

## 6. Python 의존성 설치

```bash
cd /path/to/SeeThrough/backend
pip3 install -r requirements.txt
```

---

## 7. 부팅 시 자동 실행 설정

```bash
# docker-compose 자동 시작
cd /path/to/SeeThrough/backend
docker-compose up -d

# systemd 서비스 등록 (선택)
sudo nano /etc/systemd/system/seethrough.service
```

```ini
[Unit]
Description=SeeThrough Alert Bridge
After=docker.service
Requires=docker.service

[Service]
WorkingDirectory=/path/to/SeeThrough/backend
ExecStart=docker-compose up
ExecStop=docker-compose down
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable seethrough
sudo systemctl start seethrough
```

---

## Fallback: Windows 노트북으로 전환

RPi5 성능 부족 시:

```bash
# 1. RPi5에서 RuView 중지
docker stop ruview

# 2. Windows 노트북에서 Docker Desktop으로 동일 이미지 실행
# → Windows PowerShell:
docker run -p 3000:3000 -p 3001:3001 -p 5005:5005/udp ruvnet/wifi-densepose:latest

# 3. ESP32 재프로비저닝 (target-ip를 노트북 IP로 변경)
# → hardware/esp32-flash-guide.md 참고
```
