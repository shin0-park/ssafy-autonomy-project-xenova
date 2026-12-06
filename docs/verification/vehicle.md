# 차량 통합 검증 요약

<a id="runtime"></a>
## 공통 주행 런타임

- host CTest는 controller·health와 실제 payload parser 동시 호출을 확인했다. 후속 native A/B는 각각 42단계를 통과했으며 실제 UI 생산자·장치·실보드 수락은 별도로 남았다. 재현 절차는 [공통 런타임 가이드](../../platform/apps/common/xenova-drive-runtime/README.md)에 있다. [zephyr-drive-foundation-20261029](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/zephyr-drive-foundation-20261029.md) [zephyr-drive-foundation-review-20261030](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/zephyr-drive-foundation-review-20261030.md)
- B08 C 앱의 시험 profile과 persistent bridge의 수락 범위는 당시 인계에 기록돼 있다. [behavior-app-handoff](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/platform/apps/drive/tests/behavior-app-handoff.md)

<a id="gateway"></a>
## 실보드 Gateway와 시뮬레이터

- Gateway 자동 기동은 CP2102 USB 어댑터를 연결하고 Pi 4 실보드를 한 차례 재부팅한 결과다. 당시 운영 구성은 warm·serial·feedback-3이었다. 시뮬레이터 카메라 패널과 vehicle 통합 회귀는 각각 그 시험의 대상 경로와 후보에 해당한다. [pi-gateway-usb-autostart-20261114](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/pi-gateway-usb-autostart-20261114.md) [sim-camera-263-20261103](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/sim-camera-263-20261103.md) [vehicle-develop-integration-20261108](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/verification/vehicle-develop-integration-20261108.md)
