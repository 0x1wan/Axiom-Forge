# Global Invariants 작성 가이드 (Control Plane)

본 디렉터리는 **Control Plane** 소속이며, **Verification Gate** 2단계(`global-linker-verification`)에서 전체 시스템의 무결성을 검증하는 **Global Invariant** 명세 및 테스트를 보관합니다.
구현 에이전트는 본 디렉터리 내부 파일을 직접 수정할 수 없으며, 변경이 필요한 경우 `AGENTS.md`의 **Control Plane 변경 프로토콜**에 따라 변경 제안서만 제출해야 합니다.

---

## 검증 대상 범위

Global Invariant는 개별 **Node**의 Local Invariant가 검증할 수 없는 시스템 전역 속성을 검증합니다.

1. **DAG 순환 의존성 검사 (Acyclicity):**
   - `ARCHITECTURE.md` 및 각 Node의 `MANIFEST.md`에 선언된 Upstream 의존성 그래프에 순환(Cycle)이 없는지 검증합니다.
2. **교차 참조 무결성 검사 (Cross-Reference Integrity):**
   - `global/linker/`가 생성한 `artifacts/symbol_table.json`을 기준으로 모든 심볼 ID의 유일성(Uniqueness) 및 참조 대상 존재 여부(No Dangling References)를 검증합니다.
3. **전역 공리 스키마 준수 검사 (Global Axiom Conformance):**
   - 모든 Node의 출력 **Artifact**가 `global/axioms.schema.json`에 정의된 공통 타입 및 제약을 위반하지 않는지 검증합니다.
4. **등록 및 격리 준수 검사 (Registry & Scope Isolation):**
   - `ARCHITECTURE.md`의 **Node Registry**에 미등록된 Node가 존재하지 않는지, 타 Node의 `pipeline/` 내부를 직접 참조하는 위반이 없는지 검증합니다.

---

## 작성 원칙

- **언어/도구 중립적 규격 유지:** 실행 검증 스크립트를 추가할 때 `.github/workflows/verify.yml`의 `global-linker-verification` Job에서 결정론적으로 실행 가능해야 합니다.
- **실패 시 명확한 진단 출력:** 위반된 Global Invariant ID(예: `GI-01`~`GI-05`), 위반 대상 Node/Artifact 경로, 구체적 원인을 표준 출력으로 보고해야 합니다.
- **활성화 등록:** 신규 Global Invariant를 추가한 경우 반드시 `ARCHITECTURE.md`의 **Active Global Invariants** 목록에 등록해야 합니다.


5. **GI-06** — 관계별로 상호 참조 허용 여부를 선언합니다. 금지된 관계는 그룹별로 합쳐 자기 참조와 여러 관계에 걸친 순환까지 검사합니다. 구현 담당자는 정책을 수정할 수 없습니다.
