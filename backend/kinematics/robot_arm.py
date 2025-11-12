"""
Robot Arm class for managing individual arm kinematics
"""
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.dh_transform import forward_kinematics, get_joint_positions


class RobotArm:
    """
    Class representing a single robot arm with 6 DOF
    """

    def __init__(self, name, dh_params, base_transform=None):
        """
        Initialize robot arm

        Parameters:
        -----------
        name : str
            Name of the arm (e.g., "left", "right")
        dh_params : list of dict
            DH parameters for each joint
        base_transform : np.ndarray (4x4), optional
            Transformation from world frame to arm base frame
        """
        self.name = name
        self.dh_params = dh_params
        self.num_joints = len(dh_params)

        # Base transformation (default is identity - at world origin)
        if base_transform is None:
            self.base_transform = np.eye(4)
        else:
            self.base_transform = base_transform

        # Current joint angles (default to zero)
        self.joint_angles = [0.0] * self.num_joints

    def set_joint_angles(self, angles):
        """Set joint angles (in degrees)"""
        if len(angles) != self.num_joints:
            raise ValueError(f"Expected {self.num_joints} joint angles, got {len(angles)}")
        self.joint_angles = angles

    def compute_forward_kinematics(self):
        """
        Compute forward kinematics for current joint angles

        Returns:
        --------
        dict with keys:
            - 'transforms': list of transformation matrices
            - 'positions': list of joint positions in world frame
            - 'end_effector': final transformation matrix
        """
        # Compute FK in arm's local frame
        transforms, end_effector = forward_kinematics(self.dh_params, self.joint_angles)

        # Transform to world frame
        world_transforms = []
        for T in transforms:
            T_world = self.base_transform @ T
            world_transforms.append(T_world)

        # Get positions
        positions = get_joint_positions(world_transforms)

        return {
            'transforms': world_transforms,
            'positions': positions,
            'end_effector': self.base_transform @ end_effector
        }

    def to_dict(self):
        """Convert arm state to dictionary for JSON serialization"""
        fk = self.compute_forward_kinematics()

        return {
            'name': self.name,
            'num_joints': self.num_joints,
            'joint_angles': self.joint_angles,
            'dh_params': self.dh_params,
            'positions': fk['positions'],
            'end_effector_position': fk['end_effector'][:3, 3].tolist(),
            'end_effector_orientation': fk['end_effector'][:3, :3].tolist()
        }
