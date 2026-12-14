# coding=utf-8
import warnings
from dataclasses import dataclass
from typing import Optional

import numpy as np

from trajectory_container_tools.dataclasses.core.base_trajectory_dataclass import (
    BaseTrajectoryFeature,
)


@dataclass()
class TestTrajectoryDataclass(BaseTrajectoryFeature):
    """
    Represents a trajectory dataclass that stores observations and actions.

    This class encapsulates the observations and actions in a trajectory, providing structure
    to the data for further processing, analysis, or manipulation.

    :ivar observations: The sequence of observations in the trajectory.
    :type observations: numpy.ndarray
    :ivar actions: The sequence of actions corresponding to the observations.
    :type actions: numpy.ndarray
    :ivar timestamps: Timestamp associated to the data for further processing, analysis, or manipulation.
    :type timestamps: numpy.ndarray
    :ivar velocity_frame: The frame of reference for velocity measurements. Defaults to None.
    :type velocity_frame: Optional[str]
    """

    observations: np.ndarray
    actions: np.ndarray
    timestamps: np.ndarray
    obs_are_velocity: Optional[bool]
    velocity_frame: Optional[str]


@dataclass()
class TestMotionTrajectoryDataclass(TestTrajectoryDataclass):
    """
    Handles motion trajectory data, including both observed and ground truth poses.

    This class is a data structure for managing trajectory information that includes
    the pose consistent with the observations and the corresponding ground truth pose
    data. The purpose of this class is to store and organize pose-related data for use
    in motion trajectory analysis and comparison.

    :ivar observations: The sequence of observations in the trajectory.
    :type observations: numpy.ndarray
    :ivar actions: The sequence of actions corresponding to the observations.
    :type actions: numpy.ndarray
    :ivar timestamps: Timestamp associated to the data for further processing, analysis, or manipulation.
    :type timestamps: numpy.ndarray
    :ivar velocity_frame: The frame of reference for velocity measurements. Defaults to None.
    :type velocity_frame: Optional[str]
    :ivar pose_observed: The pose consistent with the observations (e.g., the noisy path, or the
        path integrated from the observations), represented as a numpy array.
    :type pose_observed: np.ndarray
    :ivar pose_gt: The ground truth pose data represented as a numpy array.
    :type pose_gt: np.ndarray
    :ivar orientation_gt: The ground truth orientation data represented as a numpy array. Defaults to None.
    :type orientation_gt: Optional[np.ndarray]
    :ivar orientation_observed: The orientation consistent with the observations, i.e. the
        counterpart of `pose_observed`. Same convention as `orientation_gt` (e.g., a body->world
        rotation); `velocity_frame` does not apply to the orientation fields. Defaults to None.
    :type orientation_observed: Optional[np.ndarray]
    :ivar target_pose: The name of the pose field the test-time rollout is scored against, one of
        `TARGET_POSE_FIELDS`. Defaults to 'pose_observed'.
    :type target_pose: str
    """

    pose_observed: np.ndarray
    pose_gt: np.ndarray
    orientation_gt: Optional[np.ndarray] = None
    orientation_observed: Optional[np.ndarray] = None
    target_pose: str = "pose_observed"

    @property
    def pose(self) -> np.ndarray:
        """Deprecated read-only alias of `pose_observed`."""
        warnings.warn(
            "`TestMotionTrajectoryDataclass.pose` is deprecated, use `pose_observed` instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.pose_observed


#: Pose fields of `TestMotionTrajectoryDataclass` that `target_pose` can name.
TARGET_POSE_FIELDS = ("pose_observed", "pose_gt")
