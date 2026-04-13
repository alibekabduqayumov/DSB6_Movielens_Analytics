# 🎬 MovieLens Analytical Report

A professional data analysis project built on the [MovieLens](https://grouplens.org/datasets/movielens/) dataset.  
The goal is to explore cinematic data through a **storytelling-driven Jupyter Notebook** — uncovering patterns in ratings, genres, tags, and the directors behind the films.

---

## 📁 Project Structure

```
├── movielens_analysis.py   # Core analysis module (pure Python, zero external deps)
├── movielens_report.ipynb  # Narrative Jupyter Notebook report
├── test_movielens.py       # Pytest test suite
├── ratings.csv             # MovieLens ratings data
├── movies.csv              # Movie titles and genres
├── tags.csv                # User-generated tags
└── links.csv               # IMDb and TMDb ID mappings
```

---

## 🔍 What It Analyzes

| Chapter | Topic |
|---|---|
| I   | Why stories matter — the philosophy behind the data |
| II  | The cinematic landscape — genres, years, IMDb/TMDb links |
| III | The voice of the crowd — ratings, controversy, user behavior |
| IV  | The language of fans — tag analysis and keyword search |
| V   | The architects — top directors via TMDb API |
| VI  | Conclusion — what the data told us |

---

## ⚙️ Technical Highlights

- **Zero external libraries** — no pandas, no numpy, no matplotlib. Pure Python only.
- **Every cell benchmarked** with `%timeit` for performance transparency.
- **Full class coverage** — all methods of `Ratings`, `Movies`, `Tags`, and `Links` are used.
- **TMDb API integration** for real director data (replacing fragile IMDb scraping).
- **Configurable row limit** on all data loaders (`limit=` parameter).
- **Pytest test suite** covering all four classes.

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/your-username/movielens-analysis.git
cd movielens-analysis
```

### 2. Download the MovieLens dataset
Get the dataset from [grouplens.org](https://grouplens.org/datasets/movielens/latest/) and place the CSV files in the project root.

### 3. Install dependencies
```bash
pip install jupyter pytest
```

### 4. Set your TMDb API key
Get a free key at [themoviedb.org/settings/api](https://www.themoviedb.org/settings/api), then either:

```bash
export TMDB_API_KEY='your_key_here'   # Linux / Mac
set TMDB_API_KEY=your_key_here        # Windows CMD
```

Or paste it directly into the notebook setup cell:
```python
TMDB_API_KEY = 'your_key_here'
```

### 5. Run the notebook
```bash
jupyter notebook movielens_report.ipynb
```

### 6. Run the tests
```bash
pytest test_movielens.py -v
```

---

## 📦 Classes Overview

### `Ratings`
Loads `ratings.csv`. Inner sub-classes `ByMovie` and `ByUser` provide:
- `dist_by_rating()` — distribution of rating values
- `top_by_num_of_ratings(n)` — most-rated entities
- `top_by_ratings(n, ascending)` — highest / lowest average ratings
- `top_controversial(n)` — highest rating variance
- `dist_by_year()` — rating activity by calendar year

### `Movies`
Loads `movies.csv`. Provides:
- `dist_by_year()` — films per release year
- `dist_by_genre()` — films per genre
- `most_titles(n)` — top-n genres by title count
- `titles_after_year(year)` — films released from a given year onward

### `Tags`
Loads `tags.csv`. Provides:
- `most_words(n)` — tags with the most words
- `longest(n)` — tags with the most characters
- `most_words_and_longest(n)` — intersection of both
- `most_popular(n)` — most frequently used tags
- `tags_with(word)` — tags containing a keyword

### `Links`
Loads `links.csv`. Provides:
- `get_imdb(ids)` — IMDb URLs for a list of movie IDs
- `get_tmdb(ids)` — TMDb URLs for a list of movie IDs
- `top_directors(n)` — top directors fetched via TMDb API

---

## 🛡️ Security Note

Never commit your TMDb API key to a public repository.  
Use environment variables or a `.env` file and add it to `.gitignore`:
```
.env
```

---

## 📜 License

This project is for educational purposes.  
MovieLens data is provided by [GroupLens Research](https://grouplens.org).  
Movie metadata sourced from [The Movie Database (TMDb)](https://www.themoviedb.org).
