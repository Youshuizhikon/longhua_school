"""M03 short S4 camera test, local metres. No change to the six-shot timeline."""
from math import sin, cos,pi
N=64
def shot(i):
    assert 0<=i<N
    t=i/(N-1)
    u=t-.29*sin(2*pi*t)/(2*pi)
    # Track along the left path and turn toward the cove as the foliage clears.
    eye=(4.67-2.49*u-.21*sin(pi*u),10.13-2.61*u+.14*sin(pi*u),1.435+.145*u+.009*sin(3*pi*u))
    aim=(6.99-2.88*u,4.72-3.38*u,2.09+.27*u+.04*sin(pi*u))
    return eye,aim,28.