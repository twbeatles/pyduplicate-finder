# PyDuplicate Finder Pro — KTrain UI 기반 전면 재구축 실행 지시서

> 대상: `twbeatles/pyduplicate-finder` (수정 대상)  
> 시각·컴포넌트 기준: `twbeatles/ktrain` (참고 전용, 수정 금지)  
> 조사 기준일: **2026-10-15**  
> 문서 성격: **구현 에이전트 실행용 작업 명세 + 안전성/검증 게이트**  
> 범위: **GUI 셸·페이지·디자인 시스템·테마·UX·패키징·GUI 테스트**. 중복 검출/Rust 코어/CLI/DB 데이터 의미론의 변경은 원칙적으로 제외.

## 0. 에이전트에게 전달할 최상위 지시

당신은 `pyduplicate-finder`의 GUI를 `ktrain`의 **실제 코드에서 확인한 Fluent 기반 UI 시스템과 최대한 일치하도록** 전면 재구축하는 시니어 PySide6 개발자다. 기존 UI에 QSS만 덧입히거나 브랜드 색만 바꾸는 방식으로 마무리하지 말라. 다만 목적은 **시각적·상호작용적 동일 계열 경험**이지, 열차 예매 전용 구조/용어를 파일 관리 앱에 기계적으로 이식하는 것이 아니다.

1. 작업을 시작하면 **두 저장소의 최신 실제 파일 및 커밋을 다시 확인**하고 이 문서의 스냅샷과 대조한다. `ktrain`이 비공개이므로 권한 있는 GitHub 연결 또는 로컬 체크아웃을 사용한다. 접근 불가 시 추측으로 KTrain 구현을 재현했다고 주장하지 말고 증거와 함께 차단 사항으로 기록한다.
2. **Gate 0 (라이선스·의존성)** 를 통과하기 전 `PySide6-Fluent-Widgets`를 제품 의존성에 추가하거나 배포 빌드에 포함하지 않는다.
3. 기존 파일 관리 기능·데이터·안전 장치를 유지한다. 실제 사용자 파일을 삭제/이동/격리하는 자동 검증을 실행하지 않는다. 안전성 테스트는 임시 디렉터리와 독립적인 테스트 DB로 한정한다.
4. 구현은 단계별로 완료하고 **기존 테스트 + 독립 oracle + GUI 스모크 + 패키지 스모크**에서 증거를 남긴다. 기능 퇴행이 생기면 해당 단계를 수정하거나 롤백한다.
5. 기존 저장소의 `claude.md`, `gemini.md`, 기존 테스트/구현 문서에서 이미 해결된 작업은 다시 구현하지 않는다. 필요할 때 관련 지시사항은 존중하되, 이 문서의 목표와 충돌하면 근거를 적고 최소 변경안을 택한다.
6. 작업 트리에서 **삭제·덮어쓰기 전 상태를 검증**한다. `git clean -fdx`, 무조건적 `rm -rf`, 저장소 외부 디렉터리 삭제, 사용자의 다른 드라이브 정리 등은 금지한다. 기존 미커밋 파일을 보존하고 별도 브랜치/워크트리에서 작업한다.
7. 승인 없이 `ktrain` 저장소를 수정하거나 파일·이미지를 재배포하지 말고, 참고한 구현 패턴을 `pyduplicate-finder` 안에서 독립적으로 작성한다.

---

## 1. 분석 요약: 왜 '스타일 수정'으로는 부족한가

### 1.1 코드 기반 현황 비교

| 항목 | `pyduplicate-finder` 현황 | `ktrain` 실제 방식 | 실행 지시 |
|---|---|---|---|
| UI 프레임워크 | PySide6 / `QMainWindow` | PySide6 / `MSFluentWindow`(미지원 시 `FluentWindow`) | Gate 0 통과 시 셸을 qfluentwidgets 계열로 전환 |
| Fluent UI | 자체 `ModernTheme`+QSS, `src/ui/design_system/fluent.py` | `PySide6-Fluent-Widgets`, `qfluentwidgets` | '기존 Fluent 구현이 있으니 완료'라고 판정하지 말 것 |
| 내비게이션 | `Sidebar` + `QStackedWidget` | `addSubInterface`, `NavigationItemPosition.BOTTOM` | Fluent NavigationView로 전환, 기존 페이지 키 유지 |
| 카드/입력 | 커스텀 카드, `QPushButton` 등 | `HeaderCardWidget`, `BodyLabel`, `ComboBox`, `LineEdit`, `PrimaryPushButton` | 기능별 정형 컴포넌트 매핑 |
| 알림 | `ToastManager`, 자체 `InfoBar` | `InfoBar`, `MessageBox` | 상태 전달과 알림 수명/포커스 규칙 통일 |
| 테마 | 자체 Light/Dark QSS, 시스템 추종 | `Theme.AUTO`, `setTheme`, `darkdetect`, 네이티브 보정 | 단일 테마 상태 관리자 구성 |
| 레이아웃 | 페이지별 스크롤/스플리터 혼재 | 카드·페이지 골격, 반응형 `QSplitter` | 폭·높이 변화에 적응하도록 재구성 |
| 비즈니스 로직 결합 | `window.btn_*`, `window.chk_*` 등 동적 참조 및 다수 mixin | 페이지·워커·셸 구분 | 먼저 브리지/계약을 고정하고 점진적 추출 |
| 패키징 | `PyDuplicateFinder.spec` | `packaging/ktrain-gui.spec`, Qt 바인딩·리소스 수집 검사 | Fluent 리소스와 SVG/frameless 번들 검증 |

**중요한 발견:** 대상 저장소에는 이미 `src/ui/design_system/`, `src/ui/theme/`, `tests/test_design_system.py`, `tests/test_fluent_theme.py`가 존재한다. 토큰 중 일부는 KTrain(과거 srtgo)에서 유래한 값과 유사하지만, **실제 `qfluentwidgets`를 사용하는 KTrain 셸과는 다른 구현**이다. 현행 테스트를 만족시키는 QSS 변경만으로는 본 요청을 완료한 것으로 볼 수 없다.

