"""Run the freshly built ALSO on the EPFL combinational benchmarks."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ALSO = ROOT / "build/bin/also"
ABC = os.environ.get("ABC", "yosys-abc")
RESULTS = Path("build/epfl-results")
JOBS = 2
SUITES = {
    "arithmetic": "adder bar div hyp log2 max multiplier sin sqrt square",
    "random_control": "arbiter cavlc ctrl dec i2c int2float mem_ctrl priority router voter",
}

# Edit the flow, output format and expected statistics together.
FLOW = "read_aiger {aig}; ps -a; mch -a -L; ps -l; write_blif -l {netlist}"
NETLIST_SUFFIX = ".blif"
EXPECTED = ("AIG", "LUTs")


def verify_cec(aig, netlist, abc, log):
    # ALSO generates new signal names; match the primary I/Os by order.
    command = f"cec -n {aig.relative_to('build')} {netlist.relative_to('build')}"
    print(f"$ {abc} -s -c '{command}'", file=log)
    result = subprocess.run(
        [abc, "-s", "-c", command], cwd=ROOT / "build", stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout, end="", file=log)
    result.check_returncode()
    # ABC may exit successfully even for non-equivalent or undecided networks.
    if not re.search(r"^Networks are equivalent(?: after [^.\n]+)?\.", result.stdout, re.MULTILINE):
        raise ValueError("ABC CEC did not prove equivalence")


def run_case(aig, abc, log):
    netlist = RESULTS / aig.parent.name / (aig.stem + NETLIST_SUFFIX)
    netlist_path = ROOT / netlist
    netlist_path.parent.mkdir(parents=True, exist_ok=True)
    netlist_path.unlink(missing_ok=True)

    with (ROOT / aig).open("rb") as stream:
        magic, _, inputs, latches, outputs, _ = stream.readline().decode().split()
    if magic != "aig" or latches != "0":
        raise ValueError("expected a combinational binary AIGER file")

    command = FLOW.format(aig=aig, netlist=netlist)
    print(f"\n$ also -c '{command}'", file=log)
    result = subprocess.run(
        [ALSO, "-c", command], cwd=ROOT, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=120,
    )
    print(result.stdout, end="", file=log)
    result.check_returncode()
    if "[e]" in result.stdout or "[w] parse error" in result.stdout:
        raise ValueError("ALSO reported an error")

    for network in EXPECTED:
        pattern = rf"^{network}\s+i/o = {inputs}/{outputs}\s+gates = [1-9]\d*\b"
        if not re.search(pattern, result.stdout, re.MULTILINE):
            raise ValueError(f"expected nonempty {network} with {inputs}/{outputs} I/O")

    if not netlist_path.is_file() or netlist_path.stat().st_size == 0:
        raise ValueError(f"missing or empty exported netlist: {netlist}")
    verify_cec(aig, netlist, abc, log)


def main():
    abc = shutil.which(ABC)
    if abc is None:
        sys.exit(f"ABC executable not found: {ABC} (set the ABC environment variable)")
    abc = Path(abc).absolute()
    cases = [Path("build/epfl") / suite / f"{name}.aig"
             for suite, names in SUITES.items() for name in names.split()]
    if not cases:
        sys.exit("No EPFL tests configured")
    failed = []
    print(f"Running {len(cases)} EPFL cases with up to {JOBS} parallel jobs")
    with ThreadPoolExecutor(max_workers=JOBS) as executor:
        pending = {}
        for aig in cases:
            log = StringIO()
            pending[executor.submit(run_case, aig, abc, log)] = (aig, log)

        for future in as_completed(pending):
            aig, log = pending[future]
            print(log.getvalue(), end="")
            try:
                future.result()
                print(f"PASS {aig}")
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                print(f"FAIL {aig}: {error}", file=sys.stderr)
                failed.append(aig.name)
    print(f"\nEPFL: {len(cases) - len(failed)}/{len(cases)} passed")
    if failed:
        sys.exit("Failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
