# Radius of Gyration Analysis after MD Simulation in GROMACS

This repo contains the Python code for radius of gyration analysis using matplotlib after MD simulation in GROMACS. The protein of interest is [3FYR](https://www.rcsb.org/structure/3FYR).
Overview of 3FYR: Crystal structure of the sporulation histidine kinase inhibitor Sda from *Bacillus subtilis*

## Preparing 3FYR for simulation
1. Retained only chain A using the PyMol software
2. The 3FYR structure contained MSE (Selenomethionine), which is not a standard residue. It was converted to MET (Methionine) using VIM and then processed using the `tleap` module of AMBER.
3. An MD simulation of 1 ns was run using the GROMACS program.

## Installation
1. Clone the repository
```
git clone https://github.com/vishnutg14/radius-of-gyration-analysis.git
```

2. Installing requirements
```
pip install -r requirements.txt
```

## Usage

Run the script with default options (`gyrate.xvg` -> `gyration_analysis.png`):
```bash
python gyrate.py
```

Or specify a custom input file, output path, title, moving-average window, or headless mode:
```bash
python gyrate.py path/to/your_gyrate.xvg -o output.png -t "My Protein Rg" -w 10 --no-show
```
