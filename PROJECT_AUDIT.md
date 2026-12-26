# PROJECT_AUDIT — PyDuplicate Finder Pro

- 일자: 2026-12-26
- 대상: 프로젝트 루트 `C:\twbeatles-repos\pyduplicate-finder` (버전 1.3.x)
- 원칙: 제품 코드를 수정하지 않고 감사 보고서만 작성. 실행하지 않은 테스트·도구는 사실대로 표기. 스타일 취향·단순 개선안은 결함으로 분류하지 않음.
- 사용자 고지 반영: 삭제 확인 3단계(예상 요약·사전 점검·최종 확인)는 안전을 위해 유지 대상으로 보고, 제거·축소 권고를 내지 않음. 화면 낭독기·고대비·125%·200% 배율·macOS·Linux는 미확인 영역으로 둔다.

## 1. Executive Summary

전체 상태는 양호하다. 핵심 스캔 파이프라인(수집→크기 필터→부분 해시→전체 해시→후처리)과 삭제·격리·복구 파이프라인은 책임 분리가 되어 있고, GUI/CLI 모두 유사 이미지·문서 의존성 누락 시 fail-fast로 막는다. 취소·실패 경로의 세션 상태(`paused`/`failed`/`partial`)와 결과 롤백 복원도 코드에 들어 있다.

확정된 실제 문제는 3건이다. 가장 중요한 것은 실행 취소(undo) 뒤 다시 실행(redo)이 충돌 복원된 파일이 아니라 원위치의 무관한 파일을 격리해 버리는 흐름으로, 임시 격리 환경에서 재현했다. 두 번째는 과거 GUI 테스트가 실제 앱 설정 저장소의 폴더 목록을 pytest 임시 경로로 덮어쓴 잔재가 지금도 남아 있다는 점으로, 레지스트리에서 직접 확인했다. 세 번째는 빈 이름 프리셋이 모두 같은 파일 하나로 수렴하는 계약 문제다.

데이터 손상 가능성은 낮음에서 중간 사이다. 삭제는 격리함·휴지통·복구 경로로 완화되지만, redo 오대상 케이스만은 사용자가 삭제한 적 없는 파일을 건드릴 수 있어 우선 수정이 필요하다. 동시성·스케줄 검증 문제는 코드 근거가 강하나 실제 재현에는 제약이 있어 Likely로 분리했다.

## 2. Project Understanding

### 목적과 구조

이 프로젝트는 PySide6 데스크톱 앱과 네이티브 Rust 코어(`pydup_core`)가 결합된 중복 파일 탐색·정리 도구다. 진입점은 [main.py](C:/twbeatles-repos/pyduplicate-finder/main.py)(GUI)와 [cli.py](C:/twbeatles-repos/pyduplicate-finder/cli.py)(헤드리스 스캔)이며, 비즈니스 로직은 [src/core](C:/twbeatles-repos/pyduplicate-finder/src/core), 표현 계층은 [src/ui](C:/twbeatles-repos/pyduplicate-finder/src/ui)에 있다. 스캔 엔진은 [ScanWorker](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/worker.py)를 파사드로 두고 발견·필터·해싱·증분·유사 이미지·유사 문서 믹스인으로 분리되어 있다. 영속 저장소는 SQLite(`scan_cache.db`, WAL)이며 [CacheManager](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/__init__.py) 파사드 아래 DB·스키마·세션·스캔 저장·격리·작업·예약·면책·서명 믹스인으로 나뉜다. 결과 JSON은 v3 정식 스키마를 쓰고 레거시·v2·v3 로더가 호환된다.

### 실행 흐름

