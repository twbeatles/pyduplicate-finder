# PROJECT_AUDIT 02 — Rust 코어·패키징·보안

- 일자: 2026-12-26
- 범위: 1차 감사(기능·런타임 안정성)에서 덜 본 세 영역. 같은 판단 기준(Confirmed/Likely, 심각도 분리, 실행 못한 것은 사실대로)을 적용한다.
- 원칙: 제품 코드를 수정하지 않고 감사 보고서만 작성. 삭제 확인 3단계는 유지 대상으로 보고 손대지 않는다.

## 1. Executive Summary

Rust 코어 자체는 정합하다. 부분 해시(앞 4096B + 8192B 초과 시 뒤 4096B)·전체 BLAKE2b·1MiB 바이트 비교·취소 토큰의 의미가 파이썬 폴백과 일치하고, 오류·취소도 같은 값(`false`·상태 문자열)으로 수렴한다. 문제는 경계에 있다. 발견 단계의 대소문자 정책이 백엔드마다 달라 POSIX에서 파일 집합이 갈라질 수 있고, Rust 명시 선택·패키징 누락 모두 조용히 파이썬으로 대체되며 사용자는 무엇으로 돌고 있는지 알 수 없다. 보안은 공격 표면이 좁다. 서브프로세스·`eval`·`pickle`·네트워크 호출이 없고, SQL은 값 바인딩을 쓰며, 결과 스키마 파서는 안전한 `ast.literal_eval`이다. 패키징은 자동 검증이 없고 수동 smoke에만 의존한다.

## 2. Project Understanding

네이티브 브릿지는 [bridge.py](C:/twbeatles-repos/pyduplicate-finder/src/core/native/bridge.py)가 `pydup_core`를 감싸고, 스캐너 믹스인이 백엔드를 선택한다. [discovery.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/discovery.py)와 [hashing.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/hashing.py)는 테스트에서 메서드가 교체되면 Rust를 쓰지 않는 가드를 둔다. Rust 쪽은 [lib.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/lib.rs)가 GIL을 풀고(`detach`) [hashing.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/hashing.rs)·[byte_compare.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/byte_compare.rs)·[discovery.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/discovery.rs)로 위임한다. 빌드는 `scripts/build_rust_core.ps1`(maturin 휠 빌드·설치) 뒤 `PyInstaller PyDuplicateFinder.spec` 순서이며, 자동화된 exe 검증은 없고 [MANUAL_VERIFY.md](C:/twbeatles-repos/pyduplicate-finder/tests/MANUAL_VERIFY.md)의 수동 절차만 있다. 이 환경에는 휠이 설치되어 있지 않아(`import pydup_core` 실패 확인) 파이썬 폴백으로 동작한다.

## 3. Audit Coverage & Limitations

### 확인한 모듈

- [bridge.py](C:/twbeatles-repos/pyduplicate-finder/src/core/native/bridge.py) 전체, Rust 5종([lib.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/lib.rs)·[hashing.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/hashing.rs)·[discovery.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/discovery.rs)·[byte_compare.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/byte_compare.rs)·[cancellation.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/cancellation.rs)·[models.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/models.rs)·`Cargo.toml`), [PyDuplicateFinder.spec](C:/twbeatles-repos/pyduplicate-finder/PyDuplicateFinder.spec) 전체, [build_rust_core.ps1](C:/twbeatles-repos/pyduplicate-finder/scripts/build_rust_core.ps1), 요구사항·워크플로 2종, `src/core` 대상 주입·경로·비밀정보 grep.

### 수행한 검증

- `cargo fmt --check` 통과. `cargo test`는 이 머신에 MSVC 링커가 없어 컴파일 단계에서 실패했다(코드 문제가 아니라 환경 문제로 기록한다).
- `import pydup_core` 실패와 `is_rust_available() == False`를 직접 확인했다. 즉 이 환경의 모든 스캔은 파이썬 경로이며, Rust parity 25종은 실행하지 않았다.
- UI에 활성 백엔드 표시가 없음을 `src/ui` 전체 검색(0건)으로 확인했다.
- 운영 환경변수 2종이 README·`docs`에 전혀 언급되지 않음을 검색(0건)으로 확인했다.

### 미확인 영역

- Rust parity·벤치마크, frozen exe 빌드·실행, Linux·macOS 동작, 화면 낭독기·고대비·배율. 아래에서 검증했다고 쓰지 않는다.

## 4. Findings

### [ISSUE-007] 발견 단계 대소문자 정책이 백엔드마다 다르다 (POSIX)

