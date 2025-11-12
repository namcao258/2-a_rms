"""
Dual Arm Robot class for managing two 6-DOF arms
"""
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kinematics.robot_arm import RobotArm


class DualArmRobot:
    """
    Class representing a robot with two 6-DOF arms
    """

    def __init__(self):
        """Initialize dual arm robot"""
        self.left_arm = None
        self.right_arm = None

    def set_left_arm(self, dh_params, base_transform=None):
        """
        Set left arm configuration

        Parameters:
        -----------
        dh_params : list of dict
            DH parameters for left arm
        base_transform : np.ndarray (4x4), optional
            Transformation from world frame to left arm base
        """
        self.left_arm = RobotArm("left", dh_params, base_transform)

    def set_right_arm(self, dh_params, base_transform=None):
        """
        Set right arm configuration

        Parameters:
        -----------
        dh_params : list of dict
            DH parameters for right arm
        base_transform : np.ndarray (4x4), optional
            Transformation from world frame to right arm base
        """
        self.right_arm = RobotArm("right", dh_params, base_transform)

    def set_joint_angles(self, left_angles=None, right_angles=None):
        """
        Set joint angles for both arms

        Parameters:
        -----------
        left_angles : list of float, optional
            Joint angles for left arm (degrees)
        right_angles : list of float, optional
            Joint angles for right arm (degrees)
        """
        if left_angles is not None and self.left_arm is not None:
            self.left_arm.set_joint_angles(left_angles)

        if right_angles is not None and self.right_arm is not None:
            self.right_arm.set_joint_angles(right_angles)

    def compute_forward_kinematics(self):
        """
        Compute forward kinematics for both arms

        Returns:
        --------
        dict with keys 'left' and 'right', each containing FK results
        """
        result = {}

        if self.left_arm is not None:
            result['left'] = self.left_arm.compute_forward_kinematics()

        if self.right_arm is not None:
            result['right'] = self.right_arm.compute_forward_kinematics()

        return result

    def to_dict(self):
        """Convert robot state to dictionary for JSON serialization"""
        result = {}

        if self.left_arm is not None:
            result['left'] = self.left_arm.to_dict()

        if self.right_arm is not None:
            result['right'] = self.right_arm.to_dict()

        return result