### 1.2 정확히 확인한 주요 코드

**KTrain 참조 (읽기 전용)**

- `ktrain/gui/main_window.py` — `MSFluentWindow`, 내비게이션, 화면 크기, InfoBar, 창 종료 안전성
- `ktrain/gui/theme.py` — `Theme.AUTO`, OS 테마 감시, 네이티브 위젯 가독성 보정
- `ktrain/gui/app.py` — GUI 의존성 검증, DPI 초기화, 실행 진입점
- `ktrain/gui/qt_binding.py` — PySide6/PyQt 혼입 검사
- `ktrain/gui/pages/booking/base_shell.py` — `HeaderCardWidget`, `QSplitter`, 좁은 창에서 세로 전환, 액션바/진행 인디케이터
- `ktrain/gui/pages/booking/base_sections.py` — Fluent 입력 폼 및 그리드 간격
- `ktrain/gui/pages/settings/page.py`, `ktrain/gui/pages/settings/*` — 설정 화면 구조
- `ktrain/pyproject.toml` — GUI extra: `PySide6==6.12.0`, `PySide6-Fluent-Widgets==1.11.3` (**참조 시점의 버전**, 무조건적인 영구 핀 아님)
- `ktrain/packaging/ktrain-gui.spec`, `packaging/gui_bundle.py`, `tests/test_gui_qt_binding.py` — Fluent 의존성·배포 검증 참고

**PyDuplicateFinder 변경 대상**

- `main.py`, `src/ui/main_window.py` — 앱 진입점 및 `DuplicateFinderApp` (현재 `QMainWindow` 다중 상속)
- `src/ui/main_window_parts/ui_shell/legacy.py` — `init_ui`, `create_toolbar`, `apply_theme`, 페이지 전환
- `src/ui/pages/{scan,results,tools,insights,settings}_page.py` — 현재 5개 페이지 빌더
- `src/ui/components/sidebar.py`, `src/ui/components/toast.py`, `src/ui/components/results_tree/` — 내비게이션·알림·결과 트리
- `src/ui/design_system/`, `src/ui/theme/` — 자체 스타일·토큰·반응형 로직
- `src/ui/main_window_parts/{scan_flow,results_flow,settings_flow,tools_flow}/legacy.py`, `schedule_flow.py` — UI 위젯과 결합된 동작 코드
- `src/ui/controllers/*` — 동작·상태 제어 모듈
- `src/core/**`, `rust/pydup_core/**`, `cli.py` — 보존 대상 코어·CLI
- `tests/test_design_system.py`, `tests/test_fluent_theme.py`, `tests/test_main_window_result_bundle.py`, `tests/MANUAL_VERIFY.md`, `PyDuplicateFinder.spec` — 최소 회귀검증 기반

**스냅샷 식별:** 대상 기본 브랜치 `main`, 조회한 Git tree SHA `c7bf9a5aae8f8a2e2c47330ffe443151ac74981f`; KTrain 기본 브랜치 `master`, Git tree SHA `e64949077e38b6625e652dcedc3eae86d9f3aabc`. **트리 SHA는 커밋 SHA가 아니다.** 작업 시작 시 기본 브랜치 HEAD commit ID 및 변경된 파일을 별도로 기록한다.

**조사 한계:** 이 문서는 GitHub 연결로 확인한 코드 구조에 근거한다. 대상 저장소의 실제 GUI를 실행하여 화면을 촬영하거나 로컬 `pytest`·PyInstaller 빌드를 실행한 결과를 주장하지 않는다. 에이전트가 이 증거를 새로 확보해야 한다.

---

## 2. Gate 0 — 라이선스, 의존성, 환경 (필수 차단 게이트)

### 2.1 법적·배포 검토

- `PySide6-Fluent-Widgets`는 공급자 안내상 **비상업적 이용 GPLv3 / 상업적 이용 상용 라이선스**의 듀얼 라이선스다. 공급자 원문/설치 버전의 라이선스를 재확인한다.
- 대상의 `README.md`에는 **MIT License**라고 기재되어 있으나, 조회한 저장소 루트 트리에는 `LICENSE` 파일이 보이지 않았다. **README의 MIT 표기만으로 의존성 결합과 바이너리 재배포의 법적 적합성을 확정하지 말 것.** 배포 형태, 링크/번들 방식, 프로젝트 전체 라이선스, 상업적 사용 계획을 점검한다.
- GPLv3를 따르는 의존성을 도입해 배포하는 경우 소스 제공·저작권 고지 등 의무와 MIT 라이선스 코드의 결합 방식에 관한 법적 검토가 필요하다. 단순히 'MIT와 GPL은 호환되므로 문제 없음' 또는 '무조건 사용 금지'라고 단정하지 않는다.
- **배포 적합성이 확인되면 경로 A로 진행한다.** 불명확하거나 수용 불가하면 경로 B로 전환한다. 법률적 불확실성이 큰 상태에서 경로 A 배포 PR을 완료 처리하지 말고 명시적 차단 게이트로 남긴다.

| 경로 | 조건 | 구현 |
|---|---|---|
| **A: 기준 구현과 최대한 동일** | 의존성/라이선스/배포 적합성 확인 | `PySide6-Fluent-Widgets` 기반 `MSFluentWindow` + Fluent 위젯 사용 **우선안** |
| **B: 유사 시각 체계 독립 구현** | A의 라이선스·배포 조건 미충족 | 현재 순수 PySide6 기반의 `design_system`을 재구축. 화면 구조·간격·정보구조·상태 UX는 KTrain과 맞추되 라이브러리/구현이 동일하다고 주장하지 않음 |

공급자 라이선스 참고: <https://pyqt-fluent-widgets.readthedocs.io/en/latest/license.html>, <https://github.com/atiasn/PySide6-Fluent-Widgets>. 법률적 판단은 배포 시점의 계약·라이선스 원문을 기준으로 별도 검토할 것.

### 2.2 의존성·Qt 바인딩 규칙

