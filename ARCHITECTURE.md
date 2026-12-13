# Axiom Forge 아키텍처

## 대량 생성에서 제약을 적용하는 위치

이 문서는 목표 구조와 참조 구현의 경계를 설명한다. [README](README.md)의 예시와 [로드맵](ROADMAP.md)을 함께 참조한다.

| 단계 | 책임 | 검사할 실패 사례 |
| --- | --- | --- |
| 01_parse | 원본, 허용 목록, 참조 데이터와 규칙 버전을 고정한다. | 없는 버전이나 허용되지 않은 입력 |
| 02_build | ID 등 시스템이 정할 값과 LLM이 제안할 필드를 분리한다. | 모델에 고정 필드의 결정권을 넘긴 경우 |
| 03_render | 허용 범위에서 모델 또는 결정론적 생성기가 후보를 출력한다. | 원래 배정한 ID 변경, 허용 목록 밖의 참조 |
| Local | 최종 출력에 계약과 항목별 의미 검사를 적용한다. | 형식은 맞지만 필드 조합이 모순되는 경우 |
| Global | 기존 데이터와 새 후보의 선언을 모아 관계를 검증한다. | 다른 묶음과의 ID 중복, 금지된 순환, 미해결 참조 |

생성 전에 허용 범위를 좁혀도 모델 출력은 다시 검사한다. 미검사 항목은 채택 대기 상태로 둔다. 여러 항목이 얽힌 충돌은 관련 ID를 함께 보고하고, 수정한 후보를 합친 뒤 다시 검증한다. 재생성은 별도 실행으로 기록하며 제작 DAG에 역방향 의존성을 추가하지 않는다.

LLM 호출 결과의 재현성과 검증 결과의 재현성을 구분한다. 원본 후보와 규칙·참조 버전이 같으면 모델 재호출 없이 동일한 검증을 수행하는 것이 목표다. 현재 참조 Linker의 실행 범위는 아래 4절을 따른다.

## 1. Node Dependency Graph (DAG)

본 **Template** 내 모든 **Node**는 엄격한 단방향 DAG(Directed Acyclic Graph)로 연결됩니다.
제작 순서의 순환은 금지되며, 하위 **Node**는 상위 **Node**의 `pipeline/` 내부 코드가 아닌 `artifacts/`에 출력된 읽기 전용 **Artifact**만 참조합니다.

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

- [ ] **GI-06 (Reference Policy):** 미등록 관계를 거부하고, 동일한 비순환 그룹에 속하는 모든 관계를 합쳐 순환을 검사합니다.

## 4. 그래프별 경계

| 그래프 | 규칙 | 예 |
| --- | --- | --- |
| 제작 의존성 | 완성된 입력을 기다리는 관계만 Upstream으로 등록. 항상 DAG | 원본 → 정규화 → 출력 |
| 데이터 참조 | 사전 선언된 ID로 연결. 승인된 관계만 상호·자기 참조 가능 | 구성원과 조직, 양방향 이동 |
| 실행 상태 전이 | 제품이 반복, 중단, 복구 조건을 정함 | 입력 대기 → 처리 → 입력 대기 |

Node는 원시 입력 또는 상위 선언에서 ID를 얻고 자기 출력에 참조만 기록합니다. 같은 빌드의 최종 심볼 테이블이나 이전 빌드의 잔여물을 입력으로 사용하지 않습니다. 대상의 완성된 내용까지 필요하면 공통 선언을 먼저 분리합니다. Linker는 모든 선언을 수집한 뒤 참조를 해석합니다. 순환 허용은 다른 Node 코드 접근 권한을 주지 않습니다.

관계 정책은 Control Plane에서 관리합니다. GI-01/02/04/06의 참조 구현 범위는 [Linker 명세](global/linker/README.md)를 따릅니다. 체크박스는 제품 전체 검사 연결 여부를 표시합니다.
