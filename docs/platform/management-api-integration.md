# VM 관리 API 연동

공개 경로와 응답은 [VM 관리 API 계약](../contracts/vm-api-contract-v1.md), 공급·등록 조회와 통지는 [VM 공급 계약](../contracts/vm-provisioning-v1.md)에 있다. 하위 호출·오류·기한의 정의는 [CLI·Manager 명세](cli-manager-spec.md)를 따른다.

- FastAPI는 하위 작업의 수락·진행·완료·오류를 구분해 다룬다. control-operation은 원 작업 키로 결과를 다시 찾는 하위 경로다. 공개 HTTP 지원 범위는 HTTP 계약을 확인한다.
- Spring과 화면은 제출 전 정한 원 작업 키, VM, action과 원 요청을 연결해 보존한다. 수락·pending을 실제 VM 상태 변화로 표시하지 않는다. 관측 응답은 그 시점과 실행 신원에 맞춰 사용한다.
- 남은 대기·호출 예산은 원 작업 기한에서 계산한다. 재호출로 확정된 자원이나 기한을 다시 정하지 않는다. 자원값을 명시하는 기존 create 사용법과 하위 기본값의 지원 범위는 각 계약에 따른다.
- 등록 조회와 외부 통지는 분리한다. FastAPI가 Spring 설정과 송신을 소유하며, 통지 실패 후 기존 POST create를 역호출하지 않는다. [등록 배포 절차](deployment-operations.md#registration-api)를 따른다.

하위 시험, 코드 확인, HTTP·Spring·화면 종단 수락은 구분한다. [이전 연동 요청](https://lab.ssafy.com/s15-final/S15P31E110/-/blob/f703c97047cb92f53f5f4a7e27e340c3a8eb1743/docs/platform/management-integration-request.md)
