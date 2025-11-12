"""
Simple approach: Keep base frame standard (Z up) and model robot directly
"""
import numpy as np
import sys
sys.path.append('backend')

# Dimensions
L1, L2, L3, L4, L5, L6 = 0.15945, 0.0317, 0.20573, 0.19572, 0.02315, 0.02666
H1, H2, H3, H4, H5 = 0.365, 0.03403, 0.01075, 0.0402, 0.0498

# Expected positions at zero angles
expected = [
    np.array([0, 0, 0]),  # Base
    np.array([0, L1, H1]),  # J1
    np.array([0, L1+L2, H1-H2]),  # J2
    np.array([0, L1+L2+L3, H1-H2]),  # J3
    np.array([0, L1+L2+L3+L4, H1-H2+H3]),  # J4
    np.array([0, L1+L2+L3+L4+L5, H1-H2+H3-H4]),  # J5
    np.array([0, L1+L2+L3+L4+L5+L6, H1-H2+H3-H4-H5]),  # J6
]

def mdh_matrix(theta_deg, d, a, alpha_deg):
    """Modified DH transformation"""
    th = np.radians(theta_deg)
    al = np.radians(alpha_deg)
    ct, st = np.cos(th), np.sin(th)
    ca, sa = np.cos(al), np.sin(al)

    return np.array([
        [ct,      -st,     0,      a],
        [st * ca,  ct * ca, -sa,   -sa * d],
        [st * sa,  ct * sa,  ca,    ca * d],
        [0,        0,       0,      1]
    ])

def test_dh_params(params, name):
    """Test a set of DH parameters"""
    print(f"\n{'=' * 100}")
    print(f"TESTING: {name}")
    print('=' * 100)

    T = np.eye(4)
    transforms = [T.copy()]

    for p in params:
        T_i = mdh_matrix(p['theta'], p['d'], p['a'], p['alpha'])
        T = T @ T_i
        transforms.append(T.copy())

    # Compare
    print(f"\n{'Joint':<10} {'Expected':<30} {'Computed':<30} {'Error (m)'}")
    print("-" * 100)

    joints = ['Base', 'J1', 'J2', 'J3', 'J4', 'J5', 'J6']
    total_error = 0

    for i, (name, T, exp) in enumerate(zip(joints, transforms, expected)):
        pos = T[:3, 3]
        error = np.linalg.norm(pos - exp)
        total_error += error

        exp_str = f"({exp[0]:.5f}, {exp[1]:.5f}, {exp[2]:.5f})"
        pos_str = f"({pos[0]:.5f}, {pos[1]:.5f}, {pos[2]:.5f})"
        status = "OK  " if error < 0.001 else "FAIL"

        print(f"{name:<10} {exp_str:<30} {pos_str:<30} {error:.6f} {status}")

    print("-" * 100)
    print(f"Total error: {total_error:.6f} m - {'[PASS]' if total_error < 0.01 else '[FAIL]'}")

    if total_error < 0.01:
        print("\nDH Parameters:")
        print(f"{'Joint':<8} {'theta':<10} {'d':<12} {'a':<12} {'alpha':<10}")
        print("-" * 60)
        for i, p in enumerate(params, 1):
            print(f"J{i:<7} {p['theta']:<10.2f} {p['d']:<12.5f} {p['a']:<12.5f} {p['alpha']:<10.2f}")

    return total_error

print("=" * 100)
print("SYSTEMATIC DH PARAMETER DERIVATION")
print("=" * 100)

print("""
APPROACH:
--------
Standard base frame: X forward, Y right, Z up

Analysis of zero-position movements:
  Base -> J1: (0, L1, H1) = move right by L1, up by H1
  J1 -> J2: (0, L2, -H2) = move right by L2, down by H2
  J2 -> J3: (0, L3, 0) = move right by L3
  J3 -> J4: (0, L4, H3) = move right by L4, up by H3
  J4 -> J5: (0, L5, -H4) = move right by L5, down by H4
  J5 -> J6: (0, L6, -H5) = move right by L6, down by H5

Key observation: All movement is in YZ plane (X always 0).

Joint rotation axes (from user):
  J1: Horizontal (perpendicular to YZ) = X axis
  J2, J3, J4: Vertical-ish (need to allow YZ motion)
  J5, J6: Wrist joints

For J1 rotating around X:
  - Z1 should point along X
  - This requires alpha rotation

Let's try a systematic approach:
""")

