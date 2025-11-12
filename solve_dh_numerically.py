"""
Numerically derive Modified DH parameters by setting up proper frame assignments

Key insight: Frame 0's Z-axis should align with J1's rotation axis!
"""
import numpy as np
import sys
sys.path.append('backend')

# Dimensions
L1, L2, L3, L4, L5, L6 = 0.15945, 0.0317, 0.20573, 0.19572, 0.02315, 0.02666
H1, H2, H3, H4, H5 = 0.365, 0.03403, 0.01075, 0.0402, 0.0498

# World positions at zero angles (in world frame where X=forward, Y=right, Z=up)
world_positions = {
    'Base': np.array([0, 0, 0]),
    'J1': np.array([0, L1, H1]),
    'J2': np.array([0, L1+L2, H1-H2]),
    'J3': np.array([0, L1+L2+L3, H1-H2]),
    'J4': np.array([0, L1+L2+L3+L4, H1-H2+H3]),
    'J5': np.array([0, L1+L2+L3+L4+L5, H1-H2+H3-H4]),
    'J6': np.array([0, L1+L2+L3+L4+L5+L6, H1-H2+H3-H4-H5]),
}

print("=" * 100)
print("SOLUTION: Proper Modified DH Frame Assignment")
print("=" * 100)

print("""
STRATEGY:
=========
In Modified DH, Z(i) must be the rotation axis of joint i.
The trick is to set up Frame 0 such that Z0 aligns with J1's rotation axis from the start!

WORLD COORDINATE SYSTEM (for visualization):
  X: Forward (perpendicular to robot)
  Y: Right (along arm)
  Z: Up

ROBOT FRAME 0 (aligned with J1):
  Since J1 rotates around horizontal axis perpendicular to YZ plane,
  and that axis is the X direction in world coords,
  we set Z0 = X_world = (1, 0, 0) in world coordinates.

  Frame 0:
    Origin: (0, 0, 0)
    X0 = (0, 0, 1) [world Z - up]
    Y0 = (0, 1, 0) [world Y - right]
    Z0 = (1, 0, 0) [world X - forward] <- This is J1's rotation axis!

Now let's derive DH parameters step by step:
""")

def modified_dh_matrix(theta_deg, d, a, alpha_deg):
    """Modified DH transformation matrix"""
    theta = np.radians(theta_deg)
    alpha = np.radians(alpha_deg)

    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)

    return np.array([
        [ct,      -st,     0,      a],
        [st * ca,  ct * ca, -sa,   -sa * d],
        [st * sa,  ct * sa,  ca,    ca * d],
        [0,        0,       0,      1]
    ])

# Transformation from robot Frame 0 to world coordinates
# Robot Frame 0: X0=Z_world, Y0=Y_world, Z0=X_world
# World: X, Y, Z
# Robot: Z, Y, X (in world coords)
T_world_from_robot0 = np.array([
    [0, 0, 1, 0],  # X_world = Z_robot0
    [0, 1, 0, 0],  # Y_world = Y_robot0
    [1, 0, 0, 0],  # Z_world = X_robot0
    [0, 0, 0, 1]
])

print("\nFrame 0 (Base):")
print("  Z0 = J1 rotation axis = (1,0,0) in world = X_world")
print("  Located at world origin (0, 0, 0)")

