# Axiom Forge

**검증 가능한 대량 데이터 생성을 위한 LLM 제약 설계**

*Constraints for LLM data generation at scale, from individual records to the full dataset.*

[아키텍처](ARCHITECTURE.md) · [장기 로드맵](ROADMAP.md) · [실사용 문제 기록](FIELD_NOTES.md)

LLM으로 스킬 1만 개를 만들었다고 가정해 봅시다. 모든 항목이 올바른 JSON이어도, 새 스킬이 존재하지 않는 효과를 참조하거나 이전에 만든 스킬과 같은 ID를 쓸 수 있습니다. 한 건씩 읽어서는 발견하기 어려운 오류입니다.

Axiom Forge는 **무엇을 LLM이 생성할 수 있는지, 어떤 결과를 데이터셋에 넣어도 되는지**를 사람이 정의하는 아키텍처 템플릿입니다. 사람이 고정한 값과 모델이 제안할 값을 구분하고, 생성한 후보를 개별 항목과 전체 데이터셋 두 수준에서 검증하는 프레임워크를 지향합니다.

## 제약은 어디에 적용할까요?

| 시점 | 사람이 정하는 기준 | 스킬 데이터 예시 |
| --- | --- | --- |
| 생성 전 | 고정 필드, 허용된 참조 목록, LLM이 작성할 필드 | 시스템이 ID와 등급을 배정하고 모델은 이름·설명과 효과 후보를 제안 |
| 생성 후 · Local | 필수 필드, 값의 범위, 한 항목 안에서 지켜야 할 관계 | 비용이 음수이거나 자원 태그와 실제 비용이 다르면 해당 항목을 보류 |
| 통합 시 · Global | 기존 데이터와 새 묶음을 합친 뒤 확인할 조건 | 중복 ID, 없는 효과를 가리키는 참조, 진화 계보의 순환을 검출 |
| 채택 전 | 자동 검사로 판단하기 어려운 품질 기준 | 설명이 실제 효과를 잘 전달하는지, 비슷한 스킬이 지나치게 많은지 표본 검토 |

예를 들어 기존 스킬 A가 B로 진화하는 상태에서 LLM이 B의 다음 진화로 A를 제안할 수 있습니다. 두 ID는 모두 존재하고 각 항목의 형식도 맞습니다. **A → B → A**를 확인해야 계보 오류가 드러납니다. 반대로 두 지역 사이를 왕복하는 경로는 같은 형태여도 유효합니다. 어떤 관계에 순환을 허용할지는 프로젝트가 결정합니다.

## 현재 실행할 수 있는 범위

[참조 Linker](global/linker/README.md)는 이미 생성된 데이터의 심볼과 참조를 입력받아 제작 순서, 심볼 중복, 참조 누락, 관계별 순환 정책을 검사합니다. Python 3.10 이상에서 모델이나 API 키 없이 회귀 검사를 실행할 수 있습니다.

```sh
python -m unittest discover -s global/linker -p test_references.py
```

현재 저장소에는 템플릿과 참조 구현이 있습니다. 범용 LLM 호출, 토큰 단위 출력 제한, 전체 계약의 자동 집행, 실패 항목의 선택적 재생성은 현재 제공 범위에 포함되지 않습니다. 검증 통과는 실행한 규칙을 만족했다는 의미입니다. 사실성·재미·다양성은 별도의 근거나 검토가 필요합니다.

## 설계 구조

사용자가 **Control Plane**에 계약과 불변식을 정의합니다. **Execution Plane**의 각 Node는 허용된 입력으로 후보를 생성합니다. 생성 담당자가 통과 기준을 바꾸지 못하도록 역할을 분리하고, 검증할 때는 모델 출력을 고정합니다. 같은 후보와 규칙으로 판정을 재현할 수 있도록 설계합니다.

## Official Glossary (공식 용어집)

기존 Neuro-Symbolic Architecture Template(NST)의 주요 개념을 데이터 생성과 검증에 적용합니다.

