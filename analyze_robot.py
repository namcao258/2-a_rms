"""
Analyze robot structure to derive correct Modified DH parameters
"""
import numpy as np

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
positions = {
    'Base': np.array([0, 0, 0]),
    'J1': np.array([0, 0.15945, 0.365]),
    'J2': np.array([0, 0.19115, 0.33097]),
    'J3': np.array([0, 0.39688, 0.33097]),
    'J4': np.array([0, 0.5926, 0.34172]),
    'J5': np.array([0, 0.61575, 0.30152]),
    'J6': np.array([0, 0.64241, 0.25172]),
}

print("=" * 80)
print("ROBOT STRUCTURE ANALYSIS")
print("=" * 80)

print("\nPosition vectors at zero angles:")
for name, pos in positions.items():
    print(f"{name:<10} = [{pos[0]:8.5f}, {pos[1]:8.5f}, {pos[2]:8.5f}]")

print("\n" + "=" * 80)
print("DISPLACEMENT VECTORS (each joint to next):")
print("=" * 80)

joint_names = list(positions.keys())
for i in range(len(joint_names) - 1):
    from_joint = joint_names[i]
    to_joint = joint_names[i + 1]
    displacement = positions[to_joint] - positions[from_joint]
    distance = np.linalg.norm(displacement)

    print(f"\n{from_joint} -> {to_joint}:")
    print(f"  Displacement: [{displacement[0]:8.5f}, {displacement[1]:8.5f}, {displacement[2]:8.5f}]")
    print(f"  Distance:     {distance:.5f} m")

    # Suggest parameters
    print(f"  dx={displacement[0]:.5f}, dy={displacement[1]:.5f}, dz={displacement[2]:.5f}")

print("\n" + "=" * 80)
print("FRAME ASSIGNMENT ANALYSIS:")
print("=" * 80)

print("""
For Modified DH, we need to assign frames such that:
- Zi axis is the rotation axis of joint i
- Xi axis connects Zi to Zi+1 (common perpendicular)

Given that all X coordinates are 0 and motion is primarily along Y with some Z:

Frame 0 (Base):
  - Z0: Up (0, 0, 1) - since all movements have Z component
  - X0: Out (1, 0, 0)
  - Y0: Right (0, 1, 0) - primary motion direction

J1 rotates around horizontal axis (to pitch the arm up/down):
  - Z1 should be perpendicular to the arm's swing direction
  - Since arm moves in YZ plane, Z1 should point along X axis (1, 0, 0)

J2, J3, J4 rotate around vertical-like axes (parallel to each other):
  - These joints swing the arm in a plane
  - Z2, Z3, Z4 should be parallel to each other

J5 rotates the wrist:
  - Z5 perpendicular to the arm

J6 rotates end-effector:
  - Z6 along the end-effector axis
""")

print("\n" + "=" * 80)
print("KEY INSIGHT:")
print("=" * 80)
print("""
The robot structure suggests:
1. Base -> J1: Pure translation (0, L1, H1)
2. J1 is a shoulder pitch joint (rotates around X axis)
3. J2-J4 are elbow/wrist joints (parallel rotation axes)
4. J5-J6 are wrist roll/pitch joints

This is similar to an anthropomorphic arm where:
- J1 = shoulder pitch (nods forward/back)
- J2 = elbow (bends)
- J3 = wrist bend
- J4 = another wrist joint
- J5 = wrist roll
- J6 = end-effector rotation
""")