print("\n" + "-" * 100)
print("J1: Shoulder pitch (rotates around Z0)")
print("-" * 100)
print("""
J1 rotates around Z0.
At theta1=0, J1 is at world position (0, L1, H1).
In robot Frame 0 coords: (H1, L1, 0) since world(X,Y,Z) = robot(Z,Y,X)

From Frame 0 to Frame 1:
  - Rot(X0, alpha1): Rotate around X0
  - Trans(X0, a1): Translate along X0
  - Rot(Z0, theta1): Rotate around Z0 (= 0° at home)
  - Trans(Z0, d1): Translate along Z0

At home position (theta1=0):
  We need to get from robot(0,0,0) to robot(H1, L1, 0)

  If alpha1=0, a1=0, theta1=0, then we only have Trans(Z0, d1).
  This moves us to (0, 0, d1) in Frame 0.
  But we need (H1, L1, 0)!

So we need non-zero alpha1 and a1.

Let me try: alpha1 = -90°, a1 = L1, theta1 = 0, d1 = H1

After Rot(X0, -90°):
  X1 = X0 = (0, 0, 1)_world
  Y1 = Y0*cos(-90) - Z0*sin(-90) = Z0 = (1, 0, 0)_world
  Z1 = Y0*sin(-90) + Z0*cos(-90) = -Y0 = (0, -1, 0)_world
  Position still (0, 0, 0)

After Trans(X0, L1):
  Position moves along X0 = (0, 0, 1)_world by L1
  Position in world = (0, 0, L1)... wait that's wrong.

Hmm, the position is being tracked in robot frame 0, not world!
In robot Frame 0:  X0=(0,0,1)_world means translating along Z_world.
So Trans(X0, L1) in robot frame moves to (L1, 0, 0)_robot = (0, 0, L1)_world.
Still wrong!

Let me recalculate properly...

In robot Frame 0:
  X0_robot = (1, 0, 0)_robot = (0, 0, 1)_world
  Y0_robot = (0, 1, 0)_robot = (0, 1, 0)_world
  Z0_robot = (0, 0, 1)_robot = (1, 0, 0)_world

Trans(X0, L1) means: position += L1 * X0_robot = L1 * (1, 0, 0)_robot
In robot coords: (L1, 0, 0)_robot = (0, 0, L1)_world  [using transform]

No wait, I need to think in robot coordinates only during DH, then transform to world at the end.

Let me just try different parameters and test:
""")

# Try different DH parameter sets
test_params = [
    {
        'name': 'Attempt 1: alpha1=-90, a1=L1, d1=H1',
        'params': [
            {'theta_offset': 0, 'd': H1, 'a': L1, 'alpha': -90},
            {'theta_offset': 0, 'd': L2, 'a': H2, 'alpha': 0},
            {'theta_offset': 0, 'd': 0, 'a': L3, 'alpha': 0},
            {'theta_offset': 0, 'd': 0, 'a': L4, 'alpha': 0},
            {'theta_offset': 0, 'd': L5, 'a': H3, 'alpha': -90},
            {'theta_offset': 0, 'd': H4+H5, 'a': L6, 'alpha': 90},
        ]
    },
    {
        'name': 'Attempt 2: alpha1=90, a1=L1, d1=H1',
        'params': [
            {'theta_offset': 0, 'd': H1, 'a': L1, 'alpha': 90},
            {'theta_offset': 0, 'd': -H2, 'a': L2, 'alpha': 0},
            {'theta_offset': 0, 'd': 0, 'a': L3, 'alpha': 0},
            {'theta_offset': 0, 'd': H3, 'a': L4, 'alpha': 0},
            {'theta_offset': 0, 'd': -H4, 'a': L5, 'alpha': -90},
            {'theta_offset': 0, 'd': -H5+L6, 'a': 0, 'alpha': 90},
        ]
    },
]

for test in test_params:
    print(f"\n{'=' * 100}")
    print(f"TESTING: {test['name']}")
    print('=' * 100)

    # Compute forward kinematics in robot frame
    T = np.eye(4)
    transforms_robot = [T.copy()]

    for params in test['params']:
        theta = params.get('theta_offset', 0)
        d = params['d']
        a = params['a']
        alpha = params['alpha']

        T_i = modified_dh_matrix(theta, d, a, alpha)
        T = T @ T_i
        transforms_robot.append(T.copy())

    # Transform all positions to world coordinates
    print(f"\n{'Joint':<10} {'World Expected':<30} {'World Computed':<30} {'Error (m)'}")
    print("-" * 100)

    joint_names = ['Base', 'J1', 'J2', 'J3', 'J4', 'J5', 'J6']
    total_error = 0

    for i, (name, T_robot) in enumerate(zip(joint_names, transforms_robot)):
        # Transform from robot frame to world
        T_world = T_world_from_robot0 @ T_robot
        pos_world = T_world[:3, 3]

        expected = world_positions[name]
        error = np.linalg.norm(pos_world - expected)
        total_error += error

        exp_str = f"({expected[0]:.5f}, {expected[1]:.5f}, {expected[2]:.5f})"
        comp_str = f"({pos_world[0]:.5f}, {pos_world[1]:.5f}, {pos_world[2]:.5f})"
        status = "OK" if error < 0.001 else "FAIL"

        print(f"{name:<10} {exp_str:<30} {comp_str:<30} {error:.6f} {status}")

    print("-" * 100)
    print(f"Total error: {total_error:.6f} m")

    if total_error < 0.01:
        print("\n[PASS] This parameter set works!")
    else:
        print("\n[FAIL] This parameter set doesn't work")

print("\n" + "=" * 100)
