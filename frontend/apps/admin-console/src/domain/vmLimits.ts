/**
 * VM vCPU·메모리 입력 규칙. 생성 화면(VmCreatePage)과 조정 화면(ResourceAdjustmentPanel)이 같이 쓴다 (QA S15P31E110-469).
 * 백엔드 CreateVmRequest·UpdateVmResourcesRequest 는 vCPU 1~4, 메모리 최대 1024 MiB 이고 하한은 템플릿 min_memory_mib 다.
 * 메모리는 Xen 할당 단위에 맞춰 화면에서 16 MiB 단위로만 받는다.
 */
export const VCPUS_MIN = 1;
export const VCPUS_MAX = 4;
export const MEMORY_MAX_MIB = 1024;
export const MEMORY_STEP_MIB = 16;
/** 템플릿 최소값을 모를 때의 하한 (백엔드 UpdateVmResourcesRequest @Min 128) */
export const DEFAULT_MEMORY_MIN_MIB = 128;

/** 템플릿 최소값이 있으면 그것, 없으면 기본 하한 */
export function memoryMinMib(templateMinMib: number | null | undefined): number {
  return templateMinMib ?? DEFAULT_MEMORY_MIN_MIB;
}

/** 규칙에 맞으면 null, 아니면 입력칸 아래에 보일 이유 */
export function memoryProblem(value: number, minMib: number): string | null {
  if (!Number.isInteger(value)) return '메모리는 MiB 단위 정수로 입력해 주세요.';
  if (value < minMib || value > MEMORY_MAX_MIB) {
    return `메모리는 ${minMib}~${MEMORY_MAX_MIB} MiB 사이로 입력해 주세요.`;
  }
  if (value % MEMORY_STEP_MIB !== 0) return `메모리는 ${MEMORY_STEP_MIB} MiB 단위로 입력해 주세요.`;
  return null;
}

/** 규칙에 맞으면 null, 아니면 입력칸 아래에 보일 이유 */
export function vcpusProblem(value: number): string | null {
  if (!Number.isInteger(value) || value < VCPUS_MIN || value > VCPUS_MAX) {
    return `vCPU는 ${VCPUS_MIN}~${VCPUS_MAX}개 사이 정수로 입력해 주세요.`;
  }
  return null;
}
