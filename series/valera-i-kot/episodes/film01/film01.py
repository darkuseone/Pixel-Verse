"""Film 1 «Кто такой Арнольд?»: a cat with two families, played like a cheating-spouse drama.  Sets: Hall, Kitchen, Stairs, TKitchen; the cast acts by keys (toy/acting.py), cameras by set-ups (CAM)."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.more import *
from toy.tamara import *
from toy.acting import Keys, Walk, alive
W_ = TL.when; OFF = dict(x=9)
HV, HC = (.70, .80), (-.50, .80); KV, KC = (.80, .62), (-.78, .62); TC, TV, TS, TT = (-.62, .50), (1.45, .45), (.98, .42), (.12, 1.12)      # marks: hall, kitchen, Tamara's (cat, Valera stands, Valera sits, Tamara)
SIT = ((-.13, -.28, 0, -8), (.13, -.28, 0, 8)); UP = ((0, 0, 1), (0, 0, 1)); PRAY = dict(hr=(-.10, -.34, .62), hl=(.10, -.34, .62))
def R2(yaw, w): a = -math.radians(yaw); return (w[0] * cos(a) - w[1] * sin(a), w[0] * sin(a) + w[1] * cos(a), w[2])

# ------------------------------------------------------------ Valera, by scenes
V_ = {
 'h': (dict(x=HV[0], y=HV[1], yaw=-62, feet=SIT, angry=.55, brow=.1, lid=.3, hr=(-.16, -.34, .52), hl=(.20, -.30, .48), hands=('grip', 'grip'), rest=1), [
    ('v01', -.1, dict(lean=8, hr=(-.30, -.36, .86), angry=.9, wide=.3, lid=.12, _d=.15)), ('-v01', .1, dict(lean=2, hr=(-.18, -.34, .56), wide=0, lid=.34)), ('v02', -.05, dict(lean=12, head=(0, 4, 0), hl=(.30, -.38, .80), hands=('grip', 'open'), palm=((0, 0, -1), (0, 0, 1)), wide=.6, lid=.05, _d=.18)), ('-v02', .2, dict(lean=4, wide=0, lid=.34)),
    ('@h_sniff', 0, dict(x=.30, lean=16, feet=((-.13, 0, 0, -12), (.13, 0, 0, 12)), head=(-4, -8, 6), brow=.5, angry=.1, lid=.55, hl=(.22, -.24, .5), hr=(-.30, -.12, .46), _d=.01)), ('v03', .9, dict(head=(4, 2, -8), lid=.3, angry=.5, brow=(.2, 1.), lean=10)), ('v04', -.2, dict(lean=16, head=(0, -14, 0), hl=(.16, -.52, .56), hands=('grip', 'point'), wdir=(None, (-.2, -1, -.1)), lid=.4, brow=.5, angry=.1)),
    ('v04', 1.2, dict(wide=1, lid=0, brow=1, angry=0, _d=.15)), ('@h_scream', 0, dict(x=.62, lean=6, head=(0, 6, 0), wide=1.2, lid=0, angry=1.3, brow=-.1, hr=(-.42, -.24, 1.02), hl=(.42, -.24, 1.02), hands=('grip', 'open'), wdir=(None, None), palm=((0, 0, -1), (0, 1, 0)), sh=.006, rest=5, _d=0)),
    ('@title', 0, dict(sh=0, rest=3, hr=(-.34, -.18, .70), hl=(.34, -.18, .70), wide=.9, _d=.5)), ('c04', .2, dict(rest=1, angry=.1, brow=.6, wide=.3, lid=.2, hr=(-.30, -.12, .46), hl=(.32, -.12, .48), head=(0, -4, 0)))]),
 'k': (dict(x=KV[0], y=KV[1], yaw=-62, feet=SIT, angry=.6, lid=.3, hr=(-.22, -.42, .66), hl=(.24, -.42, .66), rest=1), [
    ('v06', 0, dict(head=(0, 4, 0), hr=(-.34, -.34, .92), hl=(.34, -.34, .92), palm=UP, wide=.6, lid=.08, angry=.4, brow=.4)), ('v06', 1.9, dict(hr=(-.30, -.52, .70), hl=(.10, -.36, .98), hands=('fist', 'fist'), lean=8)), ('-v06', .2, dict(hr=(-.22, -.42, .66), hl=(.24, -.42, .66), hands=('open', 'open'), lean=0, wide=.2, lid=.25, angry=.5)),
    ('v07', -.05, dict(lean=8, angry=1.1, hl=(.36, -.40, .94), hands=('open', 'point'), wide=.8, lid=.02, _d=.15)), ('v07', 1.7, dict(lean=0, hl=(.26, -.12, 1.10), hands=('fist', 'fist'), hr=(-.40, -.30, .84), wdir=(None, (0, .2, 1)), brow=.8, angry=.1, head=(10, 0, 8))), ('-v07', .2, dict(hl=(.24, -.42, .66), wdir=(None, None), hands=('open', 'open'), hr=(-.22, -.42, .66), head=(0, 0, 0), angry=.6, wide=.1, lid=.3)),
    ('v08', 0, dict(hr=(-.22, -.46, .74), hl=(.22, -.46, .74), palm=UP, brow=.9, angry=-.5, lid=.2, head=(0, 6, 4), side=0)), ('v08', 1.0, dict(side=6, head=(6, 0, 8))), ('v08', 1.9, dict(side=-6, head=(-6, 4, -6))), ('-v08', .1, dict(side=0, head=(0, 10, 0), lid=.6, brow=.6)), ('c07', .9, dict(head=(0, 0, 0), lid=.12, brow=.9, angry=0, palm=((0, 0, -1), (0, 0, -1)), hr=(-.22, -.42, .66), hl=(.24, -.42, .66))),
    ('v09', -.4, dict(lid=.22, low=.25, angry=-1.1, brow=.8, head=(-4, -8, -6), look=(0, 8), rest=1, **PRAY)), ('v10', -.05, dict(angry=1., brow=.2, low=.1, lid=.05, wide=.7, look=(0, 0), head=(0, 4, 0), lean=8, hr=(-.44, -.30, .86), hl=(.36, -.36, 1.10), hands=('open', 'point'), wdir=(None, (.5, .3, 1)), palm=UP, _d=.15)),
    ('@w_two', 0, dict(x=.72, y=.55, yaw=-48, feet=((-.13, 0, 0, -12), (.13, 0, 0, 12)), lean=6, wide=0, lid=.35, angry=.5, head=(0, -10, 0), hr=(-.30, -.32, .60), hl=(.32, -.14, .48), hands=('point', 'open'), wdir=((.1, -1, -.6), None), palm=((0, 0, -1), (0, 0, -1)), _d=0)), ('v11', 3.2, dict(wide=1, lid=0, brow=.8, lean=12, head=(0, -6, 0), hl=(.42, -.28, .92), hands=('point', 'open'), _d=.2)), ('-v11', .5, dict(wide=.2, lid=.2, angry=.9)),
    ('@b_two', 0, dict(x=.52, y=.55, yaw=-62, lean=26, head=(0, -4, 0), hr=(-.02, -.52, .26), hl=(.26, -.44, .36), hands=('grip', 'open'), wdir=(None, None), angry=.2, brow=.6, lid=.35, wide=0, _d=0)), ('-v12', 0, dict(lean=2, hr=(-.30, -.12, .46), hl=(.32, -.12, .46), hands=('open', 'open'), head=(0, -8, 0))), ('v13', -.05, dict(lean=12, angry=1.1, wide=1., lid=0, hr=(-.42, -.32, .88), hl=(.42, -.32, .88), palm=UP, head=(0, 2, 0), _d=.15)), ('c12', 0, dict(lean=2, angry=.4, wide=0, lid=.35, hr=(-.30, -.12, .46), hl=(.32, -.12, .46))),
    ('@n_dark', 0, dict(x=-.34, y=-.10, yaw=14, lean=8, angry=.9, brow=(0., .5), lid=.42, low=.3, head=(0, -2, 0), hr=(-.20, -.30, .52), hl=(.18, -.34, .50), hands=('fist', 'open'), palm=((0, 0, -1), (0, 0, -1)), nod=.5, _d=0)), ('v14', 1.1, dict(head=(10, 0, 6), hr=(-.36, -.30, .82), hands=('point', 'open'), wdir=((0, -.1, 1), None))), ('v14', 2.2, dict(head=(-2, 6, 0), lid=.5, brow=.6, angry=.4)), ('-c13', 0, dict(lid=(.75, .3), angry=.9, brow=(-.2, .4), head=(0, -8, 0), wdir=(None, None), hr=(-.30, -.12, .46), _d=.2))]),
 'd': (dict(x=.92, y=.45, yaw=-95, angry=.3, lid=.35, brow=(.1, .7), hr=(-.10, -.33, .60), hl=(.12, -.32, .54)), [('v15', -.1, dict(angry=.9, hr=(-.42, -.30, .86), hl=(.38, -.40, .74), hands=('open', 'point'), palm=UP, wide=.5, lid=.1, lean=6)), ('-v15', .2, dict(lean=0, hr=(-.30, -.12, .46), hl=(.32, -.12, .46), hands=('open', 'open'), wide=0, lid=.4, angry=.7)), ('@d_valcu', 0, dict(yaw=-50, lid=.62, low=.35, angry=1., brow=(-.2, .5), head=(-10, -4, 0), _d=0)), ('@d_valcu', .35, dict(head=(16, -2, 6), rest=6, brow=(.0, 1.1)))]),
 's': (dict(yaw=0, hr=(-.17, -.16, .5), hl=(.17, -.16, .5), lid=.2, angry=.3, brow=.4, wide=.3), [('@s_eyes', 0, dict(lid=.1, wide=.8, brow=.8)), ('@s_rub', 0, dict(lid=0, wide=1.2, brow=1., angry=-.5, sh=.003)), ('@s_slit', 0, dict(sh=.007, angry=1.3, brow=-.1, wide=1.1, lid=0, rest=3)), ('v16', 1.2, dict(angry=-.6, brow=.8)), ('v16', 3.0, dict(angry=1.4, brow=-.1)), ('@s_left', 0, dict(sh=.002, angry=.2, lid=.35, brow=.6))]),
 't': (dict(OFF, y=.52, yaw=-90, angry=1., wide=.9, lid=0), [
    ('@t_burst', 0, dict(x=2.2, lean=10, hr=(-.44, -.28, .96), hl=(.44, -.28, .96), rest=4, _d=0)), ('@t_burst', .02, dict(x=TV[0], y=TV[1], yaw=-78, _d=.62, _step=.38, _arm=.1)), ('@t_burst', .6, dict(lean=4, _d=.15)), ('@t_freeze', 0, dict(rest=3)), ('c19', .5, dict(rest=1, hr=(-.30, -.1, .45), hl=(.32, -.1, .45), angry=.8, wide=.4, lid=.1)),
    ('v18', -.05, dict(hr=(-.34, -.40, .92), palm=UP, wide=.5, angry=.6, brow=.5)), ('v18', 1.5, dict(hr=(-.28, -.1, .46), hl=(.04, -.34, .66), hands=('open', 'fist'), palm=((0, 0, -1), (0, 0, -1)), angry=1., lean=6, wide=.8)), ('-v18', .1, dict(lean=0, wide=.2, lid=.25)), ('v20', -.25, dict(wide=1.3, lid=0, brow=1.1, angry=-.3, rest=4, hl=(.33, -.1, .46), hands=('open', 'open'), _d=.15)), ('-v20', .3, dict(angry=-1.1, rest=1, low=.3, lid=.2, wide=.2)),
    ('v21', -.05, dict(angry=1.2, brow=.1, wide=.8, low=.1, lid=0, lean=8, hl=(.30, -.42, .86), hr=(-.14, -.30, .60), hands=('fist', 'point'), _d=.15)), ('v21', 1.25, dict(hr=(-.02, -.28, .60), hl=(.40, -.38, .96), hands=('point', 'point'), head=(24, 0, 0))), ('-v21', .1, dict(lean=0, head=(0, 0, 0), wide=.4, rest=1, hr=(-.30, -.1, .45), hl=(.32, -.1, .45), hands=('open', 'open'))),
    ('@t_valsad', 0, dict(angry=-1.2, brow=.7, lid=.3, low=.3, wide=0, head=(-6, -8, -6), nod=.6, **PRAY, _d=0)), ('c22', .3, dict(brow=1., lid=.12, head=(0, 0, 0))), ('-c22', .2, dict(head=(12, -10, 6), look=(14, -10), lid=.4, brow=.3, hr=(-.30, -.1, .45), hl=(.32, -.1, .45))), ('v23', .5, dict(head=(-4, 0, -4), look=(0, 0), hl=(.30, -.34, .66), palm=UP)), ('c23', .3, dict(angry=-.2, brow=.7, lid=.3)), ('v24', 0, dict(head=(0, 10, 0), hr=(-.36, -.24, .60), hl=(.36, -.24, .60), palm=UP, lid=.55)),
    ('t05', .2, dict(head=(22, 0, 0), lid=.2, brow=.8, palm=((0, 0, -1), (0, 0, -1)), hr=(-.30, -.1, .45), hl=(.32, -.1, .45))), ('v25', 0, dict(head=(20, 8, 0), lean=-4, angry=.4, brow=.7, lid=.5, hr=(-.05, -.34, .66), hands=('open', 'open'))), ('v25', 2.75, dict(head=(-10, -12, 4), lid=.12, angry=-.3, wide=.4, brow=.8)), ('v25', 4.3, dict(head=(8, 4, 0), lean=0, lid=.35, angry=.2, hr=(-.20, -.40, .98), hands=('point', 'open'), wdir=((0, -.1, 1), None), wide=0))]),
 'f': (dict(x=TS[0], y=TS[1], yaw=-68, feet=SIT, lid=.35, brow=.5, hr=(-.22, -.44, .80), wdir=((.85, .42, .40), None), hl=(.24, -.40, .62), hands=('grip', 'open'), rest=1), [
    ('@f_bite', 0, dict(hr=(-.30, -.52, .70), wdir=((.6, .1, .9), None), lid=.45, brow=(.1, .8), rest=1, _d=0)), ('@f_bite', .15, dict(hr=(-.20, -.42, .845), wdir=((.85, .42, .36), None), rest=4, _d=.38)), ('@f_bite', .78, dict(rest=1, hr=(-.26, -.48, .76), _d=.12)), ('@f_mama', -.1, dict(lid=0, wide=1.3, brow=1.2, angry=-.5, head=(0, 6, 0), hr=(-.26, -.48, .70), _d=.2)), ('-v26', .0, dict(lid=.75, low=.4, brow=1., angry=-1.1, wide=0, rest=6, head=(6, 12, 8), _d=.6)),
    ('@f_m2', 0, dict(lid=.3, low=.3, angry=-.2, head=(0, -4, 0), hr=(-.20, -.42, .845), _d=0)), ('@f_m3', 0, dict(head=(0, 10, 0), lid=.7, lean=-8, hr=(-.30, -.34, .56), hl=(.16, -.34, .52), rest=6, _d=0)), ('@f_two', 0, dict(lean=0, lid=.3, low=.15, brow=.8, head=(28, 0, 0), hr=(-.26, -.46, .78), wdir=((.3, -.2, 1), None), rest=1, _d=0)), ('@f_valcu', 0, dict(wide=1.3, lid=0, brow=1.1, angry=.2, head=(34, -10, 0), look=(10, -8), rest=4, _d=0)), ('-v28', .1, dict(rest=3, head=(-10, 0, 0), look=(0, 0), brow=1., angry=-.5)),
    ('c24', 1.9, dict(rest=1, lid=.2, wide=.3)), ('t07', 0, dict(head=(30, 4, 0), lid=.2, brow=1., hr=(-.28, -.34, .56), wdir=(None, None), hl=(.26, -.34, .56), hands=('open', 'open'))), ('@f_click', 0, dict(head=(0, 14, 0), lid=.35, _d=0)), ('@f_smile', 0, dict(head=(0, 0, 0), rest=6, lid=.45, low=.4, brow=1., angry=-.2, _d=0)), ('@f_smile', .4, dict(head=(24, 6, 6), hr=(-.10, -.34, .62), hl=(.14, -.42, .66)))]),
 'e': (dict(OFF), [
    ('@e_door', 0, dict(x=.05, y=2.45, yaw=0, lean=6, hr=(-.18, -.30, .74), hl=(.18, -.30, .74), palm=((0, -.3, -1), (0, -.3, -1)), lid=.1, wide=.4, brow=.8, _d=0)), ('@e_door', .40, dict(x=HC[0], y=HC[1], yaw=0, _via=(.42, .35), _d=2.35, _step=.34, _arm=.25)), ('@e_door', 1.1, dict(head=(30, 0, 0), look=(20, 0), _d=.3)), ('@e_door', 1.9, dict(head=(-20, 4, 0), look=(-10, 0), _d=.4)), ('@e_click', 0, dict(yaw=62, _jump=.05, _d=.45)), ('@e_click', .02, dict(wide=1.2, lid=0, brow=1.1, head=(0, 6, 0), rest=2, _d=.06)),
    ('c25', .3, dict(wide=.2, lid=.3, lean=0, head=(-14, 0, 0), look=(-12, 6), hr=(-.10, -.32, .56), hl=(.10, -.32, .56), brow=.7, angry=-.4, rest=1)), ('v29', 0, dict(look=(-14, 10), head=(-18, 4, 0), nod=.4)), ('c26', 0, dict(head=(-6, -8, 0), look=(0, 4), lid=.2)), ('v30', 0, dict(look=(12, 8), head=(-20, 2, 4))), ('c28', .2, dict(head=(0, -4, 0), look=(0, 0), wide=.5, lid=.1)), ('@e_valcu', 0, dict(angry=-1., brow=.8, lid=.42, low=.3, wide=0, head=(-10, -6, -6), rest=1, _d=0)), ('v32', .3, dict(head=(4, 6, 6), lid=.6, hr=(-.16, -.34, .70), hl=(.36, -.30, .62), palm=UP)),
    ('t08', .25, dict(head=(34, 8, 0), look=(24, 4), wide=1.1, lid=0, brow=1.2, angry=0, rest=4, _d=.12)), ('-t08', .02, dict(head=(-4, 0, 0), look=(0, 0), lid=.45, angry=.7, _d=.12)), ('@e_run', 0, dict(lid=.1, lean=12, head=(0, 0, 0), hr=(-.40, -.34, .80), hl=(.40, -.34, .80), _d=.12)), ('@e_run', .01, dict(x=-.12, y=1.46, yaw=180, _via=(.42, .70), _d=1.02, _step=.38, _arm=.2))])}
# ------------------------------------------------------------ the cat
C_ = {
 'h': (dict(OFF), [
    ('@h_door', 0, dict(x=.05, y=2.4, yaw=0, lean=4, lid=.15, brow=.6, pr=(-.10, -.20, .34), pl=(.10, -.20, .34), look=(0, 0), head=(0, 0, 0), pupil=.9, _d=0)), ('@h_door', .40, dict(x=.12, y=1.06, _d=1.85)), ('@h_door', 2.2, dict(head=(-38, 0, 0), look=(-12, 0), _d=.28)), ('@h_door', 2.65, dict(head=(34, 0, 0), look=(12, 0), _d=.32)), ('@h_tip', 0, dict(head=(0, 2, 0), look=(0, 0), _d=.4)), ('@h_tip', .10, dict(x=HC[0], y=HC[1], yaw=0, _d=1.65)), ('@h_click', .10, dict(yaw=62, _jump=.09, _d=.42)), ('@h_click', .08, dict(lean=0, wide=1.3, lid=0, brow=1.2, head=(0, 4, 0), pupil=.25, rest=2, _d=.06)),
    ('c01', -.2, dict(wide=0, lid=.5, brow=.4, rest=1, head=(-18, 2, 0), look=(-14, 6), pupil=.5, pr=(-.08, -.17, .22), pl=(.08, -.17, .22))), ('c02', 0, dict(look=(-16, 12), head=(-26, 6, 6), lid=.45)), ('@h_sniff', 0, dict(head=(6, 4, -10), lid=.2, wide=.4, look=(8, 6), rest=1, x=-.42, _d=0)), ('v03', 1.0, dict(lean=-8, head=(0, -6, -8), look=(10, 0))), ('@h_catcu', 0, dict(lean=0, head=(-22, 0, 0), look=(-16, -4), lid=.4, _d=0)), ('c03', .1, dict(look=(12, 4), head=(-10, 0, 6))), ('-c03', .1, dict(lid=.62, head=(-24, 6, 0), look=(-16, 8))),
    ('@h_catcu', .01, dict(x=HC[0], _d=0)), ('v04', 0, dict(lid=.1, wide=.4, head=(0, 6, 0), look=(0, 10), brow=.8)), ('v05', .4, dict(wide=1.1, lid=0, pupil=.3, brow=1.2, head=(0, 2, 0), look=(4, 0), pr=(-.05, -.18, .36), pl=(.05, -.18, .36), rest=0)), ('c04', -.4, dict(wide=0, lid=.45, low=.2, brow=.7, angry=-.5, head=(-8, -10, 4), look=(0, 0), pupil=.55, rest=1, pr=(-.07, -.17, .24), pl=(.07, -.17, .24)))]),
 'k': (dict(x=KC[0], y=KC[1], z=.36, yaw=62, lid=.48, low=.15, brow=.2, pr=(-.10, -.22, .22), pl=(.10, -.22, .22), rest=1), [
    ('v06', .4, dict(head=(-4, 0, 0), lid=.35)), ('c05', 0, dict(brow=(.1, 1.), head=(4, 4, 8), lid=.3, look=(4, 0))), ('v07', .1, dict(head=(0, -4, 0), lid=.2, wide=.3, brow=.6)), ('c06', -.2, dict(lid=.6, head=(-20, 8, -6), look=(-10, 10), brow=.2, wide=0, pr=(-.20, -.18, .40))), ('c07', 0, dict(head=(2, 0, 4), look=(2, 2), lid=.45, brow=(.8, .1), pr=(-.16, -.22, .38), pl=(.10, -.2, .24))), ('-c07', 0, dict(pr=(-.10, -.22, .22))),
    ('c08', -.6, dict(head=(-20, -4, 6), look=(-14, -2), lid=.42, angry=-.6, brow=.7)), ('c08', .5, dict(pr=(-.22, -.16, .42), pl=(.22, -.16, .42), head=(-8, 8, 6), look=(0, 12))), ('@k_fridge', 0, dict(x=1.72, y=1.34, z=1.885, yaw=-36, lean=16, sc=.92, head=(0, -26, 14), lid=.5, brow=(.0, .9), look=(0, 0), pr=(-.14, -.12, .05), pl=(.14, -.12, .05), _d=0)), ('c09', .8, dict(look=(0, 20), lid=.4)), ('-c09', 0, dict(look=(0, 0), lid=.6)),
    ('@w_two', 0, dict(x=-.10, y=.37, z=.077, yaw=0, lean=0, sc=1., head=(0, 2, 0), lid=.5, brow=.2, pr=(-.10, -.14, .24), pl=(.10, -.14, .24), look=(0, 0), _d=0)), ('v11', 3.2, dict(lid=.1, wide=.5, look=(0, -14), head=(0, -8, 0), brow=.8)), ('c10', 0, dict(look=(-12, 8), head=(-18, 6, 6), lid=.45, wide=0, pr=(-.05, -.18, .18), pl=(.05, -.18, .18), rest=1)),
    ('@b_two', 0, dict(x=-.52, y=.52, z=0, yaw=52, head=(0, -10, 0), look=(0, -6), lid=.5, _d=0)), ('c11', 0, dict(head=(8, 6, 6), look=(6, 8), pr=(-.16, -.2, .42), lid=.55)), ('c11', .9, dict(pr=(-.04, -.19, .20), pl=(.04, -.19, .20), head=(0, 0, 0))), ('v13', .3, dict(wide=.4, lid=.2, brow=.6)), ('c12', 0, dict(wide=0, lid=.6, head=(0, 8, 0), pr=(-.13, -.13, .2), pl=(.13, -.13, .2), look=(0, 0))), ('c12', 0, dict(yaw=-20, _d=.6)), ('c12', .75, dict(x=-.95, y=-.75, yaw=-19, _d=2.0)),
    ('@n_dark', 0, dict(x=1.70, y=1.34, z=1.885, yaw=-34, sc=.92, lean=10, head=(0, -24, 0), lid=.9, look=(0, 0), _d=0)), ('c13', -.25, dict(lid=.25, brow=.4, _d=.12)), ('-c13', .15, dict(lid=.95, brow=.0))]),
 'd': (dict(x=.02, y=.70, yaw=18, lid=.45, brow=(.2, .7), head=(0, 4, 0), pr=(-.10, -.16, .22), pl=(.20, -.12, .40)), [('v15', .3, dict(head=(34, 4, 4), look=(10, 0), lid=.35)), ('v15', 1.6, dict(head=(10, -16, 0), look=(0, -16), lid=.3, pr=(-.16, -.12, .16), pl=(.16, -.12, .16), wide=.3)), ('@d_wide2', 0, dict(head=(0, 0, 0), wide=0, _d=.3)), ('@d_wide2', .02, dict(y=2.5, yaw=180, _d=1.78, _step=.22))]),
 's': (dict(OFF), [
    ('@s_walk', 0, dict(x=-.96, y=-1.43, yaw=150, lid=.45, brow=.4, head=(0, 6, 0), _d=0)), ('@s_walk', .01, dict(x=-.10, y=.05, yaw=150, _d=2.58, _step=.20)), ('@s_stop', .0, dict(head=(0, 0, 0), _d=.1)), ('@s_stop', .22, dict(yaw=60, _d=.6)), ('@s_stop', .35, dict(head=(-50, 0, 0), lid=.6, brow=(.0, .9), angry=.5, look=(-8, 0), _d=.45)),
    ('@s_rub', 0, dict(x=.26, y=-.74, yaw=-64, lean=6, head=(0, 0, 0), lid=.2, brow=.7, angry=0, pupil=.95, look=(0, 4), pr=(-.10, -.20, .30), pl=(.10, -.20, .30), _d=0)), ('c16', .9, dict(lean=14, lid=.75, low=.4, head=(8, 6, 20), pr=(-.13, -.24, .42), pl=(.13, -.24, .42), rest=1)), ('c16', 1.7, dict(head=(-8, 4, -20))), ('c16', 2.5, dict(head=(6, 4, 18))), ('c16', 3.48, dict(x=.34, _jump=.05, _d=.34)), ('c16', 3.5, dict(lean=-6, lid=.02, wide=.9, brow=1., low=0, head=(0, 2, 0), pupil=.4, _d=.15)),
    ('c16', 4.05, dict(yaw=-10, _d=.6)), ('c16', 4.05, dict(lean=0, wide=0, lid=.35, head=(-24, 4, 0), look=(-10, 0), pr=(-.10, -.14, .22), pl=(.10, -.14, .22))), ('c16', 5.0, dict(yaw=14, _d=.5)), ('c16', 5.0, dict(head=(0, 10, 0), look=(0, 0), lid=.6, brow=.3, pr=(-.02, -.18, .36))), ('@s_ring', 0, dict(x=-.10, y=1.22, yaw=176, head=(0, 6, 0), pr=(-.13, -.13, .2), _d=0)), ('@s_ring', .25, dict(pr=(-.08, -.22, .50), _d=.12)), ('@s_ring', .45, dict(pr=(-.08, -.16, .46), _d=.08)), ('@s_ring', .6, dict(pr=(-.08, -.22, .50), _d=.08)),
    ('@s_tam', 0, dict(x=-.24, y=1.02, yaw=165, pr=(-.09, -.17, .24), pl=(.09, -.17, .24), head=(0, 14, 0), pupil=1., lid=.1, brow=.8, _d=0)), ('@s_meow', 0, dict(head=(0, 8, 12), lid=0, wide=.4, pupil=1.25, brow=1., angry=-.7, look=(0, 6), pr=(-.05, -.18, .34), pl=(.05, -.18, .34), _d=0)), ('-c17', .1, dict(head=(0, 6, -10), lid=.0)), ('@s_left', 0, dict(OFF, _d=0))]),
 't': (dict(x=TC[0], y=TC[1], z=.42, yaw=62, lid=.5, low=.35, brow=.5, head=(4, 0, 4), pr=(-.10, -.2, .22), pl=(.10, -.2, .22), pupil=.7, rest=3), [
    ('@t_feed', .3, dict(head=(20, 6, 0), rest=4, lid=.3)), ('@t_feed', 1.5, dict(rest=1, head=(8, 2, 6), lid=.85)), ('v17', .1, dict(rest=0, lid=0, wide=1.3, brow=1.2, pupil=.25, head=(18, 0, 0), _d=.1)), ('@t_catcu', 0, dict(head=(8, 0, 0), pr=(-.20, -.22, .42), pl=(.20, -.22, .42), rest=2, wide=1.1, angry=-.8, _d=0)), ('t03', .1, dict(rest=0, lid=.3, wide=.2, head=(-10, -4, 0), look=(-10, -6), brow=.6, angry=-.4, pr=(-.10, -.2, .22), pl=(.10, -.2, .22), pupil=.5)),
    ('v20', .2, dict(head=(-14, -8, 0), lid=.45, rest=1)), ('c20', .0, dict(head=(4, 0, 4), look=(0, 0), brow=.7, angry=-.5, lid=.4)), ('c20', 1.4, dict(pr=(-.22, -.18, .40), pl=(.22, -.18, .40), head=(-12, 6, 8), look=(-8, 8))), ('v21', .1, dict(wide=.7, lid=.05, pr=(-.10, -.2, .22), pl=(.10, -.2, .22), head=(6, 0, 0), look=(0, 0), brow=.9)),
    ('@t_choose', 0, dict(head=(14, 2, 0), look=(14, 0), wide=.2, lid=.3, brow=.5, angry=0, _d=.1)), ('@t_choose', .55, dict(head=(30, 6, 0), look=(24, 4))), ('@t_choose', 1.05, dict(head=(8, -20, 0), look=(4, -14), pupil=1.1, lid=.15)), ('c21', 0, dict(head=(10, 2, 6), look=(0, 0), pupil=.5, lid=.5, brow=(.1, .9), pr=(-.05, -.2, .47))), ('v22', .3, dict(pr=(-.10, -.2, .22), lid=.4, brow=.4)), ('c22', 0, dict(head=(-6, -4, 5), lid=.45, brow=.7, angry=-.5, look=(-6, 4))), ('v23', .3, dict(head=(8, 2, 0), look=(0, 0), wide=.2, lid=.25)), ('c23', 0, dict(head=(8, 0, 0), wide=0, lid=.5, brow=.1, angry=0)), ('v24', .2, dict(head=(-20, 0, 0), lid=.6)), ('t05', .3, dict(head=(30, 0, 0), lid=.4))]),
 'f': (dict(x=TC[0], y=TC[1], z=.42, yaw=62, lid=.4, low=.2, brow=.5, pr=(-.10, -.2, .22), pl=(.10, -.2, .22), pupil=.6, rest=1), [('@f_m2', 0, dict(lid=.3, rest=4)), ('@f_m3', 0, dict(head=(0, 12, 6), lid=.8, rest=1, lean=-8, _d=0)), ('@f_two', 0, dict(lean=0, head=(0, 0, 0), lid=.45, _d=0)), ('@f_catcu', 0, dict(head=(-6, 4, 0), lid=.55, brow=.4, look=(0, 0), pr=(-.12, -.2, .28), pl=(.05, -.2, .40), nod=.6, _d=0)), ('c24', 1.7, dict(head=(6, 0, 4), lid=.45, brow=(.2, .8), pl=(.14, -.22, .46))), ('-c24', .3, dict(lid=.62, head=(4, -4, 0))), ('@f_smile', 0, dict(head=(20, 4, 0), lid=.5, pr=(-.16, -.22, .42), _d=0))]),
 'e': (dict(OFF), [
    ('@e_click', 0, dict(x=HV[0], y=HV[1], z=.50, yaw=-62, lid=.5, angry=.7, brow=.0, head=(0, -4, 0), pr=(-.10, -.24, .30), pl=(.12, -.2, .22), pupil=.35, _d=0)), ('c25', 0, dict(lean=6, pr=(-.20, -.24, .44), lid=.4, head=(0, 2, 0))), ('-c25', .1, dict(lean=0, pr=(-.10, -.24, .30), lid=.55)), ('c26', -.05, dict(lean=10, wide=.7, lid=.08, angry=1., pr=(-.22, -.22, .46), pl=(.24, -.18, .40), _d=.15)), ('-c26', .2, dict(lean=0, wide=.0, lid=.5, pr=(-.10, -.24, .30), pl=(.12, -.2, .22))),
    ('c28', -.05, dict(lean=8, wide=.9, lid=0, angry=1.1, brow=-.1, pr=(-.24, -.20, .48), pl=(.24, -.20, .46), pupil=.25, _d=.15)), ('@e_catcu', 0, dict(sh=.005, lean=12, head=(0, 6, 0), wide=1.3, rest=5, _d=0)), ('v32', -.4, dict(sh=0, lean=0, wide=.4, lid=.25, angry=.2, brow=.8, rest=1, pr=(-.12, -.22, .28), pl=(.12, -.2, .22), pupil=.5)), ('v32', 1.8, dict(lid=.75, head=(0, -14, 0), brow=.4)),
    ('t08', .3, dict(head=(-34, 8, 0), look=(-24, 4), wide=1.1, lid=0, brow=1.2, pupil=.9, rest=3, _d=.12)), ('-t08', .06, dict(head=(0, 0, 0), look=(0, 0), lid=.45, angry=.7, _d=.12)), ('@e_run', 0, dict(lid=.1, head=(0, 0, 0), pr=(-.24, -.22, .42), pl=(.24, -.22, .42), _d=.12)), ('@e_run', .01, dict(x=.52, y=.98, z=0, yaw=-155, _jump=.12, _d=.42)), ('@e_run', .43, dict(x=.24, y=1.55, yaw=-155, _d=.6, _step=.22))])}
# ------------------------------------------------------------ Tamara
T_ = {
 's': (dict(OFF), [('@s_tam', 0, dict(x=.02, y=1.78, yaw=-10, lid=.15, low=.35, brow=.9, hr=(-.42, -.26, .94), hl=(.42, -.26, .94), palm=UP, head=(0, -10, 0), rest=6, _d=0)), ('t01', .9, dict(lean=16, hr=(-.30, -.42, .56), hl=(.30, -.42, .56), head=(0, -8, 6))), ('t01', 2.6, dict(lean=6, hr=(-.12, -.32, .74), hl=(.12, -.32, .74), palm=((0, 0, -1), (0, 0, -1)), head=(0, -8, -8), lid=.4)), ('@s_left', 0, dict(OFF, _d=0))]),
 't': (dict(x=TT[0] - .10, y=TT[1] - .02, yaw=-24, lid=.3, low=.35, brow=.6, rest=6, hl=(.24, -.28, .56), hr=(-.26, -.40, .84), hands=('grip', 'open'), head=(-10, -8, 6)), [('v17', .15, dict(wide=1., lid=0, low=0, rest=4, brow=1.2, head=(60, 0, 0), _d=.12)), ('c19', .2, dict(head=(-20, 0, 0))), ('@t_tam', 0, dict(x=TT[0], yaw=-6, head=(-30, -6, 0), hr=(-.10, -.26, .92), hl=(.10, -.26, .92), hands=('open', 'open'), palm=((1, 0, 0), (-1, 0, 0)), rest=4, _d=0)),
    ('v18', .2, dict(head=(34, 0, 0), wide=.4, rest=2)), ('t04', 0, dict(head=(20, 2, 0), yaw=4, wide=.1, lid=.25, hr=(-.34, -.26, .78), hl=(.08, -.30, .60), palm=((0, 0, 1), (0, 0, -1)), brow=.5, rest=1)), ('t04', 1.3, dict(head=(-24, -4, 6), lid=.4, low=.3)), ('t04', 2.4, dict(head=(22, 0, 0))), ('v21', .2, dict(wide=.6, lid=.05, hr=(-.10, -.26, .92), hl=(.10, -.26, .92), brow=1.)), ('v22', 0, dict(wide=0, lid=.3, hr=(-.12, -.30, .60), hl=(.12, -.30, .60), brow=.9, head=(14, 0, 8))),
    ('t05', -.2, dict(head=(16, 0, 8), yaw=6, lid=.28, low=.3, brow=1., hr=(-.16, -.32, .66), hl=(.34, -.36, .70), palm=((0, 0, -1), (0, 0, 1))))]),
 'f': (dict(x=TT[0] + .10, y=TT[1], yaw=14, lid=.35, low=.4, brow=.8, rest=6, hr=(-.12, -.30, .62), hl=(.12, -.30, .62), head=(10, -6, 6)), [('t06', 0, dict(head=(14, 0, 0), hr=(-.40, -.30, .80), hl=(.40, -.30, .80), palm=UP, lid=.3)), ('t06', 1.6, dict(head=(-6, 4, -6), hl=(.16, -.30, .92), hands=('open', 'point'), wdir=(None, (0, 0, 1)))), ('t06', 3.2, dict(head=(-50, -10, 0), hr=(-.44, -.24, .64), hands=('point', 'open'), wdir=(None, None))), ('@f_all', 0, dict(head=(10, 0, 0), hr=(-.12, -.30, .62), hl=(.12, -.30, .62), hands=('open', 'open'), palm=((0, 0, -1), (0, 0, -1)), _d=0)),
    ('t07', -.2, dict(x=.42, y=1.0, yaw=30, hr=(-.10, -.42, .80), hl=(.22, -.42, .80), hands=('grip', 'grip'), lean=8, head=(10, -4, 6), _d=.01)), ('@f_smile', 0, dict(lean=0, hr=(-.12, -.32, .74), hl=(.12, -.32, .74), hands=('open', 'open'), palm=((1, 0, 0), (-1, 0, 0)), lid=.5, head=(0, -4, 10), _d=0))])}


def fr(p, yaw, off, d, h, th, fov, push=.05, **k): return lambda q, u: front(p, yaw, off, d - push * q, h, th, fov, **k)
def st(a, b, fov, push=.03, roll=0): a, b = np.array(a, 'f8'), np.array(b, 'f8'); return lambda q, u: (tuple(a + (b - a) * push * q), tuple(b), fov, roll)
CAM = dict(
    h_door=st((.42, -1.75, .78), (.0, 1.5, .74), 40, .07), h_tip=st((-.55, -.62, .46), (-.24, 1.0, .58), 40), h_click=st((.10, -1.62, 1.12), (.10, .85, .80), 41, .0), h_val=st((-.30, -.60, 1.08), (.68, .80, 1.0), 38), h_cat=st((.32, -.42, .74), (-.50, .80, .63), 36), h_sniff=st((.02, -.82, .92), (-.06, .82, .82), 42, .05), h_catcu=fr(HC, 62, -24, .98, .68, .62, 36), h_two=st((.10, -1.62, 1.12), (.06, .85, .80), 41, .05),
    h_tag=fr(HC, 62, -12, .62, .44, .35, 21, .04), h_scream=fr((.62, .80), -62, 24, 1.12, .92, 1.03, 46, .16), title=st((.10, -1.62, 1.12), (.06, .85, .80), 41, .10),
    k_est=st((-.10, -2.35, 1.42), (.02, .6, .98), 45, .06), k_val=st((-.36, -.78, 1.16), (.78, .62, .98), 36), k_valw=st((-.42, -.92, 1.16), (.78, .62, .94), 43), k_cat=st((.42, -.66, 1.10), (-.77, .62, .97), 32), k_two=st((.0, -1.66, 1.24), (.0, .62, .94), 41), k_valcu=fr(KV, -62, 26, 1.12, 1.04, 1.02, 36, .12), k_catcu=fr(KC, 62, -24, 1.05, 1.04, .98, 34, .10), k_fridge=st((.62, -.42, 1.72), (1.66, 1.34, 2.27), 36, .04),
    w_two=st((.12, -1.62, 1.08), (.26, .5, .76), 41), w_dial=st((-.10, -.60, .56), (-.10, .16, .115), 24, .05), w_cat=fr((-.1, .37), 0, 10, 1.15, .80, .72, 34), b_two=st((-.02, -1.62, .98), (.02, .5, .68), 42), b_cat=fr((-.52, .52), 52, -30, 1.12, .70, .62, 36), b_val=fr((.52, .55), -62, 26, 1.25, 1.02, .98, 40), n_dark=st((-.05, -1.55, 1.12), (.34, .6, 1.36), 45, .06),
    d_wide=st((-.35, -1.75, 1.10), (.36, .75, .84), 43), d_val=fr((.92, .45), -95, 42, 1.62, 1.06, .98, 40), d_wide2=st((-.35, -1.75, 1.10), (.36, .75, .84), 43, .0), d_valcu=fr((.92, .45), -50, 24, 1.30, 1.04, 1.06, 36, .12),
    s_walk=st((1.95, -1.50, 1.42), (-.62, -.70, .72), 44, .02), s_stop=st((1.55, -1.42, 1.05), (-.50, -.42, .74), 38), s_eyes=lambda q, u: front(SB['stop'], BYAW['stop'], 0, 1.15 - .12 * q, 1.02, 1.0, 26), s_rub=st((.66, -2.34, .92), (-.16, -.62, .72), 46, .05), s_rubcu=st((.68, -1.62, .74), (.22, -.62, .64), 36), s_ring=st((-.55, -1.55, 1.16), (.34, 1.2, .84), 46), s_tam=st((.42, -.42, 1.02), (-.04, 1.6, .96), 42, .04), s_meow=st((.02, 2.10, .80), (-.22, 1.02, .69), 46, .10),
    s_slit=lambda q, u: front(SB['door'], BYAW['door'], 6, 1.18 - .16 * q, 1.22, 1.17, 30), s_left=st((-.55, -1.55, 1.16), (.44, .9, .86), 46),
    t_est=st((-.10, -2.30, 1.36), (.20, .7, .92), 46, .07), t_feed=st((-.02, -1.12, 1.14), (-.24, .72, 1.0), 40, .05), t_burst=st((.48, -.98, 1.14), (1.45, .48, 1.0), 45), t_freeze=st((.30, -2.25, 1.28), (.38, .6, .92), 45, .0), t_catcu=fr(TC, 62, -22, 1.12, 1.12, 1.06, 36), t_tam=st((-.10, -.62, 1.22), (.14, 1.12, 1.08), 37), t_val=st((.42, -.86, 1.14), (1.45, .45, 1.02), 38), t_valcu=fr(TV, -78, 32, 1.24, 1.02, 1.07, 36, .14), t_cat=st((.38, -.62, 1.16), (-.62, .5, 1.04), 32), t_wide=st((.30, -2.25, 1.28), (.38, .6, .92), 45, .03), t_choose=fr(TC, 62, -20, 1.22, 1.12, 1.06, 36, .10), t_valsad=fr(TV, -78, 34, 1.10, 1.02, 1.06, 36, .05), t_heap=st((.75, -.42, .98), (.12, .25, .64), 30, .12),
    f_bite=fr(TS, -68, 30, 1.12, 1.0, .99, 38), f_mama=fr(TS, -68, 24, 1.20, 1.04, 1.11, 38, .16), f_m1=st((.30, -.52, 1.32), (.10, .28, .62), 32), f_m2=st((.12, -1.55, 1.16), (.18, .5, .92), 41), f_m3=st((.12, -1.60, 1.20), (.18, .5, .92), 41), f_two=st((.05, -1.32, 1.18), (.62, .75, 1.0), 41), f_tam=st((-.06, -.60, 1.22), (.24, 1.12, 1.06), 38), f_bowls=st((-.30, .52, .52), (-.74, 1.5, .16), 47, .06), f_valcu=fr(TS, -68, 26, 1.08, 1.02, 1.03, 38, .16), f_catcu=fr(TC, 62, -20, 1.12, 1.10, 1.06, 33, .20), f_all=st((.30, -.10, 1.50), (.62, 1.9, 1.72), 38, .24), f_click=fr(TS, -68, 16, .92, .86, .71, 30, .05), f_smile=st((.24, -1.72, 1.20), (.30, .6, .95), 41, .06),
    e_title=st((.42, -1.75, .84), (.0, 1.5, .86), 42, .04), e_door=st((.42, -1.75, .84), (.0, 1.5, .86), 42, .07), e_click=st((.10, -1.72, 1.16), (.08, .85, .90), 43, .0), e_cat=st((-.30, -.60, 1.18), (.68, .80, 1.10), 36), e_val=st((.34, -.62, 1.10), (-.50, .80, .98), 40), e_tag=fr(HC, 62, -10, .86, .84, .69, 28, .05), e_catcu=fr(HV, -62, 22, 1.02, 1.10, 1.14, 44, .14), e_valcu=fr(HC, 62, -26, 1.18, 1.02, 1.0, 38, .10), e_two=st((.10, -1.72, 1.16), (.08, .85, .90), 43, .03), e_run=st((.10, -1.72, 1.16), (.04, 1.0, .90), 43, .05), e_stuck=st((.05, 3.95, .98), (.02, 1.8, .82), 42, .06))
SB = dict(walk0=(-1.30, -2.10), stop=(-.98, -1.22), rub=(-.62, -.62), door=(1.02, .22)); BYAW = dict(stop=yaw_to((-.98, -1.22), (-.1, .05)), rub=14, door=yaw_to((1.02, .22), (-.1, 1.5)))


class Film(kit.Film):
    WHIP, WHIN = dict(t_burst=1, e_catcu=-1), dict(t_burst=.16)

    def build(s):
        import bpy
        s.vo = Voices(s.TL); s.v, s.c, s.t = C.Valera(), C.Cat(), Tamara(); s.z = Mouse(); s.sets = dict(h=Hall(), k=flat.Kitchen(), s=Stairs(), t=TKitchen()); s.on = None
        for o in bpy.data.objects:                                                        # behind this front door there is a stairwell, not a blizzard
            if o.name.split('.')[0] in ('yard', 'ground', 'drift') or o.name.startswith('hf'): o.scale = (0, 0, 0)
        s.lob = Prop.__new__(Prop); old = set(bpy.data.objects); gr = mat('stgr', '#2a8f86', .35, coat=.4); box('lb1', (0, 4.6, .68), (6, .02, 1.36), gr, 0); box('lb2', (0, 4.61, 2.1), (6, .02, 1.5), mat('lbw', '#f4f0e0', .9), 0); box('lb3', (0, 3.25, -.009), (9, 2.9, .02), mat('lbf', '#c88a58', .4, coat=.3), 0); [box('lb4', (q * 1.62, 1.924, .066), (2.0, .03, .13), mat('white', '#ffffff', .6), 0) for q in (-1, 1)]; s.lob.objs = [o for o in bpy.data.objects if o not in old]; s.lob.vis = True
        s.bow, s.bowv = Bow(s.c.head), Bow(s.v.head); s.bow.root.matrix_local = T(0, -.06, .215) @ Rx(-.2); s.bowv.root.matrix_local = T(.0, -.17, .415) @ Rx(-.2) @ Sc(1.25)
        s.tag = Tag(s.c.medal, .15); s.tag.root.matrix_local = T(0, -.02, -.012); s.colv = Collar(s.v); s.stool, s.stc, s.stk = Stool(.28), Stool(.36, '#ff7a5a'), Stool(.42, '#5ab0ff'); s.sth = Stool(.50, '#58c070'); s.table, s.ttab = Table(), Table(.52, .56, ('#ffffff', '#e83a5a')); s.ladle, s.fork, s.forkt = Ladle(), Fork(), Fork(); s.scales, s.box, s.cut = Scales(), SpyBox(), Cutlets(); s.bowl = flat.Bowl(); s.bowl.heap(False)
        s.lamp = Lampa(); s.tear = Tears(s.v); s.flash = point((0, 0, -5), 0, '#ffb060', .12); s.key = area((0, 0, -6), (0, 0, -9), .8, 0, '#ffe0b0'); s.P = [s.bow, s.bowv, s.tag, s.colv, s.stool, s.stc, s.stk, s.sth, s.table, s.ttab, s.ladle, s.fork, s.forkt, s.scales, s.box, s.cut, s.lamp, s.lob, s.tear]
        s.K = {n: {k: Keys(b, q, W_, n == 'c') for k, (b, q) in A.items()} for n, A in (('v', V_), ('c', C_), ('t', T_))}
        y = BYAW['stop']; s.boxwalk = Walk((*SB['walk0'], y), (*SB['stop'], y), TL.T1['s_walk'] - TL.T0['s_walk'], step=.24)

    def light(s, o, at, e, to=None):
        o.data.energy = e; o.matrix_world = T(*at) if to is None else T(*at) @ (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()

    def pose(s, name, u, n, t, i):
        q = u / n; sc = 'h' if name == 'title' else name[0]; talk = s.vo.talk; L = s.vo.loud; use = set(); mood = 0; A = {}
        ks = {'w': 'k', 'b': 'k', 'n': 'k'}.get(sc, sc); st_ = {'d': 'h', 'e': 'h', 'f': 't'}.get(ks, ks)
        for k, who, seed in (('v', 'valera', 0), ('c', 'cat', .4), ('t', 'tamara', .7)):
            K = s.K[k].get(ks); A[k] = alive(K.at(t) if K else dict(OFF), t, L(who, t), lambda t, r, w=who: talk(w, t, r), seed, k == 'c')
        v, c, tm = A['v'], A['c'], A['t']; cam = CAM[name](q, u); leaf = 0; fl = (0, 0, -5), 0; key = None; tear = 0; zx = dict(x=9)
        if ks == 'h':
            use |= {s.bow, s.tag, s.lob}; seated = t < TL.F0['h_sniff'] and name[2:] != 'door'
            if name in ('h_door', 'h_tip'): mood = .74; leaf = 78 * s01(.15, 1.0, u) if name == 'h_door' else 78 - 78 * s01(.0, .5, u); v['x'] = 9; key = ((.3, 3.2, 2.1), 60, (0, 1.2, .4))
            if name == 'h_click': mood = .74 if u < .10 else 0; v['x'] = 9 if u < .10 else v['x']
            if v['x'] < 5: use |= {s.stool} if seated else set(); use.add(s.ladle)
            s.stool.put(T(HV[0], HV[1], 0)); mood = .55 * s01(0, .4, u) if name == 'title' else mood
        elif ks == 'k':
            tb = name[0] == 'k'; use |= {s.tag, s.lamp}
            if tb and name != 'k_fridge': use |= {s.table, s.stool, s.stc}
            s.table.put(T(0, .42, 0)); s.stool.put(T(KV[0], KV[1], 0)); s.stc.put(T(KC[0], KC[1], 0)); s.lamp.put(T(0, .42, 2.7) @ Ry(.16 * sin(t * 1.9) * (1 if tb else .3))); mood = .38 if tb and name != 'k_fridge' else .0
            if name in ('k_valcu',): tear = 1
            if name == 'k_fridge': v['x'] = 9
            if name[0] == 'w': use.add(s.scales); s.scales.put(T(-.10, .32, 0)); a = 5 if name == 'w_two' else 5 + 4 * pop(.6, .95, t - TL.F0['w_dial']); s.scales.kg(a + .05 * sin(t * 31))
            if name[0] == 'n': mood = 1; fl = (-.20, -.72, .62), 5.0; key = ((.7, -.2, 2.3), 26 * s01(0, .1, t - TL.V0['c13'] + .25) * (1 - s01(.2, .4, t - TL.V1['c13'])) + 3, (1.7, 1.34, 2.3))
        elif ks == 'd':
            use |= {s.tag, s.lob}; leaf = 80 * (s01(.0, .5, u) - s01(1.8, 2.1, u)) if name == 'd_wide2' else 0
            if name == 'd_valcu': c['x'] = 9
        elif ks == 's':
            use |= {s.tag, s.box}; dr = 1; b, y = SB['door'], BYAW['door']
            if name == 's_walk': bw = s.boxwalk.at(u); b, y = (bw['x'], bw['y']), bw['yaw']; dr = .06 - 1.6 * bw['_bob']; bs = bw['_side']
            elif name in ('s_stop', 's_eyes'): b, y = SB['stop'], BYAW['stop']; dr = s01(.18, .30, u) if name == 's_stop' else 1
            elif name in ('s_rub', 's_rubcu'): b, y = SB['rub'], BYAW['rub']; dr = 1; c['tail'] = 1.4; w = s01(.9, 1.2, t - TL.V0['c16']) * (1 - s01(3.4, 3.5, t - TL.V0['c16'])); y += 2.5 * w * sin(t * 4)
            elif name == 's_slit': dr = 0
            elif name == 's_left': y = BYAW['door'] + (-20 - BYAW['door']) * s01(.35, .75, u); dr = s01(.95, 1.05, u)
            sh = .010 * sin(u * 80) if name == 's_slit' else 0; v.update(x=b[0] + sh, y=b[1], z=-.2 * dr, yaw=y); s.box.put(T(b[0] + sh, b[1], -.2 * dr) @ Rz(y * D) @ Ry((bs if name == 's_walk' else 0) * D))
            if name == 's_walk': v['feet'] = tuple((f[0], f[1], f[2] + .2 * dr, *f[3:]) for f in bw['feet'])
            f = R2(y, (0, -.30, 0)); fl = (b[0] + f[0], b[1] + f[1], 1.0 - .2 * dr), 4.2 if name == 's_slit' else 1.7; s.sets['s'].leaf(82 * (s01(.75, 1.05, u) if name == 's_ring' else 1 if name in ('s_tam', 's_meow') else 0)); v['x'] = v['x'] if name != 's_tam' else 9
            if name == 's_tam': use.discard(s.box)
            if name == 's_meow': tm['x'] = 9
        elif ks in 'tf':
            use |= {s.ttab, s.stk, s.tag, s.cut}; s.ttab.put(T(.10, .35, 0)); s.stk.put(T(TC[0], TC[1], 0)); s.cut.put(T(.12, .28, .562)); lv = 20 if ks == 't' else 19
            if t < TL.F0['c19' if False else 't_freeze']: use.add(s.forkt)
            if ks == 'f':
                use |= {s.stool, s.fork}; s.stool.put(T(TS[0], TS[1], 0)); bt = 0
                if name == 'f_bite': bt = 1 if u > .74 else 0; lv = 19
                elif name == 'f_mama': bt = 1; tear = 1; mood = .45 * s01(.6, 1.2, u); key = ((.2, -.5, 2.3), 34 * s01(.6, 1.2, u), (TS[0], TS[1], 1.0))
                elif name == 'f_m1': lv = int(19 - 9 * q); v['x'] = 9 if False else v['x']
                elif name == 'f_m2': lv = int(10 - 7 * q); w = abs(sin(u * 11)); v.update(mouth=2 + int(2.9 * w), hr=lerp((-.30, -.52, .70), (-.20, -.42, .845), w)); c.update(mouth=2 + int(2.9 * abs(cos(u * 11))), pr=lerp((-.10, -.24, .20), (-.04, -.2, .42), abs(cos(u * 11))))
                elif name == 'f_m3': lv = 0; use.discard(s.fork)
                elif t > TL.F0['f_m3']: lv = 1 if t < TL.V0['t07'] - .3 else 20
                if t > TL.F0['f_valcu'] and name != 'f_valcu': use.discard(s.fork)
                if name == 'f_valcu': bt = 0
                s.fork.bite(bt)
                if name in ('f_click', 'f_smile'): use.add(s.colv)
                if name == 'f_smile': use.add(s.bowv)
                if name == 'f_bowls':
                    c['x'] = v['x'] = 9; use -= {s.stk, s.stool, s.fork, s.ttab, s.cut}; g = s01(-.15, .15, t - TL.V0['z01']); zx = dict(x=-.86 + .10 * s01(0, .4, t - TL.V0['z01'] + .2), y=1.24, yaw=176 - 170 * g, head=(0, -14 * (1 - g), 0), mouth=min(3, talk('mouse', t, 0)), hr=(-.13, -.17, .2), hl=(.13, -.17, .2), lid=.3 if g > .5 else .5, sc=.72)
            if name == 'f_all': c['x'] = v['x'] = tm['x'] = 9
            s.cut.level(lv); tear = tear or name == 't_valsad'
            if name in ('t_burst',): use -= {s.stk}
            s.sets['t'].leaf(86 * s01(n - .13, n - .02, u) if name == 't_feed' else 86 * (1 - s01(.85, 1.15, u)) if name == 't_burst' else 0)
        elif ks == 'e':
            use |= {s.lob, s.colv, s.tag}; use |= {s.sth} if name != 'e_stuck' else set(); s.sth.put(T(HV[0], HV[1], 0)); use |= {s.bowv}
            if name in ('e_title', 'e_door'): mood = .74; leaf = 78 * (s01(.1, .8, u) - s01(2.25, 2.75, u)) if name == 'e_door' else 0; c['x'] = 9; use.discard(s.sth); key = ((.3, 3.2, 2.1), 60, (0, 1.2, .4))
            elif name == 'e_click': mood = .74 if u < .10 else 0; c['x'] = 9 if u < .1 else c['x']
            if c['x'] < 5 and name not in ('e_run', 'e_stuck', 'e_two'): use.add(s.ladle)
            if name in ('e_two', 'e_run'): leaf = 86 * s01(-.2, .1, t - TL.V0['t08'])
            if name == 'e_valcu': tear = t > TL.V0['v32']
            if name == 'e_stuck':
                leaf = 92; w = sin(u * 15) * (1 - .4 * s01(1.8, 2.4, u)); a = s01(0, .18, u); v.update(x=-.20 + .02 * w, y=1.45 + .38 * a, z=0, yaw=180, roll=5 + 2 * w, lean=14, hr=(-.44, -.42, .84 + .03 * w), hl=(.20, -.46, .60 - .03 * w), hands=('open', 'open'), palm=((0, 0, -1), (0, 0, -1)), head=(10 * w, 4 + 5 * L('valera', t), -8), wide=.8, lid=.05, angry=.8, brow=.2, look=(-14, -4) if u > 1.2 else (0, 0), feet=((-.13, .10 * w, 0, 0), (.13, -.10 * w, 0, 0)), mouth=max(2, talk('valera', t, 3)), elbow=((-1, .2, .3), (1, .5, -.5)))
                c.update(x=.24 + .02 * w, y=1.48 + .40 * a, z=.32, yaw=180, roll=-10 - 3 * w, lean=16, pr=(-.20, -.30, .30), pl=(.24, -.28, .44 + .03 * w), head=(-8 * w, 4, 8), wide=.7, lid=.08, angry=.7, brow=.1, mouth=max(2, talk('cat', t, 3)), look=(12, 6) if u > 1.2 else (0, 0), feet=((-.085, -.10 + .05 * w, .06), (.085, -.10 - .05 * w, .02))); key = ((.6, 3.9, 2.2), 34, (0, 1.8, .8)); use.discard(s.stool)
        S = s.sets[st_]
        if s.on != st_: [x.show(k == st_) for k, x in s.sets.items()]; s.on = st_; s.pv = None
        S.mood(mood); S.lights(t)
        if st_ == 'h': S.leaf(leaf)
        for p in s.P: p.show(p in use)
        s.bowl.show(name[0] == 'b')
        if name[0] == 'b': s.bowl.root.matrix_world = T(-.10, .22, 0)
        for a in (c, tm): a.pop('nod', None)
        s.v.set(**v); s.c.set(**c); s.t.set(**tm); s.c.medal.hide_render = True; s.z.set(**zx); s.tear.at(t) if tear else None; s.tear.show(bool(tear))
        if s.ladle in use: s.ladle.put(s.v.wr[0] @ T(0, .05, -.04) @ Rx(1.1)) if ks == 'h' else s.ladle.put(s.c.root.matrix_world @ T(*c['pr']) @ Rx(.9) @ Sc(.8))
        if s.fork in use: s.fork.put(s.v.wr[0] @ T(0, .06, -.03))
        if s.forkt in use: s.forkt.put(s.t.wr[0] @ T(0, .06, -.03))
        s.light(s.flash, *fl); s.light(s.key, *(key if key else ((0, 0, -6), 0, (0, 0, -9))))
        return dict(cam=cam)


class Lampa(Prop):
    """an interrogation lamp on a cord; hangs from .root down"""
    def build(s): obj('lcord', *sweep([(0, 0, 0), (0, 0, -.62)], .008, 8)[:2], mat('blk', '#15151a', .3), s.root); m = mat('lsh', '#e0302a', .3, coat=.7); o = lathe('lshade', [(0, .05), (-.05, .08), (-.16, .24), (-.17, .24), (-.06, .07), (-.01, .0)], m, s.root); o.matrix_local = T(0, 0, -.60); obj('lbulb', *ball((.06, .06, .07), (0, 0, -.72)), mat('lbulb', '#fff2c0', .4, emit=9), s.root); s.pt = point((0, 0, 0), 26, '#ffe0a0', .08); s.pt.parent = s.root; s.pt.matrix_local = T(0, 0, -.82)


class Tears(Prop):
    """two big cartoon tears on Valera's cheeks"""
    def build(s, v):
        m = mat('tear', '#bfe8ff', .02, coat=1, emit=.15); s.d = []
        for q in (-1, 1): e = empty('td', v.head); obj('tdr', *clay(lambda Q: U(ell(Q, (0, 0, 0), (.022, .016, .024)), cone(Q, (0, 0, 0), (0, .004, .05), .014, .002), .01), (-.04, -.03, -.04), (.04, .03, .07), .004), m, e); s.d.append((q, e))
    def at(s, t):
        for q, e in s.d: k = (t * .55 + (.35 if q > 0 else 0)) % 1; e.matrix_local = T(q * (.118 + .03 * k), -.250 + .015 * k, .02 - .13 * k) @ Sc(min(1, k * 5))


kit.Voices.who = property(lambda s: {v[6] for v in s.TL.VOICE}); Film.who = property(lambda s: s.vo.who)
if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
