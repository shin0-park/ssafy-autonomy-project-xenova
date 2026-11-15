"""깊이 영상에서 바닥보다 높은 점을 찾아 차로마다 가장 가까운 장애물까지의 거리를 구한다.

좌표는 차체 기준이다(x 앞, y 왼쪽, z 위, 뒤 차축 가운데의 바닥이 원점, 단위 m).
"""

import math

from .lane import LANE_M

STRIDE = 2
HEIGHT_M = (0.04, 0.30)   # 바닥의 깊이 오차보다 높고 차보다 낮은 범위만 본다
AHEAD_M = (0.35, 1.6)
BIN_M = 0.05
MIN_POINTS = 25           # 5 cm 구간에 이만큼의 점이 있어야 물체로 본다
EDGE_M = 0.02             # 차선 표시 위의 점은 어느 차로에도 넣지 않는다
CORRIDOR_M = 0.145        # 차 폭의 절반에 3 cm 를 더한 값


class DepthView:
    """깊이 카메라 한 벌의 화소마다 차체 기준의 시선 방향을 미리 구해 둔다."""

    def __init__(self, camera):
        import numpy as np

        self.camera = camera
        k = np.asarray(camera.k, dtype=np.float64)
        v, u = np.mgrid[0:camera.height:STRIDE, 0:camera.width:STRIDE].astype(np.float64)
        y = (v - k[1, 2]) / k[1, 1]
        rays = np.stack(((u - k[0, 2] - k[0, 1] * y) / k[0, 0], y, np.ones_like(y)), axis=-1)
        turn = np.asarray(camera.rotation, dtype=np.float64) @ np.asarray(camera.rectification, dtype=np.float64).T
        self.rays = rays @ turn.T
        self.origin = np.asarray(camera.translation, dtype=np.float64)

    def raised(self, depth_mm):
        """RAW16 깊이 한 장(height×width, mm)에서 바닥보다 높은 점의 (x, y) 배열."""
        import numpy as np

        z = depth_mm[::STRIDE, ::STRIDE].astype(np.float64) * .001
        valid = (z >= self.camera.near_m) & (z <= self.camera.far_m)
        points = self.origin + z[..., None] * self.rays
        keep = (valid & (points[..., 2] >= HEIGHT_M[0]) & (points[..., 2] <= HEIGHT_M[1])
                & (points[..., 0] >= AHEAD_M[0]) & (points[..., 0] <= AHEAD_M[1]))
        return points[keep][:, :2]


def lane_obstacles(points, straight):
    """{'right': 거리 또는 None, 'left': …}. 거리는 뒤 차축에서 차로 방향으로 잰 가장 가까운 물체까지다."""
    import numpy as np

    result = {'right': None, 'left': None}
    if len(points) == 0:
        return result
    c, s = math.cos(straight.heading_rad), math.sin(straight.heading_rad)
    along = c * points[:, 0] + s * (points[:, 1] - straight.divider_m)
    side = -s * points[:, 0] + c * (points[:, 1] - straight.divider_m)  # 가운데 점선에서 왼쪽으로
    for lane, low, high in (('right', -LANE_M['right'] + EDGE_M, -EDGE_M), ('left', EDGE_M, LANE_M['left'] - EDGE_M)):
        result[lane] = _nearest(along[(side >= low) & (side <= high)])
    return result


def front_obstacle(points):
    """차가 곧게 갈 때 지나갈 폭 안에서 뒤 차축부터 가장 가까운 물체까지의 거리. 없으면 None 이다."""
    import numpy as np

    if len(points) == 0:
        return None
    return _nearest(points[np.abs(points[:, 1]) <= CORRIDOR_M][:, 0])


def _nearest(along):
    import numpy as np

    along = along[along >= AHEAD_M[0]]
    if len(along) < MIN_POINTS:
        return None
    counts = np.bincount(((along - AHEAD_M[0]) / BIN_M).astype(int))
    filled = np.flatnonzero(counts >= MIN_POINTS)
    return AHEAD_M[0] + float(filled[0]) * BIN_M if len(filled) else None