| 영문 명칭 | 한글 명칭 | 정의 | 매핑 경로 |
| :--- | :--- | :--- | :--- |
| **Template** | 템플릿 | 도메인 중립적인 메타 아키텍처 리포지토리 자체 및 신규 Node 복제용 표준 뼈대 | `/`, `nodes/_template/` |
| **Node** | 노드 | 단방향 DAG를 구성하는 독립적 처리 단위. 모든 Node는 `nodes/_template/`과 동일한 프랙탈 구조를 가짐 | `nodes/<node-id>/` |
| **Control Plane** | 제어 평면 | 사용자가 소유하고 설계 담당자가 승인된 의미를 구체화하는 규격·헌법·공리·계약·불변식 계층 | `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `global/axioms.schema.json`, `global/invariants/*`, `nodes/*/MANIFEST.md`, `nodes/*/contract.schema.json`, `nodes/*/invariants/*` |
| **Execution Plane** | 실행 평면 | Control Plane의 제약과 Verification Gate 통과를 전제로 후보 데이터를 만들고 결합하는 실행 계층 | `nodes/<node-id>/pipeline/*`, `global/linker/*` |
| **Verification Gate** | 검증 게이트 | 1단계(Local)와 2단계(Global)로 구성되어 Contract 및 Invariant 충족 여부를 자동 판정하도록 설계한 검증 관문 | `.github/workflows/verify.yml` |
| **Contract** | 계약 | 개별 Node의 입력과 출력 데이터 형태 및 제약 조건을 정의하는 정형 스키마 | `nodes/<node-id>/contract.schema.json` |
| **Invariant** | 불변식 | 실행 결과물이 반드시 만족해야 하는 논리적·구조적 검증 규칙(Node 단위 Local / 시스템 단위 Global) | `nodes/<node-id>/invariants/*`, `global/invariants/*` |
| **Pipeline** | 파이프라인 | 개별 Node 내부에서 `01_parse`(Symbolic) → `02_build`(Symbolic) → `03_render`(Neuro 또는 결정론적 출력) 순으로 실행되는 3단계 처리 흐름 | `nodes/<node-id>/pipeline/` |
| **Artifact** | 아티팩트 | Node의 Pipeline 또는 Linker 실행으로 생성되는 읽기 전용 산출물 및 전역 심볼 테이블 | `artifacts/` (`artifacts/<node-id>/`, `artifacts/symbol_table.json`) |
| **Linker** | 링커 | 전체 Node가 생성한 Artifact를 수집·통합하여 전역 심볼 테이블(`artifacts/symbol_table.json`)을 생성하는 전역 통합기 | `global/linker/` |
| **Scope Isolation** | 작업 반경 격리 | 특정 Node 작업 시 에이전트의 읽기/쓰기 권한을 해당 Node의 `pipeline/` 및 상위 Artifact로 엄격히 제한하는 원칙 | `AGENTS.md` (Scope Isolation Matrix), `nodes/<node-id>/pipeline/` |

---

## 프로젝트에 적용하는 순서

먼저 소수의 채택·기각 예시와 이유를 비교합니다. 반복되는 판단 중 자동으로 검사할 수 있는 기준을 계약과 불변식으로 옮깁니다.

1. **`nodes/_template/` 복제 및 Control Plane 정의**
   - `nodes/_template/` 디렉터리를 `nodes/<node-id>/`로 복제합니다.
   - 사용자 또는 위임된 설계 담당자가 `nodes/<node-id>/MANIFEST.md`, `contract.schema.json`, `invariants/*`를 작성하여 해당 Node의 책임, Contract, Local Invariant를 확정합니다.
2. **`ARCHITECTURE.md` 등록**
   - `ARCHITECTURE.md`의 **Node Dependency Graph (DAG)**와 **Node Registry**에 신규 Node의 의존성(Upstream), 출력 Artifact 경로, 1줄 책임을 등록합니다.
   - 필요 시 `global/axioms.schema.json` 및 `global/invariants/`에 Global Invariant를 반영합니다.
3. **에이전트에게 `pipeline/` 구현 위임**
   - 에이전트에게 `AGENTS.md`를 준수하여 대상 Node의 `nodes/<node-id>/pipeline/`(`01_parse/`, `02_build/`, `03_render/`) 구현을 위임합니다.
   - 고정된 정상·오류 표본으로 Local과 Global 검사를 연결합니다. 두 검사가 실제로 실행되는지 확인한 뒤 생성량을 늘립니다.


## 독립적인 프로젝트 운영

각 제품은 채택 시점의 템플릿 커밋 SHA와 적용 범위, 자체 변경점, 검사 명령을 자체 저장소에 기록합니다. 제품별 규칙과 데이터는 해당 저장소에서 관리합니다. 템플릿 main을 빌드 중 내려받지 않습니다. 업데이트할 때는 두 SHA 사이의 변경을 검토하고 필요한 부분만 이식한 뒤 회귀 검사를 통과한 경우에만 기록을 갱신합니다.

개발 중 AI는 설계 구체화, 구현, 예제 및 문구 제작에 참여할 수 있습니다. 제품 실행 중 모델 사용 여부는 각 제품이 별도로 정합니다. 생성 결과는 검토 후 고정하고 검증은 고정된 입력으로 재현합니다.

제작 순서와 데이터 참조는 [서로 다른 그래프](ARCHITECTURE.md)입니다. [참조 Linker 예제](global/linker/README.md)는 상호 참조와 금지된 순환을 구분합니다. 현재 CI의 실행 범위는 참조 회귀 검사입니다. 각 제품은 실제 입력 연결, 계약·격리 검사와 통합 테스트를 추가해야 합니다.
