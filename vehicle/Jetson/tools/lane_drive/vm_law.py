"""자율주행 VM 이 perception.result 로 조향·속도를 정하는 식과, 그 식이 바라는 조향각을 내게 하는 값.

VM(`platform/apps/autonomous/zephyr/src/autonomous.c` 의 auto_target)은 차선 중심에서 벗어난 거리와 앞쪽 차선의
방향으로 조향을 계산한다. 이 도구는 조향각을 스스로 정하므로, VM 의 식에 넣었을 때 그 조향각이 나오는
`lane_offset_m` 을 거꾸로 구해 보낸다(`heading_err_rad` 는 0). 속도는 VM 이 조향 크기에 따라 정하고,
이 도구는 `stop` 으로 세우기만 한다.

VM 에 빌드된 값(축간·앞보는 거리·한계)과 `VmLaw` 의 값이 같아야 조향이 그대로 나온다.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class VmLaw:
    wheelbase_m: float = 0.167
    reach_m: float = 0.8          # camera_ahead_m + lookahead_m
    k_offset: float = 1.0
    max_steer_rad: float = 0.49
    cruise_mps: float = 0.12
    turn_slowdown: float = 0.4

    def _raw(self, lane_offset_m, heading_err_rad=0., lookahead_m=0.6):
        heading = max(-1.4, min(1.4, heading_err_rad))
        y = -lane_offset_m + lookahead_m * math.tan(heading)
        return math.atan(self.wheelbase_m * 2 * y / (self.reach_m ** 2 + y * y)) - self.k_offset * lane_offset_m

    def steer(self, lane_offset_m, heading_err_rad=0., lookahead_m=0.6):
        """VM 이 내는 조향각."""
        return max(-self.max_steer_rad, min(self.max_steer_rad, self._raw(lane_offset_m, heading_err_rad, lookahead_m)))

    def speed(self, steer_rad, stop=False):
        """VM 이 내는 속도(장애물 목록이 비어 있을 때)."""
        return 0. if stop else self.cruise_mps * (1 - self.turn_slowdown * abs(steer_rad) / self.max_steer_rad)

    def offset_for(self, steer_rad):
        """`steer(offset)` 이 바라는 조향각이 되는 offset. 조향은 offset 에 대해 단조 감소라 이분법으로 찾는다."""
        want = max(-self.max_steer_rad, min(self.max_steer_rad, steer_rad))
        low, high = -self.reach_m, self.reach_m
        for _ in range(40):
            middle = (low + high) / 2
            if self._raw(middle) > want:
                low = middle
            else:
                high = middle
        return (low + high) / 2

    def result(self, mmps, steer_rad):
        """perception.result 의 payload. 속도 0 은 stop 으로 보낸다."""
        return dict(lane_offset_m=round(self.offset_for(steer_rad), 4), heading_err_rad=0., obstacles=[], stop=mmps <= 0)


class DeadReckoning:
    """게이트웨이의 vehicle.status(실제 속도와 적용된 조향)로 뒤 차축의 자세를 이어 간다.

    vehicle.status 에는 엔코더 자세가 없다. 조향 가운데의 치우침은 `bias_rad` 로 빼고 쓴다.
    """

    def __init__(self, wheelbase_m=0.167, bias_rad=0.):
        self.wheelbase_m, self.bias_rad = wheelbase_m, bias_rad
        self.x = self.y = self.yaw = 0.
        self.at = None

    def update(self, now, v_mps, steer_rad):
        if self.at is not None and 0 < now - self.at < 0.5:
            distance = v_mps * (now - self.at)
            self.yaw += distance * math.tan(steer_rad - self.bias_rad) / self.wheelbase_m
            self.x += distance * math.cos(self.yaw)
            self.y += distance * math.sin(self.yaw)
        self.at = now
        return self.x, self.y, self.yaw
