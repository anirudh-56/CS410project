
import { Link, useParams } from 'react-router-dom';

export default function GameDetails() {
  const {id} = useParams();
  return (
    <div className="game-page">
      <Link to="/" className="back-link">
        Back
      </Link>
      <div className="game-banner">
        <div className="game-info">
          <h1>Game Title</h1>
          <p>Release Year</p>
          <div className="game-tags">
            <span>Genre</span>
            <span>Platform</span>
          </div>
        </div>
        {/* background image */}
      </div>
      <section className="game-section">
        <h2>About This Game</h2>
        <p>Game description will appear here.</p>
      </section>
      <section className="game-section">
        <h2>Platforms</h2>
        <p>Supported platforms will appear here.</p>
      </section>
      <section className="game-section">
        <h2>Screenshots</h2>
        <div className="screenshot-grid">
          <div className="screenshot-placeholder">
            Screenshot
          </div>
          <div className="screenshot-placeholder">
            Screenshot
          </div>
          <div className="screenshot-placeholder">
            Screenshot
          </div>
        </div>
      </section>
      <section className="game-section">
        <h2>Trailer </h2>
        <div className="trailer-placeholder">
          Game trailer will appear here.
        </div>
      </section>
    </div>
  );
}