# Attempt 3: Proper frame assignment
# J1 rotates around X, so Z1 should be along X
# After frame 1, subsequent joints rotate to move in YZ plane

attempt3 = [
    {'theta': 0, 'd': 0, 'a': 0, 'alpha': 90},  # J1: Rotate frame so Z1->X
    {'theta': 0, 'd': H1, 'a': L1, 'alpha': -90},  # J2: Position and rotate back
    {'theta': 0, 'd': -H2, 'a': L2, 'alpha': 0},  # J3
    {'theta': 0, 'd': 0, 'a': L3, 'alpha': 0},  # J4
    {'theta': 0, 'd': H3, 'a': L4, 'alpha': 0},  # J5
    {'theta': 0, 'd': -H4, 'a': L5, 'alpha': 90},  # J6
    {'theta': 0, 'd': L6-H5, 'a': 0, 'alpha': 0},  # EE
]
test_dh_params(attempt3, "Attempt 3")

# Attempt 4: Different ordering
attempt4 = [
    {'theta': 90, 'd': L1, 'a': H1, 'alpha': 90},  # J1
    {'theta': -90, 'd': 0, 'a': 0, 'alpha': 0},  # J2
    {'theta': 0, 'd': L2-H2, 'a': 0, 'alpha': 0},  # J3
    {'theta': 0, 'd': L3, 'a': 0, 'alpha': 0},  # J4
    {'theta': 0, 'd': L4+H3, 'a': 0, 'alpha': -90},  # J5
    {'theta': 0, 'd': 0, 'a': 0, 'alpha': 90},  # J6
    {'theta': 0, 'd': L5+L6-H4-H5, 'a': 0, 'alpha': 0},  # EE
]
test_dh_params(attempt4, "Attempt 4")

# Attempt 5: Think of it as vertical base with horizontal J1
attempt5 = [
    {'theta': 0, 'd': H1, 'a': L1, 'alpha': 90},  # J1
    {'theta': -90, 'd': 0, 'a': 0, 'alpha': -90},  # J2: Correct orientation
    {'theta': 0, 'd': L2-H2, 'a': 0, 'alpha': 0},  # J3
    {'theta': 0, 'd': L3, 'a': 0, 'alpha': 0},  # J4
    {'theta': 0, 'd': L4+H3-H4, 'a': 0, 'alpha': 0},  # J5
    {'theta': 0, 'd': L5+L6-H5, 'a': 0, 'alpha': 0},  # J6
]
test_dh_params(attempt5, "Attempt 5")

print("\n" + "=" * 100)
print("Trying more combinations...")
print("=" * 100)

# Attempt 6-20: Systematic search
for alpha1 in [0, 90, -90]:
    for swap_a_d in [False, True]:
        name = f"alpha1={alpha1}, swap={'yes' if swap_a_d else 'no'}"

        if swap_a_d:
            p = [
                {'theta': 0, 'd': L1, 'a': H1, 'alpha': alpha1},  # J1
                {'theta': -90 if alpha1 != 0 else 0, 'd': L2, 'a': -H2, 'alpha': 0},
                {'theta': 0, 'd': L3, 'a': 0, 'alpha': 0},
                {'theta': 0, 'd': L4, 'a': H3, 'alpha': 0},
                {'theta': 0, 'd': L5, 'a': -H4, 'alpha': 0},
                {'theta': 0, 'd': L6, 'a': -H5, 'alpha': 0},
            ]
        else:
            p = [
                {'theta': 0, 'd': H1, 'a': L1, 'alpha': alpha1},
                {'theta': -90 if alpha1 != 0 else 0, 'd': -H2, 'a': L2, 'alpha': 0},
                {'theta': 0, 'd': 0, 'a': L3, 'alpha': 0},
                {'theta': 0, 'd': H3, 'a': L4, 'alpha': 0},
                {'theta': 0, 'd': -H4, 'a': L5, 'alpha': 0},
                {'theta': 0, 'd': -H5, 'a': L6, 'alpha': 0},
            ]

        err = test_dh_params(p, name)
        if err < 0.01:
            print("\n" + "!" * 100)
            print("FOUND SOLUTION!")
            print("!" * 100)
            break

print("\n" + "=" * 100)