- 위치: [discovery.rs](C:/twbeatles-repos/pyduplicate-finder/rust/pydup_core/src/discovery.rs) `build_globset` 120–145(`case_insensitive(true)`)·`is_hidden_or_system_name` 88–95 / [filters.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/filters.py) `_normalize_match` 74–78·`_is_hidden_or_system_name` 113–121
- 심각도 및 우선순위: Low / 백엔드 투명화와 함께 처리
- 신뢰도: Likely (코드 근거 강함, POSIX 실행 제약으로 미실행)
- 문제 및 발생 조건: Rust는 포함·제외 패턴을 항상 대소문자 무시로 매칭하고 시스템 파일명 3종도 무시한다. 파이썬은 Windows에서만 소문자로 내리고, POSIX에서는 원본 대소문자를 지킨다. Linux·macOS에서 `*.TMP` 제외나 대문자 `THUMBS.DB`가 백엔드에 따라 다르게 걸러진다.
- 실제 영향: Windows에서는 양쪽이 사실상 무감각이라 차이가 안 난다. POSIX에서만 스캔 집합이 갈라진다.
- 권장 수정 방향: 매칭 정책을 한쪽 기준으로 통일하고 parity 테스트에 대소문자 케이스를 추가한다.
- 회귀 테스트: 대소문자 패턴·시스템 파일명의 백엔드별 동일 결과 단언(POSIX 환경에서 실행).

### [ISSUE-008] Rust 백엔드 부재·명시 선택이 조용히 파이썬으로 대체되고 표시도 없다

- 위치: [bridge.py](C:/twbeatles-repos/pyduplicate-finder/src/core/native/bridge.py) `get_backend_name` 62–74 / [discovery.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/discovery.py) `_use_rust_discovery` 23–40 / [hashing.py](C:/twbeatles-repos/pyduplicate-finder/src/core/scanner/hashing.py) `_use_rust_hashing` 30–41
- 심각도 및 우선순위: Medium / 표시·경고 추가부터 처리
- 신뢰도: Likely (폴백 경로 코드 확정 + 이 환경에서 휠 부재 실측, 경고 없음은 UI 검색으로 확정)
- 문제 및 발생 조건: `scan_backend="rust"`나 `PYDUP_SCAN_BACKEND=rust`를 지정해도 휠이 없으면 예외가 삼켜지고 파이썬으로 돈다. 어디에도 경고·상태가 남지 않고, UI에는 활성 백엔드 표시 자체가 없다. 패키징 절에서 휠 선행 설치를 강제하지 않아 frozen exe도 같은 조용한 대체가 가능하다.
- 실제 영향: 스캔 결과는 정확하나 2배 성능 기대가 깨지고, 사용자는 느린 이유를 알 수 없다.
- 권장 수정 방향: 명시 선택 실패는 경고(스캔 경고·상태 표시 중 하나)에 남기고, 설정·결과 화면에 활성 백엔드를 표시한다. 삭제 확인 3단계는 그대로 둔다.
- 회귀 테스트: 휠 없는 환경에서 `scan_backend="rust"` 지정 시 경고 기록과 결과 정상 완료를 함께 단언한다.

### [ISSUE-009] 패키징 검증이 수동 절차에만 의존한다

- 위치: [PyDuplicateFinder.spec](C:/twbeatles-repos/pyduplicate-finder/PyDuplicateFinder.spec) (`binaries=[]`, `pydup_core`는 hiddenimport만) / [MANUAL_VERIFY.md](C:/twbeatles-repos/pyduplicate-finder/tests/MANUAL_VERIFY.md) / `.github/workflows` (exe 빌드 워크플로 없음)
- 심각도 및 우선순위: Low / 빌드 문서·연속성 묶음에서 처리
- 신뢰도: Confirmed (파일·워크플로 목록 실측)
- 문제 및 발생 조건: exe 성공 여부를 CI가 확인하지 않고, `pydup_core`는 빌드 환경에 휠이 있을 때만 딸려 들어간다. `numpy.random` 제외와 `imagehash`→`numpy` 조합의 실행 시점 파손 여부도 자동 검증이 없다(현 코드는 확정적 파손이 아니라 후보로만 둔다).
- 권장 수정 방향: wheel 선행 설치를 패키징 문서의 필수 순서로 못 박고, frozen exe 최소 기동·스캔 smoke를 자동화한다.
- 회귀 테스트: 빌드 산출물 존재 + 최소 스캔 완료 + 활성 백엔드 보고를 자동 검사한다.

### [ISSUE-010] 운영 환경변수가 문서에 없다

- 위치: [bridge.py](C:/twbeatles-repos/pyduplicate-finder/src/core/native/bridge.py) 64행(`PYDUP_SCAN_BACKEND`) / [database.py](C:/twbeatles-repos/pyduplicate-finder/src/core/cache_manager/database.py) 13·54행(`PYDUPLICATEFINDER_DB_PATH`)
- 심각도 및 우선순위: Low / 문서 정리 시 함께 처리
- 신뢰도: Confirmed (README·`docs` 검색 0건)
- 문제 및 발생 조건: 백엔드 강제와 DB 경로 재지정은 지원·장애 대응에 쓰는 변수인데, 사용자가 값 존재 자체를 모른다.
- 권장 수정 방향: README 운영 절에 두 변수의 용도·값·기본값을 명시한다.

