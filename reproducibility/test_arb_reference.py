"""Unit tests for reproducibility.arb_reference (run from the worktree root):

    <python with python-flint> -m unittest reproducibility.test_arb_reference -v

The real program outputs below were produced by the pinned JacobiRoots build (commit 5fb6e43); the mutation tests
corrupt them in the ways a wrong program could and require the checker to reject every corruption.  Tests that
run the executable itself are skipped when it is not present.
"""
import io
import math
import os
import re
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout

try:
    from flint import arb, fmpq
    HAVE_FLINT = True
except ImportError:  # pragma: no cover
    HAVE_FLINT = False

if HAVE_FLINT:
    from reproducibility import arb_reference as R

EXE = os.environ.get('JACOBI_EXE',
                     r'C:/Users/rezoc/CLionProjects/JacobiRoots-5fb6e43/build-release/JacobiRoots.exe')

# ------------------------------------------------------------------ real outputs of the pinned build
G20_ARGS = '-n 20 -a 1/3 -b -1/4 -d 30 -w'
G20_OUT = """\
root[0] = 0.990034798855052308857787357739  radius <= 3.26e-31
weight[0] = 3.87389446743196338497505588741e-03  radius <= 1.73e-33
root[1] = 0.957190014680641400415640866488  radius <= 4.05e-31
weight[1] = 1.30681990527853633221401898330e-02  radius <= 3.11e-32
root[2] = 0.902005821297186009504894863288  radius <= 3.25e-31
weight[2] = 2.58980494845567234801240006757e-02  radius <= 2.83e-32
root[3] = 0.825766399976117786812847287638  radius <= 4.04e-31
weight[3] = 4.14243712617647207627481924637e-02  radius <= 3.90e-32
root[4] = 0.730250927630669419027155579726  radius <= 3.93e-31
weight[4] = 5.88412535357652696825598730883e-02  radius <= 1.71e-32
root[5] = 0.617688999241575593801100782110  radius <= 6.90e-32
weight[5] = 7.73800617389236871942268496575e-02  radius <= 4.88e-32
root[6] = 0.490708245676129772218536472811  radius <= 2.03e-31
weight[6] = 9.62865455932881554604366556775e-02  radius <= 4.90e-32
root[7] = 0.352272926089799382199574508649  radius <= 1.91e-31
weight[7] = 1.14819672521609926833689220246e-01  radius <= 8.79e-32
root[8] = 0.205614710331177974320880350946  radius <= 1.16e-31
weight[8] = 1.32258658018471633738141118629e-01  radius <= 1.75e-31
root[9] = 0.054157231056239995414966521383  radius <= 1.13e-31
weight[9] = 1.47912960838718657466883279326e-01  radius <= 3.56e-31
root[10] = -0.098563841630567212865707416165  radius <= 4.09e-31
weight[10] = 1.61132481279628445174508657491e-01  radius <= 2.35e-31
root[11] = -0.248983339765866244632936233127  radius <= 4.68e-31
weight[11] = 1.71315935759439363527436297428e-01  radius <= 1.83e-32
root[12] = -0.393589825599767504716785973089  radius <= 2.61e-31
weight[12] = 1.77915305992573129788599867707e-01  radius <= 2.22e-31
root[13] = -0.529007566160882572448961478801  radius <= 4.66e-31
weight[13] = 1.80433402441654428909015823638e-01  radius <= 1.72e-31
root[14] = -0.652075342382208957162406813298  radius <= 2.28e-31
weight[14] = 1.78409273972178105185914041746e-01  radius <= 9.26e-32
root[15] = -0.759920257890143074276819875831  radius <= 1.16e-31
weight[15] = 1.71380245375938584237012941496e-01  radius <= 1.18e-31
root[16] = -0.850024841845707244171841994965  radius <= 2.08e-31
weight[16] = 1.58792410515777659011162944167e-01  radius <= 1.57e-31
root[17] = -0.920285960413007640702517079185  radius <= 3.21e-31
weight[17] = 1.39773686641733747197757604579e-01  radius <= 4.70e-32
root[18] = -0.969064722533396262745141592098  radius <= 5.87e-32
weight[18] = 1.12420930882450666008965062287e-01  radius <= 2.85e-31
root[19] = -0.995234667673333989141326425279  radius <= 2.70e-31
weight[19] = 7.01526644377345121514568665506e-02  radius <= 2.07e-32
n=20 a=1/3 b=-1/4 digits=30 bits=142 B=206 roots=20 max_newton_steps=3 max_radius<=4.68e-31 newton=0.00s \
certificate=0.00s weights=20 max_weight_relradius<=2.54e-30 COMPLETE_ENCLOSURE
"""

SYM7_ARGS = '-n 7 -a 3/2 -d 12 -w'
SYM7_OUT = """\
root[0] = 0.876922517772  radius <= 2.52e-13
weight[0] = 1.96355730014e-02  radius <= 2.05e-15
root[1] = 0.650834516654  radius <= 4.89e-13
weight[1] = 1.18493466927e-01  radius <= 1.44e-13
root[2] = 0.346296592181  radius <= 2.78e-13
weight[2] = 2.74204995855e-01  radius <= 4.06e-13
root[3] = 0.000000000000  radius <= 0.00e+00
weight[3] = 3.53429173529e-01  radius <= 1.49e-13
n=7 a=3/2 digits=12 bits=78 B=142 roots=4 max_newton_steps=2 max_radius<=4.89e-13 newton=0.00s certificate=0.00s \
weights=4 max_weight_relradius<=1.48e-12 COMPLETE_ENCLOSURE
"""

EXACT_ARGS = '-n 2 -a 0 -b 6 -d 10 -w'
EXACT_OUT = """\
root[0] = 0.8666666667  radius <= 3.34e-11
weight[0] = 1.428571429e+01  radius <= 4.29e-09
root[1] = 0.3333333333  radius <= 3.34e-11
weight[1] = 4.000000000e+00  radius <= 4.64e-21
n=2 a=0 b=6 digits=10 bits=71 B=135 roots=2 max_newton_steps=2 max_radius<=3.34e-11 newton=0.00s certificate=0.00s \
weights=2 max_weight_relradius<=3.01e-10 COMPLETE_ENCLOSURE
"""

