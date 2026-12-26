# tmp/sat_zone_probe.py — M01 分区边界探针（独立脚本）
import sys
sys.path.insert(0, r'F:/codexworkspace/longhua_school/tmp')
from sat_probe import probe, peaks

P = {
 'blue_X_at_Y-100': ((-40, -100), (-8, -100)),
 'blue_X_at_Y-110': ((-40, -110), (-8, -110)),
 'blue_Y_at_X-30':  ((-30, -122), (-30, -88)),
 'grove_X_at_Y-70': ((-32, -70), (24, -70)),
 'grove_Y_at_X0':   ((0, -125), (0, -45)),
 'roadS_Y_at_X20':  ((20, 75), (20, 105)),
 'roadS_X_at_Y97':  ((-50, 97), (95, 97)),
 'belt_X_at_Y-10':  ((-32, -10), (-20, -10)),
 'east_X_at_Y-36.65': ((-56, -36.65), (-44, -36.65)),
 'southcurve_Y_at_X0': ((0, 40), (0, 56)),
}
for k, (a, b) in P.items():
    probe(k, a, b)
peaks('blue_X_at_Y-100', (-40, -100), (-8, -100))
peaks('blue_X_at_Y-110', (-40, -110), (-8, -110))
peaks('blue_Y_at_X-30', (-30, -122), (-30, -88))
