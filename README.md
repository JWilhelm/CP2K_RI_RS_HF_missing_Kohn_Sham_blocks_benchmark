# RI-RS Hartree-Fock without k-points: missing blocks of the Kohn-Sham matrix

Test cases for a CP2K pull request that adds a warning. In Hartree-Fock calculations with `&HF%RI_RS` and without k-points, the exchange matrix is added only to the blocks (pairs of atoms) that the Kohn-Sham matrix has. With the default settings a large cell has no blocks for distant pairs of atoms, their exchange is left out, and the SCF may not converge or gives a wrong energy. `DFT%QS%MIN_PAIR_LIST_RADIUS -1` normally keeps the blocks of all pairs of atoms. The pull request prints a warning with this advice when blocks are missing; it does not change any energy.

- `inputs/hartree_fock/`: `<cell>_<ot or diis>_default.inp` and `..._keyword.inp` (with `MIN_PAIR_LIST_RADIUS -1`); diamond and MgO with DIIS only.
- `inputs/number_of_blocks/`: one PBE SCF step of the same cells, which prints the number of blocks.
- `inputs/warning_in_small_cells/`: quick checks of the warning (He atoms and CH₄, also spin-polarised and with ADMM; 2 MPI ranks, 2 OpenMP threads). The cell `he_near` has all blocks and prints no warning; the cells `*_far` have distant atoms and print the warning, except with the keyword.
- `outputs/`: the CP2K master of 25 December 2026 (commit f9da830) with this change (`ri_rs_hf_warning.patch`).
- `scripts/`: `run_benchmark.sh` runs the inputs, `table.py` makes the tables below, `make_inputs.py` made the inputs of the molecular cells.

The cells were chosen by hand: periodic cells of small molecules (basis set cc-pVDZ-GTH-HF, `EPS_DEFAULT` 1E-14), diamond and a MgO surface (the basis functions of a distant CO molecule are included, `EPS_DEFAULT` 1E-12). None was removed. The Hartree-Fock runs use `EPS_SCF` 1E-6.

## Number of blocks and Hartree-Fock energies

The number of pairs of atoms is N(N+1)/2 for N atoms. A run is right if the SCF converges and the energy agrees within 1E-6 Ha with the run with `MIN_PAIR_LIST_RADIUS -1`.

| Cell | Atoms | Pairs of atoms | Blocks, default | Blocks, MIN_PAIR_LIST_RADIUS -1 |
|---|---|---|---|---|
| 64 H₂O | 192 | 18528 | 18497 | 18528 |
| 32 CH₄ | 160 | 12880 | 12816 | 12880 |
| 32 NH₃ | 128 | 8256 | 8256 | 8256 |
| 32 CO₂ | 96 | 4656 | 4656 | 4656 |
| 32 H₂O | 96 | 4656 | 4656 | 4656 |
| diamond, 54 atoms | 54 | 1485 | 1485 | 1485 |
| diamond, 16 atoms | 16 | 136 | 136 | 136 |
| MgO surface with functions of a distant CO molecule | 38 | 741 | 741 | 741 |

| Cell | SCF | Default: steps | Energy (Ha) | Warning | MIN_PAIR_LIST_RADIUS -1: steps | Energy (Ha) | Warning |
|---|---|---|---|---|---|---|---|
| 64 H₂O | OT | not converged in 100 | -1126.7426154237 | yes | 18 | -1082.3351828288 | no |
| 64 H₂O | DIIS | not converged in 100 | -1082.3351952165 | yes | 15 | -1082.3351952120 | no |
| 32 CH₄ | OT | not converged in 100 | -2126.9398851759 | yes | 15 | -250.8490523600 | no |
| 32 CH₄ | DIIS | 15 | -250.8490456996 | yes | 12 | -250.8490520991 | no |
| 32 NH₃ | OT | 20 | -366.6196135137 | no | 20 | -366.6196135138 | no |
| 32 NH₃ | DIIS | 13 | -366.6196130231 | no | 13 | -366.6196130231 | no |
| 32 CO₂ | OT | 19 | -1184.6520781418 | no | 19 | -1184.6520781417 | no |
| 32 CO₂ | DIIS | 13 | -1184.6520729834 | no | 13 | -1184.6520729833 | no |
| 32 H₂O | OT | 18 | -541.2228475736 | no | 18 | -541.2228475736 | no |
| 32 H₂O | DIIS | 15 | -541.2228564117 | no | 15 | -541.2228564116 | no |
| diamond, 54 atoms | DIIS | 16 | -297.5902147633 | no | 16 | -297.5902147636 | no |
| diamond, 16 atoms | DIIS | 19 | -87.6518927484 | no | 19 | -87.6518927484 | no |
| MgO surface with functions of a distant CO molecule | DIIS | 23 | -1421.0036766627 | no | 23 | -1421.0036766675 | no |

Converged to the right energy: 9 of 13 with the default, 13 of 13 with MIN_PAIR_LIST_RADIUS -1.
Warning exactly when the run is wrong: 13 of 13.

The 32 CH₄ cell with DIIS converges with the default settings, but its energy is wrong by 6E-6 Ha.

64 H₂O with other settings (`inputs/number_of_blocks/`): 18208 of 18528 blocks with `EPS_DEFAULT` 1E-12, all 18528 blocks with `EPS_PGF_ORB` 1E-14.
