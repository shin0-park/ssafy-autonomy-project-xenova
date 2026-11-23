# 화면 연동 계약

dom0는 VM과 앱의 관측을 수집하고 정리한다. Interaction VM은 차량 화면의 웹 앱을 제공한다. HDMI 키오스크와 USB 휴대폰은 같은 통합 화면(`/display/combined`)을 연다. 외부 웹의 상태 조회와 텍스트 콘솔은 별도 연결로 운영한다.

## 상태 출처와 표시 규칙

| 상태 | 출처와 해석 |
| --- | --- |
| VM 역할 | 등록 UUID와 역할(`primary_drive`, `backup_drive`, `interaction`). 앱 이름이나 현재 주행 모드로 역할을 추정하지 않는다. |
| Xen·OS·앱 상태 | 수집기가 소스별로 정리한다. 설정된 기대 OS와 관측된 OS, 앱의 준비 상태와 VM의 실행 상태를 구분한다. |
| 주행 모드·활성 VM | 기존 [Gateway context를 읽기 전용으로 조회](display-gateway-read-v1.md)한다. 조회 실패·만료는 그 상태로 표시하며 옛 MQTT 표시 토픽이나 retained 메시지로 채우지 않는다. |
| 실행과 보고의 식별 | 등록 UUID, 관측 실행 식별자와 발행 세대·순번을 구분한다. 수집기 세대와 domid를 관측했다는 사실만으로 실제 부팅 세대가 확인되지는 않는다. |

VM1·VM2는 같은 Zephyr 번들의 주 구동·백업, VM3는 Debian Interaction이다. 인지는 Jetson에서 실행된다. 관리 웹의 역할 표시는 Spring VM 응답의 `role`을 사용하며, 역할이 비어 있으면 미지정으로 남긴다. [VM 관리 API](vm-api-contract-v1.md)를 참고한다.

Xen·Agent·앱·주행의 신선도는 소스별로 판단한다. 미수신·만료·단절을 정상 상태나 숫자 0으로 채우지 않는다. 게스트의 등록·앱 매핑과 수신 규칙은 [표시 소스 매핑](display-source-bindings-v1.md)을 따른다.

## 소비 경로

| 소비자 | 연결과 인증 | 상세 계약 |
| --- | --- | --- |
| dom0 상태 소비자 | `GET /api/v1/display/state`, `WS /ws/v1/display/state`. 서비스 Bearer 인증을 사용한다. | [표시 수집기](../../platform/services/display/router/README.md) |
| 외부 웹 상태 소비자 | Spring의 동일 상태 경로를 사용한다. REST에는 사용자 JWT Bearer를 보내고 WebSocket은 첫 프레임에서 인증한다. `display.state`로 전체 스냅샷을 받는다. | [외부 웹 연동](display-web-integration.md) |
| HDMI 키오스크 | dom0 Chromium이 Interaction VM의 `/display/combined`을 연다. 화면은 `GET /api/v1/display/presentation`으로 표시 데이터를 읽는다. | [로컬 HDMI](#local-hdmi), [운영 가이드](../platform/display-operations.md) |
| USB 휴대폰 | 휴대폰 브라우저가 통합 화면을 직접 렌더링한다. USB 중계의 인증과 허용 경로를 적용한다. | [휴대폰 접속](display-mobile-access-v1.md), [연결 API](phone-link-v1.md) |
| 웹 터미널 | Spring을 거쳐 dom0-manager 콘솔에 연결한다. 상태 JSON과 별개의 바이너리 입출력 채널이다. | [브라우저 콘솔](browser-console-v1.md), [내부 콘솔](console-websocket-v1.md) |

화면 선택은 표시할 게스트를 정한다. 주행·VM 제어는 별도의 인터페이스를 사용한다.

<a id="local-hdmi"></a>
## 로컬 HDMI와 화면 선택

이전 `/display/monitor-1`·`/display/monitor-2` 주소는 웹 앱에서 통합 화면으로 전환한다. HDMI 키오스크는 외부 Spring 없이 동작한다.

- 표시기는 same-origin `GET /api/v1/display/presentation`에서 상태를 읽는다. 신뢰된 실행기는 서비스 Bearer 토큰으로 `POST /api/v1/display/session`을 호출해 화면용 HttpOnly 쿠키를 받는다.
- 로컬 선택 API `POST /api/v1/display/selection`은 서비스 Bearer 인증을 요구한다. 입력은 `policy_epoch`, `revision`, `selection=pinned|follow_active`와 pinned일 때의 등록 `vm_id`다. 정책 불일치는 409, 잘못된 선택 대상은 400, 본문 검증 실패는 422다. follow_active는 신선한 Gateway 주행 상태의 주·백업 UUID를 사용한다.
- 출력별 `POST /api/v1/display/outputs/{output_id}/ack`의 `dom_rendered`는 DOM 반영을 확인한다. 물리 HDMI 출력과 특정 영상 프레임의 DOM revision은 별도로 확인한다.
**외부 앱 미리보기.** `VITE_TELEMETRY=console|scenario|live|legacy-live`를 명시하면 기존 `/split`, `/detail/:app`, `/sim` 앱 미리보기를 유지한다. `console`은 동일 origin BroadcastChannel, `scenario`는 합성, `live`/`legacy-live`는 Spring 주행 상태를 사용한다. 앱 미리보기에는 안내문을 표시한다. `/display/*`는 이 설정에서도 로컬 정책용으로 남는다.

<a id="legacy-spring-layout"></a>
## 이전 Spring 화면 배치 API

> **폐기 예정(2026-11-12, S15P31E110-132).** 기존 Spring 화면 배치 인터페이스는 백엔드 소스에 남아 있다. 현재 로컬 HDMI는 Interaction VM의 통합 화면을 열며 기존 Spring 배치 WebSocket에 의존하지 않는다.

기존 129번은 `GET /api/v1/displays`, `PUT /api/v1/displays/{display_id}/route`(사용자 JWT), `WS /ws/v1/displays`(사용자), `WS /ws/v1/display-service`(서비스 토큰)를 제공한다. `display-0`/`display-1`, `view=split|os-face`, `vm_id`, `expected_revision`을 사용하며 서비스와 `service.hello`, `route.set`, `route.applied`, `route.failed`, `display.status`를 교환한다.

`route.applied`·`route.failed`의 오래된 revision은 무시한다. 기존 앱 미리보기의 배치 응답은 실제 HDMI 적용 확인과 구분한다. 이전의 두 모니터 매핑과 검토한 어댑터 범위는 [표시 경로 변경 이력](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/contracts/display-route-v1.md)에 있다.

## 이전 구성과 검증 기록

모니터 두 대의 개별 계기판·인포테인먼트, 당시 원격 전송 시험과 미채택 배치 예시는 [기존 제안과 구현 이력](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/contracts/display-pipeline-v1.md)에 있다. 시험 환경과 실측 범위는 [화면 검증 요약](../verification/display.md#hdmi)을 참고한다.
