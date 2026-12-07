# place laurier sprint 1

name: temel melal  
student number: 6414016  
repository: https://github.com/temelal/AI-3rd-Strint-1

this project checks whether place laurier is growing and where its customer and delivery risks are. it follows the sprint roadmap, lecture 1 for tests and uncertainty, and lecture 2 for selection, simpson's paradox and the board summary.

## files

- `notebooks/eda_place_laurier.ipynb`: executed analysis, cleaning log, 20 questions and synthesis.
- `docs/executive_summary.pdf`: one-page english summary with french key figures.
- `docs/figures/`: four exploratory figures and one figure for each question.
- `docs/tables/`: aggregate results, scorecard, recommendations and data wishlist.
- `data/cleaning_log.csv`: cleaning decisions and counts.
- `sql/eda_queries.sql`: postgresql exploration and cleaned-value query.
- `tests/test_submission.py`: checks on the notebook and generated results.

## run from a fresh clone

use python 3.12. the private hand-in zip contains the original seven csv files in `data/raw/`. git excludes source rows to follow the brief's privacy rule. after cloning, copy the seven original course csv files into `data/raw/`; the filenames are customers, sellers, products, orders, order_items, payments and reviews, each ending in `.csv`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c requirements-lock.txt
python -m ipykernel install --prefix .venv --name python3 --display-name 'python 3'
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 notebooks/eda_place_laurier.ipynb
python src/create_summary.py
python src/clean_metadata.py
```

or open `jupyter lab` and restart the notebook kernel, run all cells, then save. the notebook works from the project root or the notebooks folder. it rebuilds the local order fact parquet, figures and aggregate tables. random resampling uses seed 6414016. core versions are pinned in requirements.txt and the tested environment is recorded in requirements-lock.txt.

```bash
python -m pip install -r requirements-dev.txt -c requirements-lock.txt
python -m pytest -q
python -m ruff check src tests
python -m pyright --pythonpath .venv/bin/python src
```

## data access and scope

this submission uses the csv source and runs six exploration queries in local sqlite. postgresql equivalents are saved in the sql folder, but neon was not run because no course credentials were available. no `.env` is needed for the local work. both-source access is still unverified; it is not reported as complete. the optional streamlit and two gcp deployments were not attempted.

gmv is sales item value plus freight, excluding canceled and unavailable orders. it is not profit. invalid delivery timestamps are missing for timing analysis. a conflicting line keeps its observed valid price; remaining placeholder prices use list price, and negative freight uses category medians with sensitivity results. every result in the summary comes from the notebook, with question references shown in the pdf.

## privacy and law 25

i handled customer identifiers, city, region, postal prefix, language and purchase history from the supplied course export. these stay in the private source package and generated local fact table. charts and published results use aggregates, and no customer-level rows or credentials are committed to github. customer names, new contact data and external enrichment were not collected. the private zip is for the teacher and should not be uploaded to a public repository.

## limits

the comparisons are observational. reviews are a selected sample, recent undelivered orders are excluded from delivery timing, the history covers only two years, and repeat-customer dependence can make order-level confidence intervals too narrow. the notebook reports coverage, null results and a holm sensitivity table. the brief has conflicting dates; the roadmap and lecture 2 show the final submission as december 12, 2026.

the local checks and clean-copy rerun are recorded in `docs/validation.txt`. an actual classmate peer check has not been done.
