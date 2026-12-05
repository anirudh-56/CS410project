import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import SearchBar from '../components/SearchBar.jsx';
import GameCard from '../components/GameCard.jsx';

export default function SearchPage() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q')?.trim() ?? '';

  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!query) {
      setResults([]);
      return;
    }

    async function loadResults() {
      setLoading(true);
      setError('');

      try {
        const response = await fetch(
          `http://localhost:8000/api/recommend?q=${encodeURIComponent(query)}&top_k=10`
        );

        if (!response.ok) {
          throw new Error('Could not load recommendations.');
        }

        const data = await response.json();
        setResults(data.results);
      } catch (error) {
        setError(error.message);
      } finally {
        setLoading(false);
      }
    }

    loadResults();
  }, [query]);

  return (
    <section className="search-page">
      <div className="search-content">
        <h1>Game Search</h1>
        <p>Describe a game you like or a type of gameplay you enjoy.</p>
        <SearchBar initialQuery={query} />
        {query && (
          <p className="search-message" role="status">
            Showing results for <strong>{query}</strong>
            {loading && <p>Finding games...</p>}

            {error && <p role="alert">{error}</p>}

            <div className="results-grid">
              {results.map((game) => (
                <GameCard key={game.id} game={game} />
              ))}
            </div>
          </p>
          )}
      </div>
    </section>
  );
}