GUI 스캔은 설정 수집→의존성 검사→재개 가능 세션 조회→워커 생성·시그널 연결→`QThread.start()` 순서이며, [scan_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/scan_flow/legacy.py)와 [scan_controller.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/controllers/scan_controller.py)가 담당한다. CLI는 같은 설정을 [ScanConfig](C:/twbeatles-repos/pyduplicate-finder/src/core/scan_engine.py)로 구성하여 워커를 동기 실행(`worker.run()`)한다. 스캔 본체는 수집→이름 전용 분기 또는 부분·전체 해시→폴더 중복→유사 이미지·문서→후처리 필터→완료 emit 순서다. 삭제는 작업 큐([OperationWorker](C:/twbeatles-repos/pyduplicate-finder/src/core/operation_queue.py))가 격리함 이동→이력 스택 기록→작업 로그 적재를 수행하고, [HistoryManager](C:/twbeatles-repos/pyduplicate-finder/src/core/history.py)가 undo·redo를 맡는다. 설정은 `QSettings("MySoft", "PyDuplicateFinderPro")`에 저장되며 종료 시 [`closeEvent`](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window.py)에서 쓴다.

### 저장 방식과 외부 의존성

SQLite는 스레드-로컬 커넥션과 WAL 모드를 쓰고, 파일 해시·세션·스캔 파일·해시·결과·선택·파일 상태·작업·격리·예약·면책·리뷰·서명을 테이블로 둔다. 마이그레이션은 `CREATE TABLE IF NOT EXISTS` 중심이며 파일 연산 항목만 v5 SAVEPOINT 마이그레이션이 있다. 외부 의존성은 PySide6·imagehash·Pillow·send2trash·psutil·watchdog·pypdf·darkdetect이며, Rust 확장이 없거나 깨지면 파이썬 폴백으로 내려간다. 네트워크를 쓰는 기능은 없고, 복구는 세션 재개·증분 재스캔·격리함 복원이 담당한다.

## 3. Audit Coverage & Limitations

### 확인한 모듈

- 스캔: [worker.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/worker.py), [discovery.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/discovery.py), [hashing.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/hashing.py), [metrics.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/metrics.py), [filters.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/filters.py), [incremental.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/incremental.py), [state.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/state.py), [scan_engine.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scan_engine.py)
- 삭제·복구: [history.py](C:/twbeatles-repos/pyduplicate-finder/src/core/history.py), [quarantine_manager.py](C:/twbeatles-repos/pyduplicate-finder/src/core/quarantine_manager.py), [operation_queue.py](C:/twbeatles-repos/pyduplicate-finder/src/core/operation_queue.py)
- 저장: [database.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/database.py), [schema.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/schema.py), [sessions.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/sessions.py), [scan_storage.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/scan_storage.py), [hash_cache.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/hash_cache.py), [jobs.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/jobs.py)
- 진입·설정·주변: [cli.py](C:/twbeatles-repos/pyduplicate-finder/cli.py), [main.py](C:/twbeatles-repos/pyduplicate-finder/main.py), [main_window.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window.py), [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py), [settings_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/settings_flow/legacy.py), [scan_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/scan_flow/legacy.py), [operation_flow_controller.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/controllers/operation_flow_controller.py), [watch_controller.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/controllers/watch_controller.py), [preset_manager.py](C:/twbeatles-repos/pyduplicate-finder/src/core/preset_manager.py), [result_groups.py](C:/twbeatles-repos/pyduplicate-finder/src/core/result_groups.py), [result_schema.py](C:/twbeatles-repos/pyduplicate-finder/src/core/result_schema.py), [selection_rules.py](C:/twbeatles-repos/pyduplicate-finder/src/core/selection_rules.py), [file_lock_checker.py](C:/twbeatles-repos/pyduplicate-finder/src/core/file_lock_checker.py), [exporting.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/exporting.py), [scheduler.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scheduler.py), [conftest.py](C:/twbeatles-repos/pyduplicate-finder/tests/conftest.py)

### 분석 도구와 수행한 검증

