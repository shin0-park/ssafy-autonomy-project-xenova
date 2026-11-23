# XENOVA 포팅 매뉴얼 (exec)

SSAFY 15기 기업연계 프로젝트 E110 **XENOVA** — Raspberry Pi 4 + Xen 멀티 OS 관리 플랫폼.
기준: `develop` 브랜치, 2026-11-17.

| 문서 | 설명 |
|---|---|
| [01_빌드_및_배포_가이드.md](01_빌드_및_배포_가이드.md) | 개발 환경과 버전, 환경 변수, 빌드 순서(dom0 → domU → 백엔드 → 프론트 → 펌웨어), EC2·보드·차량 배포, 포트, 알려진 문제, 계정·프로퍼티 파일 목록 |
| [02_외부_서비스_정보.md](02_외부_서비스_정보.md) | EC2, Let's Encrypt, GitLab, Jenkins, Mattermost, Tailscale, YOLOP 모델 출처 등 외부 서비스와 자체 구축 서비스의 구분 |
| [03_DB_덤프/](03_DB_덤프/README.md) | DB 종류와 위치, Flyway 마이그레이션으로 만든 MySQL 스키마 덤프(`xenova_schema_dump.sql`), 운영 데이터 덤프 방법 |
| [04_시연_시나리오.md](04_시연_시나리오.md) | 실제 화면·버튼 이름을 쓴 시연 순서: VM 목록·상세·콘솔·리소스 제어·이벤트, 화면 배치, 격리·자동 복구, 차량 장애 전환. 구현되지 않았거나 실보드에서 검증되지 않은 항목은 따로 표시 |

정규 보드 이미지 빌드 원문은 `docs/platform/build-guide.md`, 보드 CLI 명세는 `docs/platform/cli-manager-spec.md`에 있다.
