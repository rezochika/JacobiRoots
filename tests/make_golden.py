"""Regenerates tests/golden/*.txt from the current build. Run only when the symmetric output is meant to change."""
import pathlib
import tempfile

from tests.harness import run, normalize

GOLDEN = pathlib.Path(__file__).resolve().parent / 'golden'

CASES = [
    ('legendre_n10_d30', ['-n', '10', '-d', '30']),
    ('default_n100', []),
    ('a32_n257_d60', ['-n', '257', '-a', '3/2', '-d', '60']),
    ('a5_n12_d30', ['-n', '12', '-a', '5', '-d', '30']),
    ('a5_n12_d30_k4', ['-n', '12', '-a', '5', '-d', '30', '-k', '4']),
    ('legendre_n50_k3_d40', ['-n', '50', '-k', '3', '-d', '40']),
    ('chebT_n8_d25', ['-n', '8', '-a', '-1/2', '-d', '25']),
    ('chebU_n5_d15', ['-n', '5', '-a', '1/2', '-d', '15']),
    ('tie_n2_a13_2_d1', ['-n', '2', '-a', '13/2', '-d', '1']),
    ('tie_n2_a397_2_d1_k0', ['-n', '2', '-a', '397/2', '-d', '1', '-k', '0']),
    ('legendre_n7_d3', ['-n', '7', '-d', '3']),
    ('decimal_a_n4_d20', ['-n', '4', '-a', '1.5', '-d', '20']),
    ('a_near_minus1_n9_d30_k0', ['-n', '9', '-a', '-999/1000', '-d', '30', '-k', '0']),
    ('small_B_uncertified', ['-n', '10', '-d', '100', '-B', '8', '-q']),
    ('bad_a', ['-n', '4', '-a', 'abc']),
    ('bad_n', ['-n', '1']),
    ('k_out_of_range', ['-n', '6', '-k', '3']),
    ('bad_a_and_k', ['-n', '3', '-a', '-96/26', '-k', '1']),       # -k is reported first, as before -b existed
]

# Runs whose root indices are not proven; their stderr explains this since the root[k] label clarification, so the
# pre-feature binary cannot reproduce them (they are checked by tests/test_uncertified.py, not test_symmetric.py).
UNPROVEN_INDEX_CASES = [
    ('small_B_completeness_not_proven', ['-n', '13', '-a', '-1/2', '-d', '5', '-B', '1']),
    ('small_B_index_not_proven_k0', ['-n', '4', '-d', '5', '-k', '0', '-B', '1']),
]


def record(name, args):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out)) if name == 'legendre_n10_d30' else run(*args)
        text = 'rc=%d\n--- stdout ---\n%s--- stderr ---\n%s' % (rc, normalize(so), normalize(se))
        if out.exists():
            text += '--- file ---\n' + out.read_text(encoding='utf-8')
    return text


if __name__ == '__main__':
    GOLDEN.mkdir(exist_ok=True)
    for name, args in CASES + UNPROVEN_INDEX_CASES:
        (GOLDEN / (name + '.txt')).write_text(record(name, args), encoding='utf-8', newline='\n')
        print('wrote', name)