- CodeGraph MCP(`codegraph_explore`)로 진입점·믹스인·호출 관계를 조회하고, 반환된 원문 소스를 기준으로 삼았다. CodeGraph가 커버하지 못한 이름은 저장소 직접 읽기로 보완했다(대체 분석 명시).
- 전체 테스트 스위트·pyright·lint는 실행하지 않았다. 실행한 것은 딱 두 가지다. 첫째, 격리 회귀 테스트 1건을 오프스크린으로 실행해 통과와 레지스트리 불변을 확인했다(`test_gui_fail_fast_when_similar_dependency_missing`, 1 passed). 둘째, redo 충돌 시나리오 재현 스크립트를 `$env:TEMP` 아래 전용 임시 폴더에서 실행해 결과를 관찰했다. 운영 데이터·실제 설정은 쓰지 않았다.
- 실제 앱 창(GUI)은 띄우지 않았다. 창을 닫는 순간 `closeEvent`가 실제 설정을 다시 쓰기 때문이다. 대신 레지스트리의 실제 설정값을 읽기 전용으로 조회했다.

### 미확인 영역

- 화면 낭독기, 고대비 모드, 125%·200% 배율, macOS·Linux (사용자 고지대로 미확인이며, 본 보고서의 어떤 문장도 이를 검증한 것처럼 쓰지 않는다)
- 전체 `pytest`·`pyright`·Rust parity·벤치마크, 대용량 실측, 장시간 watch·스케줄 실동작
- 네트워크 timeout·재시도는 해당 기능이 없어 대상이 아니다(외부 통신 없음)

## 4. Findings

### [ISSUE-001] 충돌 복원 뒤 redo가 무관한 파일을 격리한다

- 위치: [history.py](C:/twbeatles-repos/pyduplicate-finder/src/core/history.py) `undo()` 242–279, `redo()` 281–312 / [quarantine_manager.py](C:/twbeatles-repos/pyduplicate-finder/src/core/quarantine_manager.py) `restore_item()` 146–216, `_conflict_restore_path()` 23–32
- 심각도 및 우선순위: High / 수정 우선순위 1위
- 신뢰도: Confirmed (임시 폴더 재현으로 확인)
- 문제 및 발생 조건: 삭제한 뒤 원위치에 다른 파일(차단 파일)이 생긴 상태에서 undo하면, 복원본은 `.restored-<시각>-<난수>` 충돌 경로에 저장된다. 그런데 `undo()`가 redo 스택에 남기는 `paths`는 원래 경로 그대로라서, 이어서 `redo()`를 하면 복원된 파일이 아니라 원위치의 차단 파일을 격리함으로 가져간다.
- 실제 영향: 사용자가 삭제한 적 없는 파일이 의도 밖으로 격리된다. 격리함에는 들어 있으니 완전 유실은 아니지만, redo 결과가 `completed`로 보고되어 사용자는 정상 동작으로 오해할 수 있다. 재현 관찰: undo 뒤 차단 파일 유지·복원본 별도 경로 존재 → redo 뒤 차단 파일이 사라지고(격리됨) 복원본은 그대로 남음.
- 코드·테스트 근거: `undo()`는 `restored_paths`를 수집해 두지만 redo 항목에는 `"paths": list(transaction.get("paths"))`(원래 경로)만 넣고 `item_ids`는 비운다. `redo()`는 그 원래 경로로 `move_to_quarantine()`을 호출한다. 충돌 복원 경로를 추적하는 기존 테스트는 없다.
- 반증 검토 및 보호 장치: 복원 자체(`restore_item`)는 부모 폴더 재생성·충돌 회피·DB 실패 시 위치 보고 등 보호가 있다. 문제는 복원이 아니라 redo의 대상 선정이다. 부분 실패 undo 뒤 redo는 원본 중 복원 실패분을 `missing`으로 기록할 뿐 같은 오대상 구조를 공유한다.
- 호출 관계 및 영향 범위: [operation_queue.py](C:/twbeatles-repos/pyduplicate-finder/src/core/operation_queue.py) `_run_undo`·`_run_redo` → `HistoryManager` → `QuarantineManager`. UI의 실행 취소·다시 실행(Ctrl+Z·Ctrl+Y)과 작업 큐 redo가 같은 경로를 탄다.
- 권장 수정 방향: undo 트랜잭션에 실제 복원 경로(`restored_paths`)를 함께 기록하고, redo는 원래 경로가 아니라 그 실제 복원 경로를 격리 대상으로 삼는다. 충돌 복원이 발생한 트랜잭션은 redo 가능 여부를 재검증(경로 존재·내용 일치)하거나, 검증 불가 시 redo를 막고 안내한다. 삭제 확인 3단계는 그대로 둔다.
- 회귀 테스트: 삭제→원위치 차단 파일 생성→undo→redo 순서의 통합 테스트. 기대 결과는 차단 파일 유지, 복원본이 다시 격리됨, redo 상태 `completed`이다. 차단 파일이 복원본과 이름만 같고 내용이 다르면 반드시 구분되어야 한다.

