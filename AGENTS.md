# AGENTS.md — 에이전트 헌법 (Control Plane Governance)

본 문서는 이 **Template** 내에서 작업하는 모든 AI 에이전트가 반드시 준수해야 하는 최상위 규칙을 정의합니다.
본 문서에 등장하는 모든 용어는 [README.md](./README.md)의 **Official Glossary (공식 용어집)** 정의를 따릅니다.

---

## 데이터 생성 작업의 우선순위

목표는 LLM으로 대량 생성한 구조화 데이터를 검증 가능한 기준에 따라 채택하는 것입니다. 먼저 소수의 채택·기각 표본에서 고정 필드와 모델 작성 필드, 항목별 규칙과 전체 참조 규칙을 구분합니다. 생성 담당자가 검사를 통과시키려고 규칙을 바꾸지 않습니다. 검증할 때는 실제 생성 결과를 고정하고 어떤 규칙을 실행했는지 기록합니다. 생성 건수, 검사 통과 건수와 최종 채택 건수를 구분합니다.

## 1. 계층별 파일 권한 (Control Plane vs. Execution Plane)

### 1.1 수정 금지 파일 목록 — Control Plane & Verification Gate (사용자 소유)

구현 에이전트는 아래 경로의 어떠한 파일도 직접 생성, 수정, 삭제할 수 없습니다.

- **Control Plane (전역):**
  - `README.md`
  - `AGENTS.md`
  - `ARCHITECTURE.md`
  - `global/axioms.*` (`global/axioms.schema.json`)
  - `global/invariants/*`
- **Control Plane (Template 및 개별 Node):**
  - `nodes/_template/MANIFEST.md`
  - `nodes/_template/contract.*` (`nodes/_template/contract.schema.json`)
  - `nodes/_template/invariants/*`
  - `nodes/<node-id>/MANIFEST.md`
  - `nodes/<node-id>/contract.*` (`nodes/<node-id>/contract.schema.json`)
  - `nodes/<node-id>/invariants/*`
- **Verification Gate:**
  - `.github/workflows/verify.yml`

### 1.2 수정 가능 파일 목록 — Execution Plane (에이전트 자율 구현 영역)

에이전트는 작업으로 명시적으로 할당된 범위에 한하여 아래 경로 내부만 자유롭게 구현·수정할 수 있습니다.

- **Node 단위 작업 시:** 할당된 단일 Node의 `nodes/<target-node>/pipeline/*` (`01_parse/`, `02_build/`, `03_render/`)
- **Linker 단위 작업 시 (명시적 위임에 한함):** `global/linker/*`

---

## 2. Control Plane 변경 프로토콜 (변경 제안서 강제)

사용자가 규칙을 소유합니다. 위임받은 설계 담당 AI는 확정된 의미를 문서, 계약, 스키마, 불변식으로 옮기고 근거와 영향을 기록할 수 있습니다. 규칙 자체의 변경, 검증 완화, 권한 확대 및 충돌은 사용자의 명시적 승인을 받은 뒤 반영합니다. 이미 승인된 내용은 재승인하지 않습니다. 구현 담당자는 자신의 검사 기준을 변경할 수 없습니다. 아래 표는 구현 담당자에게 적용됩니다. 변경이 필요한 부분은 제안하고 영향 없는 작업을 계속합니다.

```markdown
### [Control Plane 변경 제안서]
- **대상 파일:** `<수정이 필요한 Control Plane 파일 경로>`
- **변경 사유:** `<현재 규격/Contract/Invariant의 충돌 또는 누락 사유>`
- **제안 변경 내용:** `<구체적 변경 초안>`
- **영향 범위:** `<영향을 받는 Node, Artifact, Local/Global Invariant 목록>`
- **상태:** 사용자 승인 대기 중 (승인 전까지 파일 수정 보류)
```

---

## 3. Scope Isolation Matrix (작업 반경 격리 규칙)

특정 대상 Node(`<target-node>`)의 **Pipeline** 구현을 위임받은 에이전트의 파일 접근 권한은 아래 표로 엄격히 격리됩니다.

