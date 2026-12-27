# plan.py: where every button, knob and print sits on the two machines. art.py prints the panels from it, gear.py builds the parts.
# On a panel: u to the right and v away from whoever plays it, in metres, from the middle of its front edge
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ART = ROOT + '/gear/art/'
NITROUS = os.environ.get('NITROUS', ROOT + '/site/public/fonts/911porschav3.ttf'); SMALL = '/System/Library/Fonts/Helvetica.ttc'
# the sampler with the pads, on his right. W wide, D deep, ZF and ZR high in front and at the back
class S: W, D, ZF, ZR = .285, .235, .034, .060
S.L = ((S.D**2 + (S.ZR - S.ZF)**2)**.5); S.COL = [.012, .0465, .081, .1155]; S.ROW = [.0285, .063, .0975, .132]; S.PAD = .030
S.BANKS = [(u, .1572) for u in S.COL]; S.KNOBS = [(u, .1835, .0064, k, t) for u, k, t in zip(S.COL, ('dark', 'dark', 'dark', 'orange'), ('INPUT', 'MIX', 'FILTER', 'LEVEL'))]
S.LCD = (-.0825, .1935, .084, .034); S.SOFT = [(-.1225 + .020 * i, .1585) for i in range(5)]; S.WHEEL = (-.0375, .1165, .0185)
S.NUM = [(-.1225 + .019 * i, .137 - .0145 * j, str(k)) for j, r in enumerate(('789', '456', '123', '.0-')) for i, k in enumerate(r)]
S.KEYS = [(-.1195 + .0235 * i, .0705, t) for i, t in enumerate(('MODE', 'SHIFT', 'UNDO', 'STEP', 'MAIN'))]
S.PLAY = [(-.1195 + .0235 * i, .0345, k, t) for i, (k, t) in enumerate((('red', 'REC'), ('key', 'DUB'), ('key', 'STOP'), ('key', 'PLAY'), ('key', 'START')))]
# the cassette recorder with four tracks, on his left
class R: W, D, ZF, ZR = .310, .235, .030, .062
R.L = ((R.D**2 + (R.ZR - R.ZF)**2)**.5); R.CH = [-.138, -.112, -.086, -.060]; R.MASTER = -.030
R.ROWS = [(.204, 'orange', 'TRIM'), (.183, 'blue', 'HIGH'), (.162, 'blue', 'LOW'), (.141, 'white', 'SEND'), (.120, 'grey', 'PAN')]; R.TURN = [[.3, -.5, .1, .8], [-.2, .4, .9, -.1], [.6, .2, -.7, .3], [-1.2, .5, -.4, -1.5], [-.6, .7, .0, .2]]
R.SLOT = (.018, .082); R.FADE = [.066, .052, .071, .044, .062]; R.MUTE = .1015
R.WELL = (.072, .1125, .118, .080); R.GLASS = (.072, .1935, .128, .033); R.PIANO = [(.0140 + .0232 * i, .0365, t) for i, t in enumerate(('REC', 'PLAY', 'REW', 'F.FWD', 'STOP', 'PAUSE'))]
TAPE = (.1004, .0638, .0118); HUB = .0213   # a cassette, and how far its hubs are from the middle
OFF = ('mic', 'headphones')   # the user does not want these on the table (Dec 25). gear.py still knows how to build them, and leaves them out