### [ISSUE-002] 과거 테스트가 실제 앱 설정의 폴더 목록을 오염시켰고 잔재가 남아 있다

- 위치: [settings_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/settings_flow/legacy.py) `save_settings` 113행(`folders` 저장), [main_window.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window.py) `closeEvent` 257–275·`_create_settings` 56–71, [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py) `run()` 61–76, [conftest.py](C:/twbeatles-repos/pyduplicate-finder/tests/conftest.py) 격리 픽스처
- 심각도 및 우선순위: Medium / 수정 우선순위 2위(정리는 사용자 확인 후)
- 신뢰도: Confirmed (레지스트리 실측 + 단일 테스트 실행 전후 비교)
- 문제 및 발생 조건: 수정 전 GUI 테스트를 한 차례 돌리면 창 종료 시 실제 `QSettings`에 테스트 임시 폴더가 저장됐다. 현재 실제 저장소 루트의 `folders` 값은 `...\pytest-3379\test_gui_fail_fast_when_simila0\scan`이라는 존재하지 않는 pytest 경로다. 현재 `theme=dark`, `density=comfortable`는 사용자 설정으로 보이나 변경 여부까지는 단정하지 않는다.
- 실제 영향: 앱 시작 시 폴더 복원부는 존재하지 않는 경로를 걸러내므로([settings_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/settings_flow/legacy.py) 368행 주변 존재 필터) 치명적이지 않다. 그러나 사용자가 저장했던 폴더 목록이 오염된 값으로 밀려났을 수 있다.
- 코드·테스트 근거: 현재 [conftest.py](C:/twbeatles-repos/pyduplicate-finder/tests/conftest.py)는 `DuplicateFinderApp._create_settings`를 임시 INI로 패치하며, 해당 단일 테스트를 오프스크린 실행한 뒤 레지스트리 `folders`가 그대로여서 격리가 유효함을 확인했다. 다만 [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py) 71행은 `QSettings(ORG_NAME, APP_NAME)`를 직접 만들어 이 픽스처를 우회한다. 현재 그 경로를 호출하는 테스트는 없다.
- 반증 검토 및 보호 장치: 마이그레이션([settings_binding.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/adapters/settings_binding.py))은 빠진 키만 채우고 기존 값을 덮지 않는다. 오염은 마이그레이션이 아니라 종료 시 저장 경로에서 발생했다.
- 호출 관계 및 영향 범위: 모든 GUI 종료가 `closeEvent → save_settings`를 타므로, 격리 없이 GUI 테스트를 돌리면 매번 같은 오염이 재발한다.
- 권장 수정 방향: (1) 실제 저장소의 `folders` 값을 사용자 확인 후 정리한다(본 감사에서는 쓰지 않았다). (2) [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py)도 `_create_settings()`로 일원화하거나, 테스트에서 `QSettings` 생성 자체를 임시 경로로 고정한다.
- 회귀 테스트: 테스트 전후 실제 저장소 스냅샷 비교, 또는 `QSettings(ORG_NAME, APP_NAME)` 직접 생성이 금지됨을 단언하는 정적 테스트. 입력 조건은 GUI 테스트 실행, 기대 결과는 실제 저장소 불변이다.

