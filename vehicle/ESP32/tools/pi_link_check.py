"""실제 Pi Gateway 코드(xenova_gateway.feedback3)와 펌웨어의 통신 처리를 맞물려 본다.

  1. 거절 확인: 펌웨어가 알리는 capability 그대로면 Pi 가 HELLO_ACK 를 받아들이지 않는다.
  2. 부분 호환성 시험: 시험용 중계가 HELLO_ACK 의 capability 에 Pi 필수 bit 를 채워 넣으면, Pi 가 CLOCK_PROBE 를
     보내고 펌웨어의 CLOCK_REPLY 로 lease 를 만들어 CLOCK_INSTALL 하고 CLOCK_ACK 를 받아들인다.
     capability 를 고쳐 넣은 시험이므로 실제 펌웨어와 Pi 가 끝까지 연결됐다는 뜻이 아니다.

Pi 쪽은 socket:// 로 이 도구의 중계에 붙고, 중계는 호스트 시뮬레이터나 실보드와 바이트를 주고받는다.
게이트웨이 소스(feedback-3 가 들어 있는 platform/)와 protobuf==6.33.6, paho-mqtt, pyserial 이 필요하다.

  python pi_link_check.py --platform <저장소>/platform --sim <빌드 폴더>/sim_link
  python pi_link_check.py --platform <저장소>/platform --port COM8
"""
import argparse
import os
import socket
import sys
import threading
import time
from uuid import uuid4

from fb3 import (ACK3, CLOCK_ACK, CLOCK_ACK3, CLOCK_INSTALL, CLOCK_PROBE, CLOCK_REPLY, HELLO, HELLO3, HELLO_ACK,
                 REQUIRED_CAPS, Peer, Splitter, add_device_arguments, open_device, packet, unpack)

HANDSHAKE_TIMEOUT_MS = 1000
LEASE_WAIT_S = 5.0
NAMES = {HELLO: 'HELLO', HELLO_ACK: 'HELLO_ACK', CLOCK_PROBE: 'CLOCK_PROBE', CLOCK_REPLY: 'CLOCK_REPLY',
         CLOCK_INSTALL: 'CLOCK_INSTALL', CLOCK_ACK: 'CLOCK_ACK'}


class Relay:
    """Pi 쪽 socket 과 시험 대상 사이를 잇고 오간 프레임을 적어 둔다.

    supplement 가 0 이 아니면 장치가 보낸 HELLO_ACK 의 capability 에 그 bit 를 채워 Pi 로 넘긴다.
    """

    def __init__(self, device, supplement):
        self.device = device
        self.supplement = supplement
        self.from_pi = []      # (종류, payload)
        self.from_device = []  # 장치가 보낸 그대로
        self.broken = 0        # 장치 쪽에서 깨져 와서 Pi 로 넘기지 않은 조각
        self._listener = socket.create_server(('127.0.0.1', 0))
        self.port = self._listener.getsockname()[1]
        self._pi = None
        self._stop = threading.Event()
        self._threads = [threading.Thread(target=self._serve, daemon=True)]
        self._threads[0].start()

    def _serve(self):
        self._pi, _ = self._listener.accept()
        self._pi.settimeout(0.05)
        downlink = threading.Thread(target=self._to_pi, daemon=True)
        self._threads.append(downlink)
        downlink.start()
        frames = Splitter()
        while not self._stop.is_set():
            try:
                data = self._pi.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                return
            if not data:
                return
            self._record(self.from_pi, frames, data)
            self.device.write(data)

    def _to_pi(self):
        frames = Splitter()
        while not self._stop.is_set():
            for wire in frames.feed(self.device.read(0.05)):
                try:
                    kind, payload = unpack(wire)
                except ValueError:
                    self.broken += 1
                    continue
                self.from_device.append((kind, payload))
                if kind == HELLO_ACK and self.supplement and len(payload) == ACK3.size:
                    fields = list(ACK3.unpack(payload))
                    fields[3] |= self.supplement
                    wire = packet(kind, ACK3.pack(*fields))
                try:
                    self._pi.sendall(wire)
                except OSError:
                    return

    @staticmethod
    def _record(log, frames, data):
        for wire in frames.feed(data):
            try:
                log.append(unpack(wire))
            except ValueError:
                pass

    def count(self, log, kind):
        return sum(1 for row in log if row[0] == kind)

    def close(self):
        self._stop.set()
        for thread in self._threads:
            thread.join(timeout=1)
        if self._pi is not None:
            self._pi.close()
        self._listener.close()


