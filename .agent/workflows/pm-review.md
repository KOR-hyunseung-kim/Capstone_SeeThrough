---
description: PM 에이전트 - 프로젝트 요구사항 및 로드맵 검토
---

# /pm-review — 요구사항 & 로드맵 검토

## Step 1: 현재 문서 상태 확인

```bash
cat docs/spec/product-requirements.md
cat docs/spec/use-cases.md
cat docs/roadmap.md
```

## Step 2: 마일스톤 진행 상황 점검

```bash
# 완료된 Phase 확인
grep -E "\[x\]|\[/\]" docs/roadmap.md
```

## Step 3: 요구사항 변경사항 반영

- `docs/spec/product-requirements.md` 업데이트
- `docs/spec/use-cases.md` 시나리오 보완
- `docs/roadmap.md` 일정 조정

## 체크리스트

- [ ] 3개 사용 시나리오 모두 정의됨 (침입자/시니어/베이비)
- [ ] 각 시나리오별 알림 임계값 정의됨
- [ ] 하드웨어 구성과 소프트웨어 구성 일치
- [ ] Fallback 시나리오 (RPi → 노트북) 문서화됨
