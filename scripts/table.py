#!/usr/bin/env python3
"""Prints the two tables of the README from the outputs (run it in the folder scripts)."""
import re

HF, BLOCKS = "../outputs/hartree_fock/", "../outputs/number_of_blocks/"
ENERGY_TOLERANCE = 1.0e-6  # Ha
CELLS = [("water64", "64 H₂O", 192), ("methane32", "32 CH₄", 160), ("ammonia32", "32 NH₃", 128),
         ("carbon_dioxide32", "32 CO₂", 96), ("water32", "32 H₂O", 96),
         ("diamond_54_atoms", "diamond, 54 atoms", 54), ("diamond_16_atoms", "diamond, 16 atoms", 16),
         ("MgO_surface", "MgO surface with functions of a distant CO molecule", 38)]


def read(path):
    with open(path, errors="replace") as f:
        return f.read()


def hartree_fock_run(name):
    text = read(HF + name + ".out")
    steps = re.findall(r"^ +(\d+) (?:OT|DIIS|P_Mix)\S*.* (-?\d+\.\d+) +\S+$", text, re.M)
    return "SCF run converged" in text, int(steps[-1][0]), float(steps[-1][1]), "WARNING in hfx_ri_rs_gamma" in text


def number_of_blocks(name):
    return int(re.search(r"OVERLAP MATRIX\s+Number  of non-zero blocks: +(\d+)", read(BLOCKS + name + ".out")).group(1))


print("| Cell | Atoms | Pairs of atoms | Blocks, default | Blocks, MIN_PAIR_LIST_RADIUS -1 |\n|---|---|---|---|---|")
for name, label, natom in CELLS:
    blocks = [number_of_blocks(f"blocks_{name}_{setting}") for setting in ("default", "keyword")]
    print(f"| {label} | {natom} | {natom*(natom + 1)//2} | {blocks[0]} | {blocks[1]} |")

print("\n| Cell | SCF | Default: steps | Energy (Ha) | Warning | MIN_PAIR_LIST_RADIUS -1: steps | Energy (Ha) | Warning |")
print("|---|---|---|---|---|---|---|---|")
right, total, missing, warned = [0, 0], 0, 0, 0
for name, label, _ in CELLS:
    for scf in ([""] if name.startswith(("diamond", "MgO")) else ["ot_", "diis_"]):
        runs = [hartree_fock_run(f"{name}_{scf}{setting}") for setting in ("default", "keyword")]
        cells = [("" if r[0] else "not converged in ") + f"{r[1]} | {r[2]:.10f} | {'yes' if r[3] else 'no'}" for r in runs]
        print(f"| {label} | {'OT' if scf == 'ot_' else 'DIIS'} | " + " | ".join(cells) + " |")
        total += 1
        ok = [r[0] and abs(r[2] - runs[1][2]) < ENERGY_TOLERANCE for r in runs]
        right = [n + k for n, k in zip(right, ok)]
        warned += runs[0][3] != ok[0] and not runs[1][3]
print(f"\nConverged to the right energy: {right[0]} of {total} with the default, {right[1]} of {total} with MIN_PAIR_LIST_RADIUS -1.")
print(f"Warning exactly when the run is wrong: {warned} of {total}.")
