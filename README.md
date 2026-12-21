# Advanced Logic Synthesis and  Optimization tool (ALSO)

ALSO is based on the [EPFL Logic Synthesis Libraries](https://github.com/lsils/lstools-showcase), we aim to exploit advanced logic synthesis tools for both modern FPGA and emerging nanotechnologies.

## Requirements
A modern compiler is required to build the libraries. Compiled successfully with Clang 6.0.1, Clang 12.0.0, GCC 7.3.0, GCC 8.2.0,and GCC 8.4.0. 

## How to Compile
```bash
git clone --recursive https://github.com/nbulsi/also.git
cd also
mkdir build
cd build
cmake ..
make
./build/bin/also
```

You can specify the path of the complier by extending *cmake* as follows:
```bash
cmake -DCMAKE_CXX_COMPILER=/path/to/c++-compiler ..
```

Please execute 
```bash
git submodule update --recursive
```
if the third-party libraries are updated.

Then, run
```bash
git pull origin master
```
for the main repository updates.

## EPFL tests

On each push or pull request, [Linux CI](.github/workflows/linux.yml) builds ALSO
and fetches 20 [EPFL AIG circuits](https://github.com/lsils/benchmarks).
The tests check network statistics, export 6-LUT netlists as BLIF files and use
ABC `cec -n` to prove equivalence with the original AIGs by I/O order.
Missing outputs and failed or inconclusive CEC results fail CI.
Generated netlists are saved in `build/epfl-results/` and uploaded as an Actions artifact.

Edit `FLOW`, `NETLIST_SUFFIX`, `EXPECTED` or `SUITES` in [test/epfl.py](test/epfl.py)
to change the commands, output format, expected networks or test cases.
For an AIG optimization flow, end `FLOW` with `write_aiger -a {netlist}` and set
`NETLIST_SUFFIX` to `.aig`. CI runs the updated script automatically.
To run locally with the circuits in `build/epfl/{arithmetic,random_control}`,
install `yosys-abc` on Ubuntu 24.04 and run `python3 test/epfl.py` from the
repository root. To use an existing ABC executable, run
`ABC=/path/to/abc python3 test/epfl.py`.