TIE_ARGS = '-n 2 -a 7/10 -b -1/2 -d 1 -w'
TIE_OUT = """\
root[0] = 0.3  radius <= 5.01e-02
weight[0] = 9e-01  radius <= 3.51e-02
root[1] = -0.8  radius <= 2.15e-02
weight[1] = 2e+00  radius <= 4.94e-01
n=2 a=7/10 b=-1/2 digits=1 bits=40 B=104 roots=2 max_newton_steps=1 max_radius<=5.01e-02 newton=0.00s \
certificate=0.00s weights=2 max_weight_relradius<=1.98e-01 COMPLETE_ENCLOSURE
"""

TIE_REFL_ARGS = '-n 2 -a -1/2 -b 7/10 -d 1 -w'
TIE_REFL_OUT = """\
root[0] = 0.8  radius <= 2.15e-02
weight[0] = 2e+00  radius <= 4.94e-01
root[1] = -0.3  radius <= 5.01e-02
weight[1] = 9e-01  radius <= 3.51e-02
n=2 a=-1/2 b=7/10 digits=1 bits=40 B=104 roots=2 max_newton_steps=1 max_radius<=5.01e-02 newton=0.00s \
certificate=0.00s weights=2 max_weight_relradius<=1.98e-01 COMPLETE_ENCLOSURE
"""

TIE_K_ARGS = '-n 2 -a 7/10 -b -1/2 -k 0 -d 1 -w'
TIE_K_OUT = """\
root[0] = 0.3  radius <= 5.01e-02
weight[0] = 9e-01  radius <= 3.51e-02
n=2 a=7/10 b=-1/2 digits=1 bits=100 B=100 roots=1 max_newton_steps=2 max_radius<=5.01e-02 newton=0.00s \
certificate=0.00s weights=1 max_weight_relradius<=4.05e-02 ISOLATED_BY_STURM
"""

B115_ARGS = '-n 50 -d 30 -B 115 -w'
B115_OUT = """\
root[0] = 0.998866404420071050185459444974  radius <= 2.20e-31
weight[0] = 2.90862255315514095840072434286e-03  radius <= 1.30e-32
root[1] = 0.994031969432090712585108200421  radius <= 3.07e-31
weight[1] = 6.75979919574540150277887817799e-03  radius <= 1.74e-32
root[2] = 0.985354084048005882309009625632  radius <= 4.90e-31
weight[2] = 1.05905483836509692635696814992e-02  radius <= 5.16e-32
root[3] = 0.972864385106692073713344104606  radius <= 2.53e-31
weight[3] = 1.43808227614855744193789089273e-02  radius <= 3.22e-32
root[4] = 0.956610955242807942997745644157  radius <= 3.78e-31
weight[4] = 1.81155607134893903512599434224e-02  radius <= 5.00e-32
root[5] = 0.936656618944877933780874947272  radius <= 4.97e-31
weight[5] = 2.17802431701247929815920690627e-02  radius <= 1.44e-32
root[6] = 0.913078556655791893089735642772  radius <= 3.43e-31
weight[6] = 2.53606735700123904401948783854e-02  radius <= 4.64e-32
root[7] = 0.885967979523613048637540982467  radius <= 2.47e-31
weight[7] = 2.88429935805351980299063731132e-02  radius <= 3.70e-32
root[8] = 0.855429769429946084611362643935  radius <= 2.43e-31
weight[8] = 3.22137282235780166481658273230e-02  radius <= 8.83e-33
root[9] = 0.821582070859335948356254110874  radius <= 6.06e-32
weight[9] = 3.54598356151461541607346110010e-02  radius <= 2.83e-32
root[10] = 0.784555832900399263905305196341  radius <= 8.92e-33
weight[10] = 3.85687566125876752447701502364e-02  radius <= 1.81e-32
root[11] = 0.744494302226068538260536252682  radius <= 1.95e-31
weight[11] = 4.15284630901476974224119789641e-02  radius <= 3.69e-32
root[12] = 0.701552468706822251089546257884  radius <= 3.45e-31
weight[12] = 4.43275043388032754920222868304e-02  radius <= 8.94e-33
root[13] = 0.655896465685439360781624864004  radius <= 3.21e-31
weight[13] = 4.69550513039484329656330136350e-02  radius <= 1.56e-32
root[14] = 0.607702927184950239180381796392  radius <= 1.68e-31
weight[14] = 4.94009384494663149212435807514e-02  radius <= 3.64e-32
root[15] = 0.557158304514650054315522909626  radius <= 1.99e-31
weight[15] = 5.16557030695811384899052958401e-02  radius <= 8.53e-33
root[16] = 0.504458144907464201651459131849  radius <= 1.42e-31
weight[16] = 5.37106218889962465234587972557e-02  radius <= 3.81e-32
root[17] = 0.449806334974038789147131467778  radius <= 3.76e-31
weight[17] = 5.55577448062125176235674256123e-02  radius <= 3.36e-32
root[18] = 0.393414311897565127394229253824  radius <= 1.83e-31
weight[18] = 5.71899256477283837230293150660e-02  radius <= 1.03e-32
root[19] = 0.335500245419437356836988257291  radius <= 7.18e-32
weight[19] = 5.86008498132224458351224366308e-02  radius <= 5.13e-32
root[20] = 0.276288193779531990327645278521  radius <= 1.31e-31
weight[20] = 5.97850587042654575095764053126e-02  radius <= 1.73e-32
root[21] = 0.216007236876041756847284532617  radius <= 1.02e-31
weight[21] = 6.07379708417702160317500153848e-02  radius <= 1.36e-32
root[22] = 0.154890589998145902071628620941  radius <= 1.10e-31
weight[22] = 6.14558995903166637564067860839e-02  radius <= 1.91e-32
root[23] = 0.093174701560086140854450377640  radius <= 4.00e-31
weight[23] = 6.19360674206832433840875097808e-02  radius <= 3.43e-32
root[24] = 0.031098338327188876112328989666  radius <= 5.09e-32
weight[24] = 6.21766166553472623210331073606e-02  radius <= 1.68e-32
n=50 a=0 digits=30 bits=144 B=115 roots=25 max_newton_steps=3 max_radius<=4.97e-31 newton=0.00s certificate=0.00s \
weights=25 max_weight_relradius<=4.88e-30 WEIGHTS_NOT_CERTIFIED
"""
B115_ERR = """\
weight[0]: the certified enclosure (relative radius 2.89e-30) does not fix significant digit 30
weight[1]: the certified enclosure (relative radius 1.83e-30) does not fix significant digit 30
weight[2]: the certified enclosure (relative radius 9.95e-31) does not fix significant digit 30
weight[19]: the certified enclosure (relative radius 4.56e-32) does not fix significant digit 30
"""

