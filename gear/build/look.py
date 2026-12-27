# look.py VIEW[,VIEW] SAMPLES SIZE [him]   A quick picture of the table. Writes gear/look/VIEW.png
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from set import *
VIEWS = dict(wide=((0, 1.12, 3.3), (0, 1.12, 0), .27, .172, -.10, 1.6), eyes=((-.03, 1.6, -.44), (-.03, 1.04, .409), .985, .554, -.554, 1.), side=((.8, 1.78, -.82), (-.03, 1.1, .1), .62, .35, -.35, 1.), left=((-.42, 1.55, -.42), (-.42, 1.0, .12), .30, .24, -.20, 1.), right=((.36, 1.55, -.42), (.36, 1.0, .12), .30, .24, -.20, 1.), backs=((-.1, 1.16, 1.3), (0, 1.04, .1), .50, .26, -.16, 1.), front=((.36, 1.35, .95), (.36, 1.02, .30), .30, .20, -.18, 1.), top=((-.02, 2.9, .03), (-.02, .9, .0299), .40, .28, -.28, 1.), mic=((-.95, 1.55, .75), (-.35, 1.38, -.1), .40, .30, -.26, 1.))
S, G, got = setup(him='him' in ARG); os.makedirs(ROOT + '/gear/look', exist_ok=True); W = int(ARG[2])
for n in ARG[0].split(','):
    p, t, r, u, d, k = VIEWS[n]; stage.camera(S, dict(position=p, target=t, l=-r, r=r, t=u, b=d, size=[W, round(W * (u - d) / (2 * r))])); stage.shoot(S, ROOT + '/gear/look/' + n + '.png', int(ARG[1]))