- 작업 시작 환경(`python --version`, `pip freeze`, OS, Qt 플러그인 경로, 버전)을 기록.
- 경로 A: 격리된 `venv`에서 `PySide6`와 **PySide6용** `PySide6-Fluent-Widgets`만 사용. `PyQt-Fluent-Widgets`, `PyQt6-Fluent-Widgets`, `PySide2-Fluent-Widgets`를 병용하지 않는다. 이 패키지들은 모두 `qfluentwidgets` 네임스페이스를 사용하여 바인딩 혼입 위험이 있다.
- KTrain에서 확인한 `PySide6==6.12.0`, `PySide6-Fluent-Widgets==1.11.3`는 검증 출발점으로 사용하고, 기존 앱 Python 지원 범위·휠·운영체제/패키징 호환성을 검증한 뒤 버전 정책을 정한다. 사용자 환경을 이유 없이 Python 3.14 이상으로 끌어올리지 않는다.
- `ktrain/gui/qt_binding.py`의 바인딩/패키지 충돌 검사 원리를 참고하여 `pyduplicate-finder`에 독립 진단 스크립트를 만든다.
- 설치/빌드 실패 시 조용히 기존 UI로 폴백하고 '작업 완료' 처리하지 않는다. 실행 모드와 빠진 의존성을 정확히 표기한다.

---

## 3. 목표 UI 명세 (KTrain과 구조적으로 같은 계열)

### 3.1 최상위 셸

1. 앱 프레임은 KTrain과 같이 Fluent 내비게이션 셸로 구성한다(경로 A에서는 `MSFluentWindow` 우선, 미지원 환경에서 `FluentWindow` API를 검증하여 대체 가능).
2. 창 최초 크기 **약 1100×800**, 최소 크기 **약 640×560**을 출발점으로 하되 실제 DPI·모니터 작업 영역에서 잘림 없는 조건으로 최종 조정한다. KTrain의 `preferred_window_size()`와 동일한 *화면 가용 영역 clamp* 방식 적용.
3. 왼쪽 아이콘+텍스트 내비게이션: **스캔 / 결과 / 도구 / 분석**. 아래 고정 **설정**. 기존 5개 화면의 기능과 식별자(`scan`, `results`, `tools`, `insights`, `settings`)는 유지. 최초 화면은 기존과 동일한 스캔.
4. 페이지는 독립 `QWidget` 객체, 명확한 `setObjectName`, Fluent `addSubInterface`. 상단 페이지 제목/요약, 카드형 작업 구획, 여백과 스크롤 정책을 통일한다.
5. 범용 앱 툴바를 중복 생성하지 않는다. 기존 툴바의 실행 명령/단축키는 **해당 페이지 액션바/메뉴/숨김 QAction**으로 연결하여 기능 보존. 키보드 단축키 매핑 누락 금지.
6. 디자이너 임의 색/장식 금지. 참고 앱의 여백·타이포·카드와 동일 계층을 사용하며, 철도 용어/아이콘/브랜드는 복제하지 않는다. **강조 색은 KTrain의 빨간색 `#E4002B`를 초기 비교 기준**으로 하되 실제 파일 정리 앱에 맞는 대비/위험 동작 색 분리. 위험한 삭제 버튼은 기본 긍정 액션과 시각적으로 구별한다.
7. 다크/라이트/시스템 추종, 100%/125%/150%/200% DPI에서 탐색 메뉴·툴팁·테이블·대화상자·포커스 링이 일관되도록 한다. 기존 `app/theme`, `app/density`, `app/language` 키는 마이그레이션하되 제거/초기화 금지.

### 3.2 화면별 정보구조와 핵심 상호작용

#### 스캔 (`ScanPage`)

- KTrain `booking/base_shell.py`와 비슷한 **입력 조건 카드 → 실행 액션바 → 진행 정보 → 간략 결과** 흐름.
- 폴더 추가/드라이브 추가/선택 제거/전체 비우기와 폴더별 **역할** 테이블 유지. 드래그앤드롭, 보호 경로 및 중복 폴더 검증, 숨김/심볼릭 링크 옵션 보존.
- 기본 조건은 즉시 노출, 고급 조건(확장자, 크기, 이름/바이트, 유사 이미지·문서, 혼합 모드, 중복 폴더, strict, 증분, watch 등)은 `ExpandSettingCard` 또는 펼침 섹션 등으로 분리해 카드 폭을 넘기지 않는다. 원래 설정값·기본값·유효성 검사 로직 1:1 유지.
- 하단 주요 액션: **스캔 시작(PrimaryPushButton), 중단(PushButton)**; 진행 상태는 `ProgressBar`/`IndeterminateProgressRing`, 짧은 단계 메시지, 실패·부분 완료·취소 구분.
- 좁은 화면에서는 폼/요약을 세로 정렬하고 스캔 시작 버튼을 항상 식별 가능하도록 구성. 고급 설정을 가리는 대신 스크롤 제공.

#### 결과 (`ResultsPage`) — 최고 우선 검증 화면

- KTrain의 카드+분할 구조를 적용하되, **기존 `ResultsTreeWidget`의 선택·그룹·가상/증분 업데이트 계약을 우선 보존**한다. 외형 개선을 이유로 `QTableWidgetItem` 전체 재생성이나 항목 복제 방식으로 교체해 대용량 성능을 떨어뜨리지 말 것.
- 좌측 **중복 그룹/파일 결과 카드**, 우측 **선택 항목 미리보기·경로·메타데이터 카드**. `QSplitter` 사용, 넓은 창에서는 가로 배치, 좁은 창에서는 위·아래 또는 탭 전환(선택한 방식을 명세하고 접근성 보장).
- 필터 검색·증분 상태·세션 비교·선택/선택해제·스마트 선택·선택 규칙·내보내기·삭제(기존 프로그램 방식) 모두 가시적 UI에 연결.
- 빈 결과, 검색 중, 일부 오류/부분 완료, 비교 불가, 원본 파일 사라짐, 미리보기 실패 상태 각각 별도 시각 상태를 만들고, 실제 의미와 버튼 활성화를 정확히 일치시킨다.
- 미리보기는 기존 `PreviewController`의 작업 취소/요청 식별 및 GUI 스레드 안전성 계약 유지. 빠른 클릭으로 이전 파일 내용이 현재 선택에 잘못 표시되는 문제 방지.
- 삭제·격리 동작은 **필터로 보이는 항목 수와 전체 체크된 항목 수의 차이**를 확인하고 실행 전 대상 파일·그룹·복구 가능성·처리 예상치를 요약. 기존 사전 검증(`PreflightAnalyzer`)과 실행 큐를 반드시 통과시킨다.