B70_ARGS = '-n 20 -a 1/3 -b -1/4 -d 20 -B 70 -w'
B70_OUT = """\
root[0] = 0.99003479885505230886  radius <= 2.00e-20
weight[0] = 3.8738944674319633849e-03  radius <= 1.73e-20
root[1] = 0.95719001468064140042  radius <= 7.52e-21
weight[1] = 1.3068199052785363322e-02  radius <= 2.52e-20
root[2] = 0.90200582129718600950  radius <= 8.51e-21
weight[2] = 2.5898049484556723480e-02  radius <= 3.48e-20
root[3] = 0.82576639997611778681  radius <= 6.51e-21
weight[3] = 4.1424371261764720763e-02  radius <= 4.51e-20
root[4] = 0.73025092763066941903  radius <= 7.43e-21
weight[4] = 5.8841253535765269684e-02  radius <= 5.11e-20
root[5] = 0.61768899924157559380  radius <= 3.45e-21
weight[5] = 7.7380061738923687197e-02  radius <= 5.14e-20
root[6] = 0.49070824567612977222  radius <= 3.04e-21
weight[6] = 9.6286545593288155463e-02  radius <= 4.54e-20
root[7] = 0.35227292608979938220  radius <= 2.01e-21
weight[7] = 1.1481967252160992684e-01  radius <= 5.40e-20
root[8] = 0.20561471033117797432  radius <= 2.78e-21
weight[8] = 1.3225865801847163374e-01  radius <= 6.57e-20
root[9] = 0.05415723105623999541  radius <= 6.82e-21
weight[9] = 1.4791296083871865747e-01  radius <= 7.48e-20
root[10] = -0.09856384163056721287  radius <= 7.28e-21
weight[10] = 1.6113248127962844518e-01  radius <= 8.18e-20
root[11] = -0.24898333976586624463  radius <= 5.10e-21
weight[11] = 1.7131593575943936353e-01  radius <= 9.76e-20
root[12] = -0.39358982559976750472  radius <= 7.24e-21
weight[12] = 1.7791530599257312979e-01  radius <= 1.14e-19
root[13] = -0.52900756616088257245  radius <= 5.26e-21
weight[13] = 1.8043340244165442891e-01  radius <= 1.27e-19
root[14] = -0.65207534238220895716  radius <= 5.55e-21
weight[14] = 1.7840927397217810519e-01  radius <= 1.49e-19
root[15] = -0.75992025789014307428  radius <= 6.37e-21
weight[15] = 1.7138024537593858424e-01  radius <= 1.46e-19
root[16] = -0.85002484184570724417  radius <= 6.22e-21
weight[16] = 1.5879241051577765901e-01  radius <= 1.96e-19
root[17] = -0.92028596041300764070  radius <= 4.14e-21
weight[17] = 1.3977368664173374720e-01  radius <= 1.70e-19
root[18] = -0.96906472253339626275  radius <= 7.21e-21
weight[18] = 1.1242093088245066601e-01  radius <= 2.55e-19
root[19] = -0.99523466767333398914  radius <= 2.03e-20
weight[19] = 7.0152664437734512147e-02  radius <= 5.33e-19
n=20 a=1/3 b=-1/4 digits=20 bits=109 B=70 roots=20 max_newton_steps=2 max_radius<=2.03e-20 newton=0.00s \
certificate=0.00s weights=20 max_weight_relradius<=7.60e-18 DIGITS_NOT_CERTIFIED
"""
B70_ERR = """\
root[0]: the certified enclosure (radius 1.71e-20 about its exact center) does not fix decimal 20
root[19]: the certified enclosure (radius 1.96e-20 about its exact center) does not fix decimal 20
weight[0]: the certified enclosure (relative radius 4.45e-18) does not fix significant digit 20
weight[1]: the certified enclosure (relative radius 1.91e-18) does not fix significant digit 20
weight[2]: the certified enclosure (relative radius 1.34e-18) does not fix significant digit 20
weight[3]: the certified enclosure (relative radius 1.09e-18) does not fix significant digit 20
weight[4]: the certified enclosure (relative radius 8.66e-19) does not fix significant digit 20
... and 15 more
"""

B1_ARGS = '-n 13 -a -1/2 -d 5 -B 1 -w'
B1_OUT = """\
root[0] = 0.50000  radius <= 3.01e-01
root[1] = 0.50000  radius <= 3.01e-01
root[2] = 0.50000  radius <= 3.01e-01
root[3] = 0.50000  radius <= 3.01e-01
root[4] = 0.00000  radius <= 3.01e-01
root[5] = 0.00000  radius <= 3.01e-01
root[6] = 0.00000  radius <= 0.00e+00
n=13 a=-1/2 digits=5 bits=57 B=1 roots=7 max_newton_steps=1 max_radius<=3.01e-01 newton=0.00s certificate=0.00s \
weights=0 max_weight_relradius<=inf NOT_CERTIFIED
"""
B1_ERR = """\
completeness not proven (enclosures overlapping a neighbour: root[0], root[1], root[2], root[3], root[4] and 1 more; \
enclosures not above 0: root[4], root[5])
each printed interval contains a zero of P_n, but not necessarily the zero with its index
weights not computed: the root indices are not proven
root[0]: the certified enclosure (radius 3.01e-01 about its exact center) does not fix decimal 5
root[1]: the certified enclosure (radius 3.01e-01 about its exact center) does not fix decimal 5
root[2]: the certified enclosure (radius 3.01e-01 about its exact center) does not fix decimal 5
root[3]: the certified enclosure (radius 3.01e-01 about its exact center) does not fix decimal 5
root[4]: the certified enclosure (radius 3.01e-01 about its exact center) does not fix decimal 5
... and 1 more
"""

SF_ARGS = '-n 6 -a 1/3 -b -1/4 -d 5 -k 2 -B 2 -w'
SF_OUT = """\
root[2] = 0.00000  radius <= 6.43e-01
n=6 a=1/3 b=-1/4 digits=5 bits=49 B=2 roots=1 max_newton_steps=2 max_radius<=6.43e-01 newton=0.00s \
certificate=0.00s weights=0 max_weight_relradius<=inf STURM_FAILED
"""
SF_ERR = """\
index not proven: Sturm counts do not isolate the enclosure of root[2]
the printed interval contains a zero of P_n, but not necessarily the zero with index 2
weights not computed: the root indices are not proven
root[2]: the certified enclosure (radius 6.43e-01 about its exact center) does not fix decimal 5
"""


