import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Gallery from './pages/Gallery';

function App() {
    return (
        <Layout>
            <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/gallery" element={<Gallery />} />
            </Routes>
        </Layout>
    );
}

export default App;