#### 도구 (`ToolsPage`)

- 하나의 긴 스크롤에 무차별 나열하지 않고 KTrain 설정/카드 패턴과 유사하게 **비어 있는 폴더 / 격리함 / 예외 규칙 / 작업 기록 / 하드링크 관련 작업**을 구분.
- 위험 작업(격리함 영구 제거·전체 비우기·하드링크·파일 삭제)은 `MessageBox` 또는 동등한 안전 확인 UI, 대상 검증, 기본 취소, 중복 클릭 방지, 실행 결과 피드백 필요.
- 격리함 상태/날짜/크기 필터, 이전·다음 페이지 및 복구/제거 버튼 상태를 기존 구현과 일치시킨다. 기존 5,000건 이상 조회/보존 작업의 배치 정책에 영향을 주지 말 것.
- 하드링크와 격리는 **서로 다른 의미와 복구 정책**을 UI에서 설명한다.

#### 분석 (`InsightsPage`)

- 기존 스캔 성공/총 횟수, 예상 절감 공간, 실패율, 격리함 사용량 등 요약 값을 KTrain 스타일 카드형 KPI로 배치. 값/계산 의미를 임의 변경하지 말 것.
- 아래에는 스캔 세션 이력과 예약 실행 기록을 테이블로 배치. 빈 목록/실패/갱신 중 상태, 컬럼 폭·정렬·툴팁·대용량 데이터 스크롤 테스트.
- 표의 원본 데이터는 기존 조회 계층에서 사용하며 GUI 디자인을 위해 새 통계 DB를 만들지 말 것.

#### 설정 (`SettingsPage`)

- `ktrain/gui/pages/settings/page.py`에서 보이는 섹션형 패턴 적용. 외관·언어/단축키·프리셋·캐시·격리 정책·하드링크·스케줄러·기타로 그룹화.
- 기존 `QSettings("MySoft", "PyDuplicateFinderPro")` **조직/앱 식별자와 기존 키 호환성 유지**. 임의의 앱 이름으로 설정 스토어를 바꾸지 말 것.
- 다크/라이트/시스템 추종, compact/comfortable 밀도, 한국어/영어 전환이 즉시 또는 기존 계약에 맞게 적용. 테마 변경 뒤 기존 체크박스/테이블/메시지 가독성 검사.
- 예약 작업 이름·시간·빈도·출력 위치·JSON/CSV 내보내기 및 저장 시점의 설정 스냅샷 규칙을 보존한다.

### 3.3 공통 위젯의 권장 대응표

| 용도 | KTrain 참고 | 대상 적용 |
|---|---|---|
| 앱 셸 | `MSFluentWindow` / `FluentWindow` | 새 `FluentMainWindow` 혹은 호환 셸 |
| 내비게이션 | `addSubInterface`, `FluentIcon`, Bottom item | Scan/Results/Tools/Insights/Settings |
| 주요 카드 | `HeaderCardWidget` | 폴더 카드, 결과 카드, 설정 섹션 |
| 기본/중요 액션 | `PushButton` / `PrimaryPushButton` | 시작/중단/조회/저장 |
| 입력 | `LineEdit`, `ComboBox`, `BodyLabel`, `CaptionLabel` | 필터, 스케줄, 폼 |
| 안내/경고 | `InfoBar`, `InfoBarPosition` | 부분 스캔·복구·오류 상태 |
| 확인 | `MessageBox` | 삭제/격리/하드링크/종료 확인 |
| 진행 | `IndeterminateProgressRing`, progress widgets | 스캔/작업 큐 상태 |
| 테이블/트리 | 필요 시 기존 Qt `QTreeWidget`/`QTableWidget` 혼용 | 성능/기능 우선, 색·패딩·표 상태만 일치 |

**핵심:** 모든 위젯을 Fluent 위젯으로 강제 교체할 필요는 없다. **메인 셸·탭·카드·입력 폼·알림·액션의 시각·행동 일치**가 목표이고, 결과 트리 등 복잡한 Qt 위젯은 안정성·성능을 우선한다.

---

## 4. 구조 리팩터링 설계

### 4.1 목표 디렉터리 (제안, 기존 파일과 충돌 확인 후 조정)

```text
src/ui/
  app.py                         # 앱 부팅/의존성 확인/테마 초기화 (또는 기존 main.py에서 위임)
  main_window.py                 # 호환 엔트리: DuplicateFinderApp import/API 유지
  shell/
    main_window.py               # FluentWindow 기반 최상위 셸
    navigation.py                # 페이지 키 매핑, 액션/단축키
    view_state.py                # 페이지 상태·탭 전환 정책
  theme/
    fluent_theme.py              # qfluent Theme/강조 색/시스템 추종
    native_controls.py           # Qt 트리/표만 최소 보정
  components/
    result_tree_adapter.py       # 기존 ResultsTreeWidget 인터페이스 유지
    operation_confirm.py         # 위험 동작 확인·사전 검증 표시
    status_feedback.py           # InfoBar/진행 상태 중복 표시 방지
  pages/
    scan_page.py                 # 기능별 QWidget 책임 분할 가능
    results_page.py
    tools_page.py
    insights_page.py
    settings_page.py
  adapters/
    legacy_widget_refs.py        # 기존 self.btn_* / self.chk_* 접점 점진 제거
    settings_binding.py          # QSettings 키/값·마이그레이션
```

