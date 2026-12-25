#!/bin/bash
# Usage: CP2K=<path of cp2k.psmp> run_benchmark.sh ; runs all inputs one after the other (6 MPI ranks, 4 OpenMP threads)
export OMP_NUM_THREADS=4
cd "$(dirname "$0")/../inputs" || exit 1
for i in */*.inp; do (cd "$(dirname "$i")" && mpirun -n 6 "$CP2K" "$(basename "$i")" > "../../outputs/${i%.inp}.out" 2>&1); done
