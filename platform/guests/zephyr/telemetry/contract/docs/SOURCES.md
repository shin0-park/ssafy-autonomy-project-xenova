# 근거와 신규 설계의 구분

## A. Zephyr Diagnostics Core 구현 자료

1. `README.md` — Zephyr Diagnostics Core. 부팅·오류8개/RAM범위, status/rc, kernel system heap, thread stack high-water, raw32 netfront, loop 완료/지연/histogram 의미, local시간한계.
2. `RESULT.md` — 2026-10-23 실행 결과. `chore/platform/next-work`, HEAD `87c6269ffc5854e8f05cd7a049f6764f1a179bae`. local/native_sim/부분빌드 및 전체회귀 범위. MQTT·실제주행·실보드Publisher후속.

두 자료의 SHA-256은 `source-inputs.json`에 기록되어 있다. 확인 범위는 두 자료에 명시된 구현과 시험에 한정된다.

## B. 참조한 저장소 소스

- `backend`의 `backend/src/main/java/com/xenova/backend/agent/application/AgentMessageHandler.java`
  - blob SHA `563c68b2528518f05e6abcb03bdc4cfa331ebe5f`
  - v1 namespace/schema, percent/bytes 제한, sentAt 저장 경로 확인.
  - https://github.com/shin0-park/ssafy-autonomy-project-xenova/blob/backend/backend/src/main/java/com/xenova/backend/agent/application/AgentMessageHandler.java
- `vehicle`의 `platform/apps/common/xenova-mqtt-c/ports/zephyr/xm_zclient.h`
  - blob SHA `9cbd3527056bfbb716d90987bc17e8b255a8a5da`
  - 단일 client 소유 thread, 고정 출력버퍼, client별부팅/instance ID 생성설명확인.
  - https://github.com/shin0-park/ssafy-autonomy-project-xenova/blob/vehicle/platform/apps/common/xenova-mqtt-c/ports/zephyr/xm_zclient.h

위 blob SHA는 참조한 파일을 식별한다. 통합·빌드 기준은 대상 리비전, 작업트리 변경, 로컬 Diagnostics Core 버전을 함께 대조해 정한다.

## C. 공식 문서 — 외부 프로토콜 근거

| 출처 | 확인한 사항 |
|---|---|
| OASIS MQTT 3.1.1 | CleanSession·retained 독립성, QoS/ACK, publish권한거절시행동. 특히 §3.3.5 [MQTT-3.3.5-2] |
| Eclipse Mosquitto config manual | username·topic ACL, 개별쓰기권한·TLS/패스워드보안 |
| Zephyr Kernel Timing | uptime·cycle주파수·단위변환의구분 |
| JSON Schema 2020-12 Validation | 구조검사/format검사와semantic검사의구분 |

공식 주소:

- https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/mqtt-v3.1.1.html
- https://mosquitto.org/man/mosquitto-conf-5.html
- https://docs.zephyrproject.org/latest/kernel/services/timing/clocks.html
- https://json-schema.org/draft/2020-12/json-schema-validation

공식latest문서는프로토콜개념확인에만사용했다. 고정Zephyr4.4/실제Mosquitto빌드의특정API가그대로있다는증거로사용하지않는다.

## D. Telemetry 계약에서 정의한 항목

v2 namespace, 5개 stream, 필드와 자료형, metric catalog, 4 KiB 상한, 주기와 queue 기본값, 분할 규칙, 신원과 시간 표현, 수신 최소 의무, fixture와 validator는 프로젝트 Telemetry 계약에서 정의한다.

Golden의임의UUID/IP/MAC/카운터/시각/메모리/스레드/주파수는합성시험데이터다. 실제게시펌웨어의측정값이나성능보고서가아니다.
