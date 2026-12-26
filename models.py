class Movie:
    def __init__(self, title, genre, rating):
        self._title = title
        self._genre = genre
        self._rating = rating

    def is_popular(self):
        return self._rating > 7.5

    def __str__(self):
        return f"Movie({self._title}, {self._genre}, {self._rating})"
