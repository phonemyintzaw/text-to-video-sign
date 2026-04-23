import cv2
import numpy as np
from pose_format import Pose

# MediaPipe Holistic landmark indices
# Pose: 0-32, Left hand: 33-53, Right hand: 54-74
POSE_CONNECTIONS = [
    (11,12),(11,13),(13,15),(12,14),(14,16),  # arms
    (11,23),(12,24),(23,24),                   # torso
    (23,25),(25,27),(24,26),(26,28),           # legs
]
HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),        # thumb
    (0,5),(5,6),(6,7),(7,8),        # index
    (0,9),(9,10),(10,11),(11,12),   # middle
    (0,13),(13,14),(14,15),(15,16), # ring
    (0,17),(17,18),(18,19),(19,20), # pinky
    (5,9),(9,13),(13,17),           # palm
]

WIDTH, HEIGHT = 512, 512
BG_COLOR = (15, 15, 15)
POSE_COLOR = (100, 200, 100)
LHAND_COLOR = (80, 160, 255)
RHAND_COLOR = (255, 140, 80)


def _to_px(x, y):
    return int(np.clip(x, 0, 1) * WIDTH), int(np.clip(y, 0, 1) * HEIGHT)


def _draw_connections(canvas, points, connections, color, conf=None, threshold=0.1):
    for a, b in connections:
        if a >= len(points) or b >= len(points):
            continue
        ca = conf[a] if conf is not None else 1.0
        cb = conf[b] if conf is not None else 1.0
        if ca < threshold or cb < threshold:
            continue
        pa = _to_px(points[a][0], points[a][1])
        pb = _to_px(points[b][0], points[b][1])
        cv2.line(canvas, pa, pb, color, 2, cv2.LINE_AA)


def _draw_dots(canvas, points, color, conf=None, threshold=0.1, radius=4):
    for i, pt in enumerate(points):
        c = conf[i] if conf is not None else 1.0
        if c < threshold:
            continue
        px = _to_px(pt[0], pt[1])
        cv2.circle(canvas, px, radius, color, -1, cv2.LINE_AA)


def render_pose_to_video(pose_path: str, video_path: str):
    with open(pose_path, "rb") as f:
        pose = Pose.read(f.read())

    fps = int(pose.body.fps) or 25
    data = np.array(pose.body.data)       # (T, people, L, dims)
    conf = np.array(pose.body.confidence) # (T, people, L)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(video_path, fourcc, fps, (WIDTH, HEIGHT))

    for t in range(data.shape[0]):
        canvas = np.full((HEIGHT, WIDTH, 3), BG_COLOR, dtype=np.uint8)
        pts = data[t, 0]   # (L, dims)
        cfs = conf[t, 0]   # (L,)

        # Body (landmarks 0-32)
        body_pts = pts[:33]
        body_cf  = cfs[:33]
        _draw_connections(canvas, body_pts, POSE_CONNECTIONS, POSE_COLOR, body_cf)
        _draw_dots(canvas, body_pts, POSE_COLOR, body_cf, radius=3)

        # Left hand (33-53)
        lh_pts = pts[33:54]
        lh_cf  = cfs[33:54]
        _draw_connections(canvas, lh_pts, HAND_CONNECTIONS, LHAND_COLOR, lh_cf)
        _draw_dots(canvas, lh_pts, LHAND_COLOR, lh_cf, radius=4)

        # Right hand (54-74)
        rh_pts = pts[54:75]
        rh_cf  = cfs[54:75]
        _draw_connections(canvas, rh_pts, HAND_CONNECTIONS, RHAND_COLOR, rh_cf)
        _draw_dots(canvas, rh_pts, RHAND_COLOR, rh_cf, radius=4)

        out.write(canvas)

    out.release()
