#!/usr/bin/env python3
"""
SeeThrough — 텔레그램 알림 브리지
RuView WebSocket을 구독하여 이벤트 감지 시 텔레그램 메시지를 전송합니다.

설정: backend/config/modes.yaml
"""

import asyncio
import json
import logging
import argparse
import time
from datetime import datetime
from pathlib import Path

import websockets
import yaml
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ── 설정 로드 ───────────────────────────────────────────────
CONFIG_PATH = Path(__file__).parent.parent / "config" / "modes.yaml"

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

# ── 텔레그램 전송 ───────────────────────────────────────────
def send_telegram(token: str, chat_id: str, message: str):
    """텔레그램 봇 API로 메시지 전송"""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        logger.info(f"텔레그램 전송 완료: {message[:50]}...")
    except Exception as e:
        logger.error(f"텔레그램 전송 실패: {e}")

# ── 이벤트 판단 ─────────────────────────────────────────────
class EventDetector:
    def __init__(self, config: dict):
        self.config = config
        self.mode = config.get("active_mode", "intruder")
        self.mode_cfg = config["modes"][self.mode]
        self.cooldown = config.get("alert_cooldown_seconds", 30)
        self._last_alert: dict[str, float] = {}

    def _can_alert(self, event_type: str) -> bool:
        """쿨다운 체크"""
        now = time.time()
        last = self._last_alert.get(event_type, 0)
        if now - last >= self.cooldown:
            self._last_alert[event_type] = now
            return True
        return False

    def process(self, data: dict) -> list[str]:
        """감지 데이터를 분석하여 발생한 이벤트 목록 반환"""
        events = []
        presence = data.get("presence", False)
        activity = data.get("activity", "")
        breathing = data.get("vital_signs", {}).get("breathing_rate", None)
        
        mode = self.mode
        cfg = self.mode_cfg

        if mode == "intruder":
            # 침입자 감지: presence 감지 시
            if presence and self._can_alert("intrusion"):
                now_str = datetime.now().strftime("%H:%M")
                events.append(
                    f"⚠️ <b>[침입 감지]</b>\n"
                    f"현재 시각 {now_str}에 움직임이 감지됐습니다.\n"
                    f"즉시 확인하세요!"
                )

        elif mode == "senior":
            # 낙상 감지
            if activity == "fall" and self._can_alert("fall"):
                events.append(
                    "🚨 <b>[낙상 감지]</b>\n"
                    "낙상이 의심됩니다. 즉시 확인하세요!"
                )
            # 장시간 무움직임
            still_min = cfg.get("still_alert_minutes", 10)
            if activity == "still_long" and self._can_alert("still"):
                events.append(
                    f"⏰ <b>[무움직임 경보]</b>\n"
                    f"{still_min}분 이상 움직임이 없습니다."
                )
            # 바이탈 이상
            if breathing is not None:
                low, high = cfg.get("breathing_range", [8, 25])
                if not (low <= breathing <= high) and self._can_alert("vital"):
                    events.append(
                        f"💓 <b>[바이탈 이상]</b>\n"
                        f"호흡수 이상 감지: {breathing:.1f} bpm"
                    )

        elif mode == "baby":
            # 무호흡
            apnea_sec = cfg.get("apnea_alert_seconds", 30)
            if activity == "apnea" and self._can_alert("apnea"):
                events.append(
                    f"🍼 <b>[베이비 케어 — 무호흡]</b>\n"
                    f"{apnea_sec}초 이상 호흡이 감지되지 않습니다!\n"
                    "즉시 확인하세요!"
                )
            # 수면 영역 이탈
            if activity == "zone_exit" and self._can_alert("zone_exit"):
                events.append(
                    "📌 <b>[베이비 케어 — 이탈]</b>\n"
                    "아기가 수면 구역을 벗어났습니다."
                )

        return events

# ── 메인 루프 ────────────────────────────────────────────────
async def main(host: str, test_mode: bool = False):
    config = load_config()
    token = config["telegram"]["bot_token"]
    chat_id = config["telegram"]["chat_id"]
    ws_url = f"ws://{host}:3001/ws/sensing"

    if test_mode:
        logger.info("테스트 모드: 텔레그램 연결 확인 중...")
        send_telegram(token, chat_id,
                      "✅ <b>[SeeThrough]</b> 텔레그램 봇 연결 테스트 성공!")
        return

    detector = EventDetector(config)
    logger.info(f"WebSocket 연결: {ws_url} (모드: {config.get('active_mode')})")

    while True:
        try:
            async with websockets.connect(ws_url) as ws:
                logger.info("WebSocket 연결 성공")
                async for raw in ws:
                    data = json.loads(raw)
                    alerts = detector.process(data)
                    for msg in alerts:
                        send_telegram(token, chat_id, msg)
                        logger.info(f"알림 발송: {msg[:60]}")
        except Exception as e:
            logger.warning(f"연결 끊김({e}), 5초 후 재연결...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SeeThrough 텔레그램 알림 브리지")
    parser.add_argument("--host", default="localhost", help="RuView 서버 IP/hostname")
    parser.add_argument("--test", action="store_true", help="텔레그램 연결 테스트")
    args = parser.parse_args()
    asyncio.run(main(args.host, args.test))
