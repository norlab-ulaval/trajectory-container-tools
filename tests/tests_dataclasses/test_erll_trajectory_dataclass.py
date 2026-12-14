# coding=utf-8
import numpy as np
import pytest

from trajectory_container_tools.dataclasses.erll_trajectory_dataclass import (
    TARGET_POSE_FIELDS,
    TestMotionTrajectoryDataclass as MotionTrajectoryDataclass,
)


class TestMotionTrajectoryDataclassObservedAndTargetPose:
    def _make(self, setup_mock_trajectory_data, **kwargs):
        trj_len, ndim, pose_trj, time_obs_trj = setup_mock_trajectory_data(
            state_obs_ndim=3
        )
        trj = MotionTrajectoryDataclass(
            observations=pose_trj,
            actions=pose_trj,
            timestamps=time_obs_trj,
            obs_are_velocity=True,
            velocity_frame=None,
            pose_observed=pose_trj,
            pose_gt=pose_trj * 2.0,
            **kwargs,
        )
        return trj, trj_len, pose_trj

    def test_slicing_slices_poses_and_orientations_and_keeps_target_pose(
        self, setup_mock_trajectory_data
    ):
        trj_len, _, _, _ = setup_mock_trajectory_data(state_obs_ndim=3)
        # Row-dependent values, so a wrongly sliced window cannot pass the content check.
        orientation_gt = np.arange(trj_len * 4, dtype=float).reshape(trj_len, 4)
        orientation_observed = orientation_gt + 1000.0

        trj, trj_len, pose_trj = self._make(
            setup_mock_trajectory_data,
            orientation_gt=orientation_gt,
            orientation_observed=orientation_observed,
            target_pose="pose_gt",
        )
        assert trj.trajectory_len == trj_len

        trj_sliced = trj[1:4]

        assert trj_sliced.trajectory_len == 3
        assert np.array_equal(trj_sliced.pose_observed, pose_trj[1:4])
        assert np.array_equal(trj_sliced.pose_gt, pose_trj[1:4] * 2.0)
        assert np.array_equal(trj_sliced.orientation_gt, orientation_gt[1:4])
        assert np.array_equal(
            trj_sliced.orientation_observed, orientation_observed[1:4]
        )
        assert trj_sliced.target_pose == "pose_gt"

    def test_defaults(self, setup_mock_trajectory_data):
        trj, _, _ = self._make(setup_mock_trajectory_data)

        assert trj.target_pose == "pose_observed"
        assert trj.target_pose in TARGET_POSE_FIELDS
        assert trj.orientation_gt is None
        assert trj.orientation_observed is None

    def test_pose_is_a_deprecated_read_only_alias_of_pose_observed(
        self, setup_mock_trajectory_data
    ):
        trj, _, pose_trj = self._make(setup_mock_trajectory_data)

        with pytest.warns(DeprecationWarning, match="pose_observed"):
            pose = trj.pose

        assert pose is trj.pose_observed
        with pytest.raises(AttributeError):
            trj.pose = pose_trj
