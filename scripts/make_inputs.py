"""Hartree-Fock with RI-RS at the Gamma point: 5 cells x OT/DIIS x default/MIN_PAIR_LIST_RADIUS -1 (20 inputs)."""
import re, itertools
text = open("ref_water64_ot.inp").read()
coord = lambda f: re.search(r"&COORD\n(.*?) *&END COORD", open(f).read(), re.S).group(1)
def supercell(a, atoms, n=2):
    return "".join("      %s %.6f %.6f %.6f\n" % (s, *[a*(x+i) for x, i in zip(r, ijk)])
                   for ijk in itertools.product(range(n), repeat=3) for s, r in atoms)
def p213(s, x, y, z):  # equivalent positions of space group P2_1 3 (NH3, phase I)
    p = [(x, y, z), (.5-x, -y, .5+z), (-x, .5+y, .5-z), (.5+x, .5-y, -z)]
    return list({tuple(round(c % 1, 8) for c in q): (s, q) for r in p for q in (r, r[1:]+r[:1], r[2:]+r[:2])}.values())
fcc = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
u = 0.1185  # CO2, space group Pa-3
axis = [(1, 1, 1), (1, -1, 1), (1, 1, -1), (-1, 1, 1)]
co2 = [m for f, d in zip(fcc, axis) for m in [("C", f)] + [("O", tuple(c+k*u*e for c, e in zip(f, d))) for k in (1, -1)]]
h = 1.087/3**.5/5.87
ch4 = [m for f in fcc for m in [("C", f)] + [("H", tuple(c+h*e for c, e in zip(f, d)))
       for d in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]]
nh3 = p213("N", .2107, .2107, .2107) + p213("H", .3689, .2671, .1159)
systems = {"water32": (9.8528, coord("ref_water32.inp")), "water64": (12.4138, coord("ref_water64_ot.inp")),
           "ammonia32": (2*5.048, supercell(5.048, nh3)), "carbon_dioxide32": (2*5.55, supercell(5.55, co2)),
           "methane32": (2*5.87, supercell(5.87, ch4))}
kind = "    &KIND %s\n      BASIS_SET cc-pVDZ-GTH-HF-q%d\n      POTENTIAL GTH-HF-q%d\n    &END KIND\n"
for name, (a, xyz) in systems.items():
    t = re.sub(r"&COORD\n.*?( *&END COORD)", lambda m: "&COORD\n"+xyz+m.group(1), text, flags=re.S)
    t = re.sub(r"ABC .*", "ABC %.4f %.4f %.4f" % (a, a, a), t)
    t = re.sub(r"    &KIND.*&END KIND\n", "".join(kind % (e, q, q) for e, q in (("H", 1), ("C", 4), ("N", 5), ("O", 6))
               if re.search(r"^ *%s " % e, xyz, re.M)), t, flags=re.S)
    for scf, key in itertools.product(("ot", "diis"), ("default", "keyword")):
        s = t if scf == "ot" else re.sub(r" *&OT\n.*?&END OT\n", "", t, flags=re.S)
        if key == "keyword":
            s = re.sub(r"(EPS_DEFAULT .*\n)", r"\1      MIN_PAIR_LIST_RADIUS -1\n", s)
        run = f"{name}_{scf}_{key}"
        open(run + ".inp", "w").write(re.sub(r"PROJECT .*", "PROJECT " + run, s))
    print(name, len(xyz.splitlines()))
