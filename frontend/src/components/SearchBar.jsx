
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function SearchBar({ initialQuery = '' }) {
  const [query, setQuery] = useState(initialQuery);
  const navigate = useNavigate();

  useEffect(() => {
    setQuery(initialQuery);
  }, [initialQuery]);

  function handleSearch(event) {
    event.preventDefault();
    const searchText = query.trim();
    if (searchText === '') {
      return;
    }
    navigate(`/?q=${encodeURIComponent(searchText)}`);
  }

  return (
    <form className="search-bar" onSubmit={handleSearch}>
      <input
        type="text"
        placeholder="search for a game..."
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        aria-label="Search for a game"
      />
      <button type="submit">Search</button>
    </form>
  );
}
