# Axiom Forge

**사람이 규칙을 정하고, AI가 구현하고, 검증 결과로 변경을 판단합니다.**

[장기 로드맵](ROADMAP.md) · [실사용 문제 기록](FIELD_NOTES.md) · [아키텍처](ARCHITECTURE.md)

## Overview

Axiom Forge는 AI가 맡은 작업의 범위와 결과를 계약으로 검증하는 독립 오픈소스 프레임워크를 목표로 합니다. 기존 Neuro-Symbolic Architecture Template(NST)에서 출발했습니다.

현재 제공하는 것은 아키텍처 템플릿과 참조 Linker입니다. 규칙과 계약을 관리하는 **Control Plane**과 AI가 구현하는 **Execution Plane**을 분리합니다. 목표 검증 구조는 개별 작업을 검사하는 Local 단계와 전체 결과의 일관성을 검사하는 Global 단계로 구성됩니다.

모든 **Node**는 동일한 프랙탈(Fractal) 구조(`nodes/_template/`)를 공유하며, 제작 순서에 대한 단방향 DAG와 **Scope Isolation** 원칙 아래 **Artifact**만을 통해 결합합니다.

---

## Official Glossary (공식 용어집)

본 리포지토리의 모든 문서(`AGENTS.md`, `ARCHITECTURE.md` 등)는 아래 11개 공식 용어만을 일관되게 사용합니다.

| 영문 명칭 | 한글 명칭 | 정의 | 매핑 경로 |
| :--- | :--- | :--- | :--- |
| **Template** | 템플릿 | 도메인 중립적인 메타 아키텍처 리포지토리 자체 및 신규 Node 복제용 표준 뼈대 | `/`, `nodes/_template/` |
| **Node** | 노드 | 단방향 DAG를 구성하는 독립적 처리 단위. 모든 Node는 `nodes/_template/`과 동일한 프랙탈 구조를 가짐 | `nodes/<node-id>/` |
| **Control Plane** | 제어 평면 | 사용자가 소유하고 설계 담당자가 승인된 의미를 구체화하는 규격·헌법·공리·계약·불변식 계층 | `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `global/axioms.schema.json`, `global/invariants/*`, `nodes/*/MANIFEST.md`, `nodes/*/contract.schema.json`, `nodes/*/invariants/*` |
| **Execution Plane** | 실행 평면 | Control Plane의 제약과 Verification Gate 통과를 전제로 에이전트가 자율적으로 구현하는 블랙박스 실행 계층 | `nodes/<node-id>/pipeline/*`, `global/linker/*` |
| **Verification Gate** | 검증 게이트 | 1단계(Local)와 2단계(Global)로 구성되어 Contract 및 Invariant 충족 여부를 자동 판정하는 CI 검증 관문 | `.github/workflows/verify.yml` |
| **Contract** | 계약 | 개별 Node의 입력과 출력 데이터 형태 및 제약 조건을 정의하는 정형 스키마 | `nodes/<node-id>/contract.schema.json` |
| **Invariant** | 불변식 | 실행 결과물이 반드시 만족해야 하는 논리적·구조적 검증 규칙(Node 단위 Local / 시스템 단위 Global) | `nodes/<node-id>/invariants/*`, `global/invariants/*` |
| **Pipeline** | 파이프라인 | 개별 Node 내부에서 `01_parse`(Symbolic) → `02_build`(Symbolic) → `03_render`(Neuro 또는 결정론적 출력) 순으로 실행되는 3단계 처리 흐름 | `nodes/<node-id>/pipeline/` |
| **Artifact** | 아티팩트 | Node의 Pipeline 또는 Linker 실행으로 생성되는 읽기 전용 산출물 및 전역 심볼 테이블 | `artifacts/` (`artifacts/<node-id>/`, `artifacts/symbol_table.json`) |
| **Linker** | 링커 | 전체 Node가 생성한 Artifact를 수집·통합하여 전역 심볼 테이블(`artifacts/symbol_table.json`)을 생성하는 전역 통합기 | `global/linker/` |
| **Scope Isolation** | 작업 반경 격리 | 특정 Node 작업 시 에이전트의 읽기/쓰기 권한을 해당 Node의 `pipeline/` 및 상위 Artifact로 엄격히 제한하는 원칙 | `AGENTS.md` (Scope Isolation Matrix), `nodes/<node-id>/pipeline/` |

---

## Quick Start (Usage)

이 **Template**을 프로젝트로 복제한 뒤 새 **Node**를 추가하는 절차는 다음 3단계를 따릅니다.

1. **`nodes/_template/` 복제 및 Control Plane 정의**
   - `nodes/_template/` 디렉터리를 `nodes/<node-id>/`로 복제합니다.
   - 사용자 또는 위임된 설계 담당자가 `nodes/<node-id>/MANIFEST.md`, `contract.schema.json`, `invariants/*`를 작성하여 해당 Node의 책임, Contract, Local Invariant를 확정합니다.
2. **`ARCHITECTURE.md` 등록**
   - `ARCHITECTURE.md`의 **Node Dependency Graph (DAG)**와 **Node Registry**에 신규 Node의 의존성(Upstream), 출력 Artifact 경로, 1줄 책임을 등록합니다.
   - 필요 시 `global/axioms.schema.json` 및 `global/invariants/`에 Global Invariant를 반영합니다.
3. **에이전트에게 `pipeline/` 구현 위임**
   - 에이전트에게 `AGENTS.md`를 준수하여 대상 Node의 `nodes/<node-id>/pipeline/`(`01_parse/`, `02_build/`, `03_render/`) 구현을 위임합니다.
   - 구현 완료 여부는 **Verification Gate**(`.github/workflows/verify.yml`)의 1단계(Local) 및 2단계(Global) 100% 통과로 판정합니다.


## 독립적인 프로젝트 운영

각 제품은 채택 시점의 템플릿 커밋 SHA와 적용 범위, 자체 변경점, 검사 명령을 자체 저장소에 기록합니다. 제품별 규칙과 데이터는 해당 저장소에서 관리합니다. 템플릿 main을 빌드 중 내려받지 않습니다. 업데이트할 때는 두 SHA 사이의 변경을 검토하고 필요한 부분만 이식한 뒤 회귀 검사를 통과한 경우에만 기록을 갱신합니다.

개발 중 AI는 설계 구체화, 구현, 예제 및 문구 제작에 참여할 수 있습니다. 제품 실행 중 모델 사용 여부는 각 제품이 별도로 정합니다. 생성 결과는 검토 후 고정하고 검증은 고정된 입력으로 재현합니다.

제작 순서와 데이터 참조는 [서로 다른 그래프](ARCHITECTURE.md)입니다. [참조 Linker 예제](global/linker/README.md)는 상호 참조와 금지된 순환을 구분합니다. 현재 CI의 실행 범위는 참조 회귀 검사입니다. 각 제품은 실제 입력 연결, 계약·격리 검사와 통합 테스트를 추가해야 합니다.
