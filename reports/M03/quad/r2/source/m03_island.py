"""M03 review court, in local metres. WEB_SZNEWS_07 and VID1080_148s.

All placements are provisional. Structural units and scatter have local origins.
The caller owns materials and instance caching. The grass and rock placement
leaves the five bamboo root centres clear. No image or Blender dependency.
"""
from math import atan2, cos, hypot, pi, sin, tan
from random import Random
from m02_mesh import Mesh


BED = ((3.30, 3.50), (14.70, 3.50), (9., 12.60))
RADIUS = .80
GRADE = .32
ROOTS = ((6.6, 5.45), (9.25, 6.1), (10.3, 7.55), (8.7, 8.45), (11.55, 5.05))
LAMP = (9., 10.9)


def _corners(bed=BED, radius=RADIUS):
    """CCW circular fillets. Negative normals point towards the bed centre."""
    for i, (x, y) in enumerate(bed):
        a, b = bed[i-1]
        c, d = bed[(i+1) % len(bed)]
        t = atan2(y-b, x-a)
        turn = (atan2(d-y, c-x) - t) % (2*pi)
        trim = radius * tan(turn/2)
        yield (x - trim*cos(t) - radius*sin(t),
               y - trim*sin(t) + radius*cos(t), t-pi/2, turn)


def _arc(c, u, radius=RADIUS):
    x, y, a, da = c
    return (x + radius*cos(a+u*da), y + radius*sin(a+u*da), a+u*da)


def _outline(bed=BED, radius=RADIUS):
    corners = list(_corners(bed, radius))
    for i, c in enumerate(corners):
        # Turn-dependent radius cuts and wider ashlar on each flat run.
        steps=15 if len(bed)==3 else 10
        for j in range(steps):
            yield _arc(c, j/steps, radius)
        x, y, a = _arc(c, 1, radius)
        xx, yy, _ = _arc(corners[(i+1) % len(corners)], 0, radius)
        count = round(hypot(xx-x, yy-y)/.635)
        for k in range(count):
            yield (x+(xx-x)*k/count, y+(yy-y)*k/count, a)


def _wall(bed=BED, radius=RADIUS):
    """A continuous stepped section. Shared edges seal both sides of joints."""
    m = Mesh()
    # Outward to inward. The cap projects beyond both the wall and inner lip.
    section = ((.010, 0.), (.010, .022), (0., .026), (0., .343),
               (.006, .346), (.006, .352), (-.011, .352),
               (-.011, .416), (-.007, .420), (.166, .420),
               (.170, .416), (.170, .352), (.157, .352), (.157, GRADE))
    inks = (['Mortar', 'BedWall', 'BedWall', 'BedWall', 'Mortar']
            + ['BedCap']*7 + ['BedWall'])
    # Each station starts a narrow grey joint. Interpolate angular normals on
    # the shortest arc at the 2 pi seam.
    points = list(_outline(bed, radius))
    rings = []
    for (x,y,a), (u,v,b) in zip(points, points[1:]+points[:1]):
        t = .003/hypot(u-x, v-y)
        th = a + t*((b-a+pi) % (2*pi)-pi)
        rings.extend([(x,y,a), (x+t*(u-x), y+t*(v-y), th)])
    n = len(section)
    for x, y, a in rings:
        for offset, z in section:
            m.v.append((x-offset*cos(a), y-offset*sin(a), z))

    def face(indices, ink):
        m.f.append(tuple(indices))
        m.m.append(ink)
        m.smooth.append(False)

    for i in range(len(rings)):
        a = i*n
        b = (i+1) % len(rings) * n
        for j, ink in enumerate(inks):
            face((a+j, b+j, b+j+1, a+j+1), 'Mortar' if not i%2 else ink)
    face(range(n-1, len(m.v), n), 'Gravel')
    face(range(len(m.v)-n, -1, -n), 'BedWall')
    return m


