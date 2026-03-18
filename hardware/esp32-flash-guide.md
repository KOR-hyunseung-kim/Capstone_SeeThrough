# SeeThrough — ESP32-S3 플래싱 & 프로비저닝 가이드

> 작성일: 2026-03-18  
> 참고: [RuView ESP32 Releases](https://github.com/ruvnet/RuView/releases)

---

## 사전 준비

```bash
pip install esptool
```

---

## 1. 바이너리 다운로드

[GitHub Releases](https://github.com/ruvnet/RuView/releases/tag/v0.5.0-esp32) 에서 다운로드:

**8MB 보드 (대부분의 ESP32-S3-DevKitC-1)**:
- `bootloader.bin`
- `partition-table.bin`
- `ota_data_initial.bin`
- `esp32-csi-node.bin`

**4MB 보드 (ESP32-S3 SuperMini 등)**:
- `bootloader.bin`
- `partition-table-4mb.bin`
- `ota_data_initial.bin`
- `esp32-csi-node-4mb.bin`

---

## 2. 플래싱

### Windows (CMD/PowerShell)

```powershell
# 포트 확인: 장치 관리자 → 포트(COM & LPT)
# 예: COM7, COM8, COM9

# 8MB 보드
python -m esptool --chip esp32s3 --port COM7 --baud 460800 `
  write_flash --flash-mode dio --flash-size 8MB --flash-freq 80m `
  0x0 bootloader.bin `
  0x8000 partition-table.bin `
  0xf000 ota_data_initial.bin `
  0x20000 esp32-csi-node.bin
```

### macOS / Linux

```bash
# 포트 확인
ls /dev/tty*   # /dev/ttyUSB0 또는 /dev/ttyACM0

python -m esptool --chip esp32s3 --port /dev/ttyUSB0 --baud 460800 \
  write_flash --flash-mode dio --flash-size 8MB --flash-freq 80m \
  0x0 bootloader.bin \
  0x8000 partition-table.bin \
  0xf000 ota_data_initial.bin \
  0x20000 esp32-csi-node.bin
```

> 플래싱 중 오류 시: BOOT 버튼 누른 채로 연결 후 재시도

---

## 3. WiFi & RPi5 IP 프로비저닝

```bash
# RuView 저장소 클론 (provision.py 필요)
git clone https://github.com/ruvnet/RuView.git
cd RuView

# 단일 노드 프로비저닝
python firmware/esp32-csi-node/provision.py \
  --port COM7 \
  --ssid "공유기SSID" \
  --password "비밀번호" \
  --target-ip 192.168.1.100   # RPi5 고정 IP
```

---

## 4. 멀티노드 TDM 설정 (3개 권장)

공간 해상도 향상을 위해 3개 이상 노드를 시분할 모드로 설정:

```bash
# Node 0
python firmware/esp32-csi-node/provision.py \
  --port COM7 --ssid "WiFi" --password "PW" --target-ip RPI_IP \
  --node-id 0 --tdm-slot 0 --tdm-total 3

# Node 1
python firmware/esp32-csi-node/provision.py \
  --port COM8 --ssid "WiFi" --password "PW" --target-ip RPI_IP \
  --node-id 1 --tdm-slot 1 --tdm-total 3

# Node 2
python firmware/esp32-csi-node/provision.py \
  --port COM9 --ssid "WiFi" --password "PW" --target-ip RPI_IP \
  --node-id 2 --tdm-slot 2 --tdm-total 3
```

---

## 5. 프로비저닝 확인

```bash
# RPi5에서 RuView 서버 실행 후
curl http://RPI_IP:3000/api/v1/sensing/latest

# ESP32 노드 수신 로그 확인
docker logs ruview | grep "UDP"
```

---

## 6. ESP32 노드 배치 권장

```
방 배치 예시 (6m × 4m 거실):

  [Node2]─────────────[Node0]
    │                    │
    │       감지 영역     │
    │                    │
  [Node1]──────────── (공유기)
  
- 노드 간격: 2~3m
- 공유기와 노드 사이 시야선 확보
- 벽면 모서리에 배치 시 최적
```

---

## Fallback 재프로비저닝 (노트북으로 전환)

```bash
# Windows 노트북 IP 확인
ipconfig  # IPv4 주소 확인 (예: 192.168.1.50)

# 모든 노드 재프로비저닝
python provision.py --port COM7 --ssid "WiFi" --password "PW" \
  --target-ip 192.168.1.50  # 노트북 IP
```
