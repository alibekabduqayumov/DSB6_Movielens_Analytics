class Ratings:
    """Loads ratings.csv and exposes two grouped-stat sub-classes."""

    def __init__(self, path, limit=1000):
        self.path  = path
        self.limit = limit
        self.data  = self._load()

    def _load(self):
        data = []
        with open(self.path, 'r', encoding='utf-8') as f:
            next(f)
            for i, line in enumerate(f):
                if i >= self.limit: 
                    break
                parts = line.strip().split(',')
                data.append({
                    'userId':    int(parts[0]),
                    'movieId':   int(parts[1]),
                    'rating':    float(parts[2]),
                    'timestamp': int(parts[3]),
                })
        return data

    class _BaseStats:
        """Common statistics logic shared by ByMovie and ByUser."""

        def __init__(self, data, key):
            self.data = data
            self.key  = key

        def dist_by_year(self):
            """Distribution of ratings grouped by the calendar year of the timestamp."""
            from datetime import datetime
            result = {}
            for row in self.data:
                year = datetime.fromtimestamp(row['timestamp']).year
                result[year] = result.get(year, 0) + 1
            return dict(sorted(result.items()))

        def dist_by_rating(self):
            """Count of each rating value (0.5-5.0), sorted ascending."""
            result = {}
            for row in self.data:
                r = row['rating']
                result[r] = result.get(r, 0) + 1
            return dict(sorted(result.items()))

        def top_by_num_of_ratings(self, n):
            """Top-n entities by total number of ratings received, descending."""
            counts = {}
            for row in self.data:
                k = row[self.key]
                counts[k] = counts.get(k, 0) + 1
            return dict(sorted(counts.items(),
                               key=lambda x: x[1],
                               reverse=True)[:n])

        def top_by_ratings(self, n, ascending=False):
            """Top-n entities by average rating. ascending=True -> lowest first."""
            totals = {}
            counts = {}
            for row in self.data:
                k = row[self.key]
                r = row['rating']
                totals[k] = totals.get(k, 0) + r
                counts[k] = counts.get(k, 0) + 1
            averages = {k: totals[k] / counts[k] for k in totals}
            return dict(sorted(averages.items(),
                               key=lambda x: x[1],
                               reverse=not ascending)[:n])

        def top_controversial(self, n):
            """Top-n entities by rating variance (highest disagreement first)."""
            totals    = {}
            counts    = {}
            sq_totals = {}
            for row in self.data:
                k = row[self.key]
                r = row['rating']
                totals[k]    = totals.get(k, 0) + r
                counts[k]    = counts.get(k, 0) + 1
                sq_totals[k] = sq_totals.get(k, 0) + r ** 2
            variances = {
                k: sq_totals[k] / counts[k] - (totals[k] / counts[k]) ** 2
                for k in totals
            }
            return dict(sorted(variances.items(),
                               key=lambda x: x[1],
                               reverse=True)[:n])

    class ByMovie(_BaseStats):
        """Ratings statistics grouped by movieId."""
        def __init__(self, data):
            super().__init__(data, key='movieId')

    class ByUser(_BaseStats):
        """Ratings statistics grouped by userId."""
        def __init__(self, data):
            super().__init__(data, key='userId')

    # Backward-compatible aliases
    Movies = ByMovie
    Users  = ByUser