| 대상 경로 (영역) | 권한 | 계층 / 비고 |
| :--- | :--- | :--- |
| `nodes/<target-node>/pipeline/*` | **Read / Write** | **Execution Plane** — 유일하게 쓰기가 허용된 작업 반경 |
| `nodes/<target-node>/MANIFEST.md`, `contract.schema.json`, `invariants/*` | **Read Only** | **Control Plane** — 구현 기준 및 Local Invariant 확인용 |
| `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `global/axioms.*`, `global/invariants/*` | **Read Only** | **Control Plane** — 전역 규칙 및 공리 확인용 |
| `artifacts/<upstream-node>/*` | **Read Only** | **Artifact** — `MANIFEST.md`에 명시된 상위(Upstream) Node 출력물만 참조 |
| `artifacts/<target-node>/*` | **Write (실행 산출물)** | **Artifact** — 대상 Node의 Pipeline 실행 결과 출력 경로 |
| `nodes/<other-node>/*` (특히 타 Node의 `pipeline/*`) | **No Access** | **Scope Isolation 위반 금지** — 상위·병렬·하위 Node의 내부 코드 참조 및 수정 전면 금지 |
| `global/linker/*` | **Read Only** | **Execution Plane (Global)** — Linker 구현이 별도로 위임된 경우에만 Write 허용 |
| `.github/workflows/verify.yml` | **Read Only** | **Verification Gate** — 검증 기준 확인용 (수정 및 우회 금지) |

---

## 4. 구조적 제약 사항 (DAG 및 사전 등록 원칙)

1. **미등록 Node 생성 금지:** `ARCHITECTURE.md`의 **Node Registry**에 등록되지 않은 신규 Node 디렉터리(`nodes/<new-node>/`)를 임의로 생성할 수 없습니다.
2. **프랙탈 구조 유지:** 모든 Node는 `nodes/_template/`과 동일한 내부 디렉터리 구조를 유지해야 하며, `pipeline/` 외부에 임의의 파일이나 폴더를 추가할 수 없습니다.
3. **단방향 DAG 및 Artifact 결합 준수:**
   - Node 간 제작 의존성 순환은 엄격히 금지됩니다.
   - 하위 Node는 상위(Upstream) Node의 내부 `pipeline/` 코드를 직접 임포트하거나 참조해서는 안 되며, 오직 `artifacts/`에 출력된 읽기 전용 **Artifact**만 입력으로 소비해야 합니다.
4. **3단계 Pipeline 분리 준수:**
   - `01_parse/` (Symbolic): 원시 입력 및 상위 Artifact를 정형 데이터로 파싱
   - `02_build/` (Symbolic): 공리(`global/axioms.schema.json`)와 규칙 기반으로 구조화된 뼈대를 생성하고 결정론적 제약 검증 수행
   - `03_render/` (Neuro 또는 결정론적 출력): 검증된 뼈대를 바탕으로 최종 표현을 렌더링

---

## 5. 작업 완료 조건 (Definition of Done, DoD)

에이전트의 모든 구현 작업은 아래 조건을 **100% 충족**하기 전까지 완료로 간주되지 않습니다.

1. **Scope Isolation 준수 확인:** 수정된 파일이 할당된 **Execution Plane** 경로 내부에만 존재함을 확인.
2. **Verification Gate 1단계 (Local) 통과:** 대상 Node의 `contract.schema.json` 입출력 검증 및 `nodes/<target-node>/invariants/*` Local Invariant 100% 통과.
3. **Verification Gate 2단계 (Global) 통과:** `global/linker/` 실행을 통한 `artifacts/symbol_table.json` 갱신 및 `global/invariants/*` Global Invariant(순환 의존성 부재, 교차 참조 무결성 등) 100% 통과.
4. **검증 우회 금지:** 테스트 비활성화, 조건 완화, Contract/Invariant 회피 행위는 중대한 헌법 위반으로 간주합니다.


데이터 참조는 GI-04/06을 따르며 실행 상태 반복은 제품 규칙에 따릅니다. 개발 단계 AI 사용은 배포 제품의 모델 의존성을 요구하지 않습니다. 계약 생성기와 관계 정책도 Control Plane으로 보호합니다. CI의 TODO는 완료 증거가 될 수 없습니다.

## PROJECT TXT에서 넘어온 개선 제안

[PROJECT TXT](https://github.com/0x1wan/Project-TXT) 개발 세션은 사용자의 위임으로 [FIELD_NOTES.md](FIELD_NOTES.md)에 공통 개선 사례를 직접 추가·갱신하고 커밋할 수 있습니다. 이 기록 작업은 Node 구현과 별개입니다. 최신 기록에서 중복을 확인하고 AF 번호, TXT 커밋, 채택 버전, 공개 가능한 재현 단서와 영향을 남깁니다.

경험을 모아 공통 개선을 판단합니다. 재현 가능한 수정은 이 저장소의 범위와 승인 규칙에 따라 별도 브랜치에서 구현하고 회귀 검사를 남길 수 있습니다. 게임 규칙은 TXT에서 관리합니다. 여기서 변경해도 TXT의 채택 버전은 자동으로 바뀌지 않습니다.