### [ISSUE-003] SQLite 동시 쓰기에 busy 대기와 실패 전파가 없다

- 위치: [database.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/database.py) `_get_conn` 79–90·`_init_db`, [hash_cache.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/hash_cache.py) `update_cache_batch` 57–89, [scan_storage.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/scan_storage.py) `save_*_batch` 계열
- 심각도 및 우선순위: Medium / 수정 우선순위 3위
- 신뢰도: Likely (코드 근거 강함, 실제 BUSY 재현은 환경 제약으로 못함)
- 문제 및 발생 조건: 병렬 해싱 워커들이 스레드-로컬 커넥션으로 같은 DB에 동시에 쓰면 `SQLITE_BUSY`가 날 수 있다. WAL은 읽기 동시성만 돕고 쓰기-쓰기 직렬화에 대기자가 필요하다. 저장소 어디에도 `busy_timeout`이 없고, 실패는 로그만 남기고 조용히 반환된다.
- 실제 영향: 세션 파일·해시 배치 저장이 일부 누락되어 재개·증분 기준이 불완전해질 수 있다. 사용자 파일이 직접 손상되는 경로는 아니다.
- 코드·테스트 근거: `sqlite3.connect` 호출 4곳 어디에도 타임아웃·`PRAGMA busy_timeout`이 없다. `with conn:` 블록 실패 시 호출자는 성공으로 간주하고 계속 진행한다. 동시성 스트레스 테스트는 없다.
- 반증 검토 및 보호 장치: 스레드-로컬 커넥션이라 공유 커넥션 경쟁은 피했고, 배치는 청크 단위라 충돌 빈도가 낮다. Rust 배치 경로도 같은 저장 호출을 쓴다.
- 호출 관계 및 영향 범위: 해싱 믹스인→캐시 배치 저장→세션 재개·증분·결과 복원. 영향은 스캔 메타데이터에 한정된다.
- 권장 수정 방향: `_get_conn`과 `_init_db`에 `PRAGMA busy_timeout=5000`을 둔다. 배치 저장 실패는 재시도하거나 호출자에 전파하고 스캔 메트릭·경고에 기록한다.
- 회귀 테스트: 동일 DB에 대한 병렬 `executemany` 스트레스에서 손실 행 0건, `busy_timeout` 설정 단언, 실패 주입 시 경고 기록 확인.

### [ISSUE-004] 스케줄 시간 검증이 저장 계층에 없다

- 위치: [scheduler.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scheduler.py) `_parse_hhmm` 15–23, [jobs.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/jobs.py) `upsert_scan_job` 48–101, [settings_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/settings_flow/legacy.py) 202–209
- 심각도 및 우선순위: Low / 안정성 묶음에서 처리
- 신뢰도: Confirmed (코드 경로)
- 문제 및 발생 조건: GUI 저장은 `HH:MM` 엄격 검증을 통과한 값만 쓰지만, DB `upsert`는 검증 없이 저장한다. `_parse_hhmm`은 무효 입력을 clamp·기본값으로 흡수하므로(`25:99` → `23:59`) 의도와 다른 시각에 실행될 수 있다.
- 실제 영향: GUI 정상 경로에서는 발생하지 않는다. 직접 DB 입력·향후 API 경로에서만 조용한 시각 변경이 가능하다.
- 권장 수정 방향: `upsert_scan_job`에 같은 엄격 검증을 두고 실패 시 저장을 차단한다. 검증기는 스케줄러와 공유한다.
- 회귀 테스트: 무효 `time_hhmm` upsert 거부, 유효 범위 경계(`00:00`·`23:59`) 허용 확인.