이 트리는 **단일 정답이 아니다**. 기존 controllers/mixins를 무분별하게 옮기지 않고, 필요한 어댑터만 추가한다. 새 객체를 만들어 기능을 중복 구현하는 대신 기존 컨트롤러를 재사용한다.

### 4.2 마이그레이션 경계

- **원칙:** 모델/코어/CLI는 변경하지 않음 → UI 계약/어댑터 안정화 → 셸 교체 → 화면별 교체 → 레거시 정리.
- 기존 `DuplicateFinderApp` API를 공개 façade로 남길지, 클래스 상속을 변경하면서 임포트 경로를 호환할지 명시한다. `src/ui/main_window.py`를 한 번에 삭제해 테스트와 진입점이 모두 깨지지 않게 한다.
- `MSFluentWindow`와 기존 `QMainWindow` **이중 상속 금지**. Qt 부모 객체는 FluentWindow를 단일 기반으로 하고, 안전한 Python mixin 또는 조합(Composition)만 사용한다.
- 기존 `MainWindowUiShellMixin.init_ui()`가 호출하는 `setCentralWidget`, `Sidebar`, `page_stack`, `create_toolbar`는 FluentWindow의 내부 네비게이션 구조와 경쟁하므로 **새 셸 경로에서 재호출하지 않는다**. 레거시 페이지 생성·동작 브리지를 필요한 범위만 재사용.
- 현재 페이지 빌더는 `window.btn_*` 필드를 직접 할당하며 다수 mixin 메서드가 이 필드를 참조한다. 새로운 페이지 객체로 옮기는 경우 **호환 속성/adapter 또는 독립 controller 바인딩**이 완비되기 전에 기존 필드명을 삭제하지 않는다.
- 기존 `apply_theme`가 창 전체에 `ModernTheme` QSS를 적용하는 로직과 qfluentwidgets의 자체 QSS가 충돌할 수 있다. 전환 경로에서는 **광역 QSS를 중복 적용하지 않고**, 비 Fluent 트리·테이블만 명시적으로 보정한다.
- 기존 자체 `InfoBar`, `ToastManager`, Sidebar 관련 테스트는 신규 사용처로 옮긴 뒤 **기능 동등성 테스트로 교체**한다. 테스트 실패를 없애기 위해 기능을 제거하거나 무조건 skip하지 않는다.
- 스캔 워커/캐시/격리함/작업 큐의 수명 주기와 창 종료 이벤트를 결합한다. UI 닫기 중 백그라운드 워커가 살아 있으면 임의 종료, 데이터 손실을 야기하지 않게 한다.
- 언어 전환 시 `strings.tr(...)`의 기존 키를 우선 재사용하고, 새 텍스트는 ko/en 번역 키를 함께 추가. 번역 뒤 네비게이션·카드 제목·툴팁 동기화.

---

## 5. 실행 단계와 단계별 수용 기준

### Phase 0 — 기반선 수집 및 Gate 0

- 두 repo의 HEAD commit 및 `git status`, 현재 실행 화면의 밝은/어두운 테마 캡처, 화면 5종과 핵심 대화상자 캡처.
- `ktrain` GUI를 정상 실행한 화면을 같은 DPI/해상도로 촬영하여 **비교 참조 이미지** 저장. 로그인·실제 열차 예매 진행 없이 UI만 검사. 비공개 이미지/토큰은 공개 배포하지 않는다.
- 대상 GUI·CLI 실행, pytest 전체/중요 GUI 테스트, Rust parity(환경이 준비된 경우), 빌드 스모크를 수행해 PASS/FAIL/SKIP/환경 제약을 기록.
- 라이선스·의존성·바인딩·빌드 적합성 검사 완료. **Gate 0에 차단 사항이 있으면 경로 B를 택하거나 명시적 배포 차단 상태로 보고**. 애매한 상태에서 경로 A 릴리스 금지.

**산출물:** `docs/ui-rebuild/00-baseline.md`, `00-license-decision.md`, `evidence/before/`.

### Phase 1 — 디자인 계약 및 독립 GUI 스켈레톤

- KTrain의 좌측 내비게이션, page header, 카드, 버튼, 분할, 다크 테마를 대상으로 **디자인 토큰/사용 규칙표** 작성.
- 경로 A: `MSFluentWindow` 최소 실행 셸 + 5개 빈 페이지 + 네비게이션·설정 하단 고정 + 아이콘·테마·DPI 스모크. 경로 B: 동일 UX 계층을 자체 Qt로 구현.
- 실제 검색·파일 작업을 연결하기 **전** 단독 GUI 스켈레톤을 실행하여 각 화면 전환, 640×560/1100×800, 어두운 테마, 한국어/영어 레이아웃 검사.
- 기존 앱의 런타임 진입점과 테스트 임포트 호환성 확보. 새 GUI 엔트리를 추가하더라도 기존 `python main.py`가 동일하게 실행.

**수용:** 화면 전환 반복/종료 및 다크/라이트 토글 중 예외 0; KTrain과 같은 셸 및 카드 계층이 스크린샷으로 확인됨.

### Phase 2 — 스캔/설정 UI 이식

- 우선 스캔·설정을 새 컴포넌트로 구성. 기존 컨트롤러와 설정 어댑터로 연결.
- 스캔 폴더 관리, 필터/역할/고급 옵션, 취소/진행 이벤트, 예약·watch, 단축키를 기능 매트릭스와 대응.
- OS 테마 추종 및 밀도·언어 변경 시 재렌더/설정 저장/복원.
- 기존 설정 파일/DB 값을 가진 테스트 환경을 모의 재현해 **기존 값이 초기화되거나 기본값이 바뀌지 않음** 증명.

**수용:** 설정 round-trip, 세션 복원, GUI 시작/중단, 스캔 결과 일치. 프레임워크 교체 이전에 존재하던 기능별 테스트 통과.

### Phase 3 — 결과/미리보기/위험 동작 UI 이식