def _boulder(seed):
    """Faceted outcrop with sloping cleavage planes and an embedded foot."""
    m = Mesh()
    rng = Random(seed)
    planes = []
    for i in range(9):
        a = (i + rng.uniform(-.27, .27))*2*pi/9
        planes.append((cos(a), sin(a), rng.uniform(-.3, .5), rng.uniform(.78, 1.01)))
    planes.extend([( .19, -.42, 1., .89), (-.38, .16, 1., .89), (.66, .31, .89, .87)])
    sides, bands = 29, 15
    for j in range(bands+1):
        for i in range(1 if j in (0, bands) else sides):
            a = (i+.3*(j%2)+rng.uniform(-.12,.12))*2*pi/sides
            lat = -.61+(pi/2+.61)*j/bands
            x, y, z = cos(a)*cos(lat), sin(a)*cos(lat), sin(lat)
            r = 1/max(1., max((x*nx+y*ny+z*nz)/d for nx, ny, nz, d in planes))
            r += .033*sin(9*x+5*y)*sin(7*y-4*z)+rng.uniform(-.026, .026)
            m.v.append((r*x+.15*z, r*y-.12*z, .105+r*z if j else -.20))
    # Bottom closes within the gravel volume. Keep it shallow even on a tall stone.
    m.v[0] = (0., 0., -.20)
    for i, (x,y,z) in enumerate(m.v):
        if z < 0:
            m.v[i] = (x, y, z*.32)

    def face(inds):
        x,y,z = [sum(m.v[i][k] for i in inds)/3 for k in range(3)]
        value = sin(11*x + 6*y - 4*z + .85*sin(12*y+3*z)) + .42*sin(17*y+5*x+7*z)
        m.f.append(inds)
        m.m.append('Rock1' if value>.79 else 'Rock0')
        m.smooth.append(True)

    for i in range(sides):
        j = (i+1) % sides
        face((0, 1+j, 1+i))
        for k in range(bands-2):
            a, b = 1+sides*k+i, 1+sides*k+j
            if k%2:
                face((a, b, b+sides))
                face((a, b+sides, a+sides))
            else:
                face((a, b, a+sides))
                face((b, b+sides, a+sides))
        a = 1+(bands-2)*sides
        face((a+i, a+j, len(m.v)-1))
    return m


def _pebbles(seed, w, h):
    """A small triangular patch with blue-noise spacing and buried bases."""
    rng = Random(seed)
    mesh = Mesh()
    points = []
    for _ in range(1400):
        x = rng.uniform(0, w)
        y = rng.uniform(.036, h)
        if abs(x-w/2) > w/2*(1-y/h)-.043:
            continue
        size = rng.uniform(.022, .045)
        if any(hypot(x-u, y-v) < .008+.96*(size+r) for u, v, r in points):
            continue
        points.append((x, y, size))
        if len(points)==45:
            break
    for x, y, radius in points:
        i = len(mesh.v)
        spin = rng.random()*2*pi
        narrow = rng.uniform(.57, .92)
        ink = rng.choices(['Pebble0', 'Pebble1', 'Pebble2'], [21, 58, 21])[0]
        for j in range(7):
            a = j*pi/2 if j<4 else (j-4)*2*pi/3+.31
            r = radius * rng.uniform(.91, 1.15) * (1. if j<4 else .63)
            z = -.004 if j<4 else radius*rng.uniform(.38, .76)
            dx, dy = r*cos(a), r*sin(a)*narrow
            mesh.v.append((x+dx*cos(spin)-dy*sin(spin), y+dx*sin(spin)+dy*cos(spin), z))
        for f in ((3,2,1,0),(0,1,4),(1,2,5),(1,5,4),(2,3,6),
                  (2,6,5),(3,0,6),(0,4,6),(4,5,6)):
            mesh.f.append(tuple(i+v for v in f))
            mesh.m.append(ink)
            mesh.smooth.append(True)
    return mesh


def _sedge(seed):
    rng = Random(seed)
    m = Mesh()
    for i in range(rng.randint(15, 22)):
        a = i*2.4 + rng.uniform(-.45, .45)
        length = rng.uniform(.055,.245)
        height = rng.uniform(.065,.22)*(1.1-length)
        width = rng.uniform(.006,.014)
        def station(t, w, z):
            return ((.014+t*length)*cos(a)-w*sin(a),
                    (.014+t*length)*sin(a)+w*cos(a), z)
        root = station(0,0,-.009)
        left, right = station(.26,width,height*.89), station(.26,-width,height*.89)
        ridge = station(.32,0,height)
        tip = station(1,0,height*rng.uniform(.16,1.14))
        ink = 'Leaf0' if i%3==0 else 'Leaf2'
        for tri in ((root,right,ridge),(root,ridge,left),(ridge,right,tip),(ridge,tip,left)):
            m.face(tri, ink)
    return m


