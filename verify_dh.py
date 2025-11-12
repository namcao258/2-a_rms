"""
Verify Modified DH parameters against expected joint positions
"""
import numpy as np
import sys
sys.path.append('backend')

from backend.utils.dh_transform import dh_matrix_modified, forward_kinematics

# Robot dimensions (in meters)
L1 = 0.15945
L2 = 0.0317
L3 = 0.20573
L4 = 0.19572
L5 = 0.02315
L6 = 0.02666
H1 = 0.365
H2 = 0.03403
H3 = 0.01075
H4 = 0.0402
H5 = 0.0498

# Expected positions when all angles = 0
expected_positions = [
    [0, 0, 0],  # Base
    [0, 0.15945, 0.365],  # J1
    [0, 0.19115, 0.33097],  # J2
    [0, 0.39688, 0.33097],  # J3
    [0, 0.5926, 0.34172],  # J4
    [0, 0.61575, 0.30152],  # J5
    [0, 0.64241, 0.25172],  # J6
]

# Modified DH parameters
dh_params = [
    {'theta_offset': 0, 'd': 0.365, 'a': 0, 'alpha': 0},  # J1
    {'theta_offset': -90, 'd': 0.03403, 'a': 0.15945, 'alpha': 90},  # J2
    {'theta_offset': 0, 'd': 0, 'a': 0.20573, 'alpha': 0},  # J3
    {'theta_offset': 0, 'd': 0, 'a': 0.19572, 'alpha': 0},  # J4
    {'theta_offset': -90, 'd': 0.01075, 'a': 0, 'alpha': -90},  # J5
    {'theta_offset': 0, 'd': L5 + H4 + H5 + L6, 'a': 0, 'alpha': 90},  # J6 (includes EE)
]

# Joint angles (all zero)
joint_angles = [0, 0, 0, 0, 0, 0]

# Compute forward kinematics
transforms, end_effector = forward_kinematics(dh_params, joint_angles)

# Extract positions
computed_positions = []
for T in transforms:
    pos = T[:3, 3].tolist()
    computed_positions.append(pos)

# Compare
print("=" * 80)
print("VERIFICATION OF MODIFIED DH PARAMETERS")
print("=" * 80)
print("\nJoint angles: all 0°\n")

print(f"{'Joint':<10} {'Expected Position':<35} {'Computed Position':<35} {'Error (m)'}")
print("-" * 100)

total_error = 0
for i, (expected, computed) in enumerate(zip(expected_positions, computed_positions)):
    joint_name = f"J{i}" if i > 0 else "Base"
    expected_str = f"({expected[0]:.5f}, {expected[1]:.5f}, {expected[2]:.5f})"
    computed_str = f"({computed[0]:.5f}, {computed[1]:.5f}, {computed[2]:.5f})"

    # Calculate error
    error = np.sqrt(sum((e - c)**2 for e, c in zip(expected, computed)))
    total_error += error

    error_str = f"{error:.6f}"
    status = "OK" if error < 0.001 else "FAIL"

    print(f"{joint_name:<10} {expected_str:<35} {computed_str:<35} {error_str} {status}")

print("-" * 100)
print(f"Total error: {total_error:.6f} m")

if total_error < 0.01:
    print("\n[PASS] VERIFICATION PASSED! DH parameters are correct.")
else:
    print("\n[FAIL] VERIFICATION FAILED! DH parameters need adjustment.")

print("\n" + "=" * 80)
