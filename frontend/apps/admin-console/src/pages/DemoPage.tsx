import { Button, Card, Modal, StatusBadge, useToast } from '@xenova/ui';
import { useState } from 'react';
import { Link } from 'react-router';
import { ApiError } from '../api/client';
import { cancelResume, requestResume } from '../api/drive';
import {
  LIVE_POLL_MS,
  useCommandStatus,
  useEvents,
  useStartAppExit,
  useStartDomainKill,
  useVms,
} from '../api/queries';
import type { Vm } from '../api/types';
import { clock, describe } from '../domain/events';
import { MODE_HEALTH, MODE_LABEL, ROLES, vmOf } from '../domain/roles';
import { STATE_LABEL } from '../format';
import { useDrive } from '../layout/DriveContext';
import { useNow } from '../useNow';
import { VmOverviewCard } from './DashboardPage';
import styles from './pages.module.css';

/**
 * 시뮬레이션 제어 — VM1(주 구동 VM) 장애 주입 두 가지만 둔다 (2026-11-13 정리: 격리 시연 카드·트랙 조작·수동주행 입력·재개 제거).
 * - 자율주행 앱 종료: POST /vms/{id}/faults/app-exit — VM 은 그대로, 앱만 명령·생존 신호를 멈춘다
 *   → 게이트웨이가 수동주행으로 넘기고(MANUAL), 생존 신호 15초 무수신이면 복구 서비스가 VM 을 다시 띄운다.
 * - VM1 강제 종료: POST /vms/{id}/faults/domain-kill — 도메인을 즉시 없앤다(의도는 running 그대로)
 *   → 복구 서비스가 DOMAIN_ABSENT(60초 유예) 뒤 다시 띄운다. 정지(stop)와 달리 운영자가 끈 것으로 남지 않는다.
 * 두 API 는 계약안 단계 — 백엔드에 없으면 그 사실을 그대로 알린다.
 */
export function DemoPage() {
  return (
    <div className={styles.page}>
      <section className={styles.pageHead}>
        <div>
          <div className={styles.eyebrow}>시뮬레이션 제어</div>
          <h1>장애 주입</h1>
        </div>
      </section>
      <nav className={styles.simulatorTabs} aria-label="Simulator 하위 메뉴">
        <Link to="/simulator" aria-current="page">
          시뮬레이션 제어
        </Link>
        <Link to="/simulator/stress">부하 테스트</Link>
      </nav>
      <FaultCard />
      <Observation />
    </div>
  );
}

type Fault = 'app' | 'vm';

const FAULT: Record<Fault, { button: string; title: string; effect: string }> = {
  app: {
    button: '자율주행 앱 종료',
    title: 'VM1 자율주행 앱 종료',
    effect:
      'VM 은 켜진 채 자율주행 앱만 멈춘다. 명령이 끊겨 수동주행으로 넘어가고, 생존 신호가 15초 끊기면 복구 서비스가 VM 을 다시 띄운다.',
  },
  vm: {
    button: 'VM1 강제 종료',
    title: 'VM1 강제 종료',
    effect:
      '전원을 뽑듯 VM 을 즉시 없앤다. 명령이 끊겨 수동주행으로 넘어가고, 약 60초 뒤 복구 서비스가 VM 을 다시 띄운다.',
  },
};

/** 404·405 는 백엔드에 아직 이 API 가 없다는 뜻 — 일반 실패와 구분해 알린다 */
export function failureText(error: unknown): string {
  if (
    error instanceof ApiError &&
    (error.status === 404 || error.status === 405) &&
    error.code !== 'VM_NOT_FOUND'
  )
    return '백엔드에 이 장애 주입 API가 아직 없습니다.';
  return error instanceof Error ? error.message : '요청이 실패했습니다.';
}

