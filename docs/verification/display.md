# 화면 및 웹 콘솔 검증 요약

판정은 시험 당시의 배포와 환경에 해당한다. 로컬·가상 화면 시험과 실보드·실물 출력의 수락을 구분한다. [당시 시험 원자료](https://lab.ssafy.com/s15-final/S15P31E110/-/tree/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification)에서 이슈별 JSON과 연속 계측 기록을 확인할 수 있다.

<a id="console"></a>
## 웹 콘솔과 상태 구독

- 외부 웹 콘솔에서 실보드 Debian에 연결한 기록이 있다. 251번 후속 시험은 Zephyr 연결·수명주기를 확인했으며, 새 Zephyr 출력과 Debian 브라우저 회귀는 확인이 남았다. [251-board-console-20261030](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-251-board-console-20261030.md) [251-board-acceptance-20261103](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-251-board-acceptance-20261103.md)
- 253번은 게스트 송신, UUID 매핑, 수신·인증과 외부 상태 소비를 단계별로 확인했다. 정상 수집 서비스 배포와 조회 비용 감소 이후에도 공유 관측이 간헐적으로 만료됐다. [253-step5](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-253-step5.md) [253-query-latency-20261106](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-253-query-latency-20261106.md)

- 이슈 255의 Gateway 직접 읽기와 상태 전달은 로컬에서 확인했다. 당시 실보드에는 Gateway 서비스·패키지·소켓이 없어 실제 보드의 수신까지 확인하지 못했다. [Gateway 시험 기록](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-255-gateway-read-20261102.md) [로컬 시험 원자료](https://lab.ssafy.com/s15-final/S15P31E110/-/tree/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/evidence/display-255-gateway-read-20261102)

<a id="freshness"></a>
## 공유 상태 신선도

- 이슈 374의 수락 기준은 실보드의 정상 표시 피드를 받는 두 실제 브라우저에서 120초간 HTTP 오류, VM 상태의 3초 TTL 준수, MQTT 연결과 화면 상태를 확인하는 것이었다. 별도 계측 소비자를 추가하지 않고, API 응답 시간과 영상 지연을 구분하는 것도 조건이었다. [당시 수락 계획](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-374-acceptance-plan-20261106.md)
- 이슈 374의 실보드 브라우저 시험에서는 약 132초 중 3초 TTL을 넘긴 응답이 한 번 있었다. 병합 코드 적용 시험에서도 stale과 disconnected가 관측됐다. 별도로 144초간 통과한 표본이 있었으나, 목록 조회를 멈춘 뒤에도 다른 시험에서 만료가 재현됐다. 목록 조회를 단독 원인으로 확정할 근거가 없었으며 당시 연속 수신 수락은 미완료였다. [374-freshness-recheck-20261108](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-374-freshness-recheck-20261108.md) [374-postmerge-20261108](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-374-postmerge-20261108.md) [374-management-query-recheck-20261108](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-374-management-query-recheck-20261108.md)
- 저장 공간 확보 후의 표본에서는 저장 실패 없이 다음 조회를 기다리는 동안 이전 관측이 만료됐다. 이 표본의 지연은 조회 단계로 좁혔다. [374-postspace-query-timing-20261108](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-374-postspace-query-timing-20261108.md)

<a id="hdmi"></a>
## HDMI 출력과 복귀

[초기 두 모니터 설계](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/design/hdmi-display-plan.md)에는 당시 출력 매핑과 전송 후보 비교가 있다. 현재 설치와 전환은 [차량 표시 운영](../platform/display-operations.md)을 따른다.

- 초기 두 HDMI의 원격 전송 목표는 출력별 1280×720·설정 5 FPS, 영상 지연 p95 500ms 이하, JPEG 합계 8Mbps 이하, 송신기·인코더 평균 CPU 1코어 이하, 연속 수신 10분 이상이었다. 선택형 native 전송의 실보드 시험에서는 약 602.55초 동안 4.91~4.94 FPS, 전경 Chrome 지연 p95 상한 456~464ms, JPEG 약 4.48Mbps, CPU 약 0.63코어를 관측했다. 당시 LAN·시계 가정과 작은 화면 변화에 해당하는 결과다. 물리 화면 지연과 동적 영상 전체는 확인하지 않았고 시험 설정은 이후 원복했다. [당시 기준과 측정 조건](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/contracts/display-250-decisions.md) [브라우저 계측 원자료](https://lab.ssafy.com/s15-final/S15P31E110/-/tree/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/evidence/display-257-browser-20261102)
- 252·256·257번의 두 출력, 인코더, 지연, 브라우저 시험은 당시 두 HDMI 구성에서 수행했다. 410~414번은 로컬 가상 출력과 A안의 VM3·dom0 데이터 경로까지 확인했다. [252-dual-state-20261028](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-252-dual-state-20261028.md) [257-browser-acceptance-20261102](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-257-browser-acceptance-20261102.md) [414-plan-a-20261109](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-414-plan-a-20261109.md)
- 380번은 실보드 HDMI 1대의 통합 화면을 600초 관측했고 케이블 분리·복귀도 확인했다. 복귀 후 모니터 화면 좌우가 바뀐 사례는 모니터 전원을 다시 켜 복원했다. 재시험 시 장치·이미지·출력 수·해상도를 남기고 연속 표시, 분리·복귀, 전송 지연을 각각 판정한다. [380-hdmi-acceptance-20261111](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-380-hdmi-acceptance-20261111.md) [display-hardware-acceptance](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-hardware-acceptance.md)

<a id="mobile"></a>
## 휴대폰 표시와 첫 설치

- 349~351번은 로컬 인증·상태 전달, 모바일 UI와 모드 전환 회귀를 확인했다. 이후 실보드에서 S24를 연결해 표시를 확인했고, 재부팅·재연결 후에도 기본 네트워크 경로는 wlan0이었다. [349-browser-flow-20261104](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-349-browser-flow-20261104.md) [351-mode-switch-20261105](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-351-mode-switch-20261105.md) [382-385-s24-usb-20261109](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-382-385-s24-usb-20261109.md)
- 표시 VM 선택과 최초 설치 자격 공급은 로컬 회귀에서 확인했다. 실제 Xen과 블록 장치 일부는 시험 대역을 사용했다. 운영 절차는 [차량 표시 운영](../platform/display-operations.md)에 있다. [display-installation-closure-20261111](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/display-installation-closure-20261111.md)
