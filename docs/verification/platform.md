# 플랫폼 관리와 이미지 검증 요약

<a id="management"></a>
## 관리 요청과 부팅

- D02·D08의 하위 원 요청 조회·잔여 예산 시험은 HTTP·Spring·화면의 종단 수락과 구분한다. 부팅 상태 시험은 진행·지연·실패를 확인했고 물리 HDMI는 확인하지 않았다. [platform-management-boundaries-history](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/platform-management-boundaries-history.md) [management-budget-adapter-20261027](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/management-budget-adapter-20261027.md) [boot-status-20261025](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/boot-status-20261025.md)
- VM 생성 기한 경계에 작은 디스크 fixture와 가상 Xen을 사용했다. DHCP 이후 재호출은 디스크 준비와 DHCP 적용을 반복하지 않고 원 등록을 마감했다. 등록 직후 예산이 만료된 경우 다음 요청이 기존 디스크로 시작했다. [vm-create-deadline-boundaries-20261113](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/vm-create-deadline-boundaries-20261113.md)

<a id="registration"></a>
## 최초 설치와 VM 등록

- 일반 생성과 factory 최초 설치는 신원 및 설정 확정 시점이 다르다. API가 없어도 등록을 완료하고, 설정 후의 명시 통지와 재부팅 시 중복 송신 방지를 별도 HTTP 프로세스에서 확인했다. [vm-registration-signal-mapping-20261102](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/vm-registration-signal-mapping-20261102.md) [first-install-local-registration-20261105](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/first-install-local-registration-20261105.md) [vm-registration-api-20261102](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/vm-registration-api-20261102.md)

<a id="zephyr"></a>
## Zephyr 초기화·종료와 대기

[MO-04 QEMU 계측 원자료](https://lab.ssafy.com/s15-final/S15P31E110/-/tree/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification)에서 웹·Zephyr 콘솔의 시험 데이터를 확인할 수 있다.

- 제품 C와 Zephyr 스레드·잠금을 사용한 native_sim은 초기화 부분 실패와 협조 종료를 확인했다. 외부 Xen·Store·네트워크 장치는 대역을 사용했다. 계산·통신·Store 대기를 분리한 후보는 별도의 실제 Xen 비교와 브로커 단절·복귀를 확인했다. [zephyr-lifecycle-20261025](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/zephyr-lifecycle-20261025.md) [zephyr-wait-separation-20261026](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/zephyr-wait-separation-20261026.md)
- MO-04의 QEMU 콘솔 시험은 브라우저 입출력과 Zephyr 양방향 응답을 확인했다. [mo-04-qemu-acceptance](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/mo-04-qemu-acceptance.md) [mo-04-zephyr-console](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/mo-04-zephyr-console.md)

<a id="image"></a>
## 이미지와 배포

- Yocto 설정 검증은 고정 레이어, 이미지별 Xenova 배포판 선택 및 기존 설정을 대상으로 했다. [이미지 빌드 체크리스트](../platform/image-build-checklist.md)에서 새 이미지 빌드의 확인 항목을 찾을 수 있다. [xenova-distro-20261105](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/xenova-distro-20261105.md) [rpi-image-build-preflight-20261111](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/rpi-image-build-preflight-20261111.md)
