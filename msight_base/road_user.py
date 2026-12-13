from enum import IntEnum
from msight_base.map import MapInfo
from msight_base.behavior import BehaviorType


class RoadUserPoint:
    def __init__(self,
                 x=None,
                 y=None,
                 speed=None,
                 acceleration=None,
                 heading=None,
                 width=None,
                 length=None,
                 height=None,
                 poly_box=None,
                 category=None,
                 confidence=None,
                 turning_signal=None,
                 map_info=None,
                 timestamp=None,
                 frame_step=None,
                 traj_id=None,
                 sensor_data={},
                 behaviors=[],
                 conf_int_2sigma=None,
                 conf_int_vel_2sigma=None,
                 heading_confidence=None,
                 yaw_rate=None,
                 position_cov=None,
                 source_sensor=None,
                 fuser_id=None,
                 velocity=None,
                 velocity_cov=None,
                 footprint=None,
                 lat=None,
                 lon=None):
        """One road user at one time. Fields nobody has measured are None.

        Frames and units: every metric quantity (speed, sizes, covariances, velocity) is in metres and seconds, axes
        east / north; angles are degrees.

        Identity and time
        :param timestamp: capture time of the data the point comes from, seconds since the epoch
        :param frame_step: index of its frame in a trajectory manager
        :param traj_id: track id, given by a tracker; one road user keeps it over time
        :param fuser_id: the fuser's id of the object, stable while the fuser keeps it (before tracking)
        :param category: RoadUserCategory
        :param confidence: 0 .. 1, how sure the producer is that this is a road user (a detector's score)

        Position
        :param lat, lon: the position, WGS84 degrees. New code reads the geographic position here
        :param x, y: the position in the frame its pipeline works in. The vision pipeline writes WGS84 degrees,
            x = latitude and y = longitude, the same values as lat / lon (its trackers, viewers and the SDSM encoder
            read them so); pipelines in a local or UTM frame (3D) write metres. (Planned: once every reader of the
            vision pipeline's x / y uses lat / lon, x / y become UTM metres computed from lat / lon.)
        :param position_cov: 2 x 2 covariance of the position, m^2, axes east / north:
            [[var_east, cov], [cov, var_north]]. The uncertainty of this point's position as a measurement
        :param conf_int_2sigma: one number for the same uncertainty, metres: 2 sigma along the worst direction
            (2 * sqrt of the largest eigenvalue of position_cov)

        Motion
        :param speed: metres / second, >= 0
        :param heading: direction of travel, degrees clockwise from north: 0 north, 90 east, 180 south, -90 west
            (the state estimator's convention, in (-180, 180]); None when unknown (e.g. standing still)
        :param velocity: [east, north] metres / second; speed and heading in one vector (defined at any speed)
        :param velocity_cov: 2 x 2 covariance of velocity, (m/s)^2, axes east / north
        :param conf_int_vel_2sigma: one number for the speed's uncertainty, m/s: 2 sigma
        :param heading_confidence, yaw_rate, acceleration, turning_signal: not defined yet (no MSight code sets them)

        Shape
        :param length, width: metres, of the ground footprint (length along the vehicle's axis); height: metres
        :param footprint: the outline of the road user on the ground, [[lat, lon], ...] in order around it (4 corners
            for a vehicle); None for a road user without one (a pedestrian)
        :param poly_box: not defined yet (no MSight code sets it)

        Sources
        :param sensor_data: {sensor name: that sensor's own data for this road user}; image trackers read
            sensor_data[sensor]["box"] (x1, y1, x2, y2 in that sensor's image)
        :param source_sensor: the sensor whose detection the position mainly follows (a key of sensor_data)
        :param map_info, behaviors: map matching and behaviour labels
        """
        self._timestamp = timestamp
        self._frame_step = frame_step
        self.x = x
        self.y = y
        self.speed = speed
        self.acceleration = acceleration
        self.heading = heading
        self.width = width
        self.length = length
        self.height = height
        self.poly_box = poly_box
        self.category = category
        self.traj = None
        self.frame = None
        self.prev = None
        self.next = None
        self.sensor_data = sensor_data # sensor id to sensor data map
        self.confidence = confidence
        self.turning_signal = turning_signal
        self.map_info = map_info
        self.behaviors = behaviors
        self.pred_trajectory = None
        self.conf_int_2sigma = conf_int_2sigma
        self.conf_int_vel_2sigma = conf_int_vel_2sigma
        self.heading_confidence = heading_confidence
        self.yaw_rate = yaw_rate
        self.position_cov = position_cov
        self.source_sensor = source_sensor
        self.fuser_id = fuser_id
        self.velocity = velocity
        self.velocity_cov = velocity_cov
        self.footprint = footprint
        self.lat = lat
        self.lon = lon

        ## this is used to store the id when the object's trajectory is not yet created or assigned
        self._traj_id = traj_id

        ## this is also used to store the id when the object's trajectory is not yet created or assigned
        ## for some use cases, we need a uuid instead of a trajectory id (that increments from 0)
        self._traj_uuid = None

    @property
    def traj_id(self):
        if self.traj is not None:
            return self.traj.id
        return self._traj_id

    @traj_id.setter
    def traj_id(self, value):
        if self.traj is not None:
            raise AttributeError("Cannot set traj_id directly when traj is assigned.")
        self._traj_id = value

    @property
    def frame_step(self):
        if self.frame is None:
            return None
        return self.frame.step
    
    @frame_step.setter
    def frame_step(self, value):
        if self.frame is not None:
            raise AttributeError("Cannot set frame_step directly when frame is assigned.")
        self._frame_step = value

    @property
    def timestamp(self):
        if self.frame is None:
            return self._timestamp
        return self.frame.timestamp
    
    @timestamp.setter
    def timestamp(self, value):
        if self.frame is not None:
            raise AttributeError("Cannot set timestamp directly when frame is assigned.")
        self._timestamp = value

    @staticmethod
    def from_dict(object_dict):
        return RoadUserPoint(
            timestamp=object_dict.get('timestamp', None),
            frame_step=object_dict.get('frame_step', None),
            traj_id=object_dict.get('traj_id', None),
            x=object_dict.get('x', None),
            y=object_dict.get('y', None),
            speed=object_dict.get('speed', None),
            acceleration=object_dict.get('acceleration', None),
            heading=object_dict.get('heading', None),
            width=object_dict.get('width', None),
            length=object_dict.get('length', None),
            height=object_dict.get('height', None),
            poly_box=object_dict.get('poly_box', None),
            category=RoadUserCategory(int(object_dict['category'])) if object_dict.get('category') is not None else None,
            confidence=object_dict.get('confidence', None),
            turning_signal=object_dict.get('turning_signal', None),
            map_info=MapInfo.from_dict(object_dict['map_info']) if object_dict.get('map_info') else None,
            sensor_data=object_dict.get('sensor_data', {}),
            behaviors=[BehaviorType.from_name(behavior) for behavior in object_dict.get('behaviors', [])],
            conf_int_2sigma=object_dict.get('conf_int_2sigma', None),
            conf_int_vel_2sigma=object_dict.get('conf_int_vel_2sigma', None),
            heading_confidence=object_dict.get('heading_confidence', None),
            yaw_rate=object_dict.get('yaw_rate', None),
            position_cov=object_dict.get('position_cov', None),
            source_sensor=object_dict.get('source_sensor', None),
            fuser_id=object_dict.get('fuser_id', None),
            velocity=object_dict.get('velocity', None),
            velocity_cov=object_dict.get('velocity_cov', None),
            footprint=object_dict.get('footprint', None),
            lat=object_dict.get('lat', None),
            lon=object_dict.get('lon', None)
        )

    def to_dict(self):
        return {
            'traj_id': self.traj_id,
            'frame_step': self.frame_step,
            'timestamp': self.timestamp,
            'x': self.x,
            'y': self.y,
            'speed': self.speed,
            'acceleration': self.acceleration,
            'heading': self.heading,
            'width': self.width,
            'length': self.length,
            'height': self.height,
            'category': RoadUserCategory(int(self.category)) if self.category is not None else None,
            'confidence': self.confidence,
            'turning_signal': self.turning_signal,
            'poly_box': self.poly_box,
            'map_info': self.map_info.to_dict() if self.map_info else None,
            'behaviors': [str(behavior) for behavior in self.behaviors],
            'sensor_data': self.sensor_data,
            'conf_int_2sigma': self.conf_int_2sigma,
            'conf_int_vel_2sigma': self.conf_int_vel_2sigma,
            'heading_confidence': self.heading_confidence,
            'yaw_rate': self.yaw_rate,
            'position_cov': self.position_cov,
            'source_sensor': self.source_sensor,
            'fuser_id': self.fuser_id,
            'velocity': self.velocity,
            'velocity_cov': self.velocity_cov,
            'footprint': self.footprint,
            'lat': self.lat,
            'lon': self.lon,
        }

    def __repr__(self):
        return f"RoadUserPoint(x={self.x}, y={self.y}, heading={self.heading}, width={self.width}, length={self.length}, category={self.category})"


class RoadUserCategory(IntEnum):
    """
    Enum for road user categories.
    """
    UNKNOWN = -1
    SEDAN = 0
    SUV = 1
    TRUCK = 2
    BUS = 3
    PEDESTRIAN = 4
    BICYCLE = 5
    MOTORCYCLE = 6
    TRAILER = 7
    VAN = 8
    PICKUP = 9

    def __str__(self):
        return self.name.lower()
    
    @classmethod
    def from_name(cls, name: str):
        try:
            return cls[name.upper()]
        except KeyError:
            # Fall back to UNKNOWN
            return cls.UNKNOWN
