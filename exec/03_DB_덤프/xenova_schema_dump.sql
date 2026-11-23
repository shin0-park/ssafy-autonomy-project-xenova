-- XENOVA MySQL 8.4 스키마 덤프 (데이터 없음)
-- 생성: 2026-11-17T02:59:46Z, 기준 커밋 b3ffc2f4
-- 방법: mysql:8.4 임시 컨테이너에 backend/src/main/resources/db/migration/V1~V10 을 순서대로 적용 후 mysqldump --no-data
-- 주의: Flyway 를 거치지 않고 적용했으므로 flyway_schema_history 테이블은 포함되지 않는다.


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `agent_command_results`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agent_command_results` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `vm_id` varchar(36) NOT NULL,
  `command_id` varchar(128) NOT NULL,
  `operation_id` varchar(128) DEFAULT NULL,
  `status` varchar(12) NOT NULL,
  `boot_id` varchar(64) NOT NULL,
  `agent_instance_id` varchar(64) DEFAULT NULL,
  `message_id` varchar(128) DEFAULT NULL,
  `seq` bigint DEFAULT NULL,
  `submitted_at` datetime(6) DEFAULT NULL,
  `started_at` datetime(6) DEFAULT NULL,
  `finished_at` datetime(6) DEFAULT NULL,
  `duration_ms` bigint DEFAULT NULL,
  `result_json` longtext,
  `error_json` longtext,
  `received_at` datetime(6) NOT NULL,
  `contract_violation` tinyint(1) NOT NULL DEFAULT '0',
  `violation_detail` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_agent_command_results_vm_command` (`vm_id`,`command_id`),
  KEY `idx_agent_command_results_operation` (`operation_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `agent_heartbeats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agent_heartbeats` (
  `vm_id` varchar(36) NOT NULL,
  `boot_id` varchar(64) DEFAULT NULL,
  `agent_instance_id` varchar(36) DEFAULT NULL,
  `seq` bigint DEFAULT NULL,
  `sent_at` datetime(6) DEFAULT NULL,
  `received_at` datetime(6) NOT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `agent_inventories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agent_inventories` (
  `vm_id` varchar(36) NOT NULL,
  `boot_id` varchar(64) DEFAULT NULL,
  `os_id` varchar(64) DEFAULT NULL,
  `os_version_id` varchar(64) DEFAULT NULL,
  `pretty_name` varchar(255) DEFAULT NULL,
  `kernel_release` varchar(128) DEFAULT NULL,
  `hostname` varchar(255) DEFAULT NULL,
  `interfaces` longtext,
  `agent_version` varchar(64) DEFAULT NULL,
  `observed_at` datetime(6) DEFAULT NULL,
  `received_at` datetime(6) NOT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `performance_trials`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `performance_trials` (
  `trial_id` varchar(36) NOT NULL,
  `metric` varchar(32) NOT NULL,
  `definition_id` varchar(64) NOT NULL,
  `vm_id` varchar(36) DEFAULT NULL,
  `source_vm_id` varchar(36) DEFAULT NULL,
  `target_vm_id` varchar(36) DEFAULT NULL,
  `build_id` varchar(64) DEFAULT NULL,
  `template_version` varchar(64) DEFAULT NULL,
  `operation_id` varchar(64) DEFAULT NULL,
  `started_at` datetime(6) NOT NULL,
  `finished_at` datetime(6) DEFAULT NULL,
  `duration_ms` bigint DEFAULT NULL,
  `success` tinyint(1) NOT NULL,
  `failure_reason` varchar(255) DEFAULT NULL,
  `environment` varchar(16) NOT NULL,
  `raw_log_ref` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`trial_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `recovery_sync_states`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recovery_sync_states` (
  `scope_key` varchar(50) NOT NULL,
  `after_event_id` varchar(36) DEFAULT NULL,
  `updated_at` timestamp(6) NOT NULL,
  PRIMARY KEY (`scope_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `refresh_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `refresh_tokens` (
  `id` varchar(36) NOT NULL,
  `user_id` varchar(36) NOT NULL,
  `token_hash` varchar(64) NOT NULL,
  `expires_at` datetime(6) NOT NULL,
  `revoked_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_refresh_tokens_token_hash` (`token_hash`),
  KEY `idx_refresh_tokens_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `reported_agent_statuses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reported_agent_statuses` (
  `vm_id` varchar(36) NOT NULL,
  `status` varchar(10) NOT NULL,
  `changed_at` datetime(6) NOT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `reported_vm_states`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reported_vm_states` (
  `vm_id` varchar(36) NOT NULL,
  `state` varchar(10) NOT NULL,
  `changed_at` datetime(6) NOT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `revoked_access_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `revoked_access_tokens` (
  `jti` varchar(36) NOT NULL,
  `user_id` varchar(36) NOT NULL,
  `expires_at` datetime(6) NOT NULL,
  PRIMARY KEY (`jti`),
  KEY `idx_revoked_access_tokens_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` varchar(36) NOT NULL,
  `username` varchar(32) NOT NULL,
  `nickname` varchar(50) NOT NULL,
  `password_hash` varchar(100) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_users_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vehicle_control_states`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vehicle_control_states` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `scope_key` varchar(50) NOT NULL,
  `desired_mode` varchar(30) DEFAULT NULL,
  `active_mode` varchar(30) DEFAULT NULL,
  `active_vm_id` varchar(36) DEFAULT NULL,
  `active_app_id` varchar(100) DEFAULT NULL,
  `generation` bigint DEFAULT NULL,
  `applied_generation` bigint DEFAULT NULL,
  `control_boot_id` varchar(64) DEFAULT NULL,
  `control_instance_id` varchar(36) DEFAULT NULL,
  `control_seq` bigint DEFAULT NULL,
  `control_received_at` timestamp(6) NULL DEFAULT NULL,
  `status_boot_id` varchar(64) DEFAULT NULL,
  `status_instance_id` varchar(36) DEFAULT NULL,
  `status_seq` bigint DEFAULT NULL,
  `status_received_at` timestamp(6) NULL DEFAULT NULL,
  `mode_changed_at` timestamp(6) NULL DEFAULT NULL,
  `updated_at` timestamp(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_vehicle_control_states_scope_key` (`scope_key`),
  KEY `idx_vehicle_control_states_active_vm_id` (`active_vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vm_events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vm_events` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `event_id` varchar(36) NOT NULL,
  `type` varchar(40) NOT NULL,
  `severity` varchar(10) NOT NULL,
  `vm_id` varchar(36) DEFAULT NULL,
  `operation_id` varchar(36) DEFAULT NULL,
  `occurred_at` datetime(6) NOT NULL,
  `recorded_at` datetime(6) NOT NULL,
  `payload` varchar(4000) NOT NULL,
  `correlation_id` varchar(36) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_vm_events_event_id` (`event_id`),
  KEY `idx_vm_events_vm_id` (`vm_id`),
  KEY `idx_vm_events_recorded_at` (`recorded_at`),
  KEY `idx_vm_events_operation_id` (`operation_id`),
  KEY `idx_vm_events_correlation_id` (`correlation_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vm_metric_samples`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vm_metric_samples` (
  `sample_id` varchar(36) NOT NULL,
  `vm_id` varchar(36) NOT NULL,
  `boot_id` varchar(64) DEFAULT NULL,
  `source` varchar(16) NOT NULL,
  `observed_at` datetime(6) NOT NULL,
  `received_at` datetime(6) NOT NULL,
  `window_ms` int DEFAULT NULL,
  `metric_values` longtext,
  PRIMARY KEY (`sample_id`),
  KEY `idx_vm_metric_samples_vm_observed` (`vm_id`,`observed_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vm_process_snapshots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vm_process_snapshots` (
  `vm_id` varchar(36) NOT NULL,
  `boot_id` varchar(64) DEFAULT NULL,
  `observed_at` datetime(6) NOT NULL,
  `received_at` datetime(6) NOT NULL,
  `processes` longtext,
  `process_collection` json DEFAULT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vm_recovery_health`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vm_recovery_health` (
  `vm_id` varchar(36) NOT NULL,
  `last_event_id` varchar(36) DEFAULT NULL,
  `recovery_id` varchar(36) DEFAULT NULL,
  `recovery_attempt_id` varchar(36) DEFAULT NULL,
  `status` varchar(20) NOT NULL,
  `attempt` int DEFAULT NULL,
  `recoveries_total` bigint NOT NULL,
  `final_failures_total` bigint NOT NULL,
  `last_recovery_duration_ms` bigint DEFAULT NULL,
  `last_occurred_at` timestamp(6) NULL DEFAULT NULL,
  `updated_at` timestamp(6) NOT NULL,
  PRIMARY KEY (`vm_id`),
  UNIQUE KEY `uk_vm_recovery_health_last_event_id` (`last_event_id`),
  KEY `idx_vm_recovery_health_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vm_telemetry_heartbeats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vm_telemetry_heartbeats` (
  `vm_id` varchar(36) NOT NULL,
  `revision` bigint NOT NULL,
  `boot_id` varchar(36) NOT NULL,
  `publisher_instance_id` varchar(36) NOT NULL,
  `previous_boot_id` varchar(36) DEFAULT NULL,
  `previous_publisher_instance_id` varchar(36) DEFAULT NULL,
  `seq` varchar(20) NOT NULL,
  `sent_uptime_ms` varchar(20) DEFAULT NULL,
  `publisher_state` varchar(8) NOT NULL,
  `last_collection_success_uptime_ms` varchar(20) DEFAULT NULL,
  `collection_failures_total` varchar(20) DEFAULT NULL,
  `publish_submit_failures_total` varchar(20) DEFAULT NULL,
  `connection_attempts_total` varchar(20) DEFAULT NULL,
  `received_at` datetime(6) NOT NULL,
  PRIMARY KEY (`vm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
DROP TABLE IF EXISTS `vms`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vms` (
  `vm_id` varchar(36) NOT NULL,
  `name` varchar(63) NOT NULL,
  `template_id` varchar(64) NOT NULL,
  `template_version` varchar(64) DEFAULT NULL,
  `vcpus` int NOT NULL,
  `memory_mib` int NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `lifecycle` varchar(16) DEFAULT NULL,
  `guest_kind` varchar(10) DEFAULT NULL,
  `role` varchar(16) DEFAULT NULL,
  `assigned_ipv4` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`vm_id`),
  UNIQUE KEY `uk_vms_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

