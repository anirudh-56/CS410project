import { Outlet } from 'react-router-dom';

export default function AppLayout() {
  return (
    <div className="page">
      <main>
        <Outlet />
      </main>
    </div>
  );
}