def load_gateway(platform):
    for part in ('services/gateway', 'services/vm-agent/mqtt-client', 'apps/drive/world/python'):
        sys.path.insert(0, os.path.join(platform, part))
    try:
        from xenova_gateway.feedback3 import Feedback3Profile, Feedback3SerialSink
        from xenova_gateway.odometry import OdometryConfig, VehicleOdometry
        from xenova_gateway.scene_authority import StationaryPolicy
    except ImportError as exc:
        sys.exit(f'게이트웨이 코드를 불러오지 못했다 ({exc}). --platform 이 feedback-3 가 들어 있는 platform 폴더인지, '
                 'protobuf==6.33.6·paho-mqtt·pyserial 이 깔려 있는지 본다')
    return Feedback3Profile, Feedback3SerialSink, OdometryConfig, VehicleOdometry, StationaryPolicy


def describe_device(device):
    """HELLO 를 한 번 보내 장치가 알리는 digest·capability·encoder_bits 를 읽는다."""
    peer = Peer(device)
    peer.send(HELLO, HELLO3.pack(3, uuid4().bytes, bytes(32)))
    frame = peer.receive(2.0)
    if frame is None or frame[0] != HELLO_ACK or len(frame[1]) != ACK3.size:
        sys.exit(f'장치가 HELLO 에 HELLO_ACK 로 답하지 않는다 (깨진 프레임 {peer.invalid}개)')
    _, _, _, capabilities, config, firmware, encoder_bits = ACK3.unpack(frame[1])
    return capabilities, config.hex(), firmware.hex(), encoder_bits


def make_sink(gateway, relay, config, firmware, encoder_bits):
    Feedback3Profile, Feedback3SerialSink, OdometryConfig, VehicleOdometry, StationaryPolicy = gateway
    # PC 에서 중계를 거치는 시험이라 시각 허용 폭을 넉넉히 둔다. 차량·센서 실측값이 아니다
    odometry = VehicleOdometry(OdometryConfig(
        vehicle='esp32-link-check', calibration='not-measured', metres_per_tick=.001, track_width_m=.2,
        wheelbase_m=.25, maximum_speed_mps=2., maximum_clock_error_us=100000, maximum_sample_age_us=400000,
        sample_period_ms=20, encoder_bits=encoder_bits, position_error_m=.005, heading_error_rad=.01,
        distance_error_ratio=.02, heading_error_per_m=.02), str(uuid4()))
    policy = StationaryPolicy(30000, 100000, 200000, .001, .05, .1, 0., 0.)
    profile = Feedback3Profile(config, firmware, 100, 100, 200000, 1000000, 200000, 100, 100, policy, 10000000,
                               .02, 20000)
    return Feedback3SerialSink(f'socket://127.0.0.1:{relay.port}', timeout_ms=HANDSHAKE_TIMEOUT_MS,
                               odometry=odometry, profile=profile)


def poll_until(sink, seconds, done):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not done():
        sink.poll(time.monotonic())
        time.sleep(0.001)


