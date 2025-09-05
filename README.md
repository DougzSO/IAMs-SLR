## Project Description
This repository contains all materials for a systematic review and SWOT analysis on Journal Article Management systems (JAMs). The project includes data processing scripts, analytical visualizations, and manuscript preparation files.

## Repository Structure
```
├── scripts/              # Python scripts for data processing and analysis
│   ├── data_processing/  # Data cleaning and preparation scripts
│   ├── analysis/         # Statistical analysis and visualization scripts
│   └── swot_analysis/    # SWOT scoring and analysis scripts
├── data/                 # Research data
│   ├── raw/              # Raw data from Scopus and Springer
│   ├── processed/        # Cleaned and processed data
│   └── classification/   # Manual classification results
├── figures/              # Generated visualizations
│   ├── systematic_review/# Figures for the systematic review
│   └── swot_analysis/    # Figures for SWOT analysis
├── docs/                 # Documentation
│   ├── manuscript/       # Article drafts and manuscripts
│   └── evidence_matrix/  # Coded evidence matrices
└── README.md             # This file
```

## Key Components
1. **Data Sources**: 
   - Scopus database export
   - Springer Nature database export
   
2. **Processing Scripts**:
   - Data cleaning and deduplication (Python)
   - Temporal analysis and visualization
   - SWOT scoring algorithms

3. **Outputs**:
   - PRISMA flow diagram
   - Temporal distribution graphs
   - Cumulative growth charts
   - Period comparison visualizations
   - SWOT analysis results

## Installation & Usage
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd IAMs-SLR
   ```

2. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Run processing scripts in order:
   - Start with data treatment scripts in `scripts/data_processing/`
   - Then run analysis scripts in `scripts/analysis/`
   - Finally execute SWOT analysis scripts

## Dependencies
- Python 3.8+
- Pandas, NumPy, Matplotlib
- OpenPyXL for Excel processing
- SciPy for statistical analysis

## Contributing
Please read the contributing guidelines before submitting pull requests or issues.

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Contact
For questions about this research, please contact [Douglas Silva de Oliveira] at [dougz@ufmg.br].

---

*This repository follows PRISMA guidelines for systematic reviews and meta-analyses.*
