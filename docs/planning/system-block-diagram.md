# SeeThrough — 전체 시스템 블록도 (초안)

> 작성일: 2026-03-11
> 참고: [RuView 오픈소스](https://github.com/ruvnet/RuView) (WiFi DensePose 기반 Edge AI 시스템)

---

## 시스템 개요

SeeThrough는 **WiFi CSI 신호 → 신호처리 → AI 추론 → 시각화**의 파이프라인으로 동작합니다.
카메라 없이 WiFi 전파의 채널 상태 정보(CSI)만을 이용해 실내 인체를 감지합니다.

---

## 전체 시스템 블록도

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SeeThrough System                            │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    Layer 1: 신호 수집 계층                    │   │
│  │                                                              │   │
│  │   ┌──────────┐    WiFi     ┌──────────┐  ┌──────────┐       │   │
│  │   │  AP /    │  2.4/5GHz  │ ESP32-S3 │  │ ESP32-S3 │       │   │
│  │   │  Router  │ ──────────▶│  Node 1  │  │  Node 2  │  ...  │   │
│  │   │(TP-Link) │            │  (RX)    │  │  (RX)    │       │   │
│  │   └──────────┘            └────┬─────┘  └────┬─────┘       │   │
│  │        TX                      │ CSI Raw       │ CSI Raw     │   │
│  │   (Beacon 송신)                │ UDP/Serial    │             │   │
│  └────────────────────────────────┼───────────────┼─────────────┘   │
│                                   │               │                 │
│  ┌────────────────────────────────▼───────────────▼─────────────┐   │
│  │                    Layer 2: 엣지 처리 계층                    │   │
│  │                  (Raspberry Pi 5 / Jetson)                   │   │
│  │                                                              │   │
│  │   ┌─────────────────────────────────────────────────────┐   │   │
│  │   │                  CSI Collector                      │   │   │
│  │   │          (UDP 수신 / Serial 파싱, 버퍼링)            │   │   │
│  │   └────────────────────┬────────────────────────────────┘   │   │
│  │                        │ Raw CSI Frames                      │   │
│  │   ┌────────────────────▼────────────────────────────────┐   │   │
│  │   │               Signal Processor                      │   │   │
│  │   │   • 진폭/위상 추출 (Amplitude & Phase)               │   │   │
│  │   │   • 노이즈 필터링 (Hampel, Butterworth)              │   │   │
│  │   │   • TDM 슬롯 동기화 (다중 노드 시분할)               │   │   │
│  │   │   • Feature Vector 생성                             │   │   │
│  │   └────────────────────┬────────────────────────────────┘   │   │
│  │                        │ Feature Vector                      │   │
│  │   ┌────────────────────▼────────────────────────────────┐   │   │
│  │   │               AI Inference Engine                   │   │   │
│  │   │   • 존재 감지  (Presence Detection)                 │   │   │
│  │   │   • 자세 추정  (Pose Estimation / DensePose)        │   │   │
│  │   │   • 활동 분류  (Activity Recognition)               │   │   │
│  │   │   • 바이탈 사인 (호흡 / 심박 추정, 선택)            │   │   │
│  │   │   Framework: PyTorch / ONNX Runtime                 │   │   │
│  │   └────────────────────┬────────────────────────────────┘   │   │
│  │                        │ Inference Result (JSON)             │   │
│  │   ┌────────────────────▼────────────────────────────────┐   │   │
│  │   │            API / Streaming Server                   │   │   │
│  │   │        FastAPI (REST) + WebSocket                   │   │   │
│  │   │        Port: 8000 (REST), 8001 (WS)                 │   │   │
│  │   └────────────────────┬────────────────────────────────┘   │   │
│  └───────────────────────────────────────────────────────────────┘  │
│                            │                                         │
│  ┌─────────────────────────▼───────────────────────────────────┐   │
│  │                   Layer 3: 시각화 / 클라이언트 계층          │   │
│  │                                                              │   │
│  │   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   │   │
│  │   │  Web Dashboard│  │  모바일 앱   │   │  로컬 디스플레이│  │   │
│  │   │ (React/Three.js) │  (선택사항)  │   │ (RPi HDMI)   │   │   │
│  │   │  실시간 포즈  │  │  알림 수신   │   │  현장 모니터링│   │   │
│  │   │  3D 렌더링   │  └──────────────┘   └──────────────┘   │   │
│  │   └──────────────┘                                          │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 데이터 흐름 다이어그램

```
[WiFi AP]
    │ 2.4GHz 비컨 / 데이터 프레임 전송
    ▼
[ESP32-S3 RX 노드 × N]
    │ CSI Raw (진폭·위상 행렬, 56 subcarrier × antenna)
    │ 전송 방식: UDP over Ethernet / USB Serial
    ▼
[CSI Collector]
    │ 패킷 파싱, 타임스탬프 부착, 링버퍼 저장
    ▼
[Signal Processor]
    │ ① 진폭/위상 정규화
    │ ② 이상치 제거 (Hampel Filter)
    │ ③ 저역 통과 필터 (Butterworth 20Hz)
    │ ④ 슬라이딩 윈도우 특징 벡터 추출
    ▼
[AI Inference]
    │ ① Presence: Binary (있음/없음)
    │ ② Pose: 17 keypoints (COCO 형식)
    │ ③ Activity: [정지, 보행, 낙상, 앉기, …]
    ▼
[API Server]
    │ REST: GET /status, GET /pose, GET /activity
    │ WebSocket: ws://host:8001/stream (20fps)
    ▼
[Dashboard / Client]
    ✓ 실시간 포즈 3D 시각화
    ✓ 이벤트 로그 (낙상 감지 등)
    ✓ 히스토리 재생
```

---

## 컴포넌트별 역할 요약

| 계층 | 컴포넌트 | 기술 스택 | 담당 역할 |
|------|----------|-----------|-----------|
| 수집 | ESP32-S3 노드 | ESP-IDF / Arduino | WiFi CSI 측정 및 전송 |
| 수집 | WiFi AP | TP-Link 공유기 | CSI 트리거 신호(비컨) 생성 |
| 처리 | CSI Collector | Python / Rust | 패킷 수신, 파싱, 버퍼링 |
| 처리 | Signal Processor | Python (NumPy/SciPy) | 노이즈 제거, 특징 추출 |
| 추론 | AI Engine | PyTorch / ONNX | 존재·자세·활동 추론 |
| 서비스 | API Server | FastAPI | REST/WebSocket 제공 |
| 시각화 | Web Dashboard | React + Three.js | 3D 포즈 시각화 |

---

## 주요 인터페이스 정의 (초안)

```
REST Endpoints
  GET  /api/v1/status          → 시스템 상태
  GET  /api/v1/presence        → 현재 존재 여부
  GET  /api/v1/pose/latest     → 최신 자세 키포인트
  GET  /api/v1/activity/latest → 최신 활동 분류
  GET  /api/v1/history?from=&to= → 기간별 이력

WebSocket
  ws://host:8001/stream
    payload: { "timestamp": ..., "pose": [...], "activity": "...", "presence": true }
```

---

## 미결 사항 (TBD)

- [ ] 노드 수 확정 (최소 2개 권장, 3개 이상 시 공간 해상도 향상)
- [ ] CSI 전송 방식 확정 — USB Serial vs UDP over WiFi
- [ ] 모델 선택 — DensePose fine-tuning vs 경량 커스텀 모델
- [ ] 바이탈 사인 측정 기능 포함 여부
- [ ] 모바일 클라이언트 개발 범위

---

## 참고 문서

- [RuView GitHub](https://github.com/ruvnet/RuView)
- [RuView Build Guide](https://github.com/ruvnet/RuView/blob/main/docs/build-guide.md)
- [WiFi DensePose (CMU 논문)](https://arxiv.org/abs/2203.03100)
- ESP32-S3 Technical Reference Manual