def _litter(seed):
    rng, m = Random(seed), Mesh()
    for i in range(11):
        a = rng.uniform(-pi, pi)
        x,y = rng.uniform(-.22,.22), rng.uniform(-.15,.15)
        l,w,h = rng.uniform(.05,.115), rng.uniform(.006,.014), rng.uniform(.005,.018)
        root, tip = (x-l*cos(a),y-l*sin(a),0.), (x+l*cos(a),y+l*sin(a),h*.27)
        left, right = (x-w*sin(a),y+w*cos(a),h*.7), (x+w*sin(a),y-w*cos(a),h*.53)
        centre = (x,y,h)
        for tri in ((root,right,centre),(root,centre,left),(centre,right,tip),(centre,tip,left)):
            m.face(tri,'Dry')
    return m


def _lamp():
    m = Mesh()
    # Tapered cap at the top of a frosted short cylinder and two thin black bands.
    for z, r, h, mat in [(-.014,.052,.036,'Steel'), (.022,.014,.301,'Steel'),
                         (.323,.055,.083,'Steel'), (.406,.053,.124,'Lamp'),
                         (.530,.050,.004,'Lamp')]:
        m.cyl(0.,0.,z,r,h,mat,20)
    return m


def build(put):
    """Place the stone bed, low planting and path light in three review zones."""
    rng = Random(3019)
    put('Island','IslandWall',_wall())
    for i, (x, y, angle, scale) in enumerate([
            (7.55,7.29,-.28,(1.04,.80,1.18)), (11.47,6.52,.49,(.82,.64,.80)),
            (6.18,6.58,.87,(.57,.35,.48))]):
        put('Island', 'Boulder%d'%i, _boulder(137+i), (x,y,GRADE), angle, scale)
    put('Island','CourtLamp',_lamp(),(*LAMP,GRADE))

    # Similar inset triangle, pitched like the bed. Skip the three fillet tips.
    divisions = 9
    slope = (BED[1][0]-BED[0][0])/2/(BED[2][1]-BED[0][1])
    start = BED[0][1]+.19
    h = (BED[2][1] - .19*hypot(1,slope)/slope - start)/divisions
    w = 2*h*slope
    x0 = 9.-w*divisions/2
    tiles = [_pebbles(850+i, w,h) for i in range(6)]
    for j in range(divisions):
        for i in range(divisions-j):
            x,y = x0 + (i+.5*j)*w, start+j*h
            if max(i,j,divisions-1-i-j)<divisions-1:
                k = rng.randrange(len(tiles))
                put('Shingle','PebbleTile%d'%k,tiles[k],(x,y,GRADE))
            if i+j<divisions-1:
                k = rng.randrange(len(tiles))
                put('Shingle','PebbleTile%d'%k,tiles[k],(x+1.5*w,y+h,GRADE),pi)
    # Four independent tiny rosettes under the canes and against the stones.
    grass = [_sedge(200+i) for i in range(4)]
    for i, (x,y) in enumerate([(5.,4.4),(6.29,5.20),(6.81,5.64),(7.8,6.57),
                               (8.87,5.84),(9.4,6.34),(10.58,7.66),(8.59,8.84),
                               (11.43,4.84),(11.69,5.36),(11.1,7.16),(10.66,6.72)]):
        for j in range(1+i%3):
            k = rng.randrange(len(grass))
            s = rng.uniform(.52,1.16)
            put('Understory','Sedge%d'%k,grass[k],
                (x+rng.uniform(-.11,.11),y+rng.uniform(-.09,.09),GRADE),
                rng.random()*2*pi,(s,s,s*rng.uniform(.8,1.13)))
    litter = [_litter(801+i) for i in range(3)]
    for i, (x,y) in enumerate((*ROOTS,(9.2,8.9),(8.21,5.35),(11.2,7.4),(6.11,5.78))):
        put('Understory', 'Sheaths%d'%(i%3),litter[i%3],(x,y,GRADE),rng.random()*2*pi)