## 5. Security Notes (결함 없음 — 검증된 강점)

- 서브프로세스·`os.system`·`eval`·`exec`·`pickle`·네트워크 호출이 `src`·진입점에 없다(grep 실측).
- SQL 값 바인딩을 쓴다. f-string 보간은 내부 식별자(`PRAGMA table_info`, 고정 SAVEPOINT 이름)에만 있다.
- 결과 키 파싱은 `ast.literal_eval`+`json` 폴백이라 코드 실행이 없다.
- 프리셋 이름은 파일명 안전 집합으로 정규화한다(빈 이름은 1차 감사에서 차단했다).
- 격리함 파일명은 시각+난수라 충돌·예측이 어렵고, 복원은 사용자 본인 디스크 경로에만 쓴다.

## 6. Documentation Mismatches

- 패키징 절이 휠 선행 설치를 필수 순서로 적지 않았다. 설치 절의 "(선택) Rust 코어"와 이어지지 않는다([README.md](C:/twbeatles-repos/pyduplicate-finder/README.md) 209–214·295–301).
- 운영 환경변수 2종이 사용자 문서에 없다(ISSUE-010).
- 과거 메모의 parity·벤치 수치는 시점 기록이라 현재와 다를 수 있다. 참고용으로만 둔다.

## 7. Recommended Fix Plan

삭제 확인 3단계는 건드리지 않는다.

1. ISSUE-008 표시·경고 추가 (하). 백엔드 표시가 생기면 ISSUE-009 smoke 조건에도 쓴다.
2. ISSUE-007 매칭 정책 통일 + parity 케이스 (하, POSIX 실행 필요).
3. ISSUE-009 문서 순서 명시 + smoke 자동화 (중). 빌드 환경이 생기면 시작한다.
4. ISSUE-010 문서화 (하).

## 8. Test Recommendations

- POSIX 전용: 대소문자 패턴·시스템 파일명의 백엔드 동일 결과.
- 휠 없는 환경: `scan_backend="rust"` 지정 시 경고+정상 완료.
- 패키징: frozen exe 최소 기동·스캔·백엔드 보고 자동 검사.
- 보안: 신규 파일 I/O·역직렬화 추가 시 주입·순회·매직바이트 검사를 회귀에 포함한다.

## 9. Final Assessment

- Rust 정확성: 부분·전체 해시와 바이트 비교의 의미가 폴백과 일치한다. 코어 자체 결함은 찾지 못했다.
- 백엔드 투명성: 조용한 대체가 이 범위의 가장 큰 문제다(ISSUE-008).
- 패키징 신뢰도: 수동 절차만 있어 재현성이 약하다(ISSUE-009).
- 보안: 검사한 표면에서는 결함이 없다. 네트워크 기능이 없어 관련 항목은 대상이 아니다.
- 테스트 신뢰도: `cargo fmt` 통과, `cargo test`는 링커 부재로 미실행, parity는 휠 부재로 미실행이라 기존 스위트 기록에 기대지 않는다.

가장 먼저 할 일 3개: ISSUE-008(백엔드 경고·표시), ISSUE-007(매칭 정책 통일), ISSUE-010(환경변수 문서화).

## 10. Follow-up — 감사 후 수정 (2026-12-26)

- ISSUE-008: 명시적 `rust` 요청이 파이썬으로 끝나면 `latest_scan_warnings`에 기록하고, 스캔 메트릭에 `backend_hashing`·`backend_discovery`를 남긴다. GUI에는 상태 표시줄 백엔드 표시와 폴백 토스트를, 한·영 i18n 키 2종과 함께 추가했다. 신규 회귀 테스트는 통과했다.
- ISSUE-007: Rust 발견 매칭을 파이썬 폴백과 일치시켰다(Windows에서만 대소문자 무시). Rust 통합 테스트와 POSIX parity 테스트를 추가했다. 단, 이 환경에는 MSVC 링커·휠이 없어 Rust 컴파일·parity 실행은 검증하지 못했다.
- ISSUE-009·010: README 한·영에 휠 선행 설치 순서와 운영 환경변수 2종을 문서화했다.

검증: 집중 회귀 통과, `pyright` 0건, `ruff` 통과, `cargo fmt --check` 통과. 삭제 확인 3단계는 그대로 둔다.

### 빌드 실측 (2026-12-26)

- `PyInstaller PyDuplicateFinder.spec` 빌드 성공(`dist/PyDuplicateFinderPro.exe`, 약 75MB).
- 빌드 환경에 휠이 없어 `pydup_core`는 포함되지 않았다. 이 frozen exe는 Python 폴백으로 동작하며, 상태 표시줄 백엔드 표시로 확인할 수 있다.
