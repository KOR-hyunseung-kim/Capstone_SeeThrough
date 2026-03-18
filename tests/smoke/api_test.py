#!/usr/bin/env python3
"""
SeeThrough — API 스모크 테스트
RuView 서버가 정상 동작하는지 기본 엔드포인트를 확인합니다.

사용법:
  python api_test.py --host 192.168.1.100
  python api_test.py --host localhost  (Fallback: 노트북)
"""

import argparse
import asyncio
import json
import sys
import time

import requests
import websockets

GREEN = "\033[92m"
RED   = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def ok(msg): print(f"  {GREEN}✓{RESET} {msg}")
def fail(msg): print(f"  {RED}✗{RESET} {msg}")
def info(msg): print(f"  {YELLOW}→{RESET} {msg}")

# ─────────────────────────────────────────────────────────────
# REST API 테스트
# ─────────────────────────────────────────────────────────────
def test_rest(host: str) -> int:
    base = f"http://{host}:3000"
    errors = 0

    tests = [
        ("/health",                    "서버 헬스체크",        "status"),
        ("/api/v1/sensing/latest",     "감지 결과 (latest)",  "presence"),
        ("/api/v1/vital-signs",        "바이탈 사인",          None),
        ("/api/v1/pose/current",       "포즈 추정",            None),
        ("/api/v1/info",               "서버 정보",            None),
    ]

    print(f"\n{'='*50}")
    print(f"REST API 테스트  ({base})")
    print(f"{'='*50}")

    for path, name, required_field in tests:
        url = base + path
        try:
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            if required_field and required_field not in data:
                fail(f"{name} — 응답에 '{required_field}' 필드 없음")
                info(f"응답: {json.dumps(data)[:100]}")
                errors += 1
            else:
                ok(f"{name} — {resp.status_code} OK")
        except requests.exceptions.ConnectionError:
            fail(f"{name} — 연결 실패 ({url})")
            errors += 1
        except requests.exceptions.Timeout:
            fail(f"{name} — 타임아웃")
            errors += 1
        except Exception as e:
            fail(f"{name} — {e}")
            errors += 1

    return errors

# ─────────────────────────────────────────────────────────────
# WebSocket 테스트
# ─────────────────────────────────────────────────────────────
async def test_websocket(host: str) -> int:
    ws_url = f"ws://{host}:3001/ws/sensing"
    print(f"\n{'='*50}")
    print(f"WebSocket 테스트  ({ws_url})")
    print(f"{'='*50}")

    try:
        async with websockets.connect(ws_url, open_timeout=5) as ws:
            info("연결 성공, 첫 프레임 대기 중...")
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=10)
                data = json.loads(raw)
                ok(f"첫 프레임 수신 — presence={data.get('presence')}")
                if "persons" in data:
                    ok(f"persons 필드 확인 — {len(data['persons'])}명 감지")
                return 0
            except asyncio.TimeoutError:
                fail("10초 내 프레임 미수신 — ESP32 연결 확인 필요")
                return 1
    except Exception as e:
        fail(f"WebSocket 연결 실패 — {e}")
        return 1

# ─────────────────────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="SeeThrough 스모크 테스트")
    parser.add_argument("--host", default="localhost", help="RuView 서버 IP")
    args = parser.parse_args()

    print(f"\n{'='*50}")
    print(f"  SeeThrough 스모크 테스트")
    print(f"  대상 호스트: {args.host}")
    print(f"{'='*50}")
    start = time.time()

    errors = 0
    errors += test_rest(args.host)
    errors += asyncio.run(test_websocket(args.host))

    elapsed = time.time() - start
    print(f"\n{'='*50}")
    if errors == 0:
        print(f"{GREEN}✓ 전체 테스트 통과 ({elapsed:.1f}s){RESET}")
    else:
        print(f"{RED}✗ {errors}개 실패 ({elapsed:.1f}s){RESET}")
        print(f"\n체크리스트:")
        print(f"  1. RuView 서버가 실행 중인지 확인: docker ps | grep ruview")
        print(f"  2. ESP32 노드가 같은 네트워크에 연결됐는지 확인")
        print(f"  3. 방화벽 포트 개방: 3000, 3001, 5005/udp")
    print(f"{'='*50}\n")

    sys.exit(1 if errors > 0 else 0)

if __name__ == "__main__":
    main()
