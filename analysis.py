"""Check and analyse the Amazon Prime Video catalogue, then build dashboard.html."""
from pathlib import Path

import pandas as pd

from dashboard import build

ROOT = Path(__file__).parent
AGE = {"Kids and family": ["ALL", "ALL_AGES", "G", "TV-G", "TV-Y", "TV-Y7", "7+", "PG", "TV-PG"],
       "Teens (13+)": ["13+", "PG-13", "TV-14"],
       "Older teens and adults (16+)": ["16+", "16", "AGES_16_", "18+", "AGES_18_", "R", "NC-17", "TV-MA"]}
AGE_OF = {code: group for group, codes in AGE.items() for code in codes}

df = pd.read_csv(ROOT / "data/amazon_prime_titles.csv")
missing = (100 * df.isna().mean()).round(1).sort_values(ascending=False)
missing.rename("missing_pct").to_csv(ROOT / "results/missing_data.csv")

df["Type"] = df["type"]
df["Age group"] = df["rating"].map(AGE_OF).fillna("Not rated")
# "Arts, Entertainment, and Culture" is one genre with commas inside its name
df["Genre"] = (df["listed_in"].str.replace("Arts, Entertainment, and Culture", "Arts & Culture").str.split(", "))
df["Release period"] = pd.cut(df["release_year"], [1900, 1979, 1999, 2009, 2014, 2019, 2021],
                              labels=["Before 1980", "1980 to 1999", "2000 to 2009", "2010 to 2014", "2015 to 2019", "2020 to 2021"])
df["Release year"] = pd.Categorical(df["release_year"].clip(lower=1999).astype(str).replace("1999", "Before 2000"),
                                    categories=["Before 2000"] + [str(y) for y in range(2000, 2022)])
number = df["duration"].str.extract(r"(\d+)")[0].astype(int)
movie = df["type"] == "Movie"
df["Minutes"] = number.where(movie & (number > 0))
df["Seasons"] = number.where(~movie)
df["Is movie"], df["One season"] = movie.astype(int), (number == 1).where(~movie).astype(float)

genre = df.explode("Genre").groupby("Genre").agg(titles=("show_id", "size"), movies=("Is movie", "sum"), avg_movie_minutes=("Minutes", "mean")).round(0)
genre.sort_values("titles", ascending=False).to_csv(ROOT / "results/by_genre.csv")
for col in ["Type", "Age group", "Release period"]:
    df.groupby(col, observed=True).size().rename("titles").to_csv(ROOT / f"results/by_{col.lower().replace(' ', '_')}.csv")
print(missing, df["Age group"].value_counts(normalize=True), df["Release period"].value_counts(normalize=True), df["Minutes"].mean(), df["Minutes"].median(),
      df["One season"].mean(), genre.nlargest(6, "titles"), (movie & (number == 0)).sum(), (df.release_year >= 2010).mean(), df.explode("Genre").groupby("Genre")["Is movie"].mean().sort_values().head(4),
      pd.crosstab(df["Type"], df["Age group"], normalize="index"), sep="\n")

build(df, ["Type", "Age group", "Genre", "Release period", "Release year"], ["Minutes", "Seasons", "Is movie", "One season"], {
    "title": "What is in the Amazon Prime Video catalogue?",
    "sub": "Public Kaggle dataset of 9,668 titles, released up to 2021. A title can have more than one genre, so genre counts add up to more than the total. Click any bar to filter.",
    "filters": ["Type", "Age group", "Genre", "Release period"],
    "kpis": [{"label": "Titles", "f": "int", "m": ["n"]}, {"label": "Share that are movies", "f": "pct", "m": ["Is movie", "n"]},
             {"label": "Average movie length (min)", "f": "int", "m": ["Minutes", "cnt:Minutes"]},
             {"label": "TV shows with one season", "f": "pct", "m": ["One season", "cnt:One season"]}],
    "charts": [{"type": "line", "dim": "Release year", "title": "Titles by release year", "f": "int", "m": ["n"], "w": 4, "skip": 1, "hint": "Release year, not the year a title joined Prime. 1,696 titles from before 2000 are not drawn."},
               {"type": "bar", "dim": "Type", "title": "Movies and TV shows", "f": "int", "m": ["n"], "w": 2},
               {"type": "bar", "dim": "Genre", "title": "Top genres", "f": "int", "m": ["n"], "w": 3, "top": 12},
               {"type": "bar", "dim": "Genre", "title": "Average movie length by genre (min)", "f": "int", "m": ["Minutes", "cnt:Minutes"], "w": 3, "top": 12},
               {"type": "bar", "dim": "Age group", "title": "Titles by age group", "f": "int", "m": ["n"], "w": 3},
               {"type": "bar", "dim": "Release period", "title": "Titles by release period", "f": "int", "m": ["n"], "w": 3, "order": "name"}],
    "findings": ["81% of the catalogue is movies: 7,814 of 9,668 titles.",
                 "The catalogue is recent: 70% of titles were released in 2010 or later, and 25% in 2020 or 2021.",
                 "72% of TV shows have only one season in the data. Some were new and may have continued.",
                 "TV leans towards families. 40% of shows are rated for kids and family, against 21% of movies.",
                 "Drama is the biggest genre, on 38% of titles.",
                 "Country is missing for 93% of titles and date added for 98%, so this dashboard has no country map and no \"titles added\" trend. Either one would mislead."]}, ROOT / "dashboard.html")
