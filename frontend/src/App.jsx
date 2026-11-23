
import { Routes, Route } from 'react-router-dom';
import AppLayout from './components/AppLayout.jsx';
import SearchPage from './pages/SearchPage.jsx';
import GameDetails from './pages/GameDetails.jsx';

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<SearchPage />} />
        <Route path="/game/:id" element={<GameDetails/>} />
      </Route>
    </Routes>
  );
}

