# Telemetry와 실행 로그 검증 요약

<a id="telemetry"></a>
## Telemetry와 MQTT

- 제품 C 인코더와 계정·ACL 회귀는 경계값, 출처, 만료·읽기 실패와 VM별 접근 범위를 확인했다. 계약 패키지의 합성 메시지와 실제 장치 계측은 확인 범위가 다르다. [telemetry-measurements-20261026](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/telemetry-measurements-20261026.md)
- MQTT 계정 운영 시험은 같은 세대의 설정·암호 파일·ACL 조합과 게시 실패 처리를 확인했다. Tailscale·TUN 결과는 부분 이미지 시험에 해당한다. [mqtt-account-integration-20261029](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/mqtt-account-integration-20261029.md) [mqtt-tailscale-partial-20261028](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/mqtt-tailscale-partial-20261028.md)

<a id="logs"></a>
## 실행 로그

- Python 로그·인증과 Spring MVC·HTTP 연결을 로컬에서 검증했다. Spring은 실제 보안 필터와 HTTP 대역을 사용했다. 후속 이미지 설치 시험은 collector, Manager unit과 drop-in을 확인했다. 외부 서버·MySQL 전체 통합은 별도다. [실행 로그 로컬 검증](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/runtime-logs-local-20261028.md) [Spring 로그 API 시험 원자료](https://lab.ssafy.com/s15-final/S15P31E110/-/tree/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/evidence/runtime-logs-local-20261028) [runtime-log-image-integration-20261103](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/runtime-log-image-integration-20261103.md)
