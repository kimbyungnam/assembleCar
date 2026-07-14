# Characterization Tests for `assemble.py` (리팩토링 전 안전망)

## Context

`assemble.py`는 261줄짜리 단일 파일로 된 대화형 차량 조립 CLI이며, 테스트/문서/빌드 설정이 전혀 없는 상태다 . 리팩토링을 진행하기 전에, 현재 동작을 있는 그대로 고정(characterize)하는 테스트를 먼저 만들어 회귀를 방지하려 한다.

탐색 결과 확인된 리팩토링 후보 (테스트가 반드시 보호해야 할 지점):
- `is_valid_check()`와 `test_produced_car()`에 **동일한 호환성 규칙이 두 곳에 중복** (bool 반환 vs PASS/FAIL 출력)
- `run_produced_car()`의 유효성 재검사 + "고장난 엔진"(`q1 == 4`) 특수 케이스 + 코드→표시명 매핑 중복
- `select_car_type/engine/brake/steering`, `show_menu`, `run_produced_car`에 걸친 **반복되는 if/elif 코드→문자열 매핑**
- `is_valid_range()`의 스텝별로 거의 동일한 범위 검사 구조
- 모듈 레벨 전역 변수(`q0~q4`)로 상태를 관리 (테스트 간 리셋 필요)

이 계획은 **함수 단위 pytest 테스트**로 현재 동작(정상 입력, 경계값, 잘못된 입력, 모든 호환성 규칙 조합)을 캡처하는 것이 목표이며, `main()`의 대화형 루프 자체(입력 모킹을 통한 end-to-end 테스트)는 이번 범위에서 제외한다.

## 접근 방식

- 프레임워크: **pytest**
- 테스트 파일: `tests/test_assemble.py` (신규 `tests/` 디렉터리), 전역 리셋용 `tests/conftest.py`
- `assemble.py`는 모듈 레벨 globals(`q0, q1, q2, q3, q4`)를 사용하므로, 각 테스트 전/후로 이 값들을 리셋하는 **autouse fixture**를 작성해 테스트 간 오염 방지
- stdout 캡처는 pytest 내장 `capsys` fixture 사용 (한글 출력 메시지의 정확한 문자열을 스냅샷처럼 고정)
- 함수 단위 테스트에서는 `delay()`/`main()`을 직접 호출하지 않으므로 `time.sleep` 모킹은 불필요

## Phase 구성

리뷰하기 좋은 크기로 6개 Phase로 나눈다. 각 Phase는 독립적으로 커밋/리뷰 가능하며, 이후 Phase는 이전 Phase가 만든 `tests/conftest.py`를 재사용한다. 모든 Phase가 끝나면 `python -m pytest tests/ -v`가 전부 통과하는 상태가 최종 목표.

### Phase 0 — 테스트 인프라 세팅
- `tests/` 디렉터리, `tests/conftest.py` 생성 (전역 변수 리셋용 autouse fixture)
  ```python
  @pytest.fixture(autouse=True)
  def reset_globals():
      import assemble
      assemble.q0 = assemble.q1 = assemble.q2 = assemble.q3 = assemble.q4 = 0
      yield
      assemble.q0 = assemble.q1 = assemble.q2 = assemble.q3 = assemble.q4 = 0
  ```
- 빈 `tests/test_assemble.py` (또는 최소 sanity 테스트 1개: `import assemble` 성공 확인)
- 검증: `python -m pytest tests/ -v` 가 에러 없이 수집/실행됨
- 리뷰 포인트: fixture가 실제로 매 테스트 전/후 전역을 0으로 리셋하는지, import 경로가 올바른지

### Phase 1 — `is_valid_range(step, ans)` 테스트
- step 0~4 각각에 대해 하한/상한 경계값(유효/무효 양쪽) + 에러 메시지 문자열 검증
- 존재하지 않는 step 번호(예: 5)에서 암묵적으로 `True`를 반환하는 현재 동작도 고정
- 리뷰 포인트: 경계값(min-1, min, max, max+1) 케이스가 빠짐없이 parametrize 되었는지

### Phase 2 — `select_car_type/select_engine/select_brake/select_steering` 테스트
- 각 유효 코드값에 대해 전역 변수(`q0~q3`) 설정 여부 + 출력 메시지 확인
- 정의되지 않은 코드(예: `select_car_type(9)`)를 넣었을 때 전역은 설정되지만 메시지가 출력되지 않는 현재 동작도 고정
- 리뷰 포인트: 4개 함수 전부 동일한 패턴으로 커버되는지, 공통 로직은 `pytest.mark.parametrize`로 중복 최소화했는지

