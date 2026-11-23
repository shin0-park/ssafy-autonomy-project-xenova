# Runtime 진단 snapshot

`runtime.runtime_status.RuntimeStatus`는 설계14장7.1절의 exact `mapper-runtime-1`
payload만 소유한다. canonical ASCII JSON은2048B 이하이며 `fields`는 독립 사본이다.
MQTT envelope, HTTP endpoint, 사용자 RUN/STANDBY 요청은 이 codec의 계약이 아니다.
`from_bytes`는 길이를 먼저 제한하고 중복/미지 key, 숫자·비유한 상수, 잘못된
UUID/SHA/enum/u64를 거절한다. 시각과 순번은 full u64 decimal string이다.

`_Runtime.runtime_status(now)`는 호출자가 공급한 실제 J monotonic 시각에서 S가
이미 수락한 작은 원 진술만 투영한다. 파일·SQL·SHM·JPEG·doctor·네트워크를 사용하지
않고 `AsyncResourceLog`의 요청·DURABLE ACK·원 완료 시각을 변경하지 않는다.
JIO/source 설치 profile이 없으면 다른 vehicle/device를 발명하지 않고 `None`이다.

## 원 증거와 현재성

- worker 상태와 progress는 실제 lifecycle receiver가 수락한 마지막 HEARTBEAT다.
  마지막 진술 자체는 만료 후에도 보존한다. heartbeat issued/expiry/received의 기존
  네 값과 progress 순번/원 시각을 별도로 보관하며 새 snapshot 시각으로 갱신하지 않는다.
- 캡처 준비는 현재 A의 admitted RAW BIND/원 positive ACK, current STREAMING
  heartbeat, 같은 worker/binding의 CAPTURE_READY와500ms 미만 CAPTURE_PAIR를 요구한다.
  EOF/reap/STOP/회복의 old-owner fence가 제한한다. M의 clock/odom/publication/ToF
  부재나 M-only 교체는 건강한 A의 캡처 준비를 내리지 않는다.
- A의 ASSET_VALID→GRAPH_STARTED는 같은 현재 worker/binding과 원 순서를 요구한다.
  현재 M의 같은 binding NN_READY가 있으면 residency evidence를 PAIRED_OUTPUT으로
  표시한다. 이는 검산된 host asset/session 증거 수준이며 카메라 RAM readback이 아니다.
- parser VALID는 현재 M/RAW/heartbeat, 그 M의 NN_READY, 마지막 정상 parser 완료의
  원5초 수명을 요구한다. STALE_INPUT 완료는 정상 완료의 시각을 갱신하지 않는다.
  parser500ms 단일 작업 예산과 정상 완료5초 정체 감시는 별도이며 변경하지 않는다.
- S에 실제 OAK NN input/output 원 시각은 전달되지 않는다. `inference_state`는
  UNAVAILABLE, `last_input_j_us`와 `last_result_j_us`는 `null`이다. parser 완료를
  OAK inference 완료로 바꾸지 않는다.
- 현재 S에는 PublicationBinding별 metric predicate의 원 producer proof가 없다.
  `metric_ready=false`이며 이유 코드 **METRIC_UNASSESSED**를 등록한다. 후속 연결은
  실제 M의 binding·원 관측·clock/odom/calibration·원 expiry proof를 전달해야 하며
  M RUNNING, World publish 성공, parser VALID로 대신하지 않는다.

S의 내부 PREPARE/ALLOCATING/HANDLES/WORKERS는 wire enum이 아니다. 아직 원 local
준비가 없으면 STARTING, 선택 회복 중이면 RECOVERING, 정상 상주와 current worker
heartbeat가 있으면 RUNNING, 현재 worker 진술이 제한되면 DEGRADED로 투영한다.
정리 중 QUIESCING, 실제 정리·reap·종료가 확인된 뒤 STOPPED, 원 실패는 FAILED다.
RUNNING·캡처·parser 진단은 metric/World/Scene/모터의 사용 승인이 아니다.

## 소유권과 소비 경계

S-main은 최대1Hz로 `latest_runtime_status`의 불변 참조 하나만 교환한다. 새 thread나
I/O는 없으며 종료 receipt는 마지막 실제 시각으로 다시 만든 사본을 포함한다.
status 형식 오류는 최신 진단을 `None`으로 철회하고 `runtime_status_error`에 작은
오류 type만 남긴다. 필수 자원 ACK/제어 실패로 바꾸지 않는다.