### [ISSUE-005] 유사 탐지 의존성 누락 시 직접 생성한 워커가 조용히 모드를 바꾼다

- 위치: [worker.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/worker.py) 97–111, [scan_engine.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scan_engine.py) `validate_*` 87–110, GUI [scan_flow/legacy.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/main_window_parts/scan_flow/legacy.py) 427–438, [cli.py](C:/twbeatles-repos/pyduplicate-finder/cli.py) 192–197
- 심각도 및 우선순위: Low / 계약 정리 묶음에서 처리
- 신뢰도: Likely (GUI·CLI 보호 확인, 직접 호출 경로는 코드 근거)
- 문제 및 발생 조건: 생성자가 `IMAGE_HASH_AVAILABLE`·`DOCUMENT_HASH_AVAILABLE`이 거짓이면 요청 플래그를 조용히 끈다. GUI·CLI는 사전 검증 후 경고·중단하므로 보호되지만, `ScanWorker`를 직접 만드는 호출자는 유사 스캔을 요청해 놓고 정확 스캔 결과를 받을 수 있다.
- 권장 수정 방향: 호환을 깨지 않는 선에서 경고 로그와 `latest_scan_warnings` 기록 중 하나를 둔다. 3단계 확인 흐름은 손대지 않는다.
- 회귀 테스트: 의존성 없음 + 유사 플래그 요청 시 경고 기록 단언(해당 환경에서만 실행).

### [ISSUE-006] 빈 프리셋 이름이 하나의 파일로 수렴한다

- 위치: [preset_manager.py](C:/twbeatles-repos/pyduplicate-finder/src/core/preset_manager.py) `_get_preset_path` 28–34, `save_preset` 36–62
- 심각도 및 우선순위: Low / 계약 정리 묶음에서 처리
- 신뢰도: Confirmed (코드 경로)
- 문제 및 발생 조건: 이름 정규화가 빈 문자열이 되면(`""`·공백·기호만) 모두 `<preset_dir>/.json` 하나로 저장·삭제된다.
- 권장 수정 방향: 정규화 뒤 빈 이름 저장을 거부하고 호출부에 검증 메시지를 올린다.
- 회귀 테스트: `save_preset("")`은 `False`이며 파일이 생기지 않아야 한다.

## 5. Potential Functional Gaps

### 확인된 공백

- 테스트 격리의 사각지대: [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py)의 직접 `QSettings` 생성은 현재 픽스처 밖에 있다. 호출하는 테스트가 없어 당장 오염은 없으나, 누군가 `run()`·`create_application()`을 테스트에서 호출하면 실제 설정이 다시 오염된다.
- 파일 잠금 점검의 한계: POSIX의 `flock`은 자문 잠금만 보고, Windows는 1바이트 시험 잠금만 건다. 다른 프로세스가 다른 방식으로 점유하면 검출이 안 된다. 삭제 전 보조 수단으로는 유효하나 단독 보증이 아니다([file_lock_checker.py](C:/twbeatles-repos/pyduplicate-finder/src/core/file_lock_checker.py)).

### 가능성 높은 공백

- 일정 DB 검증 부재(ISSUE-004와 동일): GUI가 막아주지만 저장 계층 계약이 비어 있다.
- watch 폴링 비용: watchdog이 없으면 2.5초마다 전체 `os.walk` 스냅샷을 만든다([watch_controller.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/controllers/watch_controller.py) 128–155). 대규모 트리에서 CPU·IO 부담이 커질 수 있다. 측정한 수치는 없어 성능 공백으로만 둔다.

### 검증 필요 가설 (결함 아님)

- 화면 낭독기·고대비·125%·200% 배율·macOS·Linux 동작은 확인하지 않았다.
- 결과 그룹 키 직렬화(`str(tuple)`→`json`→`ast.literal_eval` 폴백, [result_schema.py](C:/twbeatles-repos/pyduplicate-finder/src/core/result_schema.py))의 충돌 가능성은 이론상 있으나 실제 충돌 입력은 찾지 못해 가설로 둔다.

