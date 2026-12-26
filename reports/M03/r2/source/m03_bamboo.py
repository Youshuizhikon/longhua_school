"""Courtyard bamboo in metres. One reusable culm with articulated branches.

The origin is at the ground contact. +X marks the outward growth direction.
The leaf faces use two-sided materials. All variation is local to the seed.
"""
from math import cos, sin, sqrt, pi
from random import Random
from m02_mesh import Mesh


def _offset(point, angle, distance, dz):
    return (point[0] + distance*cos(angle), point[1] + distance*sin(angle), point[2] + dz)


def _tube(mesh, points, radii, sides, materials, upright=False):
    """Shared rings. The main culm includes raised node collars in its profile."""
    if upright:
        u, v = (1, 0, 0), (0, 1, 0)
    else:
        x, y, z = (a-b for a, b in zip(points[-1], points[0]))
        reach = sqrt(x*x + y*y)
        length = sqrt(reach*reach + z*z)
        u = (-y/reach, x/reach, 0)
        v = (-x*z/(length*reach), -y*z/(length*reach), reach/length)
    ring = [tuple(a*cos(i*2*pi/sides) + b*sin(i*2*pi/sides) for a, b in zip(u,v))
            for i in range(sides)]
    for index, (point, radius) in enumerate(zip(points, radii)):
        start = len(mesh.v)
        for direction in ring:
            mesh.v.append(tuple(p + radius*d for p,d in zip(point, direction)))
        if not index:
            continue
        for i in range(sides):
            a,b = start+i, start+(i+1)%sides
            mesh.f.append((a-sides, b-sides, b, a))
            mesh.m.append(materials[index-1])
            mesh.smooth.append(True)
    if upright:
        mesh.f.extend([tuple(reversed(range(sides))), tuple(range(start,start+sides))])
        mesh.m.extend(['Culm', 'Culm'])
        mesh.smooth.extend([False, False])


def _leaf(mesh, base, angle, length, grade, key, rand):
    """Two folded halves and a long arching tip, with a slightly twisted rib."""
    half_width = length * rand(.079, .123)
    knee = rand(.31, .46)
    curl = rand(.105, .37)
    roll = rand(-.88, .88)
    shoulder = _offset(base, angle, length*knee, length*(grade*knee + curl*.34))
    tip = _offset(base, angle+rand(-.12,.12), length, length*(grade-curl))
    rib = _offset(shoulder, angle, .035*length, half_width*.24)
    wings = [_offset(shoulder, angle + pi*.5, s*half_width*cos(roll), s*half_width*sin(roll))
             for s in (1,-1)]
    i = len(mesh.v)
    mesh.v.extend([base, wings[1], tip, wings[0], rib])
    for j in range(4):
        mesh.f.append((i+j, i+(j+1)%4, i+4))
        mesh.m.append(key)
        mesh.smooth.append(False)


def bamboo(seed):
    """Return one Mesh. Seeds 0..5 are intended as a shared six-variant set."""
    rng = Random(8307 + int(seed))
    rand = rng.uniform
    mesh = Mesh()
    # Internodes shorten towards the tip. The lowest 3–6 bear no branches.
    count = rng.randint(14,17)
    intervals = [rand(.90,1.12)*(1 - .42*(i/count)**2) for i in range(count)]
    height = rand(4.39, 5.29)
    bow = rand(.30,.84)
    sway = rand(-.23,.23)
    radius = rand(.0125,.019)
    def axis(t):
        return (bow*t*(.22+.78*t), sway*t*sin(3.7*t), height*t)

    joints, centers, radii, bark = [], [axis(0)], [radius], []
    total = sum(intervals)
    for i in range(count):
        t = sum(intervals[:i+1])/total
        r = radius*(1-.85*t**1.8)
        for delta, scale, material in ((-.016,1.,'Culm'),(-.011,1.21,'Node'),(0.,1.07,'Node')):
            centers.append(axis(t+delta/height))
            radii.append(r*scale)
            bark.append(material)
        joints.append((axis(t), t))
    _tube(mesh, centers, radii, 6, bark, upright=True)

    # Alternating branch buds. Leave air between individual sprays.
    phase = rand(-pi,pi)
    twist = rand(-.42,.42)
    spray_counts = [3,3,4,4,4,4,5,4,4,4,3]
    leaf_counts = [7,8,9,10]*10 + [8,9]
    rng.shuffle(leaf_counts)
    for i, (root, t) in enumerate(joints[-11:]):
        axis_angle = phase + (pi + twist)*i + rand(-.64,.64)
        width_factor = .31 + .69*sin(pi*(i+2)/12)**.76
        span = width_factor * rand(.57,.92)
        rise = rand(.30,.61) * (1.1-.62*t)
        sag = span * rand(.16,.38)
        arch = [_offset(root, axis_angle + .16*sin(pi*f), span*f,
                        rise*f + sag*(1.3*f-1.15*f*f)) for f in (0,.20,.45,.74,1)]
        _tube(mesh, arch, [.0064,.005,.004,.0028,.0012], 3, ['Twig']*4)
        n = spray_counts[i]
        side = rng.choice((-1,1))
        for j in range(n):
            node = arch[4 if j==n-1 else min(3,1+j)]
            az = axis_angle + (side*(-1)**j*rand(.48,1.30) if j<n-1 else rand(-.24,.24))
            reach = rand(.25,.45) * (.52+.48*width_factor)
            dz = reach*rand(-.31,.68) + (.045 if i>7 else 0)
            elbow = _offset(node, az, reach*.46, dz*.56 + reach*.125)
            end = _offset(node, az + rand(-.2,.2), reach, dz)
            _tube(mesh, [node, elbow, end], [.0028,.0019,.0007], 3, ['Twig']*2)
            tint = int(rand(.25,2.45) + t*.86)
            count_leaf = leaf_counts.pop()
            for k in range(count_leaf):
                f = .12 + .88*k/(count_leaf-1)
                a,b = (node,elbow) if f<.5 else (elbow,end)
                weight = 2*f if f<.5 else 2*f-1
                base = tuple(x + (y-x)*weight for x,y in zip(a,b))
                ang = az + side*(-1)**k * ((1.-f)*rand(.59,1.30)+rand(.04,.33))
                grade = dz/reach*.54 + rand(-.36,.42) - .31*f
                size = rand(.170,.269) * (1-.34*f**3)
                value = min(3,max(0,tint+rng.choice([-1,0,0,0,1])))
                _leaf(mesh, base, ang, size, grade, 'Leaf'+str(value), rand)
    assert not leaf_counts
    assert len(mesh.f)==len(mesh.m)==len(mesh.smooth)
    assert sum(len(face)-2 for face in mesh.f) <= 2900
    return mesh
