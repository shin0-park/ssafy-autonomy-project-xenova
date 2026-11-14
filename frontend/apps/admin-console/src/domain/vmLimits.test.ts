import { describe, expect, it } from 'vitest';
import { DEFAULT_MEMORY_MIN_MIB, memoryMinMib, memoryProblem, vcpusProblem } from './vmLimits';

describe('VM 메모리·vCPU 규칙 (생성·조정 공용)', () => {
  it('메모리는 템플릿 최소값~1024 MiB, 16 MiB 단위', () => {
    expect(memoryProblem(256, 256)).toBeNull();
    expect(memoryProblem(1024, 256)).toBeNull();
    expect(memoryProblem(272, 256)).toBeNull();
    expect(memoryProblem(260, 256)).toBe('메모리는 16 MiB 단위로 입력해 주세요.');
    expect(memoryProblem(240, 256)).toBe('메모리는 256~1024 MiB 사이로 입력해 주세요.');
    expect(memoryProblem(1040, 256)).toBe('메모리는 256~1024 MiB 사이로 입력해 주세요.');
    expect(memoryProblem(Number.NaN, 256)).toBe('메모리는 MiB 단위 정수로 입력해 주세요.');
    expect(memoryProblem(256.5, 256)).toBe('메모리는 MiB 단위 정수로 입력해 주세요.');
  });

  it('템플릿 최소값을 모르면 기본 하한', () => {
    expect(memoryMinMib(512)).toBe(512);
    expect(memoryMinMib(undefined)).toBe(DEFAULT_MEMORY_MIN_MIB);
    expect(memoryMinMib(null)).toBe(DEFAULT_MEMORY_MIN_MIB);
  });

  it('vCPU 는 1~4 정수', () => {
    expect(vcpusProblem(1)).toBeNull();
    expect(vcpusProblem(4)).toBeNull();
    for (const bad of [0, 5, 1.5, Number.NaN]) {
      expect(vcpusProblem(bad)).toBe('vCPU는 1~4개 사이 정수로 입력해 주세요.');
    }
  });
});