## 6. Documentation Mismatches

- `AGENTS.md`가 저장소에 없다. 감사 요청 입력 중 유일한 부재다. 에이전트 규칙은 [claude.md](C:/twbeatles-repos/pyduplicate-finder/claude.md)(프로젝트 규칙 스냅샷)와 사용자 스코프 규칙으로만 확인했다.
- 의존성 서술 불일치: [requirements.txt](C:/twbeatles-repos/pyduplicate-finder/requirements.txt)는 `PySide6-Fluent-Widgets>=1.11.3`을 두는데, 컨텍스트 문서는 외부 Fluent 의존 없이 순수 PySide6로 패턴을 이식했다고 적는다. 주석에 Path A 조건이 있으니 정리(필수·선택·조건부 명시)가 필요하다.
- 버전 하한 분산: README·컨텍스트는 Python 3.11+, [ruff.toml](C:/twbeatles-repos/pyduplicate-finder/ruff.toml)은 `py310`, [pyrightconfig.json](C:/twbeatles-repos/pyduplicate-finder/pyrightconfig.json)은 3.14, 실제 확인 환경은 3.15다. 문서·설정·실행 중 무엇이 기준인지 한 줄로 못 박을 필요가 있다.
- 과거 업데이트 메모의 테스트 통과 수치는 시점 기록이라 현재와 다를 수 있다. 불일치가 아니라 인용 시 주의점으로만 둔다.
- `PRODUCT.md`가 없다. 제품 방향 기준 문서가 없어 다음 디자인 작업의 근거가 비어 있다(후속 조치로 별도 작성).

## 7. Recommended Fix Plan

삭제 확인 3단계(예상 요약·사전 점검·최종 확인)는 건드리지 않는다.

### 즉시 수정

1. ISSUE-001 redo 대상 수정 — undo 트랜잭션에 실제 복원 경로 기록, redo는 그 경로만 격리. 예상 난이도 중. 의존성 없음.
2. ISSUE-002 설정 정리와 일원화 — 실제 저장소 `folders` 정리는 사용자 확인 후 수동으로. [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py)는 `_create_settings()`로 일원화. 예상 난이도 하. ISSUE-001과 독립적이라 순서 무관.

### 안정성 개선

3. ISSUE-003 `busy_timeout` + 저장 실패 가시화. 예상 난이도 중. 세션·증분 테스트와 함께 검증.
4. ISSUE-004 스케줄 저장 검증 공유. 예상 난이도 하. 스케줄러 테스트와 함께 검증.

### 구조 개선

5. ISSUE-005 경고 기록, ISSUE-006 빈 이름 거부. 예상 난이도 하. 공개 API 호환을 유지한다.
6. watch 폴링 상한(스냅샷 주기·범위 제한 또는 변경분만 스캔)은 측정 수치를 먼저 뽑고 판단한다. 선행 작업 없이 손대지 않는다.

## 8. Test Recommendations

- 단위: redo 충돌 시나리오(ISSUE-001), 빈 프리셋 거부(ISSUE-006), 무효 스케줄 거부(ISSUE-004), 의존성 누락 경고(ISSUE-005).
- 통합: 종료 시 실제 설정 불변(오프스크린 GUI 기동→종료 후 저장소 스냅샷 비교), 예약 저장→다음 실행 시각 계산 왕복.
- E2E: 스캔→삭제→undo→redo 전체 체인에서 차단 파일이 살아남는지 사람 눈이 아닌 어서션으로 확인.
- 동시성: 동일 DB 병렬 배치 저장 스트레스, 취소 토큰 재사용 시나리오(기존 `dup06` 계열 확장).
- 플랫폼: Windows 실기 위주이나 가능하면 Linux 실기에서 잠금·심볼릭·권한 케이스만 선별 실행. 고대비·배율·낭독기는 별도 접근성 세션에서 다룬다.

