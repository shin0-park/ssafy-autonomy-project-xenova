# 장애 대응과 복구 검증 요약

<a id="health"></a>
## 건강 판정과 원 요청 수습

- 건강 근거, VM 실행 상태, 관측 지연을 구분한다. D01 로컬·native 시험과 실제 Xen 종단 수락은 각각 판단한다. Worker와 Gateway의 동작 기준은 [건강 판정 계약](../contracts/health-evidence-v1.md)과 [복구 시나리오](../platform/recovery-scenarios.md)에 있다. [health-evidence-20261027](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/health-evidence-20261027.md) [recovery-architecture-audit-20261027](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/recovery-architecture-audit-20261027.md)
- 영속 상태 감사와 D03 시험은 원 요청 결과 조회, 신원이나 남은 소유 자원이 불명확한 경우의 보류를 다뤘다. 실패한 private 생성의 수습과 이미 게시된 자산의 등록 미완료는 다른 경로다. 실보드에서 등록 미완료 VM 하나가 전체 자동 판정 보류를 일으킨 사례를 확인했다. [persistence-transaction-audit-20261027](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/persistence-transaction-audit-20261027.md) [recovery-scenario-closure-20261030](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/recovery-scenario-closure-20261030.md) [automatic-private-reconciliation-20261110](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/automatic-private-reconciliation-20261110.md) [recovery-registration-isolation-20261111](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/recovery-registration-isolation-20261111.md)

<a id="drive"></a>
## 주행 승계와 기능 상실

- 공통 Zephyr 펌웨어와 승계 시험은 ARM 프로필과 네트워크 송신 기준을 확인했다. 후속 로컬 회귀는 단일 지연 뒤 같은 세대 회복, 지속 장애에 따른 대기 VM 승계, 승계 불가 시 정지·재무장, 공통 입력 장애의 범위를 구분했다. [common-drive-integration-20261026](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/common-drive-integration-20261026.md) [drive-result-and-recovery-scope-20261110](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/drive-result-and-recovery-scope-20261110.md)
