import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it, vi } from 'vitest';
import type { Vm, VmState } from '../api/types';
import { initialVms, VM_IDS } from '../mocks/data';
import {
  mockAppMemorySamples,
  mockKernelHeapSamples,
  mockMemoryPoolSamples,
  mockZephyrCpuSamples,
} from '../mocks/memoryMetrics';
import { mockTelemetryHeartbeat } from '../mocks/telemetryHeartbeat';
import { VmOverviewCard } from './DashboardPage';

// 꺼진 직후에도 메트릭 창 안에는 마지막 표본이 남아 있다 — 그 상태를 그대로 흉내 낸다
vi.mock('../api/queries', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../api/queries')>()),
  useMetrics: (vmId: string) => ({
    data: {
      items: [
        ...mockKernelHeapSamples(vmId),
        ...mockMemoryPoolSamples(vmId),
        ...mockAppMemorySamples(vmId),
        ...mockZephyrCpuSamples(vmId),
      ],
    },
    isPending: false,
    isError: false,
  }),
  useTelemetryHeartbeat: (vmId: string) => ({
    data: vmId ? mockTelemetryHeartbeat(vmId) : undefined,
    isPending: false,
    isError: false,
  }),
}));

function show(state: VmState) {
  const vm: Vm = { ...initialVms().find((item) => item.vm_id === VM_IDS.autonomous)!, state };
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <VmOverviewCard
          vm={vm}
          drive={null}
          socket="open"
          now={Date.now()}
          vmStatusError={false}
          latestEvent={undefined}
        />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('대시보드 VM 카드 — 꺼진 VM 의 CPU·메모리', () => {
  it('실행 중이면 CPU·메모리 값을 보인다', () => {
    show('running');
    expect(screen.queryByText('VM 꺼짐 · 측정 없음')).toBeNull();
  });

  it.each<VmState>(['crashed', 'stopped', 'paused'])(
    '%s 이면 남은 마지막 표본 대신 "VM 꺼짐 · 측정 없음" (강제 종료가 화면에서 보이게)',
    (state) => {
      show(state);
      expect(screen.getAllByText('VM 꺼짐 · 측정 없음')).toHaveLength(2);
      expect(screen.queryByText(/^\d+(\.\d+)?%$/)).toBeNull();
      expect(screen.queryByText('연결됨')).toBeNull();
    },
  );
});
