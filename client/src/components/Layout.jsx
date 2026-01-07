import { NavLink } from 'react-router-dom';
import { Sparkles, Images, Settings } from 'lucide-react';
import './Layout.css';

function Layout({ children }) {
    return (
        <div className="layout">
            <aside className="sidebar">
                <div className="sidebar-header">
                    <div className="logo">
                        <Sparkles className="logo-icon" />
                        <span className="logo-text">3D Fashion</span>
                    </div>
                </div>

                <nav className="sidebar-nav">
                    <NavLink to="/" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                        <Sparkles size={20} />
                        <span>Create Render</span>
                    </NavLink>

                    <NavLink to="/gallery" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                        <Images size={20} />
                        <span>Gallery</span>
                    </NavLink>
                </nav>

                <div className="sidebar-footer">
                    <div className="version-info">
                        <Settings size={16} />
                        <span>v1.0.0</span>
                    </div>
                </div>
            </aside>

            <main className="main-content">
                {children}
            </main>
        </div>
    );
}

export default Layout;
