# 터미널 운영 계약

`operation_support: true`는 승인된 설치 profile에서만 켠다. 기본값은 false이며
`episode_support: true`와 같은 B09 공통/C/Gateway 쌍이 필요하다. 기능 광고만으로
운영 권위를 발급하지 않는다. 기존 operator.v2 요청·fingerprint와 `status` 응답 모양은 유지한다.
새 서비스는 주차 허용 OFF에서 시작하며 원 STOP과 현재 정지 확인 전에는 STOPPING이다.
같은 서비스의 모드 전환·A/B 승계는 허용 설정과 원 주차 예산을 유지한다.

## 터미널 명령

```text
xenova-drive operation status
xenova-drive parking permission on
xenova-drive parking permission off
xenova-drive drive depart auto
xenova-drive drive depart manual
xenova-drive mode manual
xenova-drive stop
xenova-drive manual keyboard --auto-enter
```

`permission on`은 설정만 바꾸며 WAIT에서 차량을 출발시키지 않는다. 새 profile에서
기존 `auto resume`, `parking start/cancel`은 `OPERATION_ACTION_REQUIRED`로 거절한다.
`mode manual`은 기존 명시 MANUAL 전환·재무장 의미를 유지하며 그 원 key를 수동 operation의
출처로 기록한다. `manual keyboard`의 기본값은 기존 수동 전용이고 `--auto-enter`만
[키보드 AUTO 출발](#keyboard-auto-enter)을 선택한다.

### 차가 꺼져 있던 상태에서 한 번 AUTO 출발하기

1. 기존 설치·Authority 절차로 A 담당/B 대기와 현재 VM/app identity를 준비한다.
   Gateway는 SAFE_STOP의 숨은 preference를 출력 owner로 공개하지 않는다.
   최초 설치의 실제 옵션은 `--vm-a <A_UUID> --vm-b <B_UUID> --initial-active-vm <A_UUID>`이며
   `--initial-active-vm`은 명시 최초 초기화에서만 유효하다. 기존 Authority가 있는 재기동은
   초기화를 반복하지 않는다. 현재 preference가 B라면 기존 G1 handoff를 먼저 완료해야 하며
   아래 AUTO 출발 명령이 owner를 A로 몰래 바꾸지는 않는다.
2. `status`와 `operation status`로 실제 STOPPING→WAIT를 확인한다.
   SAFE_STOP/owner 없음인 상태에서 `drive depart auto`는 거절된다.
3. `mode manual`로 기존 선택 owner의 실제 MANUAL 준비·새 control/app apply·재무장을 완료한다.
   키보드 HELD를 쓸 때는 장치 ATTACH·실제 정지·새 ARM과 WASD 해제를 완료한다.
4. `operation status`에서 현재 generation의 실제 AUTO 입력 준비가 READY인지 확인한다.
   READY는 새 mission/path가 아직 없어도 현재 World/Vehicle/pose/clock/Scene 검사로 만들 수 있다.
5. 새 `drive depart auto` 또는 READY 안내 뒤 새 Enter 한 번으로 출발을 요청한다.
   현재 MANUAL의 실제 정지·중립이 확인되면 추가 WAIT 명령은 필요하지 않다.
6. 같은 actor 회차에서 수동 추진 gate를 철회하고 STOP을 제출한다. 원 요청 기한 안에서
   기존 countdown을 진행하며 조건 상실은 취소한다. 이후 새 grant·완전 State·actual apply·
   더 새로운 계산이 각각 검산되어야 실제 출력이 가능하다.

준비 전 Enter/CLI 요청은 나중 준비를 기다리는 예약이 아니다. 거절된 원 key는 종결 기록이며
같은 key가 READY 뒤에 출발 요청으로 바뀌지 않는다. CLI는 CAS 실패를 새 key로 자동 재시도하지 않는다.
키보드의 원 이벤트 E는 접수 때만 사용하고, 수락 후 countdown은 원 operator 기한과 현재
observer/source/해제 상태를 검사한다. 길게 누른 Enter나 key repeat가 새 출발이 되지 않는다.

## 가산된 operator.v2 action

기존 envelope/UDS/권한·8192B cap·전역 g1 key 규칙을 사용한다.

| action | exact args |
|---|---|
| `parking.permission.set` | `enabled: bool`, `expected_permission_revision: decimal-u63` |
| `drive.depart` | `mode: AUTO\|MANUAL`, `expected_operation_revision`, `expected_permission_revision`, `ready_revision`: decimal-u63, `trigger_sha256`: lowercase SHA256 또는 null |
| `operation.status` | envelope는 `version:2, action` 두 필드만 |

null trigger는 명시 CLI 조작이다. 비-null digest는 인증된 KeyboardActor의 원 이벤트와 일치해야 한다.
digest만 operator socket에 적어 넣어 키보드 검사를 대신할 수 없다. 같은 CAS 값의 같은 설정은
`NO_CHANGE`이며 permission revision을 올리지 않는다. 원 key 조회는 현재성 검사보다 먼저다.

새 조회 data의 `contract`는 `operation-status-1`이다. host/Gateway/generation/원 Pi 시각,
binding(service epoch·operation revision·departure nonce·permission revision·enabled), vehicle phase,
READY revision/여부·차단 사유·원 E, active request key/countdown end/desired mode를 제공한다.
STOPPING/WAIT/COUNTDOWN/APPLYING/ACTIVE는 앱 mode·실제 바퀴 이동·주차 결과와 별개다.
READY·Enter 수락·설정 저장은 output permission이나 Device APPLIED가 아니다.

## 입력·출력과 수명

- C의 `ClockProbe.auto_input_preflight`는 비권위 입력 검사다. Gateway는 원 confirmed P4 seq/SHA,
  현재 source/generation/Vehicle·조향 provenance·trust·Scene와 checked lower+100ms의 원 E를 대조한다.
  정상 Vehicle/World 순번만 바뀌면 READY revision을 매 프레임 증가시키지 않는다.
- READY status는 같은 원 Probe의 report에 결박한다. I/O 대기로 끝난 READY는 송신 때 status만
  생략하며 숫자 clock·원 Probe/P4/lease E는 유지한다. 재전송은 원 Reply bytes 그대로다.
- 새 operation binding은 admitted current grant와 State feature32에 함께 있어야 한다. 원 grant가
  아직 publish되지 않은 창에 옛 admitted grant와 새 status를 섞어 보내지 않는다.
- full State 원문은 기존 copy4가 소유한다. 운영 owner는 현재 사본 ID/SHA·plan/phase·계산 번호와
  작은 binding proof만 보관한다. 새 State 뒤의 actual calculation과 최종 출력 시 현재 권위를 재검사한다.
- 서비스 재시작은 새 epoch의 OFF/WAIT다. 옛 operation/예약 reply는 감사·원 key 조회 자료이며
  현재 epoch의 새 권한으로 다시 포장하지 않는다. EXIT/RETURN_START는 후속 구현이다.

## 주차 OFF와 원 예산

SEARCH에서 OFF는 같은 operation의 FOLLOW projection으로 돌아간다. ON 재개는 원 attempt를
현재 grant에 다시 결박한다. 같은 mission ID/revision을 유지하고 grant revision만 전진시켜
Episode의 원 40s/6m를 새 NONE으로 초기화하지 않는다. 새 kind/설정에는 actual 새 plan/State/계산이 필요하다.

첫 SEARCH는 실제 accepted FOLLOW 사본과 그 후의 actual command가 있어야 생성한다.
원 accepted-copy SHA/계산·clock completed lower·정확한 Vehicle meter anchor를 시작 사건으로
남긴다. 수신 시각이나 오래된 ON key·가짜 g1 key로 시작하지 않는다. 120s/SEARCH90s·10m,
execution30s·5m·correction2와 원 exact reply는 OFF 중에도 보존되며 시각·거리 소비가 계속된다.
budget이 소진된 attempt를 토글/rebind로 새로 만들지 않는다.

EVAL_STOP·목표 잠금 이후의 OFF는 원 attempt를 CANCELLED로 철회하고 RAM STOP을 journal보다
먼저 제출한다. 실제 정지가 확인되어야 WAIT다. PARKED와 CANCELLED를 구분한다. 완료·중단 뒤
ON만으로 재출발하지 않는다. 칸 안/실행 중단 pose의 AUTO는 EXIT-ready가 생기기 전까지
ROUTE_NOT_READY로 거절한다. 후속 EXIT/RETURN 임무를 이 OFF 분기가 재취소하지 않는다.

Episode 등록 ACK 뒤 fixed 첫 full State 전의 일반 설정 변경은 BUSY로 거절한다. 수행중 OFF의
즉시 STOP은 유지한다. 같은 fixed State ID에 새 binding bytes를 덮어쓰는 동작은 허용하지 않는다.

current_operation은 Authority 안의 단일 6144B partition이다. attempt·exact reply는 4096B,
전체 Authority는 65536B를 유지한다. cap 초과는 HISTORY_FULL이고 원 nonce·예산을 소비하지 않는다.
고빈도 fsync·별도 DB/daemon·새 의존성은 없다. Mapper의 Pi operation gate도 원 STOP/Vehicle/E를
참조하는 현재 사실이며, absent/expired gate는 Jetson STANDBY 허가가 아니다.

<a id="keyboard-auto-enter"></a>
## 키보드 AUTO 출발

B09 A3 구현. 기존 `keyboard-source-1` v1의 HELLO/ATTACH/FRAME/ARM/FENCE/STOP_READY/STATE/DETACH 모양과 의미는 유지한다. 설치된 `operation_support` 승인과 기존 장치/RF 수락 profile을 모두 만족한 같은 키보드·evdev reader·SOCK_SEQPACKET 연결에서만 새 v2 kind를 협상한다. 이 문서는 구현 계약이며 동적·실물 시험 결과가 아니다.

### 조작 흐름

`python -m xenova_gateway.keyboard_source --auto-enter`가 명시 opt-in이다. 옵션이 없으면 기존 MANUAL 전용 v1이다. source가 flag를 보내도 중앙 설치 설정을 켤 수는 없다. 새 profile을 지원하지 않으면 HELLO_AUTO를 거절한다.

- 현재 WAIT이면 source는 추진 SID 없는 observer로 시작한다. 실제 AUTO 입력 preflight가 준비되면 AUTO_READY를 안내한다. 모든 조작 키를 놓은 두 원 관측 뒤 Enter를 **새로** 눌러 AUTO 출발을 요청한다.
- 현재 정상 MANUAL이면 기존 ATTACH→실제 STOP/기존 새 GRANT→새 Enter ARM으로 조종한다. arm된 상태에서 WASD 해제·neutral·실제 STOP과 AUTO 준비를 갖춘 뒤의 **다음** 새 Enter는 AUTO 요청이다. 움직이는 중 누른 Enter가 기존 SID를 폐기하거나 재무장하지 않는다.
- 주행 중 양쪽 AUTO의 Jetson World 입력이 만료되어 같은 VM의 MANUAL로 내려간 경우, 키보드에 `JETSON_RETURN_PENDING`이 안내된다. 현재 키보드의 중립 관측과 실제 정지, 새 World·Vehicle·clock 준비가 맞으면 기존 3초 AUTO 카운트다운을 시작한다. 카운트다운 중에도 키보드와 입력 준비가 유지되어야 한다. AUTO 적용 전에 새 Enter를 누르면 기존 `mode.manual` 경로로 수동 유지 의사를 반영한다. 수동 키보드의 추진 재무장은 기존 절차를 따른다.
- Jetson 복귀 절차 중 확인한 키보드 연결이 끊기거나 키 관측 기한이 만료되면 즉시 출력을 차단하고 `SAFE_STOP`으로 전환한다. 재연결 뒤에는 운영자가 MANUAL을 명시적으로 선택하고 키보드를 다시 무장한다.
- 준비 전/만료된 안내에서 누른 Enter는 소비한다. 반복 value2, 중복 down, READY를 기다리며 계속 누르고 있는 Enter는 나중 요청으로 바뀌지 않는다. ARM과 AUTO_ENTER를 한 이벤트로 함께 만들지 않는다.
- 중앙 수락 뒤 COUNTDOWN/APPLYING/ACTIVE의 원 request ID를 확인하면 같은 source는 observer로 남는다. 원 MANUAL FRAME은 AUTO 입력으로 재해석하지 않으며 `AUTO_DEPARTING` 거절로만 전송 credit을 정리한다. HELD 철회·WAIT/countdown·새 grant/fullState/실제 apply/fresh calculation의 출력 gate는 중앙의 책임이다.
- 명시 MANUAL 출발이 실제 MANUAL 제어로 수락되면 같은 source가 기존 ATTACH부터 다시 진행한다. 자동으로 ARM하지 않는다. AUTO→MANUAL의 원 STOP·새 SID/입력 epoch·새 Enter ARM 조건은 유지한다. 정상 MANUAL same-SID CONTINUE는 기존 경로로 원 입력/E/keyup fence를 보존한다.

키보드 준비 안내는 현재 입력·geometry preflight 진술이다. 새 임무/path/APPLIED를 Enter 전에 요구하지 않는다. READY, source packet 접수, SUBMITTED 응답은 모터 출력 허가가 아니다.

### exact local packet

소켓과 봉투 필드 집합은 기존과 같다. `version`은 **새 kind에만2**, 원 kind에는1이다. source/channel/device/link UUID와 Pi host monotonic 원 시각을 쓴다. 새 숫자 문자열은 canonical decimal-u63, generation은 기존 uint32, key mask는 기존8bit다. 최대2048B·JSON 깊이6을 유지한다. `AUTO_FRAME`은 아래8필드의 이름이다.

`device_instance, link_epoch, source_sample_seq, key_event_seq, t1_pi_us, t2_pi_us, key_mask, last_event_pi_us`

| 새 kind | payload의 exact 필드 |
|---|---|
| HELLO_AUTO | 기존 HELLO의 device_profile/device_identity_sha256/kernel_abi_sha256 + device_instance/link_epoch |
| OBSERVE | AUTO_FRAME. SID나 수동 추진 권한이 없는 현재 입력 관측 |
| AUTO_ENTER | AUTO_FRAME + enter_event_seq/operation_revision/permission_revision/ready_revision/generation/expected_owner/operator_request_id |
| AUTO_READY | device_instance/link_epoch/generation/owner/mode/operation_revision/permission_revision/parking_enabled/ready_revision/auto_ready/vehicle_phase/blocked_reason/valid_until_pi_us/active_request_id/desired_mode/manual_attach_available/supported/reply_to_kind/reply_to_sequence |
| AUTO_RESULT | operator_request_id/trigger_sha256/accepted/terminal/phase/result/reply_to_sequence |

AUTO_READY의 mode는 실제 `SAFE_STOP|MANUAL|AUTO_READY|AUTO`, phase는 `STOPPING|WAIT|COUNTDOWN|APPLYING|ACTIVE`, desired_mode는 `NONE|AUTO|MANUAL`이다. owner는 SAFE_STOP에서 null일 수 있고 blocked_reason/active_request_id/result도 해당 상태에서 null일 수 있다. `manual_attach_available`은 현재 실제 mode MANUAL이며 operator hold가 없다는 UI 문맥일 뿐 기존 ATTACH의 STOP·현재 owner/generation/apply 검사를 대신하지 않는다. 정기 안내는 reply_to_kind/sequence=null, HELLO_AUTO/OBSERVE의 원 응답은 두 원 값을 갖는다.

필드 집합과 타입별 최대 길이로 구성한 stdlib JSON shape 상한은 HELLO_AUTO804B, OBSERVE740B, AUTO_ENTER1114B, AUTO_READY1222B, AUTO_RESULT869B다. g1 key는 실제 허용 길이보다 작게 계산하지 않도록100문자로 보수 계산했다. 이는 앱/codec 실행 결과가 아닌 정적 상한이다. 실제 최대 벡터 codec 회귀는 작성했으며 Nano 통합 묶음에서 실행해야 한다.

AUTO_ENTER의 enter_event_seq는 key_event_seq와 같고 원 operator key는 `g1:<host>:<keydown_pi_us//1000>:<원 nonce>`다. actor는 정확한 원 frame/sample/event/device/link와 envelope t1/E를 검사한다. 두 neutral 표본 뒤 원 event HWM이 정확히1 증가한 Enter down만 후보다. actor의 최초 READY 안내보다 먼저 발생한 이벤트도 거절한다. 준비 revision은 원 상태의 revision이며 새 정상 Vehicle/World 표본마다 임의로 증가시키지 않는다.

### 중앙 연결·원 수명

내부 호출은 다음 하나다.

```python
OperatorService.submit_auto_depart(call, *, trigger_sha256, valid_until_pi_us, current)
```

반환은 기존 operator 응답 모양의 `queue.Queue(maxsize=1)`다. 현재 상태는 `OperatorService.operation_status()`의 별도 `operation-status-1` view를 읽는다. 기존 status v2 exact 형태와 operator.v2 fingerprint/domain은 바꾸지 않는다.

`trigger_sha256 = SHA256(canonical({"domain":"keyboard.auto-enter.v2","packet":<원 v2 packet 전체>}))`다. 중앙 call은 `drive.depart`와 원 g1 key, 원 mode/owner/generation, 원 operation/permission/ready revisions와 이 digest를 사용한다. `deadline_pi_ms=원 keydown 발급ms+10000`으로 고정한다. 일반 operator socket에서 digest 문자열만 자칭하여 typed K 입력이 되는 것은 중앙이 거절한다.

원 입력 접수 기한은 frame t1+150ms이며 재전송은 원 bytes/E다. actor는 즉시 `AUTO_RESULT accepted=true, terminal=false, phase=SUBMITTED, result=PENDING`을 보낼 수 있다. 이는 중앙 호출 인계 접수이며 내구 수락이나 이동 허가가 아니다. 그 뒤에도 source가 원 FRAME/OBSERVE를 계속 보내므로 journal 대기가 입력을 멈추지 않는다. 중앙 Queue1 결과를 같은 actor가 가져와 원 key/digest에 결박한 비동기 결과로 보낸다. 거절·종료 결과를 새 READY에서 다시 출발시키지 않는다.

접수 뒤3초 countdown에150ms event E를 새로 붙이거나 계속 요구하지 않는다. 중앙의 원 operator deadline과 현재 preflight/의미 문맥, 같은 source/channel/device/link의 새 원 관측을 검사한다. callback의 관측 freshness는150ms다. 원 Enter HWM/64 mask 유지 또는 그 Enter의 단 한 번 release(HWM+1/0 mask)만 허용한다. 다른 조작 키의 짧은 down+up도 HWM을2 올려 취소하므로 bitmap만0이라는 이유로 숨기지 않는다. source/연결 손실이나 기존 release/fault fence도 callback을 무효화한다. SID 없는 observer의 입력 오류는 채널을 닫아 전송 대기 중인 옛 AUTO_ENTER가 오류 뒤에 나가지 않게 한다. READY·owner·mode·permission·STOP 변화의 중앙 검사와 별개이며, 원 event/SHA/request/E를 갱신하지 않는다.

### 자원·시험 경계

기존 foreground K1/reader1, 기존 Gateway actor와 socket thread를 재사용한다. observer scope1·원 frame slot1·후보1·pending trigger1·결과 cache1만 추가하며 source의 ordinary/latest/fence와 server의 connection2/TX4 상한을 유지한다. 별도 Authority writer·fsync owner·daemon·poll thread·런타임 의존성은 없다. AUTO status 안내는50ms 간격이며 기존 bounded outgoing 경로를 쓴다. 정보성 갱신은 queue가 차면 생략하며 이것만으로 정상 MANUAL SID를 fence하지 않는다. 원 결과·STOP/fence 전송의 기존 장애 처리는 유지한다.

`tests/test_keyboard_auto.py`는 실제 parser/source/KeyboardActor와 명시 중앙 API leaf를 연결한다. 중앙 journal/countdown·C preflight/완전 State·장치 STOP은 별도 통합 묶음에서 검증한다. `tests/test_keyboard_server.py`는 같은 seqpacket leaf의 새 kind 전달을 검사한다. 기존 keyboard source/actor/server의 MANUAL·sameSID·release·RF/링크 fence 회귀도 통합 선택에 포함한다. 작성 당시 PC에서는 AST만 확인하고 앱/import/pytest/collect/SSH는 실행하지 않았다.
