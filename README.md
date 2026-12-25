# What is in the Amazon Prime Video catalogue?

An analysis of 9,668 titles: what kind, how recent, and for whom. It also shows which questions this dataset can't answer.

![Dashboard](images/dashboard.png)

> Practice project on a public Kaggle dataset. Not official Amazon data.

**Interactive version:** download [`dashboard.html`](dashboard.html) and open it in a browser. Click any bar to filter.

## What the data shows

- **Mostly movies.** 7,814 movies (81%) and 1,854 TV shows.
- **Mostly recent.** 70% of titles were released in 2010 or later, and 25% in 2020 or 2021.
- **TV leans towards families.** 40% of shows are rated for kids and family, against 21% of movies.
- **72% of TV shows have one season in the data.** Some were new and may have continued.
- **Drama leads,** on 38% of titles.

## What this data can't tell you

| Column | Missing |
|---|---|
| Date added to Prime | 98.4% |
| Country | 93.0% |
| Director | 21.5% |
| Cast | 12.8% |

A map of countries would describe only 7% of the catalogue, so there isn't one here. The same goes for a "titles added by month" chart.

## How the data was cleaned

- 24 different age ratings (`TV-PG`, `7+`, `ALL_AGES`...) grouped into three age groups plus "Not rated". The grouping is a judgement call.
- "Arts, Entertainment, and Culture" kept as one genre. Splitting on commas turns it into three.
- 10 movies with a length of 0 minutes left out of the average length.

## Limits

- It covers releases up to 2021. The catalogue will have changed since.
- It shows what is available, not what people watch.
- A title can have several genres, so genre counts add up to more than 9,668.

## Files

| Path | What it is |
|---|---|
| [`analysis.py`](analysis.py) | Checks, cleaning, analysis and dashboard |
| [`data/`](data) | The Kaggle file |
| [`results/`](results) | Summary tables and missing-data table |
| [`old-power-bi/`](old-power-bi) | The first Power BI version |

Run it: `pip install -r requirements.txt`, then `python analysis.py`

**Tools:** Python (pandas), HTML/JavaScript dashboard, Power BI (first version)