function FaultCard() {
  const vms = useVms();
  const { drive } = useDrive();
  const [confirm, setConfirm] = useState<Fault | null>(null);
  const vm = vmOf('autonomous', vms.data?.items, drive);
  const app = drive?.apps.autonomous;
  const mode = drive?.control?.mode ?? null;
  const running = vm?.state === 'running';
  return (
    <Card title={vm ? `VM1 · ${vm.name}` : 'VM1'}>
      <div className={styles.appCard} style={{ borderTop: `3px solid ${ROLES.autonomous.color}` }}>
        {!vm ? (
          <p className={styles.dim}>
            {vms.isLoading
              ? 'VM 목록을 불러오는 중…'
              : '주 구동 역할의 VM 을 찾지 못했습니다. VM 역할을 확인하세요.'}
          </p>
        ) : (
          <div className={styles.rows}>
            <div>
              <span>VM 상태</span>
              <span>{STATE_LABEL[vm.state] ?? vm.state}</span>
            </div>
            <div>
              <span>자율주행 명령</span>
              <span className={styles.mono}>{app?.command_fresh ? `${app.command_hz} Hz` : '없음'}</span>
            </div>
            <div>
              <span>자율주행 앱 생존 신호</span>
              <span className={styles.mono}>
                {app?.heartbeat_ago_ms != null ? `${(app.heartbeat_ago_ms / 1000).toFixed(1)}초 전` : '없음'}
              </span>
            </div>
            <div>
              <span>주행 모드</span>
              <span>
                {mode ? (
                  <StatusBadge health={MODE_HEALTH[mode]} label={MODE_LABEL[mode]} size="sm" />
                ) : (
                  '미확인'
                )}
              </span>
            </div>
          </div>
        )}
        <div className={styles.row}>
          {(['app', 'vm'] as const).map((fault) => (
            <Button
              key={fault}
              variant="danger"
              style={{ flex: 1 }}
              disabled={!running}
              title={vm && !running ? 'VM1 이 실행 중일 때만 쓸 수 있습니다' : undefined}
              onClick={() => setConfirm(fault)}
            >
              {FAULT[fault].button}
            </Button>
          ))}
        </div>
        {vm && <AppExitAction vm={vm} open={confirm === 'app'} onClose={() => setConfirm(null)} />}
        {vm && <DomainKillAction vm={vm} open={confirm === 'vm'} onClose={() => setConfirm(null)} />}
        <Resume />
      </div>
    </Card>
  );
}

/**
 * 장애 뒤 복구되면 게이트웨이는 재개 가능(AUTO_READY)에서 멈춘다 — 자율주행으로 스스로 돌아가지 않는다(계약 v1.7).
 * 콘솔에서 돌리는 곳은 여기 하나다 (대시보드 배너가 이 화면을 가리킨다). 3·2·1 중에는 취소할 수 있다.
 */
function Resume() {
  const { drive } = useDrive();
  const toast = useToast();
  const [sending, setSending] = useState(false);
  const ready = drive?.control?.mode === 'AUTO_READY';
  const counting = drive?.resume ?? null;
  const send = async (job: () => Promise<void>) => {
    setSending(true);
    try {
      await job();
    } catch (error) {
      toast.show(error instanceof Error ? error.message : '요청을 처리하지 못했습니다.', 'fault', 5000);
    } finally {
      setSending(false);
    }
  };
  return (
    <div className={styles.row}>
      <Button
        style={{ flex: 1 }}
        disabled={!ready || !!counting || sending}
        onClick={() => void send(requestResume)}
      >
        {counting ? `${Math.max(1, Math.ceil(counting.remaining_ms / 1000))}초 뒤 자율주행` : '자율주행 재개'}
      </Button>
      {counting && (
        <Button
          variant="danger"
          style={{ flex: 1 }}
          disabled={sending}
          onClick={() => void send(cancelResume)}
        >
          취소 — 수동주행 유지
        </Button>
      )}
    </div>
  );
}

/**
 * 누른 결과를 같은 화면에서 본다: VM1(주 구동)·VM2(백업) 카드는 대시보드 Overview 와 같은 카드라
 * VM1 이 꺼지면 CPU·메모리가 "VM 꺼짐 · 측정 없음" 으로 바뀌고 VM2 가 제어를 넘겨받는 것이 나란히 보인다.
 * 아래 줄은 VM1 과 게이트웨이(모드 전환) 이벤트만 — VM2·인터랙션 VM 은 섞지 않는다.
 */
