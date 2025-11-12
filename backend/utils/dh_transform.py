"""
DH Transformation utilities for robot kinematics
Modified DH parameters convention (Craig's convention)
"""
import numpy as np


def deg_to_rad(degrees):
    """Convert degrees to radians"""
    return np.radians(degrees)


def dh_matrix_modified(theta, d, a, alpha):
    """
    Compute the Modified Denavit-Hartenberg transformation matrix (Craig's convention)

    Parameters:
    -----------
    theta : float
        Joint angle (degrees) - rotation about z(i)
    d : float
        Link offset (meters) - translation along z(i)
    a : float
        Link length (meters) - translation along x(i-1)
    alpha : float
        Link twist (degrees) - rotation about x(i-1)

    Returns:
    --------
    T : np.ndarray (4x4)
        Homogeneous transformation matrix

    Modified DH: X(i-1) -> Z(i-1) -> Z(i) -> X(i)
    T = Rot(X, alpha) * Trans(X, a) * Rot(Z, theta) * Trans(Z, d)
    """
    # Convert angles to radians
    theta_rad = deg_to_rad(theta)
    alpha_rad = deg_to_rad(alpha)

    # Compute trigonometric values
    ct = np.cos(theta_rad)
    st = np.sin(theta_rad)
    ca = np.cos(alpha_rad)
    sa = np.sin(alpha_rad)

    # Modified DH transformation matrix
    T = np.array([
        [ct,      -st,     0,      a],
        [st * ca,  ct * ca, -sa,   -sa * d],
        [st * sa,  ct * sa,  ca,    ca * d],
        [0,        0,       0,      1]
    ])

    return T


def forward_kinematics(dh_params, joint_angles):
    """
    Compute forward kinematics using Modified DH parameters

    Parameters:
    -----------
    dh_params : list of dict
        List of Modified DH parameters for each joint
        Each dict has keys: 'd', 'a', 'alpha', 'theta_offset'
        - theta: rotation about z(i) [variable + offset]
        - d: translation along z(i)
        - a: translation along x(i-1)
        - alpha: rotation about x(i-1)
    joint_angles : list of float
        Joint angles in degrees (variable theta values)

    Returns:
    --------
    transforms : list of np.ndarray
        List of transformation matrices from base to each joint
    end_effector : np.ndarray (4x4)
        Final transformation matrix to end effector
    """
    if len(dh_params) != len(joint_angles):
        raise ValueError("Number of DH parameters must match number of joint angles")

    # Start with identity matrix (base frame)
    T = np.eye(4)
    transforms = [T.copy()]

    # Compute cumulative transformation for each joint
    for i, (params, angle) in enumerate(zip(dh_params, joint_angles)):
        # Total theta = joint angle + offset
        theta = angle + params.get('theta_offset', 0)
        d = params['d']
        a = params['a']
        alpha = params['alpha']

        # Compute Modified DH matrix for this joint
        T_i = dh_matrix_modified(theta, d, a, alpha)

        # Cumulative transformation
        T = T @ T_i
        transforms.append(T.copy())

    return transforms, T


def get_joint_positions(transforms):
    """
    Extract joint positions from transformation matrices

    Parameters:
    -----------
    transforms : list of np.ndarray
        List of transformation matrices

    Returns:
    --------
    positions : list of list
        List of [x, y, z] positions for each joint
    """
    positions = []
    for T in transforms:
        pos = T[:3, 3].tolist()
        positions.append(pos)

    return positions


def get_joint_orientations(transforms):
    """
    Extract joint orientations (rotation matrices) from transformation matrices

    Parameters:
    -----------
    transforms : list of np.ndarray
        List of transformation matrices

    Returns:
    --------
    orientations : list of np.ndarray
        List of 3x3 rotation matrices for each joint
    """
    orientations = []
    for T in transforms:
        R = T[:3, :3]
        orientations.append(R)

    return orientations