- 결과 트리와 미리보기의 원래 성능/이벤트 계약을 보존하면서 Splitter/카드·액션바를 재구성.
- 스마트/최신/오래된/규칙 선택, 검색 필터, 그룹 조작, 세션 비교, 결과 가져오기/내보내기, 선택 상태 지속 저장.
- 파일 위험 동작은 **확인 모달 → preflight → operation queue → 결과 표시** 순서 보장. 중복 실행·클릭 중첩·필터 오해 방지.
- 취소/실패/부분 성공 뒤 이전 결과 메타데이터와 선택 상태가 어떻게 복원되는지 독립 검증.

**수용:** 실제 사용자 데이터에 접근하지 않는 fixture 기반 안전성·동작 동등성 증거; 대규모 그룹 렌더/스크롤 성능 기준 통과.

### Phase 4 — 도구/분석/대화상자/UI 마감

- 도구·분석 페이지, 세션·스케줄·격리함·하드링크 대화상자 및 메뉴를 공통 Fluent 스타일로 통일.
- 메인 UI 외의 보조 대화상자까지 레거시 QSS 혼재·다크 테마 누락을 찾아 수정.
- 텍스트 줄바꿈, 키보드 Tab 이동, 툴팁, 화면 읽기용 accessibleName, 비활성 사유, 오류 알림을 검토.
- 과거 테마 구성요소 제거 여부는 실제 참조 검사(`rg`) 및 테스트 통과 후 판단. 당장 불필요한 삭제·구조 변경을 하지 않는다.

**수용:** 5개 화면과 중요한 다이얼로그 전체가 시각적으로 한 계열, 기능 행렬 전부 구현/검증됨.

### Phase 5 — 패키징·정리·배포 자격

- `PyDuplicateFinder.spec`에서 실제 추가된 Fluent/qframeless 리소스, QtSvg, 폰트/아이콘, metadata, hidden imports를 검증. **기존 `PySide6.QtSvg` exclude가 Fluent 아이콘 구현에 필요하다면 명시적으로 해제**하고 실패 증거를 기준으로 조정.
- `ktrain`의 PyInstaller 패키징 패턴을 참고하되 대상의 Rust extension, `pypdf`, `Pillow`, Windows용 dll 등의 기존 수집 정책을 유지.
- 깨끗한 venv에서 설치→GUI 실행→테마/아이콘→스캔/결과→종료→재시작 스모크. 개발환경에서만 작동하고 frozen 실행 파일에서 깨지는 상태는 실패.
- Windows 기본 검증, 다른 OS는 가능할 경우 실행 확인하고 미검증 환경을 별도로 표시.
- README/설치 지침/의존성/라이선스/화면 캡처·변경 이력 업데이트.

**수용:** 배포 대상 환경에서 번들 GUI가 런타임 의존성 오류 없이 구동하고 핵심 기능이 동일하게 동작. 소스 빌드 성공만으로 완료 판정 금지.

---

## 6. 필수 안전성·테스트 체계 (독립 oracle)

### 6.1 실행할 기본 검사 예시

다음 명령은 **실행 예시**이며 실제 프로젝트 개발 환경의 버전/CI 설정에 맞게 조정하고 실행 결과를 로그로 보관한다.

```powershell
python --version
python -m pip freeze
python -m pytest -q
python -m pytest -q tests/test_design_system.py tests/test_fluent_theme.py
python -m pytest -q tests/test_main_window_result_bundle.py tests/test_main_window_selection_perf.py tests/test_results_tree_perf.py
python -m pytest -q tests/test_preview_controller_thread_safety.py tests/test_operation_flow_controller.py tests/test_quarantine_manager.py
python -m pytest -q tests/test_navigation_controller.py tests/test_main_window_scheduler_snapshot.py
# Rust 툴체인·모듈이 있는 경우
python -m pytest -q tests/rust_parity
# 최종 배포 검증은 프로젝트 실제 빌드 절차에 맞추어 실행
python -m PyInstaller PyDuplicateFinder.spec --noconfirm
```

- 헤드리스 Linux 등에서는 `QT_QPA_PLATFORM=offscreen`을 적용할 수 있으나 **offscreen 통과 ≠ 실제 Windows 시각 검증**이다.
- 바뀐 외관에 결합된 기존 디자인 테스트(`test_fluent_theme`, `test_design_system` 등)는 업데이트 가능하나, 기존 기능 계약 테스트를 삭제하거나 무조건 `skip`으로 처리하지 않는다. 변경 전후 실패 유형을 기록한다.
- 새 `pytest-qt` 기반 UI 테스트는 프로젝트 의존성 정책에 따라 dev/test extra로만 추가. `QApplication` 하나, 격리 DB, 작업자 종료를 fixture로 관리.

### 6.2 최소 신규 테스트 목록

1. `test_gui_shell_navigation`: 모든 페이지 키, 선택 상태/하단 설정 위치, 키보드 단축키, 반복 전환.
2. `test_gui_qt_binding`: 패키지 충돌 및 PySide6 전용 qfluentwidgets 확인 (경로 A), 추가 의존성 스모크.
3. `test_gui_theme_density_i18n`: 테마/밀도/언어 전환, 저장/재시작, 시스템 테마 전환 경계.
4. `test_gui_scan_parity`: 폴더 역할·필터·설정 → 이전과 동일한 `ScanConfig` 또는 canonical 설정 결과.
5. `test_gui_results_parity`: 동일 synthetic 결과 → 동일 그룹/파일 표시 수, 체크 집합, 필터/증분/미리보기 상태.
6. `test_gui_destructive_guard`: 잘못된 파일·권한 실패·필터 선택 불일치·미리보기 변경 중 삭제·중복 클릭·Preflight 거절 등에서 부적절한 파일 작업 호출 **0회**.
7. `test_gui_quarantine_restore`: 임시 파일만 대상으로 격리/복원/정책 경로와 상태 동등성 확인.
8. `test_gui_settings_migration`: 기존 키/기본값/언어·테마·프리셋·스케줄 스냅샷 호환성.
9. `test_gui_close_worker`: 실행 중 스캔/미리보기/작업 큐에서 종료, 중단, 정리, 캐시 close, signal disconnect.
10. `test_gui_layout_responsive`: 640×560/1100×800/작업 영역 제한·DPI·화면 배율에서 잘림/가려짐/버튼 접근성.
11. `test_gui_packaged_smoke`: GUI 빌드 산출물에서 Qt plugins, SVG/아이콘, Fluent fonts, native DLL, 종료 상태 및 restart.

