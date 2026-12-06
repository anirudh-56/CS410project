
import { Link } from 'react-router-dom';
export default function GameCard({ game }) {
  if (!game) {
    return null;
  }
  return (
    <a href={'https://google.com/search?q=' + encodeURIComponent(game.title+ ' ' + game.genres?.join(' ') + ' video game')} target="_blank" rel="noopener noreferrer" className="game-card">
        <h3>{game.title ?? 'Title Placeholder'}</h3>
      <p>{game.genres?.join(', ') ?? 'Genre Placeholder'}</p>
    </a>
  );
}
    {/* Future implementation of internal routing to game detail page
      
      <Link to={`/game/${game.id}`} className="game-card">
      <div className="game-card-image">
        {game.cover_url ? (
          <img src={game.cover_url} alt={game.title} />
        ) : (
          <span>Cover Placeholder</span>
        )}
      </div>
      <h3>{game.title ?? 'Title Placeholder'}</h3>
      <p>{game.genres?.join(', ') ?? 'Genre Placeholder'}</p>
    </Link> */}

