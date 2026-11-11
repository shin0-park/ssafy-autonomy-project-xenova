"""cutoff alarm 을 '지금'에 바짝 붙인 기한으로 되풀이해 걸어 본다.

CLOCK_INSTALL 의 cutoff 를 장치가 그 프레임을 처리하는 순간의 앞뒤 1 ms 안에 오게 잡는다. 답은 둘 가운데 하나여야 한다.

  - INSTALLED: 그때 device_now 는 cutoff 전이고, 기한 뒤 재전송에는 REJECTED CLOCK_EXPIRED 가 온다
  - REJECTED CLOCK_EXPIRED: 그때 device_now 는 이미 cutoff 를 지났다

DEVICE_FAULT 가 나오면 기한에 alarm 이 울리지 않은 것이다. 다섯 번에 세 번은 기한 두 개를 함께 건다.
먼 기한을 먼저 걸거나, 차례로 걸거나, 수십 us 차이로 걸어서, 앞 기한이 끝난 뒤에도 뒤 기한이 살아 있다가
제때 만료되는지 본다.

  실보드:            python cutoff_stress.py --port COM8 [--trials 1000]
  호스트 시뮬레이터: python cutoff_stress.py --sim <빌드 폴더>/sim_link
"""
import argparse
import collections
import random
import statistics
import sys
import time
from uuid import uuid4

from fb3 import (ACK3, CLOCK3, CLOCK_ACK, CLOCK_ACK3, CLOCK_INSTALL, CLOCK_PROBE, CLOCK_REPLY, HELLO, HELLO3,
                 HELLO_ACK, INSTALL3, PROBE3, Peer, add_device_arguments, now_us, open_device, packet, reason_name)
from link_bench import lease_terms

INSTALLED, REJECTED, CLOCK_EXPIRED, TIMESTAMP_ORDER = 1, 3, 7, 17
NEAR_US = (-700, 1100)  # 처리 순간에 붙이는 기한을 그 순간 기준으로 어디에 둘지
SETTLE_US = 3000        # 기한이 지났다고 볼 여유. 펌웨어가 alarm 을 놓쳤다고 보는 1 ms 보다 길다
ONE, FAR_FIRST, IN_TURN, TWINS = '기한 하나', '먼 기한 먼저', '차례로', '수십 us 차이로'
KINDS = (ONE, ONE, FAR_FIRST, IN_TURN, TWINS)
Lease = collections.namedtuple('Lease', 'sequence wire cutoff ack')


class Failed(Exception):
    """장치의 답이 기대와 다르다."""