### 6.3 독립 oracle 및 증거 규정

UI는 단순 픽셀 스냅샷만으로 검증하지 않는다. 다음을 **별개의 근거**로 동시에 확인한다.

- **계약 oracle:** 동일한 임시 파일 트리·설정·스캔 결과를 기존 GUI/CLI/코어 경로와 새 GUI 경로에 공급하고, 정규화한 `ScanConfig`/결과 그룹/작업 계획/선택 경로 집합이 같음을 비교.
- **시각 oracle:** 같은 OS/DPI/창 크기에서 KTrain의 셸·컴포넌트 구조와 새 GUI의 스크린샷을 비교(라벨과 내용은 달라도 내비게이션, 간격, 카드 계층, 버튼/상태 UX 비교). 자동 픽셀 diff는 보조자료이며 사람이 화면을 직접 검토.
- **안전 oracle:** 작업 전후 임시 폴더 내 파일 내용/해시/경로·DB 스냅샷을 비교하고, 거절/취소 케이스에서 사용자 파일 변경이 없음을 검증.
- **성능 oracle:** 기존·신규 빌드에서 동일 fixture(예: 1천/1만 그룹 수준으로 실제 가능한 크기), warm/cold, 반복 실행 후 p50/p95 렌더·필터·선택 토글·메모리 사용량을 비교. UI 개선을 핑계로 속도/메모리 급격 퇴보 허용 금지. **사전에 합의한 임계치가 없다면 측정치를 제출하고 유의미한 퇴보를 별도 차단 이슈로 기록**한다.
- **mutation 검사:** 위험 동작의 확인 가드, 대상 검증, 취소/오류 처리 테스트에서 최소 몇 개의 표적 분기를 변형/무력화하고 테스트가 실패하는지 확인. 이를 전체 mutation score로 과장하지 않는다.

**PASS/FAIL/BLOCKED/NOT_RUN**을 구분. 실행하지 않은 것은 '통과'라고 쓰지 않는다. 신규 테스트가 기존 계약과 달라졌다면 테스트 완화 대신 변경 이유·사용자 영향·대체 oracle을 기록한다.

---

## 7. 기능 보존 매트릭스 — 구현/검증 시 체크

| 기능/시나리오 | 유지되어야 할 계약 | 대표 근거·검증 위치 |
|---|---|---|
| 폴더 선택/역할/드래그앤드롭 | 대상 경로·역할·보호/예외/오류 처리 | `scan_page.py`, `scan_flow`, preflight tests |
| 기본·고급 스캔 | 기존 기본값·hash/config 정규화 | `scan_flow`, `tests/test_scan_hash_config_canonicalization.py` |
| Rust/Python fallback | 코어 선택과 결과 동일; GUI 변경과 독립 | `src/core/native`, `tests/rust_parity/` |
| 증분/캐시·watch | 복원/증분/재실행·중복 이벤트 통제 | `settings_flow`, `scan_flow`, scheduler/watch tests |
| 결과 그룹·필터·선택 | 대상/선택/검토 상태·전후 메타데이터 보존 | `results_flow`, `ResultsTreeWidget` tests |
| 파일 미리보기 | 비동기 스레드 안전·오래된 응답 무시 | `PreviewController`, thread safety tests |
| 삭제·격리·복원·undo/redo | 사전 확인, 복구 가능성, DB 정합성 | `OperationFlowController`, `history`, quarantine tests |
| 하드링크 정리 | 대상 검증과 원복 정책 | `tools_flow`, `tests/test_hardlink_undo.py` |
| 프리셋/설정 | `QSettings`, 기본값·저장·복원 | `settings_flow`, preset tests |
| 예약 스캔/기록 | job 설정 스냅샷·실행/스킵 정책 | `schedule_flow`, scheduler tests |
| GUI·CLI JSON/CSV | 기존 v3 등 결과 호환성 유지 | `src/core/result_schema.py`, exporting/CLI tests |
| 한국어·영어·접근성 | 번역/단축키/포커스/툴팁 일관성 | `src/utils/i18n`, i18n tests |
| 패키징 | Windows exe·Qt·Rust/native 리소스 정상 | `.spec`, packaged smoke |

---

## 8. 예상 리스크 및 우선 대응

| 리스크 | 중대도 | 사전 대응 |
|---|---|---|
| GPL/상용 라이선스와 MIT 표기/배포 충돌 | **P0** | Gate 0 분기 A/B, 배포 전 검토 |
| FluentWindow와 기존 QMainWindow/setCentralWidget 혼용 | **P0** | 새 셸, 단일 Qt 기반 클래스, legacy init_ui 경로 분리 |
| `window.btn_*` / `chk_*` 참조 끊김 | **P0** | 위젯 계약 목록화·어댑터·이벤트 테스트 |
| 삭제/격리 UI의 잘못된 선택 범위 | **P0** | visible vs selected 수량 명시, preflight oracle |
| QSettings 키/기본값 변경으로 사용자 설정 소실 | **P0** | 동일 store ID/key 유지, round-trip 테스트 |
| 복잡한 결과 트리를 일괄 새로 만들어 성능 악화 | **P1** | 기존 트리 구현 유지, synthetic 대규모 벤치 |
| Fluent Qt binding 충돌/패키지 혼입 | **P1** | venv + `qt_binding` 진단을 CI 앞단에 |
| 기존 전체 QSS와 Fluent QSS 충돌 | **P1** | 광역 ModernTheme 제거 시점 명시, native만 최소 보정 |
| PyInstaller `QtSvg` 제외/아이콘 리소스 누락 | **P1** | frozen artifact 실행 검사, 정확한 SVG 의존성 검토 |
| 스캔/미리보기 백그라운드 워커 orphan | **P1** | 종료 및 취소 테스트/워커 wait |
| 좁은 화면/한글·영문 길이에서 잘림 | **P1** | splitter 세로 전환, 스크롤, 실제 DPI 캡처 |
| 기존 디자인 테스트의 무의미한 삭제/skip | **P1** | 동등 계약 재작성, 삭제 사유 기록 |

