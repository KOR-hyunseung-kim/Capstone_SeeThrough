#!/usr/bin/env python3
"""
SeeThrough — GPIO 제어 모듈 (Raspberry Pi 5)
RuView WebSocket 이벤트에 따라 LED와 Buzzer를 제어합니다.

GPIO 핀 배치:
  GPIO 18 → LED 빨강 (침입 감지)
  GPIO 23 → LED 주황 (시니어/베이비 케어 경보)
  GPIO 24 → LED 초록 (정상 상태)
  GPIO 25 → Buzzer
"""

import asyncio
import json
import logging
import time
import argparse

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    logging.warning("RPi.GPIO 없음 — 시뮬레이션 모드로 실행")

import websockets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [GPIO] %(message)s"
)
logger = logging.getLogger(__name__)

# ── 핀 정의 ─────────────────────────────────────────────────
PIN_LED_RED    = 18   # 침입 감지 (빨강)
PIN_LED_ORANGE = 23   # 시니어/베이비 경보 (주황)
PIN_LED_GREEN  = 24   # 정상 (초록)
PIN_BUZZER     = 25   # 부저

ALL_PINS = [PIN_LED_RED, PIN_LED_ORANGE, PIN_LED_GREEN, PIN_BUZZER]

# ── GPIO 초기화 ──────────────────────────────────────────────
def gpio_setup():
    if not GPIO_AVAILABLE:
        return
    GPIO.setmode(GPIO.BCM)
    for pin in ALL_PINS:
        GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)
    logger.info("GPIO 초기화 완료")

def gpio_cleanup():
    if not GPIO_AVAILABLE:
        return
    GPIO.cleanup()

def pin_set(pin: int, value: bool):
    if GPIO_AVAILABLE:
        GPIO.output(pin, GPIO.HIGH if value else GPIO.LOW)
    else:
        logger.info(f"[SIM] GPIO {pin} → {'HIGH' if value else 'LOW'}")

def all_off():
    for pin in ALL_PINS:
        pin_set(pin, False)

# ── LED/Buzzer 패턴 ──────────────────────────────────────────
def blink(pin: int, count: int = 3, interval: float = 0.3):
    """LED 또는 Buzzer 점멸"""
    for _ in range(count):
        pin_set(pin, True)
        time.sleep(interval)
        pin_set(pin, False)
        time.sleep(interval)

def alert_intruder():
    """침입 감지: 빨강 LED 빠른 점멸 + Buzzer 3회"""
    logger.info("🚨 침입 경보 발동")
    for _ in range(3):
        blink(PIN_LED_RED, count=2, interval=0.15)
        blink(PIN_BUZZER, count=1, interval=0.2)

def alert_fall():
    """낙상 감지: 빨강 LED 지속 + Buzzer 연속"""
    logger.info("🚨 낙상 경보 발동")
    pin_set(PIN_LED_RED, True)
    blink(PIN_BUZZER, count=5, interval=0.3)
    time.sleep(2)
    all_off()

def alert_vital():
    """바이탈 이상: 주황 LED 점멸"""
    logger.info("⚠️ 바이탈 이상 경보")
    blink(PIN_LED_ORANGE, count=5, interval=0.5)

def alert_baby():
    """베이비 케어 경보: 주황 LED + Buzzer 2회"""
    logger.info("🍼 베이비 케어 경보")
    blink(PIN_LED_ORANGE, count=3, interval=0.4)
    blink(PIN_BUZZER, count=2, interval=0.3)

def status_normal():
    """정상 상태: 초록 LED 1회 짧게"""
    pin_set(PIN_LED_GREEN, True)
    time.sleep(0.5)
    pin_set(PIN_LED_GREEN, False)

# ── Self-test ────────────────────────────────────────────────
def self_test():
    """GPIO 자가진단: 모든 LED와 Buzzer 순서대로 테스트"""
    logger.info("GPIO Self-test 시작")
    pins = {
        "LED 빨강 (GPIO 18)": PIN_LED_RED,
        "LED 주황 (GPIO 23)": PIN_LED_ORANGE,
        "LED 초록 (GPIO 24)": PIN_LED_GREEN,
        "Buzzer (GPIO 25)":   PIN_BUZZER,
    }
    for name, pin in pins.items():
        logger.info(f"  테스트 중: {name}")
        blink(pin, count=2, interval=0.3)
        time.sleep(0.3)
    logger.info("GPIO Self-test 완료 ✓")

# ── WebSocket 이벤트 처리 ────────────────────────────────────
async def gpio_ws_loop(host: str):
    ws_url = f"ws://{host}:3001/ws/sensing"
    logger.info(f"WebSocket 연결: {ws_url}")

    while True:
        try:
            async with websockets.connect(ws_url) as ws:
                async for raw in ws:
                    data = json.loads(raw)
                    activity = data.get("activity", "")
                    presence = data.get("presence", False)

                    if activity == "fall":
                        await asyncio.to_thread(alert_fall)
                    elif activity in ("intrusion",) or (
                        data.get("mode") == "intruder" and presence
                    ):
                        await asyncio.to_thread(alert_intruder)
                    elif activity in ("apnea", "zone_exit"):
                        await asyncio.to_thread(alert_baby)
                    elif activity == "vital_abnormal":
                        await asyncio.to_thread(alert_vital)
                    elif not presence:
                        await asyncio.to_thread(status_normal)

        except Exception as e:
            logger.warning(f"연결 끊김({e}), 5초 후 재연결...")
            await asyncio.sleep(5)

# ── Entry Point ──────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SeeThrough GPIO 제어")
    parser.add_argument("--host", default="localhost", help="RuView 서버 IP")
    parser.add_argument("--test", action="store_true", help="GPIO Self-test 실행")
    args = parser.parse_args()

    gpio_setup()
    try:
        if args.test:
            self_test()
        else:
            asyncio.run(gpio_ws_loop(args.host))
    finally:
        gpio_cleanup()
