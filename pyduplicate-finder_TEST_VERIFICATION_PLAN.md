# pyduplicate-finder — 실파일 무결성 중심 테스트 검증·고도화 실행 지시서

> 대상: `twbeatles/pyduplicate-finder` · GitHub: https://github.com/twbeatles/pyduplicate-finder  
> 조사 기준: 2026-10-15, `main` HEAD `c7bf9a5aae8f` (착수 시 최신 HEAD를 다시 기록)  
> 문서 목적: **스캐너가 정확한 중복을 찾아내고, 삭제·격리·복원 시 사용자의 원본 바이트를 잃지 않는다는 것을 실파일 실행으로 증명**한다.  
> 사용자 지시: 아래 계획을 단순 제안으로 끝내지 말고 환경이 허용하는 범위에서 코드·테스트·CI·증거 문서를 구현하고 검증하라. 실제 수행하지 않은 검증은 `BLOCKED` 또는 `NOT RUN`으로 표시한다.

## 0. 최상위 실행 계약

1. 시작할 때 README/`claude.md`/`gemini.md`/현재 에이전트 지침·기존 사용자 변경·최근 커밋을 읽고 `git status --short`, HEAD SHA, Python·Rust·Windows 환경, 설치된 `pydup_core` 위치와 버전을 기록한다. 다른 사람이 작업한 변경을 삭제하거나 무조건 덮어쓰지 않는다.
2. 허용되는 **삭제/격리/하드링크/영구삭제 대상은 테스트 하네스가 해당 실행에서 만든 격리 디렉터리 내부**로 한정한다. 루트 디렉터리·사용자 홈·실사진·백업·공유 폴더에는 파괴적 테스트를 실행하지 않는다. 대상 경로가 테스트 루트 밖이면 실행 전 거부한다. junction, symlink, `..`, 경로 교체 등으로 안전 경계를 벗어날 수 있는지 검증한다.
3. 기존 기능(하드링크 Undo, 격리함, 시스템 폴더 보호, preflight, Rust fallback, SQLite WAL, 결과 스키마 v3)을 이미 구현되어 있음에도 새로 만들거나 과거 버그로 재신고하지 않는다. 먼저 테스트로 현 동작을 확인한다.
4. 모의 객체만 사용하는 단위 테스트 증가는 성과가 아니다. **실제 임시 파일 바이트·inode/file ID·SQLite DB·Python/Rust 백엔드·Windows 실제 파일시스템**으로 불변식을 검증해야 한다. 별도 OS/권한 검증은 운영자 승인 없이 수행하지 않는다.
5. 성공 기준은 **핵심 위험별 독립 oracle PASS + 의도적 결함을 검출한 RED 증거 + 수정 후 GREEN + 원본 불변**이다. 테스트 수/커버리지 증가는 보조 지표다. `SKIP`을 `PASS`로 합산하지 않는다.
6. `git clean -fdx`, 무차별 `rm -rf`/`rmdir`, 테스트 외 경로 재귀 삭제, 운영 캐시 초기화, 원본 스캔 대상 자동 삭제 금지. 긴 실행은 시간·메모리 상한을 둔다. 실제 사용자 파일은 읽기 전용으로도 테스트에 사용하지 않는다.

## 1. 조사 기준선 — 실제 확인한 코드·테스트·CI