function Observation() {
  const { drive, socket } = useDrive();
  const vms = useVms(LIVE_POLL_MS, { keepLastData: true });
  const events = useEvents({ limit: 30 });
  const now = useNow();
  const items = vms.data?.items;
  const vm1 = vmOf('autonomous', items, drive);
  const vm2 = vmOf('manual', items, drive);
  const nameOf = (vmId: string | null) => items?.find((vm) => vm.vm_id === vmId)?.name ?? '';
  const recent = (events.data?.items ?? [])
    .filter((event) => event.vm_id === null || (vm1 && event.vm_id === vm1.vm_id))
    .slice(0, 6);
  return (
    <Card title="관측 — VM1 · VM2">
      <div className={styles.cols2}>
        {[vm1, vm2].map((vm) =>
          vm ? (
            <VmOverviewCard
              key={vm.vm_id}
              vm={vm}
              drive={drive}
              socket={socket}
              now={now}
              vmStatusError={vms.isError}
              latestEvent={undefined}
            />
          ) : null,
        )}
      </div>
      <div className={styles.rows} role="list" aria-label="VM1 최근 이벤트">
        {recent.map((event) => (
          <div key={event.event_id} role="listitem">
            <span className={styles.mono}>{clock(event.occurred_at)}</span>
            <span>{describe(event, nameOf).title}</span>
          </div>
        ))}
      </div>
      {recent.length === 0 && <p className={styles.dim}>VM1·게이트웨이 이벤트가 아직 없습니다.</p>}
    </Card>
  );
}

function ConfirmModal({
  fault,
  vm,
  open,
  onClose,
  onConfirm,
}: {
  fault: Fault;
  vm: Vm;
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
}) {
  return (
    <Modal
      open={open}
      title={FAULT[fault].title}
      onClose={onClose}
      footer={
        <>
          <Button variant="secondary" onClick={onClose}>
            취소
          </Button>
          <Button
            variant="danger"
            onClick={() => {
              onConfirm();
              onClose();
            }}
          >
            {FAULT[fault].button}
          </Button>
        </>
      }
    >
      <p>
        <b>{vm.name}</b> — {FAULT[fault].effect}
      </p>
    </Modal>
  );
}

function AppExitAction({ vm, open, onClose }: { vm: Vm; open: boolean; onClose: () => void }) {
  const start = useStartAppExit(vm.vm_id);
  const [commandId, setCommandId] = useState<string | null>(null);
  const status = useCommandStatus(vm.vm_id, commandId);
  const result = status.data;
  let text: string | null = null;
  let fault = false;
  if (start.isPending) text = '자율주행 앱 종료 명령을 보내는 중…';
  else if (start.isError) {
    text = `자율주행 앱 종료 실패 — ${failureText(start.error)}`;
    fault = true;
  } else if (result?.status === 'REJECTED' || result?.status === 'FAILED') {
    // 거부를 성공처럼 보이지 않게: 사유만 보인다 (DEMO_DISABLED 등)
    text = `VM 이 명령을 거부했습니다 — ${result.message ?? result.status}`;
    fault = true;
  } else if (result) text = `자율주행 앱 종료 명령 ${result.status} — 위 명령·생존 신호가 끊기는지 보세요.`;
  else if (commandId) text = '명령을 보냈습니다. VM 의 응답을 기다리는 중…';
  return (
    <>
      <ConfirmModal
        fault="app"
        vm={vm}
        open={open}
        onClose={onClose}
        onConfirm={() => {
          if (start.isPending) return;
          setCommandId(null);
          start.mutate(
            { app_id: 'autonomous' },
            { onSuccess: (command) => setCommandId(command.command_id) },
          );
        }}
      />
      {text && (
        <p className={styles.dim} data-tone={fault ? 'fault' : 'ok'} role="status">
          {text}
        </p>
      )}
    </>
  );
}

function DomainKillAction({ vm, open, onClose }: { vm: Vm; open: boolean; onClose: () => void }) {
  const kill = useStartDomainKill(vm.vm_id);
  let text: string | null = null;
  if (kill.isPending) text = 'VM1 강제 종료 요청을 보내는 중…';
  else if (kill.isError) text = `VM1 강제 종료 실패 — ${failureText(kill.error)}`;
  else if (kill.isSuccess)
    text = 'VM1 을 강제 종료했습니다. 복구 서비스가 약 60초 뒤 다시 띄웁니다 — 위 VM 상태를 보세요.';
  return (
    <>
      <ConfirmModal
        fault="vm"
        vm={vm}
        open={open}
        onClose={onClose}
        onConfirm={() => {
          if (!kill.isPending) kill.mutate();
        }}
      />
      {text && (
        <p className={styles.dim} data-tone={kill.isError ? 'fault' : 'ok'} role="status">
          {text}
        </p>
      )}
    </>
  );
}
