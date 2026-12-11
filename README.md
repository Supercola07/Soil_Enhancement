Code for the manuscript "Normal-year yield gains misrepresent the value of soil improvement for drought resilience in a changing climate".

## System requirements

- Operating system (tested on Windows 10/11)
- APSIM Classic v7.10 (r4220)
- Python 3.12 (tested on Python 3.12.9)
- Main Python packages (numpy 1.26.4, pandas 2.3.3, scipy 1.17.0, scikit-learn 1.6.1, matplotlib 3.7.5, joblib 1.5.3, factor-analyzer 0.5.1)
- ArcGIS (for final spatial map display)
- No special hardware is required, though a multi-core CPU is helpful for running many APSIM simulations in parallel.

## Installation

1. Install APSIM Classic v7.10 and Python 3.12.
2. Install the required Python packages.

## Code structure

1. `Global_variables.py` sets the project root path (`PATH`) and common helper functions.
2. `APSIMs.py` builds and runs APSIM simulation files.
3. `Chapter1_CV` runs APSIM cultivar calibration and validation.
4. `Chapter2_Database` and `Chapter2_Simulation` prepare regional grid inputs and run historical simulations (1980 to 2024).
5. `Chapter3_Soil_Enhance` builds the random forest surrogate model, runs Monte Carlo cross-validation, finds optimal soils, and validates them in APSIM.
6. `Chapter4_Uncertainty` runs Monte Carlo uncertainty simulations and spatial block validation.
7. `Chapter5_Driving` runs PCA to identify dominant soil properties.
8. `Chapter6_Figures` makes the main and supplementary figures and tables.

## Usage and notes

1. Before running the code, download the raw climate, soil, land-use, and crop-area datasets listed in the manuscript and format them into APSIM input files (`.met` and soil tables). We did not include data download and preprocessing scripts here because those general steps are not specific to this study.
2. Update `PATH` in `Global_variables.py` and the local `Apsim.exe` path in `APSIMs.py` to match your computer.
3. Run the scripts in order from `Chapter1_CV` to `Chapter6_Figures` to reproduce our results.
4. Most plots are made directly in Python (`Chapter6_Figures`), while some spatial maps are finalized and displayed in ArcGIS.
5. No demo dataset is included because this study relies on large-scale and time-consuming APSIM simulations across 21,385 grid cells. Users can reproduce all results by following our scripts in order.

## Data

The observational maize yield dataset for calibration and validation is available on Figshare (https://doi.org/10.6084/m9.figshare.34763046). Other public climate, soil, and crop datasets are listed in the Data Availability section of the manuscript.
