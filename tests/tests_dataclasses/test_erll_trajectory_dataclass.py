# coding=utf-8
import numpy as np

from trajectory_container_tools.dataclasses.erll_trajectory_dataclass import (
    TestMotionTrajectoryDataclass as MotionTrajectoryDataclass,
)


class TestMotionTrajectoryDataclassTargetWorldPose:
    def test_slicing_slices_target_world_pose(self, setup_mock_trajectory_data):
        trj_len, ndim, pose_trj, time_obs_trj = setup_mock_trajectory_data(
            state_obs_ndim=3
        )
        pose_gt_trj = pose_trj * 2.0
        # Row-dependent values, so a wrongly sliced window cannot pass the content check.
        target_world_pose_trj = np.arange(trj_len * ndim, dtype=float).reshape(trj_len, ndim)

        trj = MotionTrajectoryDataclass(
            observations=pose_trj,
            actions=pose_trj,
            timestamps=time_obs_trj,
            obs_are_velocity=True,
            velocity_frame=None,
            pose=pose_trj,
            pose_gt=pose_gt_trj,
            orientation_gt=None,
            target_world_pose=target_world_pose_trj,
        )

        assert trj.trajectory_len == trj_len
        assert np.array_equal(trj.target_world_pose, target_world_pose_trj)

        trj_sliced = trj[1:4]

        assert trj_sliced.trajectory_len == 3
        assert trj_sliced.target_world_pose.shape == (3, ndim)
        assert np.array_equal(trj_sliced.target_world_pose, target_world_pose_trj[1:4])
        assert np.array_equal(trj_sliced.pose, pose_trj[1:4])
        assert np.array_equal(trj_sliced.pose_gt, pose_gt_trj[1:4])

    def test_target_world_pose_defaults_to_none(self, setup_mock_trajectory_data):
        trj_len, ndim, pose_trj, time_obs_trj = setup_mock_trajectory_data(
            state_obs_ndim=3
        )

        trj = MotionTrajectoryDataclass(
            observations=pose_trj,
            actions=pose_trj,
            timestamps=time_obs_trj,
            obs_are_velocity=True,
            velocity_frame=None,
            pose=pose_trj,
            pose_gt=pose_trj,
        )

        assert trj.target_world_pose is None