class Link:
    """session 을 맺고 CLOCK_INSTALL 을 보내며, 지금 보낸 프레임을 장치가 처리할 장치 시각을 어림한다."""

    def __init__(self, peer):
        self.peer = peer
        self.lost = collections.Counter()  # 답이 오지 않았거나 깨져 온 횟수 (보낸 프레임 종류별)
        self.probe_sequence = 0
        self.clock_sequence = 0
        self.offset = None  # 첫 probe 의 p1 - d2. PC 시각에서 빼면 장치 시각 언저리가 된다
        self.lags = collections.deque(maxlen=15)  # ACK 의 device_now 가 그 어림보다 얼마나 뒤였는지
        self.pi, self.epoch = uuid4().bytes, uuid4().bytes
        self.device, config = self._hello(uuid4().bytes, bytes(32))
        self._hello(self.pi, config)

    def _hello(self, pi, config):
        for _ in range(3):
            self.peer.send(HELLO, HELLO3.pack(3, pi, config))
            frame = self.peer.receive()
            if frame is not None and frame[0] == HELLO_ACK and len(frame[1]) == ACK3.size:
                fields = ACK3.unpack(frame[1])
                if fields[1] == pi:
                    return fields[2], fields[4]
            self.lost['HELLO'] += 1
        sys.exit('장치가 HELLO 에 HELLO_ACK 로 답하지 않는다')

    def _reply(self, kind, layout, at, sequence, sent_as):
        """보낸 것과 순번이 같은 응답의 (필드들, 받은 시각). 0.5초 안에 오지 않으면 None"""
        deadline = time.monotonic() + 0.5
        while True:
            frame = self.peer.receive(deadline - time.monotonic())
            if frame is None:
                self.lost[sent_as] += 1
                return None
            if frame[0] == kind and len(frame[1]) == layout.size:
                fields = layout.unpack(frame[1])
                if fields[at] == sequence:
                    return fields, frame[2]

    def probe(self):
        """(p1, p4, d2, d3). 답을 받지 못하면 None"""
        self.probe_sequence += 1
        p1 = now_us()
        self.peer.send(CLOCK_PROBE, PROBE3.pack(self.pi, self.device, self.probe_sequence, p1))
        reply = self._reply(CLOCK_REPLY, CLOCK3, 2, self.probe_sequence, 'CLOCK_PROBE')
        if reply is None:
            return None
        fields, p4 = reply
        if self.offset is None:
            self.offset = p1 - fields[4]
        return p1, p4, fields[4], fields[6]

    def ask(self, lease):
        """CLOCK_INSTALL 을 보내고 CLOCK_ACK 필드 9개를 받는다. 답을 받지 못하면 None"""
        sent = now_us()
        self.peer.send_wire(lease.wire)
        reply = self._reply(CLOCK_ACK, CLOCK_ACK3, 3, lease.sequence, 'CLOCK_INSTALL')
        if reply is None:
            return None
        ack = reply[0]
        if ack != lease.ack:  # 살아 있는 lease 의 재전송에는 처음 적어 둔 device_now 가 온다
            self.lags.append(ack[7] - (sent - self.offset))
        return ack

    def after(self, margin_us):
        """지금 보내는 프레임을 장치가 처리할 때부터 margin_us 뒤의 장치 시각 (어림)"""
        return int(now_us() - self.offset + (statistics.median(self.lags) if self.lags else 0) + margin_us)

    def install(self, measured, cutoff):
        self.clock_sequence += 1
        terms = lease_terms(*measured, 500000)._replace(cutoff=cutoff)
        wire = packet(CLOCK_INSTALL, INSTALL3.pack(self.pi, self.device, self.epoch, self.clock_sequence,
                                                   self.probe_sequence, *terms))
        lease = Lease(self.clock_sequence, wire, cutoff, None)
        return lease._replace(ack=self.ask(lease))

    def settle(self, lease):
        """기한이 지난 뒤 다시 보내 마지막 답을 받는다. 아직 기한 전이라 같은 INSTALLED 가 오면 더 기다린다."""
        for _ in range(8):
            time.sleep(max(0, lease.cutoff + SETTLE_US - self.after(0)) / 1e6)
            ack = self.ask(lease)
            if ack is not None and not (ack[5] == INSTALLED and ack[7] < lease.cutoff):
                return ack
        return None


def describe(ack):
    return '답 없음' if ack is None else f'status {ack[5]}, reason {reason_name(ack[6])}'