class Movies:
    """Loads movies.csv and provides catalogue-level analysis."""

    def __init__(self, path, limit=1000):
        self.path  = path
        self.limit = limit
        self.data  = self._load()

    def _load(self):
        import csv
        data = []
        with open(self.path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for i, row in enumerate(reader):
                if i >= self.limit:
                    break
                data.append({
                    'movieId': int(row[0]),
                    'title':   row[1],
                    'genres':  row[2].split('|'),
                })
        return data

    def dist_by_year(self):
        """Count of films per release year (parsed from title parentheses)."""
        import re
        result = {}
        for row in self.data:
            match = re.search(r'\((\d{4})\)', row['title'])
            if match:
                year = int(match.group(1))
                result[year] = result.get(year, 0) + 1
        return dict(sorted(result.items()))

    def dist_by_genre(self):
        """Count of films per genre, sorted descending."""
        result = {}
        for row in self.data:
            for genre in row['genres']:
                result[genre] = result.get(genre, 0) + 1
        return dict(sorted(result.items(),
                           key=lambda x: x[1],
                           reverse=True))

    def most_titles(self, n):
        """Top-n genres by number of titles."""
        return dict(list(self.dist_by_genre().items())[:n])

    def titles_after_year(self, year):
        """Alphabetically sorted list of film titles released on or after year."""
        import re
        result = []
        for row in self.data:
            match = re.search(r'\((\d{4})\)', row['title'])
            if match and int(match.group(1)) >= year:
                result.append(row['title'])
        return sorted(result)


class Tags:
    """Loads tags.csv and provides tag-level text analysis."""

    def __init__(self, path, limit=1000):
        self.path  = path
        self.limit = limit
        self.data  = self._load()

    def _load(self):
        import csv
        data = []
        with open(self.path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for i, row in enumerate(reader):
                if i >= self.limit:
                    break
                data.append({
                    'userId':    int(row[0]),
                    'movieId':   int(row[1]),
                    'tag':       row[2],
                    'timestamp': int(row[3]),
                })
        return data

    def most_words(self, n):
        """Top-n unique tags by word count, descending."""
        result = {}
        for row in self.data:
            tag = row['tag']
            result[tag] = len(tag.split())
        return dict(sorted(result.items(),
                           key=lambda x: x[1],
                           reverse=True)[:n])

    def longest(self, n):
        """Top-n unique tags by character length, descending."""
        result = {}
        for row in self.data:
            tag = row['tag']
            result[tag] = len(tag)
        return dict(sorted(result.items(),
                           key=lambda x: x[1],
                           reverse=True)[:n])

    def most_words_and_longest(self, n):
        """Tags that appear in both most_words(n) and longest(n)."""
        window         = max(n * 3, 30)
        most_words_set = set(self.most_words(window).keys())
        longest_set    = set(self.longest(window).keys())
        intersection   = sorted(most_words_set & longest_set)
        if not intersection:
            all_tags     = {row['tag'] for row in self.data}
            word_ranked  = sorted(all_tags,
                                  key=lambda t: len(t.split()),
                                  reverse=True)[:n]
            char_ranked  = sorted(all_tags, key=len, reverse=True)[:n]
            intersection = sorted(set(word_ranked) & set(char_ranked))
        return intersection

    def most_popular(self, n):
        """Top-n tags by usage frequency (case-insensitive), descending."""
        result = {}
        for row in self.data:
            tag = row['tag'].lower()
            result[tag] = result.get(tag, 0) + 1
        return dict(sorted(result.items(),
                           key=lambda x: x[1],
                           reverse=True)[:n])

    def tags_with(self, word):
        """Alphabetically sorted list of unique tags that contain word."""
        seen   = set()
        result = []
        for row in self.data:
            tag = row['tag']
            if word.lower() in tag.lower() and tag not in seen:
                seen.add(tag)
                result.append(tag)
        return sorted(result)


class Links:
    """Loads links.csv and provides external-URL utilities and director scraping."""

    def __init__(self, path, limit=1000):
        self.path  = path
        self.limit = limit
        self.data  = self._load()

    def _load(self):
        data = []
        with open(self.path, 'r', encoding='utf-8') as f:
            next(f)
            for i, line in enumerate(f):
                if i >= self.limit:
                    break
                parts = line.strip().split(',')
                if len(parts) < 2 or not parts[1].strip():
                    continue
                data.append({
                    'movieId': int(parts[0]),
                    'imdbId':  parts[1].strip(),
                    'tmdbId':  parts[2].strip() if len(parts) > 2 and parts[2].strip() else None,
                })
        return data

    def get_imdb(self, list_of_movie_ids):
        """Map movieId -> full IMDb URL for each id in the list."""
        result = {}
        for row in self.data:
            if row['movieId'] in list_of_movie_ids:
                result[row['movieId']] = f"https://www.imdb.com/title/tt{row['imdbId']}/"
        return dict(sorted(result.items()))

    def get_tmdb(self, list_of_movie_ids):
        """Map movieId -> full TMDb URL for each id in the list."""
        result = {}
        for row in self.data:
            if row['movieId'] in list_of_movie_ids and row['tmdbId']:
                result[row['movieId']] = f"https://www.themoviedb.org/movie/{row['tmdbId']}"
        return dict(sorted(result.items()))

    def top_directors(self, n):
        """Top-n directors by number of films, scraped from IMDb."""
        import urllib.request
        import re
        directors = {}
        for row in self.data[:50]:
            url = f"https://www.imdb.com/title/tt{row['imdbId']}/"
            try:
                req = urllib.request.Request(
                    url,
                    headers={'User-Agent': 'Mozilla/5.0'}
                )
                response = urllib.request.urlopen(req, timeout=5)
                html = response.read().decode('utf-8')
                match = re.search(r'"director".*?"name":"(.*?)"', html)
                if match:
                    director = match.group(1)
                    directors[director] = directors.get(director, 0) + 1
            except:
                continue
        return dict(sorted(directors.items(),
                           key=lambda x: x[1],
                           reverse=True)[:n])


class Tests:

    # ── Ratings ──────────────────────────────────────────────────────────────

    def test_ratings_load(self):
        """Data loads correctly with default limit."""
        r = Ratings('ratings.csv')
        assert isinstance(r.data, list)
        assert len(r.data) == 1000
        assert isinstance(r.data[0], dict)

    def test_ratings_custom_limit(self):
        """Custom limit is respected."""
        r = Ratings('ratings.csv', limit=200)
        assert len(r.data) == 200

    def test_ratings_data_types(self):
        """Each field has the correct Python type."""
        r   = Ratings('ratings.csv')
        row = r.data[0]
        assert isinstance(row['userId'],    int)
        assert isinstance(row['movieId'],   int)
        assert isinstance(row['rating'],    float)
        assert isinstance(row['timestamp'], int)

    def test_dist_by_rating(self):
        """dist_by_rating returns a sorted dict with float keys and int values."""
        r      = Ratings('ratings.csv')
        bm     = r.ByMovie(r.data)
        result = bm.dist_by_rating()
        assert isinstance(result, dict)
        assert all(isinstance(k, float) for k in result)
        assert all(isinstance(v, int)   for v in result.values())
        keys = list(result.keys())
        assert keys == sorted(keys)

    def test_top_by_num_of_ratings(self):
        """top_by_num_of_ratings returns exactly n items in descending order."""
        r      = Ratings('ratings.csv')
        bm     = r.Movies(r.data)
        result = bm.top_by_num_of_ratings(10)
        assert isinstance(result, dict)
        assert len(result) == 10
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    def test_top_by_ratings(self):
        """top_by_ratings returns float averages in [0.5, 5.0]."""
        r      = Ratings('ratings.csv')
        bm     = r.ByMovie(r.data)
        result = bm.top_by_ratings(10)
        assert isinstance(result, dict)
        assert len(result) == 10
        for v in result.values():
            assert isinstance(v, float)
            assert 0.5 <= v <= 5.0

    def test_top_controversial(self):
        """top_controversial returns variances in descending order."""
        r      = Ratings('ratings.csv')
        bm     = r.ByMovie(r.data)
        result = bm.top_controversial(10)
        assert isinstance(result, dict)
        assert len(result) == 10
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    def test_dist_by_year_ratings(self):
        """dist_by_year on ByMovie returns a year-ascending dict."""
        r      = Ratings('ratings.csv')
        bm     = r.ByMovie(r.data)
        result = bm.dist_by_year()
        assert isinstance(result, dict)
        keys = list(result.keys())
        assert keys == sorted(keys)

    def test_byuser_dist_by_year(self):
        """ByUser.dist_by_year also returns year-ascending dict."""
        r      = Ratings('ratings.csv')
        bu     = r.ByUser(r.data)
        result = bu.dist_by_year()
        assert isinstance(result, dict)
        keys = list(result.keys())
        assert keys == sorted(keys)

    # ── Movies ───────────────────────────────────────────────────────────────

    def test_movies_load(self):
        """Movies data loads correctly."""
        m = Movies('movies.csv')
        assert isinstance(m.data, list)
        assert isinstance(m.data[0]['movieId'], int)
        assert isinstance(m.data[0]['title'],   str)
        assert isinstance(m.data[0]['genres'],  list)

    def test_movies_custom_limit(self):
        """Custom limit is respected for Movies."""
        m = Movies('movies.csv', limit=50)
        assert len(m.data) == 50

    def test_dist_by_genre(self):
        """dist_by_genre returns a dict of str -> int."""
        m      = Movies('movies.csv')
        result = m.dist_by_genre()
        assert isinstance(result, dict)
        assert all(isinstance(k, str) for k in result)
        assert all(isinstance(v, int) for v in result.values())

    def test_movies_dist_by_year(self):
        """dist_by_year returns year-ascending dict."""
        m      = Movies('movies.csv')
        result = m.dist_by_year()
        assert isinstance(result, dict)
        keys = list(result.keys())
        assert keys == sorted(keys)

    # ── Tags ─────────────────────────────────────────────────────────────────

    def test_tags_load(self):
        """Tags data loads correctly."""
        t   = Tags('tags.csv')
        row = t.data[0]
        assert isinstance(row['userId'],    int)
        assert isinstance(row['movieId'],   int)
        assert isinstance(row['tag'],       str)
        assert isinstance(row['timestamp'], int)

    def test_most_popular(self):
        """most_popular returns n items in descending frequency order."""
        t      = Tags('tags.csv')
        result = t.most_popular(10)
        assert isinstance(result, dict)
        assert len(result) == 10
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    def test_tags_with(self):
        """tags_with returns a sorted list."""
        t      = Tags('tags.csv')
        result = t.tags_with('fun')
        assert isinstance(result, list)
        assert result == sorted(result)

    def test_most_words_and_longest_returns_list(self):
        """most_words_and_longest always returns a list."""
        t      = Tags('tags.csv')
        result = t.most_words_and_longest(10)
        assert isinstance(result, list)

    # ── Links ────────────────────────────────────────────────────────────────

    def test_links_load(self):
        """Links data loads correctly."""
        lk = Links('links.csv')
        assert isinstance(lk.data, list)
        assert isinstance(lk.data[0]['movieId'], int)
        assert isinstance(lk.data[0]['imdbId'],  str)

    def test_get_imdb(self):
        """get_imdb returns valid IMDb URLs."""
        lk     = Links('links.csv')
        result = lk.get_imdb([1, 2, 3])
        assert isinstance(result, dict)
        for url in result.values():
            assert url.startswith('https://www.imdb.com')

    def test_get_tmdb(self):
        """get_tmdb returns valid TMDb URLs."""
        lk     = Links('links.csv')
        result = lk.get_tmdb([1, 2, 3])
        assert isinstance(result, dict)
        for url in result.values():
            assert url.startswith('https://www.themoviedb.org')


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])