# ------------------------------------------------------------------ helpers to corrupt outputs
def _lines(text):
    return text.splitlines()


def _join(lines):
    return '\n'.join(lines) + '\n'


def _bump_last_digit(value):
    """Change the last digit of a printed number (keeping its length)."""
    m = re.search(r'(\d)(e[+-]\d+)?$', value)
    i = m.start(1)
    digit = int(value[i])
    return value[:i] + str((digit + 1) % 10 if digit != 9 else 8) + value[i + 1:]


def _replace_value(text, kind, index, transform, field=0):
    """Apply transform to the value (field 0) or radius (field 1) of root[index] / weight[index]."""
    out = []
    pat = re.compile(r'(%s\[%d\] = )(\S+)(  radius <= )(\S+)$' % (kind, index))
    for ln in _lines(text):
        m = pat.match(ln)
        if m:
            val, rad = m.group(2), m.group(4)
            if field == 0:
                val = transform(val)
            else:
                rad = transform(rad)
            ln = m.group(1) + val + m.group(3) + rad
        out.append(ln)
    return _join(out)


def _tenth(radius_text):
    M, e, digits = R.parse_sci(radius_text)
    return '%d.%02de%+03d' % (M // 100, M % 100, e - 1)


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestRounding(unittest.TestCase):
    def test_round_fixed_half_away(self):
        self.assertEqual(R.round_fixed(fmpq(1, 4), 1), 3)          # 0.25 -> 0.3
        self.assertEqual(R.round_fixed(fmpq(-1, 4), 1), -3)        # -0.25 -> -0.3
        self.assertEqual(R.round_fixed(fmpq(7, 20), 1), 4)         # 0.35 -> 0.4
        self.assertEqual(R.round_fixed(fmpq(-1, 20), 1), -1)       # -0.05 -> -0.1
        self.assertEqual(R.round_fixed(fmpq(1, 25), 1), 0)         # 0.04 -> 0.0
        self.assertEqual(R.round_fixed(fmpq(-1, 25), 1), 0)
        self.assertEqual(R.round_fixed(fmpq(13, 15), 10), 8666666667)
        self.assertEqual(R.round_fixed(fmpq(2499999, 10 ** 7), 1), 2)
        self.assertEqual(R.round_fixed(fmpq(-995, 1000), 2), -100)

    def test_fixed_boundary(self):
        self.assertEqual(R.fixed_boundary(2, 3, 1), fmpq(1, 4))
        self.assertEqual(R.fixed_boundary(-3, -2, 1), fmpq(-1, 4))
        self.assertEqual(R.fixed_boundary(-1, 0, 2), fmpq(-1, 200))
        self.assertEqual(R.fixed_boundary(0, 1, 2), fmpq(1, 200))
        for q in (fmpq(1, 4), fmpq(-1, 4), fmpq(-1, 200)):    # the boundary itself rounds away from zero
            N = R.round_fixed(q, 1 if q.q == 4 else 2)
            self.assertEqual(abs(N), 3 if q.q == 4 else 1)

    def test_round_sig(self):
        self.assertEqual(R.round_sig(fmpq(9995, 1000), 3), (100, 1))      # carry: 9.995 -> 1.00e+01
        self.assertEqual(R.round_sig(fmpq(9994, 1000), 3), (999, 0))
        self.assertEqual(R.round_sig(fmpq(1, 4), 1), (3, -1))             # tie away: 2.5e-01 -> 3e-01
        self.assertEqual(R.round_sig(fmpq(25, 1000), 1), (3, -2))
        self.assertEqual(R.round_sig(fmpq(100, 7), 10), (1428571429, 1))
        self.assertEqual(R.round_sig(fmpq(4), 10), (4000000000, 0))
        self.assertEqual(R.round_sig(fmpq(1, 10 ** 400), 3), (100, -400))
        self.assertEqual(R.round_sig(fmpq(999999, 10 ** 6), 2), (10, 0))   # 0.999999 -> 1.0e+00
        self.assertEqual(R._sig_text(100, 1, 3), '1.00e+01')
        self.assertEqual(R._sig_text(9, -1, 1), '9e-01')
        self.assertEqual(R.sig_boundary(999, 0, 3), fmpq(1999, 200))          # 9.995

    def test_floor_log10(self):
        self.assertEqual(R.floor_log10(fmpq(1000)), 3)
        self.assertEqual(R.floor_log10(fmpq(999)), 2)
        self.assertEqual(R.floor_log10(fmpq(1, 1000)), -3)
        self.assertEqual(R.floor_log10(fmpq(999, 1000)), -1)
        self.assertEqual(R.floor_log10(fmpq(10 ** 5000 + 1, 3)), 4999)

    def test_prev_printed(self):
        self.assertEqual(R.prev_printed('4.29e-09'), R.parse_decimal('4.28e-09'))
        self.assertEqual(R.prev_printed('1.00e-30'), R.parse_decimal('9.99e-31'))
        self.assertEqual(R.prev_printed('0.00e+00'), 0)


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestParsing(unittest.TestCase):
    def test_parameters(self):
        P = R.parse_param
        self.assertEqual(P('7/10'), fmpq(7, 10))
        self.assertEqual(P('-1/2'), fmpq(-1, 2))
        self.assertEqual(P('1/-2'), fmpq(-1, 2))
        self.assertEqual(P('0.7'), fmpq(7, 10))
        self.assertEqual(P('-0.99'), fmpq(-99, 100))
        self.assertEqual(P('.75'), fmpq(3, 4))
        self.assertEqual(P('-.75'), fmpq(-3, 4))
        self.assertEqual(P('2.'), fmpq(2))
        self.assertEqual(P('+3'), fmpq(3))
        self.assertEqual(P('-999/1000'), fmpq(-999, 1000))
        for bad in ('1/0', 'abc', '1.2.3', '.', '-', '1e5', ' 1', '1/2/3', '0x10', '1_0', ''):
            with self.assertRaises(ValueError, msg=bad):
                P(bad)

    def test_decimals(self):
        self.assertEqual(R.parse_fixed('-0.3'), (-3, 1))
        self.assertEqual(R.parse_fixed('0.8666666667'), (8666666667, 10))
        self.assertEqual(R.parse_fixed('-0.000'), (0, 3))
        self.assertEqual(R.parse_sci('1.428571429e+01'), (1428571429, 1, 10))
        self.assertEqual(R.parse_sci('9e-01'), (9, -1, 1))
        self.assertEqual(R.parse_decimal('1.428571429e+01'), fmpq(1428571429, 10 ** 8))
        self.assertEqual(R.parse_decimal('4.64e-21'), fmpq(464, 10 ** 23))
        self.assertEqual(R.parse_decimal('0.00e+00'), 0)
        self.assertEqual(R.parse_decimal('-0.3333333333'), fmpq(-3333333333, 10 ** 10))
        big = '0.' + '7' * 10000                 # beyond Python's default int/str digit limit
        self.assertEqual(R.parse_decimal(big), fmpq(int('7' * 10000), 10 ** 10000))
        for bad in ('0.3.4', '1e', 'inf', 'nan', '0,5'):
            with self.assertRaises(ValueError, msg=bad):
                R.parse_decimal(bad)

    def test_arb_bounds_exact(self):
        with R._prec(300):
            x = arb(fmpq(1, 3))
            lo, hi = R.arb_bounds(x)
            self.assertTrue(lo < fmpq(1, 3) < hi)
            self.assertLess(hi - lo, fmpq(1, 2 ** 290))           # not rounded to 53 bits
        with R._prec(53):
            lo2, hi2 = R.arb_bounds(x)                           # independent of the current precision
        self.assertEqual((lo, hi), (lo2, hi2))


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestRecurrenceAndSturm(unittest.TestCase):
    def test_ratio_product_matches_arb_jacobi_p(self):
        cases = [(fmpq(0), fmpq(0)), (fmpq(1, 3), fmpq(-1, 4)), (fmpq(1, 2), fmpq(-1, 2)),     # a+b = 0
                 (fmpq(-1, 3), fmpq(-2, 3)), (fmpq(-1, 2), fmpq(-1, 2)), (fmpq(50), fmpq(1, 7))]  # a+b = -1
        pts = [fmpq(3, 10), fmpq(-7, 9), fmpq(99, 100), fmpq(1), fmpq(13, 7)]
        with R._prec(256):
            for a, b in cases:
                fam = R.Family(a, b)
                for n in (1, 2, 3, 7, 30, 50):
                    st = R.Steps(fam, n)
                    for x in pts:
                        ref = arb(x).jacobi_p(n, arb(a), arb(b))
                        mine = R.ratio_product(st, arb(x))
                        exact = R.exact_value(fam, n, x)
                        self.assertTrue(mine.overlaps(ref), (a, b, n, x))
                        self.assertTrue(ref.overlaps(arb(exact)), (a, b, n, x))
                        self.assertTrue(mine.overlaps(arb(exact)), (a, b, n, x))

    def test_sturm_legendre(self):
        with R._prec(128):
            st2 = R.Steps(R.Family(fmpq(0), fmpq(0)), 2)          # zeros +-0.57735
            for x, V in ((fmpq(1, 10), 1), (fmpq(3, 5), 0), (fmpq(-3, 5), 2), (fmpq(1, 2), 1), (fmpq(-1, 2), 1)):
                self.assertEqual(R.sturm_count(st2, arb(x)), V, x)
            self.assertEqual(R.sturm_count(st2, arb(0)), 1)       # P_1(0) = 0: counted over the pair (P_0, P_1, P_2)
            st3 = R.Steps(R.Family(fmpq(0), fmpq(0)), 3)          # zeros 0, +-0.774597
            for x, V in ((fmpq(1, 10), 1), (fmpq(-1, 10), 2), (fmpq(4, 5), 0), (fmpq(-4, 5), 3), (fmpq(7, 10), 1),
                         (fmpq(2), 0), (fmpq(-2), 3)):
                self.assertEqual(R.sturm_count(st3, arb(x)), V, x)
            self.assertIsNone(R.sturm_count(st3, arb(0)))         # P_3(0) = 0: undecided, not guessed
            st10 = R.Steps(R.Family(fmpq(3, 2), fmpq(3, 2)), 10)  # every odd P_k vanishes at 0
            self.assertEqual(R.sturm_count(st10, arb(0)), 5)
            self.assertEqual(R.sturm_count(st10, arb(0).union(arb(fmpq(1, 2 ** 100)))), 5)

    def test_degree_zero(self):
        # regression: ratio_product over m = 0 steps returned P_1(x) instead of P_0 = 1, which made the n = 1
        # weight (derivative factor P_0^{(a+1,b+1)} = 1) wrong
        with R._prec(128):
            for a, b in ((fmpq(4, 3), fmpq(3, 4)), (fmpq(0), fmpq(0)), (fmpq(-1, 2), fmpq(7, 10))):
                st0 = R.Steps(R.Family(a, b), 0)
                for x in (fmpq(1, 5), fmpq(-3, 7), fmpq(0)):
                    self.assertTrue(R.ratio_product(st0, arb(x)) == 1, (a, b, x))
                    self.assertEqual(R.sturm_count(st0, arb(x)), 0, (a, b, x))
                    self.assertTrue(R.log_derivative(st0, arb(x)) == 0, (a, b, x))
            # n = 1: the single Gauss-Jacobi node (b-a)/(a+b+2) carries the whole mass mu_0
            a, b = fmpq(4, 3), fmpq(3, 4)
            W = R.Reference(1, a, b).weight(arb((b - a) / (a + b + 2)), 128)
            self.assertTrue(W.overlaps(R.mu0_ball(a, b)), W)

    def test_program_limits(self):
        # the program rejects these arguments (exit 2), so the checker must not accept output for them
        for bad in ('-n 1 -d 5 -w', '-n 0 -d 5', '-n 5 -d 0', '-n 5 -a -1', '-n 5 -a 0 -b -3/2', '-n 5 -k -1'):
            with self.assertRaises(ValueError, msg=bad):
                R.parse_program_args(bad.split())
        out = ('root[0] = -0.07547  radius <= 1.00e-05\nweight[0] = 3.6029e+00  radius <= 1.00e-04\n'
               'n=1 a=4/3 b=3/4 digits=5 bits=60 B=100 roots=1 max_newton_steps=1 max_radius<=1.00e-05 newton=0.00s '
               'certificate=0.00s weights=1 max_weight_relradius<=1.00e-04 COMPLETE_ENCLOSURE\n')
        res = R.check_run('-n 1 -a 4/3 -b 3/4 -d 5 -w'.split(), out, '', 0)
        self.assertFalse(res['passed'])
        self.assertIn('input', [f['kind'] for f in res['failures']])

    def test_exact_ties(self):
        self.assertEqual(R.exact_value(R.Family(fmpq(7, 10), fmpq(-1, 2)), 2, fmpq(1, 4)), 0)
        self.assertEqual(R.exact_value(R.Family(fmpq(-1, 2), fmpq(7, 10)), 2, fmpq(-1, 4)), 0)
        ref = R.Reference(2, fmpq(7, 10), fmpq(-1, 2))
        self.assertEqual(ref.count(fmpq(1, 4) + fmpq(1, 10 ** 30), 200), 0)
        self.assertEqual(ref.count(fmpq(1, 4) - fmpq(1, 10 ** 30), 200), 1)


def _locate_weight(n, a, b, l, x0, d=40):
    ref = R.Reference(n, a, b)
    E = math.ceil(3.33 * (d + 30))
    P = ref.prec_for(E)
    with R._prec(P):
        x = arb(x0).mid()
    loc = ref.locate(l, x, E)
    with R._prec(P):
        X = R.ball(loc.lo, loc.hi)
    return loc, ref.weight(X, P), P


def _q(x):
    return fmpq(*float(x).as_integer_ratio())


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestWeights(unittest.TestCase):
    def test_legendre_n5(self):
        for l in range(5):
            if l == 2:
                continue                                           # the zero 0: centre formula below
            with R._prec(300):
                xa, wa = arb.legendre_p_root(5, l, weight=True)
            loc, W, P = _locate_weight(5, fmpq(0), fmpq(0), l, _q(xa.mid()))
            with R._prec(P):
                self.assertTrue(arb(loc.lo) < xa < arb(loc.hi))
                self.assertTrue(W.overlaps(wa))
                self.assertLess(W.rad() / W.mid(), arb(10) ** -50)
        with R._prec(300):
            _, wc = arb.legendre_p_root(5, 2, weight=True)
            self.assertTrue(R.Reference(5, 0, 0).centre_weight(300).overlaps(wc))     # 128/225

    def test_chebyshev_t(self):
        for n in (4, 7, 64):
            for l in sorted({0, n // 3, n - 1}):
                x0 = _q(math.cos((2 * l + 1) * math.pi / (2 * n)))
                loc, W, P = _locate_weight(n, fmpq(-1, 2), fmpq(-1, 2), l, x0)
                with R._prec(P):
                    self.assertTrue(W.overlaps(arb.pi() / n), (n, l))
        with R._prec(300):
            self.assertTrue(R.Reference(7, fmpq(-1, 2), fmpq(-1, 2)).centre_weight(300).overlaps(arb.pi() / 7))

    def test_zero_shared_with_an_intermediate_polynomial(self):
        # T_1000 and U_399 (the shifted family of T) share the zero cos(pi/400): the ratio product must cope
        n, l = 1000, 2
        loc, W, P = _locate_weight(n, fmpq(-1, 2), fmpq(-1, 2), l, _q(math.cos(5 * math.pi / 2000)))
        with R._prec(P):
            self.assertTrue(W.is_finite())
            self.assertTrue(W.overlaps(arb.pi() / n))
            self.assertLess(W.rad() / W.mid(), arb(10) ** -50)

    def test_exact_case_0_6(self):
        for l, zero, w in ((0, fmpq(13, 15), fmpq(100, 7)), (1, fmpq(1, 3), fmpq(4))):
            loc, W, P = _locate_weight(2, fmpq(0), fmpq(6), l, zero + fmpq(1, 10 ** 9))
            self.assertTrue(loc.lo < zero < loc.hi)
            wlo, whi = R.arb_bounds(W)
            self.assertTrue(wlo <= w <= whi)
        with R._prec(200):
            self.assertTrue(R.mu0_ball(fmpq(0), fmpq(6)).overlaps(arb(fmpq(128, 7))))   # 100/7 + 4

    def test_moment_factors(self):
        self.assertEqual(R.moment_factor(fmpq(0), fmpq(0), 2), fmpq(1, 3))         # Legendre: mu_2/mu_0
        self.assertEqual(R.moment_factor(fmpq(0), fmpq(0), 3), 0)
        self.assertEqual(R.moment_factor(fmpq(-1, 2), fmpq(-1, 2), 2), fmpq(1, 2))  # Chebyshev T
        self.assertEqual(R.moment_factor(fmpq(-1, 2), fmpq(-1, 2), 4), fmpq(3, 8))


def _check(args, out, err='', code=0):
    return R.check_run(args.split(), out, err, code)


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestRealOutputs(unittest.TestCase):
    def assertPassed(self, res):
        self.assertTrue(res['passed'], (res['failures'], res['undecided']))

    def test_general_complete(self):
        res = _check(G20_ARGS, G20_OUT)
        self.assertPassed(res)
        self.assertEqual(res['checked_nodes'], list(range(20)))
        self.assertEqual(res['checked_weights'], list(range(20)))
        self.assertEqual(res['node_index_proofs'], 20)
        self.assertEqual(res['rounding_checks'], 40)
        self.assertEqual(res['radius_checks'], 40)
        self.assertEqual([m['m'] for m in res['moment_checks'] if m['passed']], [0, 1, 2, 3, 4])
        self.assertLess(res['max_node_error_over_radius'], 1)
        self.assertLess(res['max_weight_error_over_radius'], 1)

    def test_symmetric_odd_centre(self):
        res = _check(SYM7_ARGS, SYM7_OUT)
        self.assertPassed(res)
        self.assertEqual(res['checked_nodes'], [0, 1, 2, 3])
        self.assertEqual(len(res['moment_checks']), 5)

    def test_exact_rational_case(self):
        self.assertPassed(_check(EXACT_ARGS, EXACT_OUT))

    def test_exact_ties(self):
        for args, out, which in ((TIE_ARGS, TIE_OUT, 'root[0]'), (TIE_REFL_ARGS, TIE_REFL_OUT, 'root[1]'),
                                 (TIE_K_ARGS, TIE_K_OUT, 'root[0]')):
            res = _check(args, out)
            self.assertPassed(res)
            self.assertTrue(any(which in nt and 'exactly the decimal tie' in nt for nt in res['notes']), res['notes'])

    def test_tie_rounded_toward_zero_fails(self):
        bad = TIE_OUT.replace('root[0] = 0.3', 'root[0] = 0.2')
        res = _check(TIE_ARGS, bad)
        self.assertFalse(res['passed'])
        self.assertIn('node-rounding', [f['kind'] for f in res['failures']])

    def test_weights_not_certified(self):
        res = _check(B115_ARGS, B115_OUT, B115_ERR, 1)
        self.assertPassed(res)
        self.assertEqual(res['legendre_arb_checks'], 25)
        self.assertEqual(res['rounding_checks'], 25 + 21)           # 4 weights carry no rounding claim

    def test_digits_not_certified_truncated_stderr(self):
        res = _check(B70_ARGS, B70_OUT, B70_ERR, 1)
        self.assertPassed(res)

    def test_exit_code_not_given_is_undecided(self):
        # regression: without the exit code the status/exit-code claim was skipped with a note and the run passed
        res = _check(EXACT_ARGS, EXACT_OUT, '', None)
        self.assertFalse(res['passed'])
        self.assertEqual(res['failures'], [])
        self.assertEqual([u['kind'] for u in res['undecided']], ['exit-code'])

    def test_not_certified(self):
        res = _check(B1_ARGS, B1_OUT, B1_ERR, 1)
        self.assertPassed(res)
        self.assertEqual(res['radius_checks'], 7)
        self.assertEqual(res['node_index_proofs'], 0)

    def test_sturm_failed(self):
        self.assertPassed(_check(SF_ARGS, SF_OUT, SF_ERR, 1))


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestMutations(unittest.TestCase):
    """Every corruption of a real output must FAIL."""

    def assertFails(self, args, out, err='', code=0, kinds=None):
        res = R.check_run(args.split(), out, err, code)
        self.assertFalse(res['passed'], 'corrupted output accepted')
        if kinds:
            found = {f['kind'] for f in res['failures']}
            self.assertTrue(found & set(kinds), (found, res['failures'][:3], res['undecided'][:3]))
        return res

    def test_a_node_last_digit(self):
        for l in (0, 9, 19):
            bad = _replace_value(G20_OUT, 'root', l, _bump_last_digit)
            self.assertNotEqual(bad, G20_OUT)
            self.assertFails(G20_ARGS, bad, kinds=['node-rounding'])
        bad = _replace_value(SYM7_OUT, 'root', 1, _bump_last_digit)
        self.assertFails(SYM7_ARGS, bad, kinds=['node-rounding'])

    def test_b_weight_last_digit(self):
        for l in (0, 10, 19):
            bad = _replace_value(G20_OUT, 'weight', l, _bump_last_digit)
            self.assertNotEqual(bad, G20_OUT)
            self.assertFails(G20_ARGS, bad, kinds=['weight-rounding'])
        bad = _replace_value(SYM7_OUT, 'weight', 3, _bump_last_digit)        # the centre's weight
        self.assertFails(SYM7_ARGS, bad, kinds=['weight-rounding'])

    def test_c_radius_tenth(self):
        # root[11] has the largest radius (4.68e-31): its error is dominated by the rounding to 30 decimals
        bad = _replace_value(G20_OUT, 'root', 11, _tenth, field=1)
        self.assertIn('4.68e-32', bad)
        self.assertFails(G20_ARGS, bad, kinds=['node-radius'])
        bad = _replace_value(EXACT_OUT, 'root', 0, _tenth, field=1)
        self.assertFails(EXACT_ARGS, bad, kinds=['node-radius'])
        bad = _replace_value(EXACT_OUT, 'weight', 0, _tenth, field=1)        # 1.43e-09 error, radius 4.29e-10
        self.assertFails(EXACT_ARGS, bad, kinds=['weight-radius'])

    def test_d_swapped_indices(self):
        lines = _lines(G20_OUT)
        i3 = next(i for i, ln in enumerate(lines) if ln.startswith('root[3] '))
        i4 = next(i for i, ln in enumerate(lines) if ln.startswith('root[4] '))
        a, b = lines[i3].split(' = ', 1)[1], lines[i4].split(' = ', 1)[1]
        lines[i3], lines[i4] = 'root[3] = ' + b, 'root[4] = ' + a              # values exchanged, labels kept
        self.assertFails(G20_ARGS, _join(lines), kinds=['node-index', 'node-radius'])
        lines = _lines(G20_OUT)                                                # labels exchanged
        lines[i3], lines[i4] = lines[i3].replace('root[3]', 'root[4]'), lines[i4].replace('root[4]', 'root[3]')
        self.assertFails(G20_ARGS, _join(lines))

    def test_e_scaled_weights(self):
        d = 30
        factor = 1 + fmpq(1, 10 ** (d - 3))

        def scale(text):
            M, e, digits = R.parse_sci(text)
            M2, e2 = R.round_sig(R.sci_value(M, e, digits) * factor, digits)
            return R._sig_text(M2, e2, digits)

        bad = G20_OUT
        for l in range(20):
            bad = _replace_value(bad, 'weight', l, scale)
        res = self.assertFails(G20_ARGS, bad, kinds=['weight-rounding', 'weight-radius', 'moments'])
        kinds = [f['kind'] for f in res['failures']]
        self.assertGreaterEqual(kinds.count('weight-radius'), 15)
        self.assertIn('moments', kinds)

    def test_weak_status_interval_without_zero(self):
        bad = SF_OUT.replace('root[2] = 0.00000  radius <= 6.43e-01', 'root[2] = 0.00000  radius <= 1.00e-01')
        self.assertFails(SF_ARGS, bad, SF_ERR, 1, kinds=['node-radius'])
        bad = B1_OUT.replace('root[3] = 0.50000  radius <= 3.01e-01', 'root[3] = 0.50000  radius <= 1.00e-03')
        self.assertFails(B1_ARGS, bad, B1_ERR, 1, kinds=['node-radius'])

    def test_partial_status_claims(self):
        # an unnamed weight of a WEIGHTS_NOT_CERTIFIED run still carries its rounding claim
        bad = _replace_value(B115_OUT, 'weight', 10, _bump_last_digit)
        self.assertFails(B115_ARGS, bad, B115_ERR, 1, kinds=['weight-rounding'])
        # a certified status while stderr names uncertified weights is contradictory
        bad = B115_OUT.replace('WEIGHTS_NOT_CERTIFIED', 'COMPLETE_ENCLOSURE')
        self.assertFails(B115_ARGS, bad, B115_ERR, 0, kinds=['status'])
        # claiming COMPLETE_ENCLOSURE for the -B 70 output is false: 7 of its weights are not correctly rounded
        bad = B70_OUT.replace('DIGITS_NOT_CERTIFIED', 'COMPLETE_ENCLOSURE')
        res = self.assertFails(B70_ARGS, bad, '', 0, kinds=['weight-rounding'])
        self.assertEqual(sorted(f['index'] for f in res['failures'] if f['kind'] == 'weight-rounding'),
                         [0, 4, 5, 6, 7, 10, 19])
        # and so is DIGITS_NOT_CERTIFIED with a stderr that does not mention the further 15 weights
        truncated = ''.join(ln for ln in B70_ERR.splitlines(True) if not ln.startswith('... and'))
        self.assertFails(B70_ARGS, B70_OUT, truncated, 1, kinds=['weight-rounding'])
        # wrong exit code
        self.assertFails(B115_ARGS, B115_OUT, B115_ERR, 0, kinds=['exit-code'])
        # a node named on stderr keeps its radius claim
        bad = _replace_value(B70_OUT, 'root', 0, _tenth, field=1)
        self.assertFails(B70_ARGS, bad, B70_ERR, 1, kinds=['node-radius'])

    @staticmethod
    def _b115_undecided(more, named=range(5), corrupt=True):
        """The -B 115 output with weights 0..7 printed as undecided (no enclosure), stderr naming `named` and then
        '... and `more` more'; optionally weight[10] with a wrong last digit and a radius widened to cover it."""
        lines = []
        for ln in _lines(B115_OUT):
            m = re.match(r'weight\[(\d+)\] = ', ln)
            lines.append('weight[%s] = undecided' % m.group(1) if m and int(m.group(1)) <= 7 else ln)
        out = _join(lines).replace('max_weight_relradius<=4.88e-30', 'max_weight_relradius<=inf')
        if corrupt:
            out = _replace_value(out, 'weight', 10, _bump_last_digit)
            out = _replace_value(out, 'weight', 10, lambda r: '5.00e-31', field=1)
        err = ''.join('weight[%d]: no enclosure (the enclosures of the zeros are too wide)\n' % l for l in named)
        return out, err + ('... and %d more\n' % more if more else '')

    def test_tail_allowance_excludes_undecided_weights(self):
        # regression: "... and K more" counts the unnamed undecided weights too (main.cpp); they used up the
        # allowance meant for unnamed printed weights, so a wrongly rounded weight[10] passed
        out, err = self._b115_undecided(3, corrupt=False)
        res = R.check_run(B115_ARGS.split(), out, err, 1)
        self.assertTrue(res['passed'], (res['failures'], res['undecided']))      # the genuine values still pass
        out, err = self._b115_undecided(3)
        res = self.assertFails(B115_ARGS, out, err, 1, kinds=['weight-rounding'])
        self.assertIn(10, [f['index'] for f in res['failures'] if f['kind'] == 'weight-rounding'])
        # more unnamed undecided lines than stderr accounts for, and an unnamed undecided line before a named one
        out, err = self._b115_undecided(2, corrupt=False)
        self.assertFails(B115_ARGS, out, err, 1, kinds=['stderr'])
        out, err = self._b115_undecided(3, named=range(1, 6), corrupt=False)
        res = self.assertFails(B115_ARGS, out, err, 1, kinds=['stderr'])
        self.assertIn(0, [f['index'] for f in res['failures'] if f['kind'] == 'stderr'])

    def test_summary_fields(self):
        bad = G20_OUT.replace('max_weight_relradius<=2.54e-30', 'max_weight_relradius<=2.54e-31')
        self.assertFails(G20_ARGS, bad, kinds=['summary'])
        bad = G20_OUT.replace('max_radius<=4.68e-31', 'max_radius<=4.00e-31')
        self.assertFails(G20_ARGS, bad, kinds=['summary'])
        bad = G20_OUT.replace('a=1/3 b=-1/4', 'a=1/3 b=-1/5')
        self.assertFails(G20_ARGS, bad, kinds=['summary'])
        lines = [ln for ln in _lines(G20_OUT) if not ln.startswith('root[7] ') and not ln.startswith('weight[7] ')]
        self.assertFails(G20_ARGS, _join(lines), kinds=['indices'])


@unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
class TestCli(unittest.TestCase):
    def test_saved_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'out.txt')
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(EXACT_OUT)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.main(['--stdout', path, '--args', EXACT_ARGS, '--exit-code', '0'])
            self.assertEqual(code, 0, buf.getvalue())
            self.assertTrue(buf.getvalue().startswith('PASSED'))
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(EXACT_OUT.replace('0.8666666667', '0.8666666666'))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(R.main(['--stdout', path, '--args', EXACT_ARGS, '--exit-code', '0']), 1)
            with open(path, 'w', encoding='utf-8') as fh:     # regression: no --exit-code is not a pass
                fh.write(EXACT_OUT)
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(R.main(['--stdout', path, '--args', EXACT_ARGS]), 1)
            self.assertTrue(buf.getvalue().startswith('FAILED'), buf.getvalue())


@unittest.skipUnless(HAVE_FLINT and os.path.exists(EXE), 'python-flint or the pinned executable is missing')
class TestWithExecutable(unittest.TestCase):
    def run_check(self, args):
        p = subprocess.run([EXE] + args.split(), capture_output=True, text=True, timeout=600)
        return R.check_run(args.split(), p.stdout, p.stderr, p.returncode)

    def test_large_n_selected_zero(self):
        res = self.run_check('-n 100000 -a 1/3 -b -1/4 -k 0 -d 50 -w')
        self.assertTrue(res['passed'], (res['failures'], res['undecided']))
        self.assertEqual(res['checked_weights'], [0])

    def test_legendre_complete_with_arb_route(self):
        res = self.run_check('-n 64 -d 40 -w')
        self.assertTrue(res['passed'], (res['failures'], res['undecided']))
        self.assertEqual(res['legendre_arb_checks'], 32)

    def test_endpoint_parameter_and_decimal_input(self):
        for args in ('-n 60 -a -99/100 -b 1/2 -d 40 -w', '-n 30 -a 0.7 -b -0.5 -d 25 -w',
                     '-n 41 -a -999/1000 -d 30 -w'):
            res = self.run_check(args)
            self.assertTrue(res['passed'], (args, res['failures'], res['undecided']))


if __name__ == '__main__':
    unittest.main()
