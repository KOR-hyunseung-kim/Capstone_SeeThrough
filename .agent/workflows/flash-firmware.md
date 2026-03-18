---
description: ESP32-S3 CSI 노드 펌웨어 플래싱 & WiFi 프로비저닝
---

# /flash-firmware — ESP32-S3 펌웨어 플래싱

## 사전 준비

1. Python esptool 설치
```bash
pip install esptool
```

2. RuView 저장소 클론 (provision.py 사용)
```bash
git clone https://github.com/ruvnet/RuView.git
cd RuView
```

3. 사전빌드 바이너리 다운로드
   - [v0.5.0-esp32](https://github.com/ruvnet/RuView/releases/tag/v0.5.0-esp32) 다운로드
   - 파일: `bootloader.bin`, `partition-table.bin`, `ota_data_initial.bin`, `esp32-csi-node.bin`

## Step 1: 포트 확인

```bash
# Windows
# 장치 관리자 → 포트(COM & LPT) 확인 (예: COM7)

# macOS/Linux
ls /dev/tty*  # /dev/ttyUSB0 또는 /dev/ttyACM0
```

## Step 2: 펌웨어 플래싱 (8MB 보드)

```bash
python -m esptool --chip esp32s3 --port COM7 --baud 460800 \
  write_flash --flash-mode dio --flash-size 8MB --flash-freq 80m \
  0x0 bootloader.bin \
  0x8000 partition-table.bin \
  0xf000 ota_data_initial.bin \
  0x20000 esp32-csi-node.bin
```

> 4MB 보드인 경우: `partition-table-4mb.bin`, `esp32-csi-node-4mb.bin` 사용

## Step 3: WiFi & RPi IP 프로비저닝

```bash
# RPi5의 IP 주소 확인 후 입력
python firmware/esp32-csi-node/provision.py \
  --port COM7 \
  --ssid "your_wifi_ssid" \
  --password "your_wifi_password" \
  --target-ip 192.168.x.x   # RPi5 IP
```

## Step 4: 멀티노드 설정 (3개 이상 권장)

```bash
# Node 0 (첫 번째 ESP32)
python provision.py --port COM7 \
  --ssid "YourWiFi" --password "secret" --target-ip RPI_IP \
  --node-id 0 --tdm-slot 0 --tdm-total 3

# Node 1 (두 번째 ESP32)
python provision.py --port COM8 \
  --ssid "YourWiFi" --password "secret" --target-ip RPI_IP \
  --node-id 1 --tdm-slot 1 --tdm-total 3

# Node 2 (세 번째 ESP32)
python provision.py --port COM9 \
  --ssid "YourWiFi" --password "secret" --target-ip RPI_IP \
  --node-id 2 --tdm-slot 2 --tdm-total 3
```

## Step 5: 동작 확인

```bash
# RPi5에서 RuView 서버 실행 후
curl http://RPI_IP:3000/api/v1/sensing/latest
# → {"presence": true/false, "persons": [...]} 확인
```

## Fallback (노트북 연산)

속도 문제 발생 시 `--target-ip`를 Windows 노트북 IP로 변경 후 재프로비저닝:
```bash
python provision.py --port COM7 \
  --ssid "YourWiFi" --password "secret" \
  --target-ip LAPTOP_IP
```

## 참고

- [hardware/esp32-flash-guide.md](../../hardware/esp32-flash-guide.md)
- [RuView ESP32 Firmware README](https://github.com/ruvnet/RuView/blob/main/firmware/esp32-csi-node/README.md)
