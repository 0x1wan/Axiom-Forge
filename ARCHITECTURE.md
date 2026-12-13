# ARCHITECTURE.md — 1페이지 시스템 지도 (Control Plane)

본 문서는 이 **Template**에서 관리되는 전체 **Node**의 단방향 DAG 구조, **Node Registry**, 그리고 활성화된 **Global Invariant**를 단일 페이지로 명세합니다.
본 문서는 **Control Plane** 소속이며 사용자만 수정할 수 있습니다. 모든 용어는 [README.md](./README.md)의 **Official Glossary (공식 용어집)**를 따릅니다.

---

## 1. Node Dependency Graph (DAG)

본 **Template** 내 모든 **Node**는 엄격한 단방향 DAG(Directed Acyclic Graph)로 연결됩니다.
순환 참조는 금지되며, 하위 **Node**는 상위 **Node**의 `pipeline/` 내부 코드가 아닌 `artifacts/`에 출력된 읽기 전용 **Artifact**만 참조합니다.

```text
# Level 0 (Root Nodes — 외부 원시 입력만 소비, Upstream Node 없음)
#   [<level-0-node-a>]    [<level-0-node-b>]
#           │                     │
#           ▼ (Artifact)          ▼ (Artifact)
# Level 1 (Derived Nodes — Level 0 Artifact 참조)
#   [<level-1-node-a>] ◄──────────┘
#           │
#           ▼ (Artifact)
# Level 2 (Composite Nodes — Level 0/1 Artifact 조합)
#   [<level-2-node-a>]
#           │
#           ▼ (All Node Artifacts)
# Global Linker (global/linker/) ──► artifacts/symbol_table.json
```

> **작성 규칙:** 신규 **Node** 추가 시 위 그래프에 해당 Level과 화살표(Artifact 의존 방향)를 명시한 뒤 아래 **Node Registry**에 등록합니다.

---

## 2. Node Registry

이 표에 등록되지 않은 **Node**는 생성 및 실행할 수 없습니다. (`nodes/_template/`은 복제용 **Template** 뼈대이므로 실행 대상 Node로 등록하지 않습니다.)

| Node | 경로 | 의존성 (Upstream) | 출력 Artifact | 1줄 책임 |
| :--- | :--- | :--- | :--- | :--- |
| *(등록된 Node 없음)* | — | — | — | — |

<!-- 등록 예시 포맷 (실제 Node 추가 시 주석을 해제하지 말고 동일 양식으로 새 행 추가):
| `<node-id>` | `nodes/<node-id>/` | `none` 또는 `<upstream-node-id>` | `artifacts/<node-id>/` | `<해당 Node의 단일 책임을 1줄로 명세>` |
-->

---

## 3. Active Global Invariants

**Verification Gate** 2단계(`global-linker-verification`)에서 전체 **Artifact** 및 `artifacts/symbol_table.json`을 대상으로 강제되는 전역 **Invariant** 목록입니다. 상세 구현 규칙은 [global/invariants/README.md](./global/invariants/README.md)를 참조합니다.

- [ ] **GI-01 (DAG Acyclicity):** 등록된 모든 **Node** 간 의존성 그래프에 순환 참조(Cycle)가 존재하지 않아야 한다.
- [ ] **GI-02 (Registry Consistency):** `nodes/` 하위의 모든 실행 **Node**(`_template/` 제외)는 본 문서의 **Node Registry**에 등록되어 있어야 한다.
- [ ] **GI-03 (Global Axiom Conformance):** 모든 **Node**의 출력 **Artifact**는 `global/axioms.schema.json`에 정의된 공통 공리 및 타입 규격을 준수해야 한다.
- [ ] **GI-04 (Cross-Reference Integrity):** `global/linker/`가 생성한 `artifacts/symbol_table.json` 기준, **Node** 간 모든 교차 참조(심볼 ID)가 유일하고 미해결 참조(Dangling Reference)가 없어야 한다.
- [ ] **GI-05 (Scope Isolation Integrity):** 어떠한 **Node**의 `pipeline/`도 타 **Node**의 `pipeline/` 내부 코드를 직접 참조하지 않아야 한다.
