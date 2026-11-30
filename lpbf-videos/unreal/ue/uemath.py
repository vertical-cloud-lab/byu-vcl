"""Plain-Python maths shared by the cook step (on the runner) and the Unreal build script.

Unreal's embedded Python has no numpy, so everything the build script computes per key lives here, and
unreal/check.py tests these same functions against numpy on the runner.

Frames
------
record   millimetres, right-handed, z up (PR 318's Scene).
ideal    what an Unreal actor would hold if the mesh importer mapped a mesh-local point p (mm) to
         q = (0.1 px, -0.1 py, 0.1 pz): centimetres, left-handed, z up. cook.py writes every key in this frame.
actual   what the importer really did: q' = a * P @ q, with P a signed permutation and a > 0. calibrate() reads
         a and P off the bounds of a calibration box that travels through the same import as every mesh, and
         correct() turns an ideal key into the one to give the actor. If the importer does what is expected,
         a = 1 and P is the identity, and correct() changes nothing.

Rotations are 3 x 3, row-major lists of 9, acting on column vectors: column j is where the local axis j points.
"""
import math

CALIB_MM = (100.0, 200.0, 300.0)                 # the calibration box, mesh-local millimetres, from the origin
CALIB_IDEAL = (10.0, -20.0, 30.0)                # its far corner in the ideal frame, cm


def rotator(m):
    """(roll, pitch, yaw) in degrees, Unreal's FRotator convention, of a proper rotation matrix (row-major 9).

    Unreal builds the matrix from a rotator as
        X axis = (CP*CY, CP*SY, SP)
        Y axis = (SR*SP*CY - CR*SY, SR*SP*SY + CR*CY, -SR*CP)
        Z axis = (-(CR*SP*CY + SR*SY), CY*SR - CR*SP*SY, CR*CP)
    """
    # Re-orthonormalize first (Gram-Schmidt, X then Y). The records hold float32 matrices, and near pitch +-90 deg
    # the yaw read from the X axis and the roll read from the Y and Z axes stop agreeing with each other unless the
    # axes are exactly orthogonal: an upright part then came back 0.1-0.2 mm off (issue 444, video 4b's wand).
    xx, xy, xz = m[0], m[3], m[6]
    yx, yy, yz = m[1], m[4], m[7]
    n = math.sqrt(xx * xx + xy * xy + xz * xz) or 1.0
    xx, xy, xz = xx / n, xy / n, xz / n
    d = yx * xx + yy * xy + yz * xz
    yx, yy, yz = yx - d * xx, yy - d * xy, yz - d * xz
    n = math.sqrt(yx * yx + yy * yy + yz * yz) or 1.0
    yx, yy, yz = yx / n, yy / n, yz / n
    zz = xx * yy - xy * yx                        # Z = X x Y, its z component
    cp = math.hypot(xx, xy)
    pitch = math.atan2(xz, cp)
    # With exactly orthogonal axes these two are an exact inverse for any cp > 0, however small. The old cut-off at
    # |sin(pitch)| 0.999999 treated anything within 0.08 deg of vertical as vertical: up to 1.7 mm off over 1 m.
    if cp > 1e-9:
        yaw = math.atan2(xy, xx)
        roll = math.atan2(-yz, zz)
    else:                                         # looking straight up or down: yaw and roll are one angle
        yaw = 0.0
        roll = math.atan2(yx * (1.0 if xz > 0 else -1.0), yy)
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)


def matrix_from_rotator(roll, pitch, yaw):
    """The inverse of rotator(): row-major 9, columns are the X, Y and Z axes."""
    sr, cr = math.sin(math.radians(roll)), math.cos(math.radians(roll))
    sp, cp = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
    sy, cy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    x = (cp * cy, cp * sy, sp)
    y = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp)
    z = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    return [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]]


def calibrate(mn, mx, tol=0.03):
    """(a, P) from the imported calibration box's bounds (min and max corners, Unreal units).

    P is a list of three (source axis, sign): actual axis i = a * sign * ideal axis `source`.
    Raises ValueError if the box did not come through as an axis-aligned box with a corner at the origin."""
    ends = []
    for i in range(3):
        lo, hi = float(mn[i]), float(mx[i])
        size = hi - lo
        if size <= 0:
            raise ValueError("calibration box is flat along axis %d: %r %r" % (i, mn, mx))
        if abs(lo) <= tol * size:
            ends.append(hi)
        elif abs(hi) <= tol * size:
            ends.append(lo)
        else:
            raise ValueError("calibration box has no corner at the origin along axis %d (%.4g..%.4g): "
                             "the importer moved the pivot" % (i, lo, hi))
    order = sorted(range(3), key=lambda i: abs(ends[i]))          # smallest extent is the ideal x, then y, then z
    ratios = [abs(ends[order[j]]) / abs(CALIB_IDEAL[j]) for j in range(3)]
    a = sum(ratios) / 3.0
    if max(abs(r - a) for r in ratios) > tol * a:
        raise ValueError("calibration box is not 1 : 2 : 3 after import: extents %r" % (ends,))
    P = [None, None, None]
    for j in range(3):
        i = order[j]
        P[i] = (j, 1.0 if (ends[i] > 0) == (CALIB_IDEAL[j] > 0) else -1.0)
    return a, P


def is_identity(a, P, tol=0.03):
    return abs(a - 1.0) <= tol and all(P[i] == (i, 1.0) for i in range(3))


def correct(rot, scale, a, P):
    """An ideal key's rotation and scale -> the ones to give an actor whose mesh came in as q' = a P q.

    T_lin = R S (aP)^-1 = (R P^T) (P S P^T) / a. P S P^T is S with its entries permuted; R P^T has R's columns
    permuted and signed. If P mirrors, one axis of the result is flipped and its scale made negative."""
    r = [0.0] * 9
    s = [0.0] * 3
    det = 1.0
    for i in range(3):                            # column i of R P^T = sign_i * column source_i of R
        j, sg = P[i]
        det *= sg
        for row in range(3):
            r[row * 3 + i] = sg * rot[row * 3 + j]
        s[i] = scale[j] / a
    # parity of the permutation
    perm = [P[0][0], P[1][0], P[2][0]]
    if perm in ([0, 2, 1], [2, 1, 0], [1, 0, 2]):
        det = -det
    if det < 0:                                   # improper: flip the local x axis and carry the sign in the scale
        for row in range(3):
            r[row * 3] = -r[row * 3]
        s[0] = -s[0]
    return r, s


def apply_actor(loc, rot, scale, q):
    """World point of mesh-local point q under an actor transform (location, rotation matrix, scale)."""
    v = [q[0] * scale[0], q[1] * scale[1], q[2] * scale[2]]
    return [loc[k] + rot[k * 3] * v[0] + rot[k * 3 + 1] * v[1] + rot[k * 3 + 2] * v[2] for k in range(3)]


def focal_length(vfov_deg, sensor_height):
    """Focal length (mm) that gives a vertical field of view of vfov_deg on a sensor of that height."""
    return (sensor_height / 2.0) / math.tan(math.radians(vfov_deg) / 2.0)