consumer는 `snapshot_j_us`를 원 snapshot 시각으로 표시하고 오래된 사본을 현재
준비로 취급하지 않아야 한다. HTTP 요청/재접속이나 사본 읽기로 snapshot·worker·모델의
원 시각/expiry를 연장하지 않는다. 후속 S-http는 selector 기반 bounded owner이며,
목표 직접 thread8개(S4/A1/M2/D1)다. 현재 이 모듈은 HTTP/JPEG를 시작하지 않는다.

`RuntimeStatusTests`는 순수 값 계약, `ResidentStatusSnapshotTests`는 실제 lifecycle
codec/receiver와 소프트웨어 RAW ACK에서 시작한 owner별 투영을 검사한다. 이 시험은
실제 장치·모델 성능·HTTP·주행 준비나8개 thread 실측 수락을 주장하지 않는다.

## Mapper 처리 단계와 로컬 진단

M worker state는 로컬 처리 단계다. `RUNNING`은 현재 원 입력에서 수락된 계산 결과가
있다는 뜻이며, metric 보정·현재 World·Pi 이동 권한을 승인하지 않는다. CPU 진전과
parser 준비, 원 관측의 현재성, 실제 World의 유효성은 각각 별도로 검사한다.

parser 준비는 기존 fresh NN 해석5회다. 그 전에는 `WARMUP`을 유지한다. 준비 직후
현재 수락 결과가 없으면 `WAIT_INPUT`이고, 결과가 있으면 다음 순서로 분류한다.

|원 수락 결과의 사실|M 상태|
|---|---|
|source 미결박|WAIT_INPUT|
|최종 `PI_J_CLOCK_UNAVAILABLE`|WAIT_CLOCK|
|현재 Vehicle 또는 전체 capture pose/bracket 부재|WAIT_ODOM|
|mapping 미준비이며 명시 provenance/DB/LOAD 대기|WAIT_STORAGE|
|quarantine, 복원 미준비 또는 명시 profile 부적격|DEGRADED|
|그 밖의 현재 처리 결과|RUNNING|

과거 Vehicle 행이나 선택 ToF 입력의 clock 경고만으로 `WAIT_CLOCK`을 만들지 않는다.
진행 중인 CP가 있어도 mapping이 현재 준비되어 있으면 저장 대기로 낮추지 않는다.
frame-local 진단 처리도 로컬 계산이므로 `RUNNING`일 수 있다. 이 분류는 core summary의
`metric_ready`·`world_valid`·`live_authority`를 읽거나 바꾸지 않는다.

M-main은 compute가 수락한 원 generation/result를 받고 JSON 해석 전후에 원 expiry를
검사한다. 결과가 만료되면 `WAIT_INPUT`으로 돌아간다. 마지막 summary는 과거 진단으로
보존하지만 원 기한을 연장하지 않는다. 폐기할 결과가 있어도 원 parser 첫 준비 기한과
NN 무진전 감시는 계속 수행한다. `QUIESCING`·`RECOVERING`·`FAILED`·`STOPPED`는 덮지 않는다.
heartbeat 송신/role watchdog/STOP/재시작 정책은 바꾸지 않는다.

S의 `runtime-result.json`은 검산된 마지막 heartbeat를 `workers.<role>.phase`와
`mapper_diagnostics.phase`에 기록한다. 원 issued/expiry/수신 시각과 `current`를 함께 남긴다.
종료·EOF·회수·복구 중이거나 원 기한/기존1초 heartbeat 공백을 넘으면 `current=false`다.
이는 heartbeat 진술의 현재성이고 현재 World의 증거가 아니다.

`external_waits`는 현재 M heartbeat가 보고한 WAIT 상태의 사유만 표시한다. 미관측·만료·
종료 뒤에는 null이고, `last_observed_waits`는 마지막 진술의 사유를 남긴다. 빈 배열은
현재 보고된 WAIT가 없다는 뜻으로, 모든 외부 의존성이나 World가 준비됐다는 뜻은 아니다.
`parser_warmup_observed`는 현재 M worker 세대가5회 준비를 마쳤다는 과거 사실이다. M 또는
A/M 복구로 이 세대가 바뀌면 초기화되며, 정상 종료 뒤에는 true로 남을 수 있다.
`cpu_active`와 `cpu_last_terminal`은 기존
원 MapperJobWatch 진도이며, `world_current=null`은 이 lifecycle 통로에서 현재 World를
판정하지 않았다는 뜻이다. 실제 World outbox와 Pi 소비자의 원 기한·source 검산은 별도다.
