# Node Manifest (Control Plane)

> **주의:** 본 파일은 **Control Plane** 소속이며 사용자 또는 승인 내용을 구체화하는 설계 담당자만 작성·수정할 수 있습니다.
> 신규 **Node** 생성 시 `nodes/_template/`을 `nodes/<node-id>/`로 복제한 뒤 아래 플레이스홀더를 채우고 `ARCHITECTURE.md`에 등록하세요.

---

## 1. 기본 정보

- **Node ID:** `<node-id>`
- **DAG Level:** `<0 | 1 | 2 | ...>`
- **1줄 책임:** `<이 Node가 수행하는 단일 책임을 1줄로 명세>`

---

## 2. 의존성 (Upstream)

하위 **Node**는 상위 **Node**의 `pipeline/` 내부 코드가 아닌 아래 명시된 읽기 전용 **Artifact** 경로만 참조해야 합니다.

| Upstream Node ID | 참조 Artifact 경로 (Read Only) | 참조 목적 |
| :--- | :--- | :--- |
| `none` | — | — |

---

## 3. 입출력 경로 (I/O Specification)

- **입력 경로 (Read Only):** `<원시 입력 경로 또는 상위 Node의 artifacts/<upstream-node>/>`
- **출력 Artifact 경로 (Write):** `artifacts/<node-id>/`
- **Contract 스키마:** `nodes/<node-id>/contract.schema.json`
- **Local Invariant 위치:** `nodes/<node-id>/invariants/`

---

## 4. Pipeline 단계 구성 (Execution Plane)

에이전트는 `AGENTS.md`의 **Scope Isolation** 원칙에 따라 아래 3단계 **Pipeline** 내부만 구현합니다.

1. `pipeline/01_parse/` **[Symbolic]:** 원시 입력 및 상위 Artifact를 정형 데이터로 파싱
2. `pipeline/02_build/` **[Symbolic]:** `global/axioms.schema.json` 및 규칙 기반으로 구조화된 뼈대를 생성하고 결정론적 제약 검증 수행
3. `pipeline/03_render/` **[Neuro 또는 결정론적 출력]:** 검증된 뼈대를 바탕으로 최종 산출물을 렌더링하여 `artifacts/<node-id>/`로 출력


## 5. 참조와 실행 정책

- 내보내는 심볼 및 버전 표기 방식 — 미정
- 참조 관계 이름과 전역 순환 정책 그룹 — 미정
- ID 선언 입력과 실제 제작 선행 조건 — 별도 기재
- 개발 중 AI 사용 및 출력 고정 방법, 배포 환경의 모델 의존성 — 제품별 기재

## 6. LLM 데이터 생성 제약

- 생성 단위와 묶음 크기, 채택·기각 표본 및 판단 이유 — 미정
- 시스템이 고정할 값과 모델이 제안할 필드, 허용 목록 및 출처 버전 — 미정
- 최종 후보에 적용할 계약과 한 항목 안의 의미 검사 — 미정
- 기존 데이터셋과 통합할 때 검사할 중복·참조·관계 정책 — 미정
- 자동 검사 범위 밖의 품질 기준과 사람의 검토 방법 — 미정
- 실패 시 보류·재생성 범위와 비용 한도, 다시 검사할 대상 — 미정
- 모델 재호출 없이 검사하기 위해 보존할 입력·후보·규칙 버전 — 미정
