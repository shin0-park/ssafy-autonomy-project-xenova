import { describe, expect, it } from 'vitest';
import { appliedMessage, normalizePinning, pinningEqual, togglePcpu, toggleVmPcpu } from './vcpuPinning';

describe('vCPU pinning draft', () => {
  it('서버 순서와 무관하게 같은 affinity를 같은 값으로 본다', () => {
    expect(
      pinningEqual(
        [
          { vcpu: 1, pcpus: [3, 0] },
          { vcpu: 0, pcpus: [2] },
        ],
        [
          { vcpu: 0, pcpus: [2] },
          { vcpu: 1, pcpus: [0, 3] },
        ],
      ),
    ).toBe(true);
  });

  it('VM 단위 토글은 모든 vCPU에 같은 pCPU 집합을 적용한다', () => {
    const current = [
      { vcpu: 0, pcpus: [0, 3] },
      { vcpu: 1, pcpus: [0, 3] },
    ];
    expect(toggleVmPcpu(current, 0)).toEqual([
      { vcpu: 0, pcpus: [3] },
      { vcpu: 1, pcpus: [3] },
    ]);
    expect(toggleVmPcpu(current, 2)).toEqual([
      { vcpu: 0, pcpus: [0, 2, 3] },
      { vcpu: 1, pcpus: [0, 2, 3] },
    ]);
  });

  it('셀 토글 시 중복 없이 정렬하고 마지막 pCPU는 해제하지 않는다', () => {
    const current = [{ vcpu: 0, pcpus: [1] }];
    expect(togglePcpu(current, 0, 1)).toEqual(current);
    expect(togglePcpu(togglePcpu(current, 0, 3), 0, 1)).toEqual([{ vcpu: 0, pcpus: [3] }]);
    expect(normalizePinning([{ vcpu: 0, pcpus: [3, 0, 3] }])).toEqual([{ vcpu: 0, pcpus: [0, 3] }]);
  });
});

describe('핀닝 적용 문구 (host_preparation_required)', () => {
  it('false 면 바로 시작, true 면 호스트 준비 뒤 시작, 값이 없으면 사실만', () => {
    expect(appliedMessage(false)).toBe('CPU 배치를 바꿨습니다. 바로 VM을 시작할 수 있습니다.');
    expect(appliedMessage(true)).toBe(
      'CPU 배치를 바꿨습니다. 보드 호스트 준비가 끝난 뒤 VM을 시작할 수 있습니다.',
    );
    expect(appliedMessage(undefined)).toBe('CPU 배치를 바꿨습니다.');
  });
});
