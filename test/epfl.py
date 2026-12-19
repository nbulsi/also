"""Run the freshly built ALSO on the EPFL combinational benchmarks."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ALSO = ROOT / "build/bin/also"
SUITES = {
    "arithmetic": "adder bar div hyp log2 max multiplier sin sqrt square",
    "random_control": "arbiter cavlc ctrl dec i2c int2float mem_ctrl priority router voter",
}

# Edit the command sequence and expected statistics together.
FLOW = "read_aiger {aig}; ps -a; lut_mapping -k 6; ps -l"
EXPECTED = ("AIG", "LUTs")


def run_case(aig):
    with (ROOT / aig).open("rb") as stream:
        magic, _, inputs, latches, outputs, _ = stream.readline().decode().split()
    if magic != "aig" or latches != "0":
        raise ValueError("expected a combinational binary AIGER file")

    command = FLOW.format(aig=aig)
    print(f"\n$ also -c '{command}'")
    result = subprocess.run(
        [ALSO, "-c", command], cwd=ROOT, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=120,
    )
    print(result.stdout, end="")
    result.check_returncode()
    if "[e]" in result.stdout or "[w] parse error" in result.stdout:
        raise ValueError("ALSO reported an error")

    for network in EXPECTED:
        pattern = rf"^{network}\s+i/o = {inputs}/{outputs}\s+gates = [1-9]\d*\b"
        if not re.search(pattern, result.stdout, re.MULTILINE):
            raise ValueError(f"expected nonempty {network} with {inputs}/{outputs} I/O")


def main():
    cases = [Path("build/epfl") / suite / f"{name}.aig"
             for suite, names in SUITES.items() for name in names.split()]
    if not cases:
        sys.exit("No EPFL tests configured")
    failed = []
    for aig in cases:
        try:
            run_case(aig)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"FAIL {aig}: {error}", file=sys.stderr)
            failed.append(aig.name)
    print(f"\nEPFL: {len(cases) - len(failed)}/{len(cases)} passed")
    if failed:
        sys.exit("Failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
