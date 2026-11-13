import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { ToastProvider } from '@xenova/ui';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError } from '../api/client';
import { DemoPage, failureText } from './DemoPage';

const appExit = vi.hoisted(() => ({
  mutate: vi.fn(),
  isPending: false,
  isError: false,
  isSuccess: false,
  error: null,
}));
const domainKill = vi.hoisted(() => ({
  mutate: vi.fn(),
  isPending: false,
  isError: false,
  isSuccess: false,
  error: null,
}));
const vmState = vi.hoisted(() => ({ state: 'running' as string }));
const driveState = vi.hoisted(() => ({
  mode: 'AUTO' as string,
  resume: null as null | { remaining_ms: number },
}));
const resumeApi = vi.hoisted(() => ({
  requestResume: vi.fn(async () => undefined),
  cancelResume: vi.fn(async () => undefined),
}));

vi.mock('../api/drive', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../api/drive')>()),
  requestResume: resumeApi.requestResume,
  cancelResume: resumeApi.cancelResume,
}));
// 카드 내부(메트릭·heartbeat 조회)는 VmOverviewCard.test 가 본다 — 여기선 어느 VM 카드가 놓이는지만
vi.mock('./DashboardPage', () => ({
  VmOverviewCard: ({ vm }: { vm: { name: string } }) => <article aria-label={`VM 카드 ${vm.name}`} />,
}));

vi.mock('../api/queries', () => ({
  LIVE_POLL_MS: 2000,
  useVms: () => ({
    isLoading: false,
    data: {
      items: [
        {
          vm_id: 'vm-a',
          name: 'Zephyr 주행 A',
          role: 'primary_drive',
          state: vmState.state,
          guest_kind: 'zephyr',
        },
        {
          vm_id: 'vm-b',
          name: 'Zephyr 주행 B',
          role: 'backup_drive',
          state: 'running',
          guest_kind: 'zephyr',
        },
      ],
    },
  }),
  useStartAppExit: () => appExit,
  useStartDomainKill: () => domainKill,
  useCommandStatus: () => ({ data: undefined }),
  useEvents: () => ({
    data: {
      items: [
        {
          event_id: 'e1',
          type: 'drive.mode.changed',
          severity: 'WARNING',
          vm_id: null,
          occurred_at: '2026-11-13T05:20:25Z',
          payload: { from: 'AUTO', to: 'MANUAL', reason: 'command_timeout' },
        },
        {
          event_id: 'e2',
          type: 'vm.state.changed',
          severity: 'INFO',
          vm_id: 'vm-b',
          occurred_at: '2026-11-13T05:20:24Z',
          payload: { from: 'running', to: 'stopped' },
        },
      ],
    },
  }),
}));
vi.mock('../layout/DriveContext', () => ({
  useDrive: () => ({
    drive: {
      control: { mode: driveState.mode, active_vm_id: 'vm-a' },
      resume: driveState.resume,
      apps: { autonomous: { command_fresh: true, command_hz: 50, heartbeat_ago_ms: 400 } },
    },
    socket: 'open',
  }),
}));

function show() {
  render(
    <ToastProvider>
      <MemoryRouter>
        <DemoPage />
      </MemoryRouter>
    </ToastProvider>,
  );
}

