
import { useSearchParams } from 'react-router-dom';
import SearchBar from '../components/SearchBar.jsx';

export default function SearchPage() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q')?.trim() ?? '';
  return (
    <section className="search-page">
      <div className="search-content">
        <h1>Game Search</h1>
        <p>Describe a game you like or a type of gameplay you enjoy.</p>
        <SearchBar initialQuery={query} />
        {query && (
          <p className="search-message" role="status">
            Showing results for <strong>{query}</strong>
          </p>
        )}
      </div>
    </section>
  );
}