def run(link, trials):
    """(결과별 횟수, INSTALLED 때 남은 시간들, 그 자리 만료 때 지난 시간들, 문제 목록)"""
    count = collections.Counter()
    margins, overdue = [], []

    def at_the_edge(lease, d3):
        """처리 순간에 붙인 기한의 답을 센다. 기한 뒤에 만료를 확인할 것이면 True"""
        ack = lease.ack
        if ack is None:
            return True  # 답을 못 받았어도 기한 뒤 재전송에는 CLOCK_EXPIRED 가 와야 한다
        if ack[5:7] == (INSTALLED, 0):
            if ack[7] >= lease.cutoff:
                raise Failed(f'INSTALLED 인데 device_now 가 cutoff 를 {ack[7] - lease.cutoff} us 지남')
            count['INSTALLED'] += 1
            margins.append(lease.cutoff - ack[7])
            return True
        if ack[5:7] == (REJECTED, CLOCK_EXPIRED):
            if ack[7] < lease.cutoff:
                raise Failed(f'cutoff 까지 {lease.cutoff - ack[7]} us 남았는데 CLOCK_EXPIRED')
            count['그 자리에서 CLOCK_EXPIRED'] += 1
            overdue.append(ack[7] - lease.cutoff)
            return True
        if ack[5:7] == (REJECTED, TIMESTAMP_ORDER) and lease.cutoff <= d3:
            return False  # probe 응답보다 앞선 기한. 주고받는 시간이 거의 없는 시뮬레이터에서만 나온다
        raise Failed(describe(ack))

    def installed(lease):
        """여유를 두고 건 기한이 설치됐는가. 답을 못 받았거나 PC 가 늦어 이미 지난 기한이었으면 False"""
        ack = lease.ack
        if ack is not None and ack[5:7] == (INSTALLED, 0):
            return True
        if ack is None or (ack[5:7] == (REJECTED, CLOCK_EXPIRED) and ack[7] >= lease.cutoff):
            return False
        raise Failed(f'여유 있는 기한 설치에 {describe(ack)}')

    def expect_alive(lease):
        """기한까지 여유가 있을 때만 본다. 살아 있으면 처음과 같은 CLOCK_ACK 가 온다"""
        if link.after(0) > lease.cutoff - 2 * SETTLE_US:
            return
        ack = link.ask(lease)
        if ack is not None and ack != lease.ack and ack[7] < lease.cutoff:
            raise Failed(f'cutoff 까지 {lease.cutoff - ack[7]} us 남았는데 {describe(ack)}')

    def expect_expired(lease):
        ack = link.settle(lease)
        if ack is None or ack[5:7] != (REJECTED, CLOCK_EXPIRED):
            raise Failed(f'기한 뒤 재전송에 {describe(ack)}')

    # 장치까지 걸리는 시간을 먼저 잰다. 넉넉한 기한으로 설치해 두고 alarm 으로 끝나게 둔다
    for _ in range(20):
        if len(link.lags) >= 5:
            break
        measured = link.probe()
        if measured is not None:
            link.install(measured, link.after(300000))
    else:
        return count, margins, overdue, ['준비 단계에서 CLOCK_INSTALL 에 답을 받지 못함']
    time.sleep(0.4)

    for trial in range(trials):
        measured = link.probe()
        if measured is None:
            continue
        kind = KINDS[trial % len(KINDS)]
        try:
            second = None
            if kind in (ONE, FAR_FIRST):
                if kind == FAR_FIRST:
                    second = link.install(measured, link.after(150000))
                first = link.install(measured, link.after(random.uniform(*NEAR_US)))
                watch_first = at_the_edge(first, measured[3])
            else:
                first = link.install(measured, link.after(45000))
                second = link.install(measured, link.after(90000) if kind == IN_TURN
                                      else first.cutoff + random.randrange(80))
                watch_first = installed(first)
            if watch_first:
                expect_expired(first)
            if second is not None and installed(second):
                expect_alive(second)
                expect_expired(second)
                count[kind] += 1
        except Failed as failure:
            return count, margins, overdue, [f'{trial}번째 ({kind}): {failure}']
    return count, margins, overdue, []


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_device_arguments(parser)
    parser.add_argument('--trials', type=int, default=1000)
    parser.add_argument('--seed', type=int, default=441)
    args = parser.parse_args()
    sys.stdout.reconfigure(errors='backslashreplace')
    random.seed(args.seed)
    device = open_device(args)
    peer = Peer(device)
    try:
        link = Link(peer)
        count, margins, overdue, problems = run(link, args.trials)
    finally:
        device.close()

    print(f"처리 순간에 붙인 기한: INSTALLED {count['INSTALLED']}, 그 자리에서 CLOCK_EXPIRED {count['그 자리에서 CLOCK_EXPIRED']}")
    for name, values in (('INSTALLED 때 cutoff 까지 남은 시간', margins), ('그 자리 만료 때 cutoff 를 지난 시간', overdue)):
        if values:
            near = ', '.join(f'{limit} us 미만 {sum(value < limit for value in values)}' for limit in (20, 50, 200))
            print(f'  {name}: 최소 {min(values)} us, {near}')
    print('기한 둘을 함께 건 시험: ' + ', '.join(f'{kind} {count[kind]}' for kind in (FAR_FIRST, IN_TURN, TWINS)))
    lost = ', '.join(f'{name} {times}' for name, times in link.lost.items()) or '없음'
    print(f'답을 받지 못한 프레임: {lost}. 깨진 프레임 {peer.invalid}개')
    for text in problems:
        print('FAIL  ' + text)
    print('cutoff_stress: ' + ('실패' if problems else '통과'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