- Python 코어·GUI: `src/core/scanner/`, `src/core/native/`, `src/core/cache_manager/`, `src/core/operation_queue.py`, `src/core/quarantine_manager.py`, `src/core/history.py`, `src/core/preflight.py`, `src/core/result_groups.py`, `src/core/result_schema.py`, `src/ui/`, `cli.py`.
- Rust 코어: `rust/pydup_core/` (`hashing.rs`, `byte_compare.rs`, `discovery.rs`, `cancellation.rs`), `scripts/test_rust_core.ps1`.
- 기존 테스트 예: `tests/test_hardlink_undo.py`는 Windows에서 하드링크 교체 후 복원을 검사한다; `tests/test_result_groups.py`는 유사/이름/폴더 그룹의 하드링크 부적격을 확인한다; `tests/test_cli.py`는 현재 출력 계약을 가짜 worker로 검사한다. 이들 테스트를 대체하거나 복제하지 않는다.
- 확인된 자동화 `.github/workflows/rust-audit.yml`은 `rust/**` 등 Rust 변경에만 반응하며 cargo fmt/clippy/test/machete/audit를 실행한다. 최근 `rust-audit` 실행은 성공했다. **Python 전체 테스트/연결된 PyO3 바인딩 실측이 필수 PR 게이트인지 별도 증거를 확인할 것.** 없다면 확장한다.
- 현재 `QuarantineManager.move_to_quarantine()`은 실제 `shutil.move` 후 DB 이력 삽입, 실패 시 롤백을 시도한다. `restore_item()`은 충돌 시 별도 경로를 만들고 DB 상태를 갱신한다. 이 **파일·DB 사이 비원자적 구간**을 의도적 장애로 점검하되 결함 확정은 재현 후에만 한다.
- 조사 출처: [README](https://github.com/twbeatles/pyduplicate-finder/blob/main/README.md), [quarantine_manager.py](https://github.com/twbeatles/pyduplicate-finder/blob/main/src/core/quarantine_manager.py), [rust-audit.yml](https://github.com/twbeatles/pyduplicate-finder/blob/main/.github/workflows/rust-audit.yml).

## 2. Phase 0 — 재현 가능 기준선·안전 하네스

- `docs/quality/2026-10-file-safety/BASELINE.md`에 HEAD/OS/FS(NTFS인지)/Python/Rust/PyO3/의존성·커밋 전 변경, 기존 테스트 명령·통과/실패/skip을 남긴다.
- 먼저 기존 테스트를 실행한다. 예시 명령은 `python -m pytest tests -q`, `python -m pyright`(설치 시), `(cd rust/pydup_core && cargo test --all-targets --all-features)`이며 **실제 저장소 설치 가이드를 우선**한다. 환경 미설치면 실패로 숨기지 말고 원인 기록.
- `tests/quality/fixtures_factory.py` 등 테스트 격리 루트, 유효한 canonical root 판정, 테스트 매니페스트(`file path`, `SHA-256`, size, file ID, mtime, 예상 KEEP/DELETE, 권한)를 별도 구현한다. 항상 미리보기/manifest 검증 후 임시 디렉터리 내부에서만 실행.
- 결정론적 케이스 세트: 동일 바이트·동일 이름 다른 바이트·빈 파일·한글/이모지 파일명·대소문자 차이·같은 크기 다른 내용·경로 길이 경계·잠긴 파일·부분 읽기 실패·숨김 파일·변경된 mtime·hardlink·symlink/junction·여러 볼륨·읽기 전용·내용 변경 TOCTOU. 미지원 OS/FS 항목은 개별 `BLOCKED`.
- 독립 oracle은 `hashlib.sha256` **파일 전체 스트리밍** + `filecmp` 또는 순차 byte comparison + `os.stat()`/Windows file identity를 사용하되 프로덕션의 중복 분류기/선택 정책 함수를 import하여 기대값을 계산하지 않는다. hash만 같고 바이트가 다르면 정확 중복으로 승인하지 않는다.
- 테스트 데이터 최소 30개 시나리오, 최소 2개 크기 등급(1KB, 16MiB), 큰 부하 검증은 opt-in 별도. 수치 자체는 보조 기준.

## 3. Phase 1 — 정확 중복 및 Python↔Rust 실동작 parity (P0)

| ID | 실제 실행 시나리오 | 독립 기대값/반드시 검증할 불변식 |
|---|---|---|
| DUP-01 | 서로 다른 경로의 동일 바이트 / 동일 이름 다른 바이트 | 정확 중복 그룹에 **바이트가 같은 경우만** 포함. group cardinality·고유 파일 ID 비교 |
| DUP-02 | 0바이트/같은 크기 다른 내용/부분 해시만 동일 | false positive 0, 최종 byte comparison 정책 고정 |
| DUP-03 | hardlink 및 symlink / cycle | 같은 물리 파일의 중복 집계 방지; 루트 외 링크를 통한 삭제 대상 확장 금지 |
| DUP-04 | Rust 모듈 설치 상태와 명시적 Python fallback | 동일 매니페스트 대비 정확 그룹·정렬 규칙·제외 패턴·오류 분류 parity |
| DUP-05 | 파일 탐색 후 해싱 사이 바이트 변경 | stale fingerprint 감지·재검증·위험 작업 거절 |
| DUP-06 | 스캔 중 cancel→resume / 캐시 손상 | 최종 그룹과 clean scan 같음; 잘못된 캐시를 신뢰하지 않음 |
| DUP-07 | `selection_policy`, primary/secondary, safelist/ignore | 사전 정의한 KEEP 파일은 삭제/링크 후보에서 제외 |
| DUP-08 | CLI JSON v3/legacy loader/GUI 그룹 | serialized 결과와 재로드 후 파일/그룹 의미·결정 상태 동일 |

- 함수 내부를 mock한 Python/Rust 비교는 parity 증거가 아니다. 반드시 **빌드·import된 실제 `pydup_core`** 와 실제 fallback으로 두 번 돌리고 결과의 경로를 정규화하여 비교한다.
- 다중 스레드 탐색 결과 정렬 차이는 정규화하되 그룹 멤버 누락/오검출은 허용하지 않는다. 실파일 bytes baseline과 비교.
- property/metamorphic: 파일명을 바꿔도 byte 동등성이 유지됨; 새 무관 파일 추가가 기존 그룹을 뒤틀지 않음; 동일 파일 내용을 변경하면 이전 캐시의 중복 관계가 제거됨; 경로 순서 바꿔도 결과 집합 동일.

## 4. Phase 2 — 삭제·격리·복원·하드링크 종단간 검증 (P0)

| ID | 실험 | 합격 불변식 및 실패 기준 |
|---|---|---|
| FS-01 | 실제 격리→프로세스 종료→새 프로세스에서 복원 | 원래 SHA-256/크기/내용 복구, DB 상태 일치, 격리본 중복 잔류 없음 |
| FS-02 | 격리 이동 직후 **DB insert 오류** | 원본 위치 복귀 또는 복구 가능한 orphan 보고. 원본과 격리 파일이 동시에 사라지면 FAIL |
| FS-03 | 파일 이동 성공 후 **DB status update 오류** | 상태 reconciliation/명시적인 재시도; UI에 거짓 성공 표시 금지 |
| FS-04 | 원래 경로에 다른 내용 파일 생성 후 복원 | 새로운 파일 보존 + 안전한 충돌 이름으로 원본 복원; 두 파일 SHA 확인 |
| FS-05 | 하드링크 통합 및 Undo | 두 원래 파일의 바이트 복원 + 원본/대상 file ID·link count 전후 불변식; 다른 파일 삭제 금지 |
| FS-06 | 삭제 계획 저장 후 내용 변경/mtime 복원 위장 | 최신 바이트·파일 ID 기반 검증으로 stale plan 차단(현재 계약은 path/size/mtime; 한계는 별도 표시) |
| FS-07 | 취소·프로세스 kill을 격리/복원 경계에서 반복 | 가능한 상태 `before/after/recoverable`만 허용, orphan 자동 정리 또는 수동 복구 절차 입증 |
| FS-08 | 잠금 파일·권한 오류·디스크 공간 부족 시뮬레이션 | 실패 파일은 그대로, 이미 성공 파일/부분 실패가 분리 표시, 원본 삭제 0 |
| FS-09 | 자동 retention 경계(만료/미만/공간 압박) | 살아 있는 격리 레코드를 purge하지 않음; 삭제 대상 정확, 알림·기록 일치 |
| FS-10 | GUI 삭제 버튼→실제 worker→SQLite 이력→복원 | 테스트 계정 임시 폴더에서만 실파일 변화 검증. 가짜 `OperationResult`만 확인하면 불합격 |

- 실제 네이티브 삭제·하드링크는 **격리 루트에 생성한 파일만** 사용한다. root guard 및 `resolve()` 비교는 symlink/junction·경로 경합을 고려해 강화한다. 위험 경로 재검증을 명령 직전에 실시.
- failure injection은 파일 시스템을 강제 손상시키지 않고 격리 프로세스의 파일 API/DB commit 경계를 hook으로 중단한다. 강제 kill 시 백업 매니페스트와 임시 홈을 보존하고 사후 판독한다.
- 현재 rollback 구현/기존 `test_hardlink_undo.py`와 중복되는 단순 사례는 만들지 말고 **실질 미검증 간극**에 초점.

## 5. Phase 3 — 의도적 결함 검출(Mutation/Negative controls)

테스트가 GREEN인 후 임시 worktree 또는 독립 복사본에서 mutation을 **하나씩** 적용한다. 파괴적 결함을 운영 경로에서 시험하지 않는다. mutation 원복과 HEAD 확인은 필수.

| Mutant | 일시 변경 | 죽여야 할 테스트 |
|---|---|---|
| M1 | 같은 크기 파일이면 바이트 비교 생략 | DUP-02 |
| M2 | cached fingerprint 무조건 신뢰 | DUP-05/06 |
| M3 | 하드링크 동등 파일을 별도 파일로 집계 | DUP-03 |
| M4 | 파일 이동 성공 뒤 DB INSERT 실패 무시 | FS-02 |
| M5 | 복원 시 기존 파일 무조건 덮어쓰기 | FS-04 |
| M6 | 작업 계획의 stale 검사 건너뛰기 | FS-06 |
| M7 | 그룹 종류에 상관없이 hardlink 허용 | DUP-07/FS-05 |
| M8 | 격리 retention 기준 반전 | FS-09 |
| M9 | 오류 발생 후 무조건 `completed` 처리 | FS-08/10 |

- **최소 8개 실행·8개 검출을 목표**로 하되, 각 결과에 `original SHA`, mutation diff, test command, 비영(非零) exit, 실패 assertion, 원복 SHA를 기록한다. 검출 못 하면 `SURVIVED`로 남기고 검증 공백을 수정한다. 동일 assertion만 사소하게 변경한 mutation 개수 부풀리기 금지.

## 6. Phase 4 — CI·실환경 게이트

1. 기존 Rust audit workflow 유지. 별도 Python quality workflow를 추가하거나 현재 워크플로와 연동하여 **`src/**`, `tests/**`, `cli.py`, 종속성/패키징 변경 시** pytest·정적검사가 실제 실행되게 한다. `rust/**` 변경 시 PyO3 통합·Python fallback parity도 함께 실행하되 빌드 시간이 무리라면 단계별 분리하고 필수 위험 게이트 명시.
2. Windows runner에서 하드링크·파일 잠금·대소문자·긴 경로를 테스트한다. Linux runner는 가능한 범위에서 symlink·기본 filesystem parity만 수행. 미지원 케이스는 OS별 명시 `SKIP`/`BLOCKED`.
3. Rust wheel을 실제 설치하는 작업은 wheel 빌드·패키지 import provenance 검사 후 진행한다. Rust가 없는 Python만 실행하고 parity PASS 주장 금지.
4. 느린 작업/실수로 파일 삭제할 위험이 있는 시나리오는 `filesystem_real`/`slow` 등의 명시적 opt-in marker로 격리. 환경이 안전한 테스트 스크래치인지 assert하여 fail-closed. CI 기본 필수 subset에는 위험한 실제 파일 작업도 임시 폴더 격리 아래 포함한다.
5. 임의 변경으로 커버리지 수치를 낮추거나 테스트를 skip하지 않는다. 메모리/시간/파일 수 상한을 적용하고 성능 회귀는 환경별 중앙값 3회 측정, 정확성 게이트보다 후순위.

## 7. 결과물과 완료 판정

파일 경로(권장): `docs/quality/2026-10-file-safety/BASELINE.md`, `TEST_MATRIX.md`, `MUTATION_EVIDENCE.md`, `TEST_VERIFICATION_REPORT.md`; 테스트 코드는 `tests/quality/` 또는 현 저장소의 관례. 실제 파일/사용자 경로/개인정보가 로그로 남지 않게 경로 익명화.

최종 보고서에는 아래 표를 **테스트/시나리오 단위**로 채운다.

| ID | HEAD | OS/FS/백엔드 | 실행 명령 | expected(독립 oracle) | observed/파일 SHA | PASS/FAIL/BLOCKED | 증거 경로 |
|---|---|---|---|---|---|---|---|
| FS-01 | … | Windows/NTFS/native | … | sha256_before == sha256_after | … | … | … |

최종 합격은 (A) 기존 suite 회귀 0, (B) P0 위협 모두 PASS, (C) 실제 원본 loss 0, (D) Python/Rust 실제 binding parity PASS 또는 명시적 BLOCKED, (E) mutation 최소 8건 검출 증거, (F) CI 전체 필수 게이트 녹색, (G) 릴리스/EXE 실행이 대상이면 별도 실기동 PASS의 **교집합**. 하나라도 미검증이면 `PARTIAL/BLOCKED`로 보고한다. `BLOCKED` 항목에 환경·해결 전제·재검증 명령·책임자를 명시한다.

### 에이전트 최종 보고 양식

```text
BASE SHA / END SHA:
변경 파일과 의도:
기존 테스트(수, 실행시간, 실패·skip):
실파일 oracle 통과 / 미실행:
Python↔Rust 실제 결과 parity:
격리·Undo·하드링크·스캔 취소·복구 결과:
Mutation(죽음/생존/미실행), 증거:
CI PR 링크/상태:
발견한 실제 결함 및 재현·수정·재검증:
남은 차단 항목/위험(소유자·명령):
작업 범위 밖 파일 변경 여부:
```
