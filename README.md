# Data Analysis with Python

Code and data for *Data Analysis with Python*, Book 3 in the ML Manuals series.

Every chapter has its own folder with the data it uses, a runnable notebook, and a plain Python script with the same code. Click a badge below to open that chapter straight in Google Colab — no setup, no install, nothing to download.

| Chapter | Title | Open in Colab |
|---|---|---|
| 1 | Thinking Like an Analyst | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter01_thinking_like_an_analyst/notebook.ipynb) |
| 2 | Checking Data Quality | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter02_checking_data_quality/notebook.ipynb) |
| 3 | Combining and Reshaping Data | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter03_combining_and_reshaping_data/notebook.ipynb) |
| 4 | Working with Dates and Time | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter04_working_with_dates_and_time/notebook.ipynb) |
| 5 | SQL Basics | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter05_sql_basics/notebook.ipynb) |
| 6 | Joining and Grouping with SQL | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter06_joining_and_grouping_with_sql/notebook.ipynb) |
| 7 | Advanced SQL | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter07_advanced_sql/notebook.ipynb) |
| 8 | Describing Data with Statistics | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter08_describing_data_with_statistics/notebook.ipynb) |
| 9 | Relationships and Correlation | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter09_relationships_and_correlation/notebook.ipynb) |
| 10 | Samples, Uncertainty and Hypothesis Testing | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter10_samples_uncertainty_and_hypothesis_testing/notebook.ipynb) |
| 11 | Working with Text and Qualitative Data | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter11_working_with_text_and_qualitative_data/notebook.ipynb) |
| 12 | Funnels, Cohorts and Segments | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter12_funnels_cohorts_and_segments/notebook.ipynb) |
| 13 | Telling Stories with Charts | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter13_telling_stories_with_charts/notebook.ipynb) |
| 14 | Reports, Excel and Dashboards | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter14_reports_excel_and_dashboards/notebook.ipynb) |
| 15 | A Complete Case Study | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MLManuals/Data-Analysis-with-Python/blob/main/chapter15_a_complete_case_study/notebook.ipynb) |

## What's in each folder

- `notebook.ipynb` — the chapter's code as a notebook, in the same order it appears in the book, with a markdown cell before each code cell explaining what it does. Click the chapter's badge above to run it in Colab, or open it locally with Jupyter.
- `script.py` — the same code as one plain Python file, no notebook needed.
- The data files that chapter uses, sitting right next to the notebook, so nothing needs downloading separately.
- `README.md` — a short note on that chapter's files.

## Running locally instead of Colab

Clone the repo, install the requirements, and open any chapter folder:

```
git clone https://github.com/MLManuals/Data-Analysis-with-Python.git
cd Data-Analysis-with-Python
pip install -r requirements.txt
jupyter notebook chapter01_thinking_like_an_analyst/notebook.ipynb
```

## Regenerating the data

All the data used across the book comes from one script, `make_data.py`, at the root of this repo. It uses fixed random seeds, so running it again produces the exact same files already sitting in each chapter folder. You only need it if you want to see how the data was built, or want to regenerate it yourself.

## About the book

*Data Analysis with Python* is Book 3 in the **ML Manuals** series — ebooks that teach practical, job-ready data and machine learning skills through one continuing story, Maya's work at Harbour and Home.
