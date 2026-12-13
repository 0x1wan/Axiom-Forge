# Local Invariants 작성 안내 (Control Plane)

본 디렉터리는 **Control Plane** 소속이며, 해당 **Node**의 **Pipeline**이 생성한 **Artifact**가 충족해야 하는 **Local Invariant** 테스트 및 규칙을 작성하는 위치입니다.
에이전트는 본 디렉터리 내부 파일을 직접 수정할 수 없으며, 수정이 필요한 경우 `AGENTS.md`의 **Control Plane 변경 프로토콜**에 따라 변경 제안서만 제출해야 합니다.

---

## 검증 범위 (Verification Gate 1단계 — Local)

1. **Contract 적합성 검증:**
   - `nodes/<node-id>/pipeline/`의 입출력이 `nodes/<node-id>/contract.schema.json`을 100% 준수하는지 검증합니다.
2. **로컬 구조·제약 검증:**
   - `02_build/`(Symbolic) 단계에서 생성된 중간 뼈대 및 `03_render/`(Neuro) 최종 출력 **Artifact**가 본 Node 고유의 논리적 불변식을 만족하는지 검증합니다.
3. **결정론성 및 경계 조건 검증:**
   - 허용되지 않은 입력, 누락된 필드, 경계값 조건에 대해 예상된 오류 또는 방어 동작을 수행하는지 검증합니다.

---

## 실행 연동

- 본 디렉터리의 모든 Local Invariant 테스트는 `.github/workflows/verify.yml`의 `local-node-verification` Job(1단계 Verification Gate)에서 자동 실행됩니다.
- 모든 Local Invariant가 100% 통과해야 2단계(`global-linker-verification`)로 진행할 수 있습니다.
