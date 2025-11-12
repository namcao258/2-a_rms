"""
Derive correct Modified DH parameters for the robot

Key observations:
1. At zero angles, all joints lie in the YZ plane (X=0 for all)
2. J1 rotates around horizontal axis (Z1 along X direction)
3. J2-J4 rotate around parallel axes
4. J5-J6 are wrist joints

Modified DH convention:
- Zi = rotation axis of joint i
- Xi-1 = common perpendicular from Zi-1 to Zi
- Transform from frame i-1 to i:
  T = Rot(X(i-1), alpha(i)) * Trans(X(i-1), a(i)) * Rot(Z(i), theta(i)) * Trans(Z(i), d(i))
"""

import numpy as np

# Dimensions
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

print("=" * 80)
print("DERIVING CORRECT MODIFIED DH PARAMETERS")
print("=" * 80)

print("""
FRAME ASSIGNMENT:

Frame 0 (Base):
  Origin: (0, 0, 0)
  X0: Forward (1, 0, 0) - perpendicular to robot plane
  Y0: Right (0, 1, 0) - along arm direction
  Z0: Up (0, 0, 1)

Frame 1 (J1 - shoulder pitch):
  Origin: (0, L1, H1) = (0, 0.15945, 0.365)
  Z1: Rotation axis = X direction = (1, 0, 0) [horizontal, perpendicular to YZ plane]
  J1 rotates around Z1, causing arm to swing in YZ plane

  To get from Frame 0 to Frame 1 at theta1=0:
  - Need to translate along Y0 by L1
  - Need to translate along Z0 by H1
  - Need to rotate frame so Z1 points along X0

  Modified DH for J1:
  - a1 (translate along X0): 0
  - alpha1 (rotate around X0): 90° (makes Z1 point along X0)
  - theta1: 0° (variable, rotation around Z1)
  - d1 (translate along Z1): Need to achieve (0, L1, H1)

  After Rot(X0, 90°), the frame becomes:
    X1: still (1, 0, 0)
    Y1: (0, 0, 1) [was Z0]
    Z1: (0, -1, 0) [was -Y0]
  Wait, that's wrong!

Let me reconsider...

Actually, if Z1 needs to point along X (forward), and initially Z0 points up:
  Rot(Y0, 90°) would make Z0 point forward (along X)
  But Modified DH uses Rot(X, alpha) not Rot(Y, alpha)

Let me think differently:

After Rot(X0, 90°):
  X1 = X0 = (1, 0, 0)
  Y1 = Y0*cos(90) - Z0*sin(90) = -Z0 = (0, 0, -1)
  Z1 = Y0*sin(90) + Z0*cos(90) = Y0 = (0, 1, 0)

So Z1 points along Y direction (right). That makes sense!

Then Trans(X0, 0) does nothing.
Then Rot(Z1, 0) does nothing (theta1=0).
Then Trans(Z1, d1) moves along Z1=(0,1,0) by d1, giving (0, d1, 0).

But we need to get to (0, L1, H1)!

The issue: I forgot that Modified DH also includes the initial translation!
Wait, no... Let me re-read Modified DH carefully.

Actually, the problem is I'm misunderstanding the frame setup. Let me try a different approach.
""")

print("\n" + "=" * 80)
print("ALTERNATIVE APPROACH: Work backwards from positions")
print("=" * 80)

print("""
Strategy: Set up frames such that the transformation naturally produces
the observed positions.

At zero angles:
- J1 at (0, L1, H1)
- J1 rotates around X axis (perpendicular to YZ plane)

So Z1 should be along X: Z1 = (1, 0, 0)

From Frame 0 to Frame 1:
  We go from origin (0,0,0) to (0, L1, H1) with Z1 pointing along X.

In Modified DH, to make Z point along X from pointing along Z:
  - Rotate around X by 90° makes: Y->Z, Z->-Y (wait, still wrong)
  - Rotate around Y by 90° makes: X->-Z, Z->X  (this is it! But DH uses X rotation...)

The issue is that Modified DH only allows alpha rotation around X(i-1), not Y(i-1).

So I need to set up Frame 0 differently, OR use a different sequence.

ACTUAL SOLUTION:
Looking at most robot manipulators, the FIRST joint is often special.
What if J1 is actually a ROTARY BASE (like a turntable)?

Re-reading user's description: "J1 xoay vai quanh trục ngang"
"J1 rotates shoulder around horizontal axis"

Hmm, but user also said all joints are at X=0 when angles=0.
This means J1 doesn't cause X motion!

So J1 rotates around an axis perpendicular to the YZ plane.
That axis is X.

For Modified DH:
  If I want Z1 to point along +X direction:
  - Start with Z0 pointing +Z (up)
  - I need Z1 = +X = (1, 0, 0)

The transformation sequence is:
  1. Rot(X(i-1), alpha): Rotate around X(i-1)
  2. Trans(X(i-1), a): Translate along X(i-1)
  3. Rot(Z(i), theta): Rotate around Z(i)
  4. Trans(Z(i), d): Translate along Z(i)

If Z0=(0,0,1) and I want Z1=(1,0,0):
  After Rot(X, 90°): Y'=(0,0,1), Z'=(0,-1,0) - Not X!
  After Rot(X, -90°): Y'=(0,0,-1), Z'=(0,1,0) - Still not X!

The issue: Rotating around X can never make Z point along X!
  Rot(X, α) keeps X fixed and rotates Y,Z in YZ plane.

So how do serial manipulators handle this?

INSIGHT: The standard practice is:
  - Frame 0 has Z0 along J1's rotation axis!
  - NOT always "Z pointing up"

Let me redefine Frame 0:

Frame 0 (Base, reoriented):
  Origin: (0, 0, 0)
  Z0: Along J1 rotation axis = (1, 0, 0) [horizontal, forward]
  X0: (0, 0, 1) [up]
  Y0: (0, 1, 0) [right]

Then J1 rotates around Z0, which is already along X in world coordinates!
""")