### Phase 3 — `is_valid_check()` / `test_produced_car()` 테스트 (호환성 규칙, 최우선 리팩토링 대상)
- 5가지 비호환 규칙 각각(Sedan+Continental, SUV+Toyota, Truck+WIA, Truck+Mando, Bosch브레이크+비Bosch조향) + 유효 조합 다수를 parametrize로 커버
- `is_valid_check()`는 bool 반환, `test_produced_car()`는 PASS/FAIL 메시지 문자열 검증
- 두 함수가 동일한 규칙 데이터를 사용하는 것을 명시하기 위해, 모듈 상단에 공유 상수 리스트(`(q0,q1,q2,q3,expected_valid)` 튜플들)를 정의해 두 테스트 함수가 같은 테이블을 재사용
- 리뷰 포인트: 이 Phase가 향후 리팩토링(중복 로직 통합)의 핵심 안전망이므로 5개 규칙이 각각 최소 1개 이상 케이스로 커버되는지 꼼꼼히 확인

### Phase 4 — `run_produced_car()` 테스트
- 비호환 조합 → "자동차가 동작되지 않습니다" 출력 후 조기 반환 (스펙 미출력) 검증
- `q1 == 4`(고장난 엔진) + 나머지 유효 조합 → 고장 메시지만 출력, 스펙 미출력 검증
- 완전 유효 조합 → Car Type/Engine/Brake/Steering 4줄 + "자동차가 동작됩니다" 정확한 포맷 검증 (대표 샘플 조합들)
- 리뷰 포인트: 3개 분기(무효/고장엔진/정상) 각각 최소 1개 케이스, Phase 3의 규칙 데이터를 재사용해 중복 정의 방지

### Phase 5 — `show_menu(step)` 테스트
- 화면 클리어(ANSI 코드) + step 0~4 각각의 정확한 메뉴 텍스트 전체 캡처 (step 0의 아스키아트 포함)
- 존재하지 않는 step(예: -1, 5)에서 헤더만 출력되는 현재 동작도 고정
- 리뷰 포인트: 텍스트 스냅샷이 실제 소스의 print 문과 한 글자도 다르지 않은지 (한글 메시지 오탈자 주의)

### Phase 6 — `main()` 대화형 루프 end-to-end 테스트
- `builtins.input`을 스크립트된 입력 시퀀스로, `assemble.delay`를 no-op으로 monkeypatch해 결정적/빠르게 실행
- 각 테스트는 항상 `"exit"`로 끝나야 무한루프가 종료됨
- 커버 케이스:
  - 시작하자마자 `"exit"` → 첫 메뉴 출력 후 "바이바이" 출력하고 종료
  - 숫자가 아닌 입력 → 범위를 벗어난 입력 → 정상 선택 → `0` 입력으로 뒤로가기(step>0일 때 step-1) → exit
  - 전체 플로우: 4단계(차량/엔진/브레이크/조향) 순차 선택 → step4에서 RUN → 다시 step4에서 Test → `0`으로 처음 화면 복귀(step==4일 때는 0으로) → exit
- 이미 정의된 `MENU_BODIES`, `CAR_TYPE_NAMES` 등 Phase 1~5의 상수/헬퍼를 재사용해 기대 출력을 조립 (중복 정의 방지)
- 리뷰 포인트: 뒤로가기 분기 두 가지(`step==4 → 0`, `step>0 → step-1`)가 모두 케이스에 포함되는지, `input()`의 실제 프롬프트 문자열("INPUT > ")은 mock이 가로채므로 캡처 대상이 아님을 인지하고 있는지

## 공통 사항

- 프레임워크: **pytest** (이미 `requirements.txt`에 존재)
- stdout 캡처는 pytest 내장 `capsys` fixture 사용
- 함수 단위 테스트에서는 `delay()`/`main()`을 직접 호출하지 않으므로 `time.sleep` 모킹 불필요
- `main()` 테스트(Phase 6)는 `monkeypatch`로 `input`/`delay`를 대체해 실제 대기 시간 없이 실행

## 최종 검증

- `python -m pytest tests/ -v` 전체 통과
- `is_valid_check`/`test_produced_car`의 5개 규칙 분기, `run_produced_car`의 3개 분기, `is_valid_range`의 5개 step, `main()`의 뒤로가기/RUN/Test/exit 흐름이 모두 최소 1개 이상 테스트로 커버되는지 확인
- 이후 실제 리팩토링 시 매 변경마다 `pytest tests/` 재실행해 그린 상태 유지