def transcript(relay):
    kinds = sorted({row[0] for row in relay.from_pi} | {row[0] for row in relay.from_device})
    text = ', '.join(f'{NAMES.get(kind, hex(kind))} Pi→{relay.count(relay.from_pi, kind)} '
                     f'장치→{relay.count(relay.from_device, kind)}' for kind in kinds)
    return text + (f', 깨져 와서 Pi 로 넘기지 않은 장치 조각 {relay.broken}' if relay.broken else '')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_device_arguments(parser)
    parser.add_argument('--platform', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                                           '..', 'platform'),
                        help='feedback-3 가 들어 있는 platform 폴더 (기본: 이 저장소)')
    parser.add_argument('--seconds', type=float, default=0.5,
                        help='부분 호환성 시험에서 첫 lease 를 받은 뒤 더 주고받는 시간 (기본 0.5)')
    args = parser.parse_args()
    sys.stdout.reconfigure(errors='backslashreplace')
    gateway = load_gateway(args.platform)
    failed = 0

    def check(ok, text):
        nonlocal failed
        failed += not ok
        print(('ok    ' if ok else 'FAIL  ') + text)

    device = open_device(args)
    try:
        capabilities, config, firmware, encoder_bits = describe_device(device)
        missing = REQUIRED_CAPS & ~capabilities
        print(f'      장치 capability 0x{capabilities:04x}, Pi 필수 0x{REQUIRED_CAPS:04x} 가운데 없는 것 0x{missing:04x}')

        print('거절 확인: 펌웨어가 알리는 capability 그대로')
        relay = Relay(device, 0)
        sink = make_sink(gateway, relay, config, firmware, encoder_bits)
        try:
            poll_until(sink, HANDSHAKE_TIMEOUT_MS / 1000 + 0.5, lambda: sink.fault is not None)
            check(missing != 0, '펌웨어의 capability 에 Pi 필수 bit 가 모자람')
            check(relay.count(relay.from_device, HELLO_ACK) == 1, '장치가 Pi 의 HELLO 에 HELLO_ACK 로 답함')
            check(not sink.ready and sink.rejected == 1, f'Pi 가 그 HELLO_ACK 를 받아들이지 않음 (ready {sink.ready}, rejected {sink.rejected})')
            check(sink.fault == 'DEVICE_HANDSHAKE_TIMEOUT', f'Pi 가 handshake 실패로 끝냄 (fault {sink.fault})')
            check(relay.count(relay.from_pi, CLOCK_PROBE) == 0, 'Pi 가 CLOCK_PROBE 를 보내지 않음')
            print('      ' + transcript(relay))
        finally:
            sink.close()
            relay.close()

        print(f'부분 호환성 시험: 중계가 HELLO_ACK 의 capability 에 모자란 bit(0x{missing:04x})를 채워 넣음')
        relay = Relay(device, REQUIRED_CAPS)
        sink = make_sink(gateway, relay, config, firmware, encoder_bits)
        try:
            poll_until(sink, LEASE_WAIT_S, lambda: any(lease['ack'] for lease in sink.leases.values()))
            poll_until(sink, args.seconds, lambda: False)
            acks = [CLOCK_ACK3.unpack(row[1]) for row in relay.from_device if row[0] == CLOCK_ACK]
            check(sink.ready and sink.fault is None, f'Pi 가 HELLO_ACK 를 받아들임 (ready {sink.ready}, fault {sink.fault})')
            check(relay.count(relay.from_pi, CLOCK_PROBE) >= 2
                  and relay.count(relay.from_device, CLOCK_REPLY) >= 2, 'Pi 의 CLOCK_PROBE 에 장치가 CLOCK_REPLY 로 답함')
            check(relay.count(relay.from_pi, CLOCK_INSTALL) >= 1, 'Pi 가 그 응답으로 lease 를 만들어 CLOCK_INSTALL 을 보냄')
            check(bool(acks) and all(ack[5:7] == (1, 0) for ack in acks), f'장치가 INSTALLED 로 답함 ({len(acks)}개)')
            check(any(lease['ack'] for lease in sink.leases.values()), 'Pi 가 CLOCK_ACK 를 받아들여 lease 를 쓸 수 있게 됨')
            check(sink.rejected == 0, f'Pi 가 버린 장치 프레임 {sink.rejected}개')
            print('      ' + transcript(relay))
        finally:
            sink.close()
            relay.close()
    finally:
        device.close()
    print('pi_link_check: ' + ('실패 %d건' % failed if failed else '통과. 두 번째는 부분 호환성 시험이며 종단 연결 완료가 아니다'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