describe('시뮬레이션 제어 — VM1 장애 주입만 남긴다', () => {
  beforeEach(() => {
    appExit.mutate.mockClear();
    domainKill.mutate.mockClear();
    vmState.state = 'running';
    driveState.mode = 'AUTO';
    driveState.resume = null;
    resumeApi.requestResume.mockClear();
    resumeApi.cancelResume.mockClear();
    // jsdom 에는 <dialog> 메서드가 없다
    HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
      this.open = true;
    };
    HTMLDialogElement.prototype.close ??= function (this: HTMLDialogElement) {
      this.open = false;
    };
  });

  it('부하 테스트 탭은 남고, 격리 시연·트랙 조작·수동주행 입력은 없다', () => {
    show();
    expect(screen.getByRole('link', { name: '부하 테스트' })).toBeInTheDocument();
    expect(screen.queryByText('격리 시연')).toBeNull();
    expect(screen.queryByText('수동주행 입력')).toBeNull();
    expect(screen.queryByText(/트랙 조작/)).toBeNull();
    expect(screen.queryByText(/강제 종료 API\(-135\)/)).toBeNull();
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual([
      '자율주행 앱 종료',
      'VM1 강제 종료',
      '자율주행 재개',
    ]);
  });

  it('VM1 = 주 구동 VM 의 상태·자율 명령·생존 신호를 보인다', () => {
    show();
    expect(screen.getByText('VM1 · Zephyr 주행 A')).toBeInTheDocument();
    expect(screen.getByText('50 Hz')).toBeInTheDocument();
    expect(screen.getByText('0.4초 전')).toBeInTheDocument();
  });

  it('[자율주행 앱 종료] 는 확인 뒤 app_id=autonomous 로 한 번만 보낸다', () => {
    show();
    fireEvent.click(screen.getByRole('button', { name: '자율주행 앱 종료' }));
    expect(appExit.mutate).not.toHaveBeenCalled();
    fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: '자율주행 앱 종료' }));
    expect(appExit.mutate).toHaveBeenCalledTimes(1);
    expect(appExit.mutate.mock.calls[0]![0]).toEqual({ app_id: 'autonomous' });
    expect(domainKill.mutate).not.toHaveBeenCalled();
  });

  it('[VM1 강제 종료] 는 확인 뒤 domain-kill 을 보낸다', () => {
    show();
    fireEvent.click(screen.getByRole('button', { name: 'VM1 강제 종료' }));
    fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'VM1 강제 종료' }));
    expect(domainKill.mutate).toHaveBeenCalledTimes(1);
    expect(appExit.mutate).not.toHaveBeenCalled();
  });

  it('VM1 이 실행 중이 아니면 두 버튼 모두 비활성', () => {
    vmState.state = 'stopped';
    show();
    expect(screen.getByRole('button', { name: '자율주행 앱 종료' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'VM1 강제 종료' })).toBeDisabled();
  });

  it('백엔드에 API 가 없으면(404) 그렇게 알리고, VM 없음 404 는 원래 문구', () => {
    expect(failureText(new ApiError(404, { code: 'NOT_FOUND', message: 'No static resource' }))).toBe(
      '백엔드에 이 장애 주입 API가 아직 없습니다.',
    );
    expect(failureText(new ApiError(404, { code: 'VM_NOT_FOUND', message: 'VM을 찾을 수 없습니다.' }))).toBe(
      'VM을 찾을 수 없습니다.',
    );
  });
});

describe('시뮬레이션 제어 — 누른 결과를 같은 화면에서', () => {
  beforeEach(() => {
    vmState.state = 'running';
    driveState.mode = 'AUTO';
    driveState.resume = null;
    resumeApi.requestResume.mockClear();
    resumeApi.cancelResume.mockClear();
  });

  it('VM1·VM2 카드(대시보드와 같은 카드)와 VM1·게이트웨이 최근 이벤트를 보인다', () => {
    show();
    expect(screen.getByRole('article', { name: 'VM 카드 Zephyr 주행 A' })).toBeInTheDocument();
    expect(screen.getByRole('article', { name: 'VM 카드 Zephyr 주행 B' })).toBeInTheDocument();
    const events = screen.getByRole('list', { name: 'VM1 최근 이벤트' });
    expect(within(events).getAllByRole('listitem')).toHaveLength(1); // VM2 이벤트는 빼고 게이트웨이 모드 전환만
  });

  it('[자율주행 재개] 는 재개 가능(AUTO_READY)일 때만 켜지고 누르면 재개를 요청한다', () => {
    show();
    expect(screen.getByRole('button', { name: '자율주행 재개' })).toBeDisabled();
    cleanup();
    driveState.mode = 'AUTO_READY';
    show();
    fireEvent.click(screen.getByRole('button', { name: '자율주행 재개' }));
    expect(resumeApi.requestResume).toHaveBeenCalledTimes(1);
  });

  it('3·2·1 중에는 [취소] 로 수동주행을 유지한다', () => {
    driveState.mode = 'AUTO_READY';
    driveState.resume = { remaining_ms: 2100 };
    show();
    expect(screen.getByRole('button', { name: '3초 뒤 자율주행' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: '취소 — 수동주행 유지' }));
    expect(resumeApi.cancelResume).toHaveBeenCalledTimes(1);
  });
});
