"""트랙과 차를 간단한 모형으로 두고 Driver 를 돌려 본다. 카메라가 보는 범위만 차선 표시로 넘긴다.

트랙은 긴 직선 둘과 왼쪽 90도 모서리 넷이고 차는 반시계 방향으로 돈다. 좌표의 x 는 첫 긴 직선의 방향이다.

  python -m tools.lane_drive.sim [--short 0.4] [--laps 1] [--gain 1.0] [--bias-deg 0] [--yaw-scale 1.0] [--change 0.3]
"""
import argparse
import math

from .driver import Driver
from .ground import Mark
from .lane import LANE_M, WHEELBASE_M
from .path import DIVIDER_ARC_M

LONG_M = 1.51
DASH_PITCH_M = 0.13
LENS_X_M, NEAR_X_M, FAR_X_M, HALF_FOV = 0.294, 0.63, 2.0, math.radians(34.5)
HALF_WIDTH_M, FRONT_M, REAR_M = 0.115, 0.30, 0.10


def divider(short_m, step=0.005):
    """가운데 점선을 따라 한 바퀴 도는 (x, y, 진행 방향) 목록."""
    points = []
    position, heading = (0., 0.), 0.
    for length in (LONG_M, short_m, LONG_M, short_m):
        for index in range(int(length / step)):
            points.append((position[0] + math.cos(heading) * index * step, position[1] + math.sin(heading) * index * step, heading))
        position = (position[0] + math.cos(heading) * length, position[1] + math.sin(heading) * length)
        center = (position[0] - math.sin(heading) * DIVIDER_ARC_M, position[1] + math.cos(heading) * DIVIDER_ARC_M)
        steps = int(DIVIDER_ARC_M * math.pi / 2 / step)
        for index in range(steps):
            angle = heading - math.pi / 2 + math.pi / 2 * index / steps
            points.append((center[0] + DIVIDER_ARC_M * math.cos(angle), center[1] + DIVIDER_ARC_M * math.sin(angle),
                           angle + math.pi / 2))
        heading += math.pi / 2
        position = (center[0] + DIVIDER_ARC_M * math.cos(heading - math.pi / 2),
                    center[1] + DIVIDER_ARC_M * math.sin(heading - math.pi / 2))
    return points


def offset(line, distance):
    """진행 방향의 왼쪽으로 distance 만큼 옮긴 선."""
    return [(x - math.sin(h) * distance, y + math.cos(h) * distance) for x, y, h in line]


