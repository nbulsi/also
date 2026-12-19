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
The tests check gate counts are positive and I/O counts match the AIGER header
before and after 6-LUT mapping.

Edit `FLOW`, `EXPECTED` or `SUITES` in [test/epfl.py](test/epfl.py) to change
the commands, expected networks or test cases. CI runs the updated script automatically.
To run locally with the circuits in `build/epfl/{arithmetic,random_control}`,
run `python3 test/epfl.py` from the repository root.
