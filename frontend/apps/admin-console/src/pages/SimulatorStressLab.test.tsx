import { act, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { CommandStatusResponse, Vm } from '../api/types';
import { SimulatorStressLab } from './SimulatorStressLab';

const linux = (id: string, name: string): Vm => ({
  vm_id: id,
  name,
  guest_kind: 'linux',
  state: 'running',
  agent_status: 'ONLINE',
  ipv4: null,
  template_id: 'debian',
  template_version: '13',
  vcpus: 2,
  memory_mib: 1024,
});
const zephyr: Vm = { ...linux('vm-z', 'autonomous'), guest_kind: 'zephyr', agent_status: undefined };

const state = vi.hoisted(() => ({
  vms: [] as Vm[],
  /** 명령 상태 조회 기록 [vmId, commandId] */
  queried: [] as [string, string | null][],
  status: undefined as Partial<CommandStatusResponse> | undefined,
  stress: vi.fn(),
  delay: vi.fn(),
  exit: vi.fn(),
}));

vi.mock('../api/queries', () => {
  const mutation = (fn: () => unknown) => ({ mutateAsync: fn, isPending: false });
  return {
    useVms: () => ({ data: { items: state.vms } }),
    useMetrics: () => ({ data: { items: [] } }),
    useProcesses: () => ({ data: undefined }),
    useThreads: () => ({ data: undefined }),
    useStartStress: () => mutation(state.stress),
    useStartAutoDelay: () => mutation(state.delay),
    useStartAgentExit: () => mutation(state.exit),
    useCommandStatus: (vmId: string, commandId: string | null) => {
      state.queried.push([vmId, commandId]);
      return { data: commandId ? state.status : undefined, isError: false, error: null };
    },
  };
});
vi.mock('@xenova/ui', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@xenova/ui')>()),
  useToast: () => ({ show: vi.fn() }),
}));

const renderLab = () =>
  render(
    <MemoryRouter>
      <SimulatorStressLab />
    </MemoryRouter>,
  );

beforeEach(() => {
  state.vms = [linux('vm-a', 'interaction'), linux('vm-b', 'manual-linux'), zephyr];
  state.queried = [];
  state.status = { status: 'ACCEPTED', error: null };
  state.stress.mockReset();
  state.delay.mockReset();
  state.exit.mockReset();
});

/** 응답을 붙잡아 두었다가 resolve 로 보낸다 */
function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((r) => (resolve = r));
  return { promise, resolve };
}

describe('부하 실험실 명령 조회 (S15P31E110-468)', () => {
  it('명령 응답 전에 VM 을 바꾸면, 응답 뒤에도 이전 VM 의 명령 ID 로 새 VM 을 조회하지 않는다', async () => {
    const reply = deferred<{ command_id: string }>();
    state.stress.mockReturnValue(reply.promise);
    renderLab();
    await userEvent.click(screen.getByRole('button', { name: 'CPU 부하 시작' }));
    await userEvent.click(screen.getByRole('button', { name: /manual-linux/ }));
    await act(async () => reply.resolve({ command_id: 'cmd-a' }));
    expect(state.queried.filter(([, id]) => id === 'cmd-a')).toEqual([]);

    // 다시 보낸 VM 으로 돌아오면 그 VM 의 명령으로만 조회한다
    await userEvent.click(screen.getByRole('button', { name: /^LINUX\s*interaction|interaction/ }));
    expect(state.queried.filter(([, id]) => id === 'cmd-a').every(([vm]) => vm === 'vm-a')).toBe(true);
  });

  it('선택 VM 이 목록에서 사라져 첫 VM 으로 바뀌어도 이전 명령 ID 를 붙이지 않는다', async () => {
    state.stress.mockResolvedValue({ command_id: 'cmd-b' });
    const view = renderLab();
    await userEvent.click(screen.getByRole('button', { name: /manual-linux/ }));
    await userEvent.click(screen.getByRole('button', { name: 'CPU 부하 시작' }));
    expect(state.queried).toContainEqual(['vm-b', 'cmd-b']);

    state.vms = [linux('vm-a', 'interaction'), zephyr];
    state.queried = [];
    view.rerender(
      <MemoryRouter>
        <SimulatorStressLab />
      </MemoryRouter>,
    );
    expect(state.queried.length).toBeGreaterThan(0);
    expect(state.queried.every(([vm, id]) => id === null || vm === 'vm-b')).toBe(true);
    expect(state.queried).not.toContainEqual(['vm-a', 'cmd-b']);
  });
});