---

## 9. 에이전트 실행 순서 및 PR 원칙

1. `git status`, `git rev-parse HEAD` 및 두 repo ref 확인. 미커밋 변경은 보존. 별도 브랜치 `feat/ktrain-fluent-ui-rebuild` 또는 worktree 생성.
2. `docs/ui-rebuild/00-baseline.md`에 현재 기능·GUI 테스트·성능·캡처·의존성 결과, `00-license-decision.md`에 Gate 0 판단 근거를 작성.
3. 단계별 소형 커밋 권장: `shell/theme` → `scan/settings` → `results/safety` → `tools/insights/dialogs` → `packaging/docs/tests`.
4. 각 단계에서 `pytest`를 실행하고 이전 단계 실패와 신규 실패를 구분. 상태 스냅샷과 코어 결과를 독립 비교.
5. 단계별 스크린샷 `docs/ui-rebuild/evidence/after/` 저장. 비공개 참조 앱 캡처는 GitHub 공개 리포지토리에 올리지 않음(필요하면 비공개 로컬 증거로 기록).
6. UI 코드 리팩터링 중 핵심 스캔/파일 작업 안전 로직을 다루어야 하는 경우, 범위 밖 변경임을 문서화하고 별도 커밋/테스트로 격리.
7. 종결 PR에 **변경 목록, 라이선스·의존성 결정, 전후 화면 비교, 기능 매트릭스, 테스트 실행 로그, 미검증 환경, 성능 변화, 알려진 제한**을 첨부.
8. 기존 UI와 신규 UI를 오랫동안 병렬 유지하여 유지보수 부담을 키우지 않는다. 기능·테스트·배포 등가성이 입증된 뒤 레거시 코드를 명시적으로 정리하되, PR 범위 외 데이터/설정은 보존.

### 완료 판정 (Definition of Done)

- [ ] `ktrain`의 실제 Fluent 셸과 정보구조가 코드 및 캡처로 확인 가능한 수준으로 재현됨.
- [ ] 5개 화면과 주요 대화상자가 같은 디자인 언어로 통일됨. 단순 QSS 색상 수정이 아님.
- [ ] 라이선스/의존성 Gate 0이 문서화되었고 배포 차단 사항이 없음(없다고 증명 못하면 명시적으로 BLOCKED).
- [ ] 기존 기능 보존 매트릭스의 항목이 모두 PASS 또는 근거 있는 별도 후속 이슈로 구분됨. **P0 안전 항목은 후속 이슈로 미룰 수 없음**.
- [ ] 기존 테스트, GUI 신규 테스트, 독립 oracle, Rust/CLI 범위 회귀, 패키지 실행 결과가 기록됨.
- [ ] 파일 삭제·격리·하드링크·작업 취소 경로는 실제 사용자 데이터를 건드리지 않는 테스트로 안전 확인됨.
- [ ] 다크/라이트/시스템 추종, 언어, 밀도, 설정 재시작, 125%/150% DPI, 최소 창 크기에서 사용자에게 보이는 문제 없음.
- [ ] 결과 트리 대용량 성능/메모리의 유의미한 퇴보가 없거나, 퇴보가 확인된 항목을 해결함.
- [ ] 빌드 산출물(Windows 우선)에서 시작·작업·종료·재시작/설정 복원이 실제 검증됨.
- [ ] README, 개발 의존성, 기존 디자인 관련 테스트, 릴리스 설명이 새 구현을 정확히 반영함.

---

## 10. 작업 완료 후 보고 템플릿

```markdown
# PyDuplicateFinder KTrain UI Rebuild — 결과 보고
- 대상 HEAD (before/after):
- 참조 KTrain HEAD:
- 경로 A/B 및 라이선스 판단:
- 실제 변경 파일/구성요소:
- 디자인 일치 증거(스크린샷 경로):
- 기능 보존 매트릭스 PASS/FAIL/BLOCKED:
- 테스트별 정확한 실행 명령 / 날짜 / 환경 / 출력 요약:
- CLI/Rust/UI 독립 oracle 비교 결과:
- 대규모 결과 UI 성능 비교:
- Windows/PyInstaller 산출물 실행 증거:
- 미검증 환경 및 후속 이슈:
- 사용자 데이터 무변경·위험 작업 테스트 경로 확인:
- PR URL 또는 커밋 SHA:
```

### 참고 링크

- [수정 대상 저장소](https://github.com/twbeatles/pyduplicate-finder)
- [참고 저장소 KTrain (권한 필요)](https://github.com/twbeatles/ktrain)
- [KTrain Fluent 메인 셸](https://github.com/twbeatles/ktrain/blob/master/ktrain/gui/main_window.py)
- [KTrain Fluent 카드/반응형 페이지 셸](https://github.com/twbeatles/ktrain/blob/master/ktrain/gui/pages/booking/base_shell.py)
- [KTrain 테마 연동](https://github.com/twbeatles/ktrain/blob/master/ktrain/gui/theme.py)
- [PyDuplicateFinder UI 셸](https://github.com/twbeatles/pyduplicate-finder/blob/main/src/ui/main_window_parts/ui_shell/legacy.py)
- [PyDuplicateFinder 결과 화면](https://github.com/twbeatles/pyduplicate-finder/blob/main/src/ui/pages/results_page.py)
- [PyDuplicateFinder 패키징](https://github.com/twbeatles/pyduplicate-finder/blob/main/PyDuplicateFinder.spec)
- [Fluent Widgets 라이선스 안내](https://pyqt-fluent-widgets.readthedocs.io/en/latest/license.html)