## 9. Final Assessment

- 기능 정확성: 스캔·분류·내보내기 본류는 근거가 탄탄하다. redo 한 갈래(ISSUE-001)만 확정 결함이다.
- 안정성: 취소·실패·재개의 뼈대는 있으나 저장 계층의 동시성 여유(ISSUE-003)가 아쉽다.
- 데이터 무결성: 격리함·롤백·존재 필터가 받쳐준다. ISSUE-001은 격리함 안에 있어 복구 가능하지만 의도 밖 이동이라 High를 유지한다.
- 오류 복구: 세션 상태 전이와 결과 롤백이 코드에 있다. 저장 실패의 조용한 흡수만 고치면 된다.
- 호환성: Windows 실측만 했고, macOS·Linux·보조 기술·배율은 미확인으로 둔다.
- 테스트 신뢰도: 격리 픽스처는 유효함을 실측했고, 본 감사가 실행한 테스트는 1건뿐이라 전체 신뢰도는 기존 스위트에 기대지 않았다.

가장 먼저 수정할 문제 3개: ISSUE-001(충돌 복원 뒤 redo 오대상), ISSUE-002(설정 오염 정리와 `QSettings` 생성 일원화), ISSUE-003(`busy_timeout`과 저장 실패 가시화).

## 10. Follow-up — 감사 후 수정 (2026-12-26)

감사 당일 아래 수정을 적용하고 검증했다. 삭제 확인 3단계는 그대로 둔다.

- ISSUE-001: `undo()`가 실제 복원 경로를 redo 항목에 기록하고, `redo()`는 그 경로만 격리한다. 이전 형식 항목은 원래 경로로 폴백한다. 신규 회귀 테스트(`test_redo_after_conflict_restore_targets_restored_file`)는 수정 전 실패·수정 후 통과를 확인했다.
- ISSUE-002(코드 부분): [app.py](C:/twbeatles-repos/pyduplicate-finder/src/ui/app.py)의 직접 `QSettings` 생성을 `DuplicateFinderApp._create_settings()`로 일원화했다. 실제 저장소의 `folders` 잔재는 사용자 확인 전이라 손대지 않았다.
- ISSUE-003: 스레드-로컬 커넥션과 `_init_db`에 `PRAGMA busy_timeout=5000`을 두었다. `PRAGMA busy_timeout` 단언 테스트를 추가했다.
- ISSUE-004: `is_valid_hhmm()`을 [scheduler.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scheduler.py)에 두고 `upsert_scan_job`에서 무효 시간을 `ValueError`로 차단한다. GUI 저장 검증과 같은 정규식이다.
- ISSUE-005: 의존성 누락으로 꺼진 유사 엔진 요청을 `_similar_engine_warnings`에 기록하고 스캔 경고에 합친다.
- ISSUE-006: 빈 프리셋 이름의 저장·삭제·내보내기·존재 확인을 거부한다.

검증: 집중 회귀 50건 통과, `pyright` 0건, `ruff check src tests` 통과. 전체 스위트는 250 passed·27 skipped이며, 640×560 가로 스크롤 2건(`test_pages_fit_without_horizontal_scroll`)은 수정 전 바닥에서도 동일하게 실패하는 기존 환경 문제라 이번 변경과 무관하다. 실제 설정 `folders`는 전체 스위트 실행 전후로 변하지 않았다.

### 2026-12-26 추가 조치 (2차 목표)

- 실제 저장소 `folders`의 pytest 잔재를 제거했다(테마·밀도는 untouched). 제거 전 값은 `...\pytest-3379\test_gui_fail_fast_when_simila0\scan` 1건이었다.
- [PRODUCT.md](C:/twbeatles-repos/pyduplicate-finder/PRODUCT.md)를 작성했다(권장안 적용, 플랫폼은 `desktop`으로 실측 기재).


