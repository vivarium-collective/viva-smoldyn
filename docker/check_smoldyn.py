"""Run in the compose image's final stage while it builds (docker/compose.Dockerfile): the image's Smoldyn, the
virtualcell fork's wheel, runs both of viva-smoldyn's processes, or the build fails.

viva_smoldyn imports smoldyn only when a process starts, so check_core.py would pass with a Smoldyn that cannot load,
or one without the fork's hybrid API (smoldyn._smoldyn.HybridGrid), which SmoldynHybridProcess needs.
"""

import smoldyn
import smoldyn._smoldyn as engine

from viva_smoldyn import SmoldynHybridProcess, build_core
from viva_smoldyn.composites import build_composite

print("smoldyn", smoldyn.__version__, engine.__file__)

# SmoldynProcess, in the package's reversible-dimerization composite (250 A, A + A <-> B), run for 2 time units as
# tests/test_default_path.py runs it: every A is free or bound in a B.
sim = build_composite("reversible-dimerization")
sim.run(2.0)
counts = sim.state["molecule_counts"]
assert counts["A"] + 2 * counts["B"] == 250, counts
print("SmoldynProcess: reversible-dimerization at t=2:", dict(counts))

# SmoldynHybridProcess, with the model tests/test_hybrid.py uses (100 A molecules on an 11x11 grid, no reactions),
# advanced 10 steps: the molecules binned on the grid are all of them.
model = ["dim 2", "boundaries 0 0 10", "boundaries 1 0 10", "species A", "difc A 1",
         "time_start 0", "time_stop 1", "time_step 0.01", "mol 100 A u u", "end_file"]
hybrid = SmoldynHybridProcess({
    "grid": {"origin": [0.0, 0.0], "size": [10.0, 10.0], "num": [11, 11]},
    "config_text": "\n".join(model),
    "particle_species": ["A"],
    "field_species": [],
    "dt": 0.01,
    "step_multiplier": 1,
}, core=build_core())
out = hybrid.update({"fields": {}}, 0.1)
binned, total = float(out["particle_counts"]["A"].sum()), out["particle_totals"]["A"]
assert binned == total == 100.0, (binned, total)
print(f"SmoldynHybridProcess: {binned:g} of {total:g} molecules binned on the grid after 10 steps")
