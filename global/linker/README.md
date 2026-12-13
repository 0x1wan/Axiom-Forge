# Global Linker 명세 (Execution Plane)

본 디렉터리는 **Execution Plane** 소속이며, 개별 **Node**들이 `artifacts/<node-id>/`에 출력한 모든 **Artifact**를 수집·통합하여 전역 심볼 테이블(`artifacts/symbol_table.json`)을 생성하는 **Linker** 구현 위치입니다.

---

## 책임 (Responsibilities)

1. **전체 Artifact 수집:**
   - `ARCHITECTURE.md`의 **Node Registry**에 등록된 모든 **Node**의 출력 경로(`artifacts/<node-id>/`)에서 읽기 전용 **Artifact**를 수집합니다.
2. **전역 심볼 테이블 생성:**
   - 각 **Artifact**에서 선언(Export) 및 참조(Import/Reference)되는 심볼을 추출·정규화하여 `artifacts/symbol_table.json`으로 출력합니다.
3. **결정론적(Deterministic) 실행:**
   - 동일한 입력 **Artifact** 집합에 대해 항상 바이트 수준으로 동일한 `artifacts/symbol_table.json`을 생성해야 합니다.

---

## 입출력 인터페이스

- **입력 (Read Only):**
  - `ARCHITECTURE.md` (등록된 Node 목록 및 DAG 순서 참조)
  - `global/axioms.schema.json` (공통 심볼/식별자 규격 참조)
  - `artifacts/<node-id>/*` (각 Node가 생성한 Artifact)
- **출력 (Write):**
  - `artifacts/symbol_table.json` (전역 심볼 인덱스 및 교차 참조 매핑 테이블)

---

## 제약 사항

- Linker는 어떠한 **Node**의 `pipeline/` 내부 코드에도 직접 의존해서는 안 되며, 오직 출력된 **Artifact**만 소비합니다.
- Linker 구현 및 수정은 **Verification Gate** 2단계(`global-linker-verification`)에서 `global/invariants/*`를 100% 통과해야 완료로 인정됩니다.
