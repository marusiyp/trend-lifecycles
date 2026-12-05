# trend-lifecycles
How fashion trends rise and fall: clustering 20 years of Google Trends curves and testing whether YouTube creators predict them.

**Status:** In progress, release January 2027.

## Questions
1. **Lifecycle types.** What shapes do fashion trends follow over time (fads, slow burns, comebacks, staples)? Found by clustering Google Trends curves.
2. **Creators vs. searches.** Do YouTube creators start talking about a trend before people start searching for it?
3. **Early warning.** Can a model spot a trend's lifecycle type from its first months of data?
4. **Live predictions.** Apply the model to current trends and publish its predictions.

## Repository layout
```
trend-lifecycles/
├── terms.csv            # list of fashion terms with category, first year and notes
├── environment.yml      # conda environment
├── notebooks/           # analysis notebooks, numbered by section
├── src/                 # reusable Python code
├── data/
│   ├── raw/trends/      # Google Trends downloads (monthly and weekly)
│   └── processed/       # cleaned data ready for analysis
├── predictions/         # model predictions for current trends
└── app/                 # Streamlit app
```

## How to run
1. Install [Miniconda](https://docs.conda.io/en/latest/miniconda.html).
2. Create and activate the environment:
   ```
   conda env create -f environment.yml
   conda activate trends
   ```
3. Open the notebooks in VS Code or Jupyter and choose the `trends` kernel. Start with `notebooks/01_term_list.ipynb`.
