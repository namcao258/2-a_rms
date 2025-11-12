"""
Flask web application for dual arm robot kinematics visualization
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import numpy as np
from kinematics.dual_arm_robot import DualArmRobot

app = Flask(__name__,
            template_folder='../frontend',
            static_folder='../frontend')
CORS(app)

# Global robot instance
robot = DualArmRobot()


@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')


@app.route('/api/configure', methods=['POST'])
def configure_robot():
    """
    Configure robot arms with DH parameters

    Expected JSON format:
    {
        "left_arm": {
            "dh_params": [
                {"d": 0.1, "a": 0.0, "alpha": 90, "theta_offset": 0},
                ...
            ],
            "base_position": [x, y, z],  // optional
            "base_orientation": [roll, pitch, yaw]  // optional (degrees)
        },
        "right_arm": { ... }
    }
    """
    try:
        data = request.json

        # Configure left arm
        if 'left_arm' in data:
            left_config = data['left_arm']
            dh_params = left_config['dh_params']

            # Create base transform if provided
            base_transform = None
            if 'base_position' in left_config:
                base_transform = create_base_transform(
                    left_config.get('base_position', [0, 0, 0]),
                    left_config.get('base_orientation', [0, 0, 0])
                )

            robot.set_left_arm(dh_params, base_transform)

        # Configure right arm
        if 'right_arm' in data:
            right_config = data['right_arm']
            dh_params = right_config['dh_params']

            # Create base transform if provided
            base_transform = None
            if 'base_position' in right_config:
                base_transform = create_base_transform(
                    right_config.get('base_position', [0, 0, 0]),
                    right_config.get('base_orientation', [0, 0, 0])
                )

            robot.set_right_arm(dh_params, base_transform)

        return jsonify({
            'status': 'success',
            'message': 'Robot configured successfully'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400


@app.route('/api/kinematics', methods=['POST'])
def compute_kinematics():
    """
    Compute forward kinematics for given joint angles

    Expected JSON format:
    {
        "left_angles": [0, 0, 0, 0, 0, 0],  // optional
        "right_angles": [0, 0, 0, 0, 0, 0]  // optional
    }
    """
    try:
        data = request.json

        # Set joint angles
        left_angles = data.get('left_angles')
        right_angles = data.get('right_angles')

        robot.set_joint_angles(left_angles, right_angles)

        # Compute forward kinematics
        fk_result = robot.compute_forward_kinematics()

        # Prepare response
        response = {}

        if 'left' in fk_result:
            response['left'] = {
                'positions': fk_result['left']['positions'],
                'end_effector': {
                    'position': fk_result['left']['end_effector'][:3, 3].tolist(),
                    'orientation': fk_result['left']['end_effector'][:3, :3].tolist()
                }
            }

        if 'right' in fk_result:
            response['right'] = {
                'positions': fk_result['right']['positions'],
                'end_effector': {
                    'position': fk_result['right']['end_effector'][:3, 3].tolist(),
                    'orientation': fk_result['right']['end_effector'][:3, :3].tolist()
                }
            }

        return jsonify({
            'status': 'success',
            'data': response
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400


@app.route('/api/robot_state', methods=['GET'])
def get_robot_state():
    """Get current robot state including DH parameters and joint angles"""
    try:
        state = robot.to_dict()
        return jsonify({
            'status': 'success',
            'data': state
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400


def create_base_transform(position, orientation_deg):
    """
    Create homogeneous transformation matrix from position and orientation

    Parameters:
    -----------
    position : list [x, y, z]
        Position in meters
    orientation_deg : list [roll, pitch, yaw]
        Orientation in degrees (XYZ Euler angles)

    Returns:
    --------
    T : np.ndarray (4x4)
        Homogeneous transformation matrix
    """
    # Convert orientation to radians
    roll, pitch, yaw = np.radians(orientation_deg)

    # Rotation matrices
    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(roll), -np.sin(roll)],
        [0, np.sin(roll), np.cos(roll)]
    ])

    Ry = np.array([
        [np.cos(pitch), 0, np.sin(pitch)],
        [0, 1, 0],
        [-np.sin(pitch), 0, np.cos(pitch)]
    ])

    Rz = np.array([
        [np.cos(yaw), -np.sin(yaw), 0],
        [np.sin(yaw), np.cos(yaw), 0],
        [0, 0, 1]
    ])

    # Combined rotation (ZYX order)
    R = Rz @ Ry @ Rx

    # Create homogeneous transform
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = position

    return T


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
