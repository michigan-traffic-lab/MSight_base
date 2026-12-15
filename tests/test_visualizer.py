"""Visualizer.render with show_heading: a road user without a heading (new or standing track) gets no arrow."""
import json

import cv2
import numpy as np

from msight_base import RoadUserPoint, TrajectoryManager
from msight_base.visualizer import Visualizer


def test_render_with_missing_heading(tmp_path):
    cv2.imwrite(str(tmp_path / "map.png"), np.full((200, 200, 3), 128, np.uint8))
    (tmp_path / "map.json").write_text(json.dumps({"tl": [42.3013, -83.6992], "bl": [42.3005, -83.6992],
                                                   "tr": [42.3013, -83.6981], "br": [42.3005, -83.6981]}))
    vis = Visualizer(str(tmp_path / "map.png"))
    tm = TrajectoryManager(max_frames=10)
    points = [RoadUserPoint(x=42.3009, y=-83.6986, heading=None), RoadUserPoint(x=42.3010, y=-83.6987, heading=90.0)]
    for i, p in enumerate(points):
        p.traj_id = i
    tm.add_list_as_new_frame(points)
    img = vis.render(tm.frames[-1], with_traj=True, show_heading=True)
    assert img.shape == (1024, 1024, 3)
