# 03. DB 덤프

## 1. DB 종류와 위치

| DB | 종류 | 위치 | 스키마 관리 |
|---|---|---|---|
| 관리 서버 DB `xenova` | **MySQL 8.4** (utf8mb4 / utf8mb4_0900_ai_ci) | EC2 Docker 볼륨 `mysql-data` (`compose.yaml`), 호스트 `127.0.0.1:3306` | Flyway `backend/src/main/resources/db/migration/V1~V10`, Hibernate `ddl-auto: validate` |
| 토큰 저장소 | Redis 7.4 (appendonly) | EC2 Docker 볼륨 `redis-data` | 스키마 없음 (refresh/폐기 토큰) |
| 보드 실행 로그 | SQLite | 보드 dom0 `/var/lib/xenova-runtime-logs/logs.sqlite3` (`runtime-log-db.env`) | dom0-manager 코드가 생성 |

레포에 추적되는 `.db`·`.sqlite` 파일은 **없다**. `git ls-files`의 `.sql` 파일은 Flyway 마이그레이션 10개뿐이다.
마이그레이션에는 `INSERT`가 없으므로 시드 데이터·초기 관리자 계정도 없다(계정은 `POST /api/v1/auth/signup`으로 만든다).

## 2. 포함 파일

| 파일 | 내용 |
|---|---|
| `xenova_schema_dump.sql` | MySQL 8.4 **스키마 전용 덤프** (테이블 17개, 데이터 없음) |

생성 방법 (2026-11-17, 커밋 `b3ffc2f4`): 임시 `mysql:8.4` 컨테이너(utf8mb4_0900_ai_ci)에 `V1`~`V10`을 버전 순서대로 적용한 뒤 아래 명령을 실행했다.

```bash
mysqldump --no-data --routines --triggers --skip-comments --set-gtid-purged=OFF xenova
```

Flyway를 거치지 않고 직접 적용했기 때문에 `flyway_schema_history` 테이블은 덤프에 없다. 이 덤프로 DB를 만든 뒤 Backend를 띄우면 Flyway가 이력 테이블이 없는 비어 있지 않은 스키마로 판단해 기동을 거부할 수 있다. **새 환경에서는 빈 DB로 Backend를 기동해 Flyway가 직접 스키마를 만들게 하는 것이 정규 경로**이고, 이 덤프는 구조 참고용이다.

테이블: `users`, `vms`, `refresh_tokens`, `revoked_access_tokens`, `agent_heartbeats`, `agent_inventories`, `agent_command_results`, `performance_trials`, `recovery_sync_states`, `reported_agent_statuses`, `reported_vm_states`, `vehicle_control_states`, `vm_events`, `vm_metric_samples`, `vm_process_snapshots`, `vm_recovery_health`, `vm_telemetry_heartbeats`

## 3. 운영 데이터 덤프 — TODO

- TODO(확인 필요): **운영 데이터가 들어 있는 최신 덤프는 만들지 않았다.** 운영 DB는 EC2 컨테이너 안에 있고 레포에는 없다. 아래 명령은 EC2에서 담당자가 직접 실행한다(비밀번호는 `/opt/xenova/.env`의 `MYSQL_ROOT_PASSWORD`).

```bash
cd /opt/xenova
docker compose exec -T mysql sh -c \
  'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --routines --triggers --set-gtid-purged=OFF "$MYSQL_DATABASE"' \
  > xenova_dump.sql
```

- `users.password_hash`(bcrypt), `refresh_tokens` 등 인증 정보가 들어가므로, 제출용이면 해당 테이블을 빼거나 비우는 것을 검토한다.
- TODO(확인 필요): 보드 실행 로그 SQLite가 제출 대상인지. 대상이면 보드에서 `sqlite3 /var/lib/xenova-runtime-logs/logs.sqlite3 .dump > runtime_logs_dump.sql`을 실행한다.
