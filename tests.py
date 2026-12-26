from models import Movie

popular_movie = Movie("Interstellar", "Sci-Fi", 8.7)
edge_movie = Movie("Edge Case", "Drama", 7.5)

assert popular_movie.is_popular() is True
assert edge_movie.is_popular() is False
print("OK: is_popular tests passed")