class Track:
    def __init__(self, short_m):
        self.center = divider(short_m)
        self.outer = offset(self.center, -LANE_M['right'])[::6]
        self.inner = offset(self.center, LANE_M['left'])[::6]
        pitch = int(DASH_PITCH_M / 0.005)
        self.dashes = [(x, y) for x, y, _ in self.center[pitch // 2::pitch]]

    def marks(self, pose):
        """차의 실제 자세에서 카메라에 보이는 표시."""
        x0, y0, yaw = pose
        c, s = math.cos(yaw), math.sin(yaw)

        def body(point):
            dx, dy = point[0] - x0, point[1] - y0
            return c * dx + s * dy, -s * dx + c * dy

        def visible(point):
            return NEAR_X_M <= point[0] <= FAR_X_M and abs(point[1]) <= (point[0] - LENS_X_M) * math.tan(HALF_FOV)

        result = [Mark('dash', (point,), 0.085) for point in map(body, self.dashes) if visible(point)]
        for line in (self.outer, self.inner):
            run = []
            for point in [*map(body, line), None]:
                if point is not None and visible(point) and (not run or math.dist(run[-1], point) < 0.06):
                    run.append(point)
                    continue
                if len(run) >= 8:
                    result.append(Mark('solid', tuple(run), sum(math.dist(a, b) for a, b in zip(run, run[1:]))))
                run = [point] if point is not None and visible(point) else []
        return tuple(result)

    def clearance(self, pose):
        """차체 네 모서리가 바깥 실선 안쪽·섬 바깥쪽에 얼마나 남는지 (바깥 여유, 섬 여유). 음수면 넘은 것이다."""
        x0, y0, yaw = pose
        c, s = math.cos(yaw), math.sin(yaw)
        corners = [(x0 + c * dx - s * dy, y0 + s * dx + c * dy)
                   for dx in (FRONT_M, -REAR_M) for dy in (HALF_WIDTH_M, -HALF_WIDTH_M)]
        outside = inside = math.inf
        for corner in corners:
            px, py, heading = min(self.center, key=lambda p: (p[0] - corner[0]) ** 2 + (p[1] - corner[1]) ** 2)
            lateral = -math.sin(heading) * (corner[0] - px) + math.cos(heading) * (corner[1] - py)  # 왼쪽이 +
            outside = min(outside, lateral + LANE_M['right'])
            inside = min(inside, LANE_M['left'] - lateral)
        return outside, inside

    def lane_offset(self, pose):
        """뒤 차축이 가운데 점선에서 왼쪽으로 얼마나 떨어져 있는지."""
        px, py, heading = min(self.center, key=lambda p: (p[0] - pose[0]) ** 2 + (p[1] - pose[1]) ** 2)
        return -math.sin(heading) * (pose[0] - px) + math.cos(heading) * (pose[1] - py)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--short', type=float, default=0.4, help='짧은 변의 직선 길이')
    parser.add_argument('--know-short', action='store_true', help='Driver 에 짧은 변 길이를 알려 준다')
    parser.add_argument('--laps', type=float, default=1.0)
    parser.add_argument('--gain', type=float, default=1.0, help='실제 조향 / 명령 조향')
    parser.add_argument('--bias-deg', type=float, default=0.0, help='조향 가운데의 치우침')
    parser.add_argument('--yaw-scale', type=float, default=1.0, help='엔코더가 보는 회전 / 실제 회전')
    parser.add_argument('--radius', type=float, default=0.65)
    parser.add_argument('--inset', type=float, default=0.08)
    parser.add_argument('--change', type=float, help='긴 직선에서 이만큼 달린 뒤 옆 차로로 옮긴다')
    parser.add_argument('--quiet', action='store_true')
    args = parser.parse_args()
    track = Track(args.short)
    driver = Driver(radius_m=args.radius, short_m=args.short if args.know_short else None, inset_m=args.inset,
                    long_m=LONG_M if args.know_short else None)
    pose = [0.05, -LANE_M['right'] / 2, 0.]
    odometry = [0., 0., 0.]
    perimeter = 2 * (LONG_M + args.short) + 2 * math.pi * (DIVIDER_ARC_M + LANE_M['right'] / 2)
    travelled = now = 0.
    actual = 0.
    worst = [math.inf, math.inf]
    changed = False
    stopped_at = None
    period, tick = 0.09, 0.01
    while travelled < args.laps * perimeter and now < 400:
        mmps, steer = driver.step(now, track.marks(pose), tuple(odometry))
        if driver.note and not args.quiet:
            print('%6.1fs %.2f m  %s' % (now, travelled, driver.note))
        driver.note = None
        if args.change is not None and not changed and travelled >= args.change:
            changed = driver.change_lane(now, tuple(odometry))
        if mmps == 0:
            stopped_at = stopped_at if stopped_at is not None else now
            if now - stopped_at > 3:
                print('멈춤: %.1f초, %.2f m, 상태 %s, 점선에서 %+.3f m' % (now, travelled, driver.state, track.lane_offset(pose)))
                break
        else:
            stopped_at = None
        for _ in range(int(period / tick)):
            target = max(-0.35, min(0.35, steer * args.gain + math.radians(args.bias_deg)))
            actual += max(-0.03, min(0.03, target - actual))  # 조향이 따라오는 속도 3 rad/s
            distance = mmps / 1000 * tick
            turn = distance * math.tan(actual) / WHEELBASE_M
            pose[2] += turn
            pose[0] += distance * math.cos(pose[2])
            pose[1] += distance * math.sin(pose[2])
            odometry[2] += turn * args.yaw_scale
            odometry[0] += distance * math.cos(odometry[2])
            odometry[1] += distance * math.sin(odometry[2])
            travelled += distance
        now += period
        outside, inside = track.clearance(pose)
        worst = [min(worst[0], outside), min(worst[1], inside)]
    print('끝: %.1f초, %.2f m (한 바퀴 %.2f m), 바깥 실선 여유 최소 %+.3f m, 섬 여유 최소 %+.3f m, 마지막 점선에서 %+.3f m' % (
        now, travelled, perimeter, worst[0], worst[1], track.lane_offset(pose)))


if __name__ == '__main__':
    main()
