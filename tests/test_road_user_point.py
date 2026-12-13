import json

from msight_base import RoadUserPoint


def test_fusion_fields_default_to_none():
    p = RoadUserPoint(x=42.3, y=-83.7)
    assert p.position_cov is None and p.source_sensor is None and p.fuser_id is None
    assert p.velocity is None and p.velocity_cov is None and p.footprint is None
    assert p.lat is None and p.lon is None
    d = p.to_dict()
    assert d["position_cov"] is None and d["source_sensor"] is None and d["fuser_id"] is None


def test_fusion_fields_round_trip():
    p = RoadUserPoint(x=42.3, y=-83.7, lat=42.3, lon=-83.7, category=0, confidence=0.8, traj_id="7",
                      position_cov=[[0.2, 0.01], [0.01, 0.3]], source_sensor="cam_a__nadir", fuser_id=12,
                      sensor_data={"cam_a__nadir": {"box": [1.0, 2.0, 3.0, 4.0]}},
                      velocity=[3.0, -4.0], velocity_cov=[[0.5, 0.0], [0.0, 0.5]],
                      footprint=[[42.30001, -83.70002], [42.30001, -83.69998], [42.29999, -83.69998], [42.29999, -83.70002]])
    back = RoadUserPoint.from_dict(json.loads(json.dumps(p.to_dict(), default=int)))
    assert back.position_cov == [[0.2, 0.01], [0.01, 0.3]]
    assert back.source_sensor == "cam_a__nadir" and back.fuser_id == 12
    assert back.velocity == [3.0, -4.0] and back.velocity_cov == p.velocity_cov and back.footprint == p.footprint
    assert back.sensor_data == p.sensor_data and (back.x, back.y) == (p.x, p.y) == (back.lat, back.lon)


def test_a_dict_without_the_fusion_fields_still_loads():
    """Messages written before the fields existed."""
    d = RoadUserPoint(x=42.3, y=-83.7, category=0).to_dict()
    for key in ("position_cov", "source_sensor", "fuser_id", "velocity", "velocity_cov", "footprint", "lat", "lon"):
        d.pop(key)
    back = RoadUserPoint.from_dict(d)
    assert back.position_cov is None and back.source_sensor is None and back.fuser_id is None
    assert back.velocity is None and back.footprint is None and back.lat is None
