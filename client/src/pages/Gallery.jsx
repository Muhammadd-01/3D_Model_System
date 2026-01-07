import { useState, useEffect } from 'react';
import { toast } from 'react-hot-toast';
import { Image, Video, Download, Trash2, RefreshCw, Clock, CheckCircle, XCircle, Loader2 } from 'lucide-react';
import { rendersAPI } from '../services/api';
import './Gallery.css';

function Gallery() {
    const [jobs, setJobs] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [filter, setFilter] = useState('all');
    const [page, setPage] = useState(1);
    const [pagination, setPagination] = useState(null);

    const loadJobs = async () => {
        setIsLoading(true);
        try {
            const params = { page, limit: 12 };
            if (filter !== 'all') {
                params.status = filter;
            }

            const response = await rendersAPI.list(params);
            setJobs(response.data || []);
            setPagination(response.pagination);
        } catch (error) {
            toast.error('Failed to load renders');
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        loadJobs();
    }, [filter, page]);

    const handleRefresh = () => {
        loadJobs();
    };

    const getStatusBadge = (status) => {
        const badges = {
            queued: { icon: Clock, class: 'badge-warning', label: 'Queued' },
            processing: { icon: Loader2, class: 'badge-primary', label: 'Processing' },
            complete: { icon: CheckCircle, class: 'badge-success', label: 'Complete' },
            failed: { icon: XCircle, class: 'badge-error', label: 'Failed' },
            cancelled: { icon: XCircle, class: 'badge', label: 'Cancelled' }
        };

        const badge = badges[status] || badges.queued;
        const Icon = badge.icon;

        return (
            <span className={`badge ${badge.class}`}>
                <Icon size={12} className={status === 'processing' ? 'animate-spin' : ''} />
                {badge.label}
            </span>
        );
    };

    const formatDate = (date) => {
        return new Date(date).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    return (
        <div className="gallery">
            <header className="gallery-header">
                <div>
                    <h1>Render Gallery</h1>
                    <p>View and download your rendered outputs</p>
                </div>

                <button className="btn btn-secondary" onClick={handleRefresh}>
                    <RefreshCw size={18} />
                    Refresh
                </button>
            </header>

            {/* Filters */}
            <div className="gallery-filters">
                {['all', 'complete', 'processing', 'queued', 'failed'].map(f => (
                    <button
                        key={f}
                        className={`filter-btn ${filter === f ? 'active' : ''}`}
                        onClick={() => { setFilter(f); setPage(1); }}
                    >
                        {f.charAt(0).toUpperCase() + f.slice(1)}
                    </button>
                ))}
            </div>

            {/* Content */}
            {isLoading ? (
                <div className="gallery-loading">
                    <div className="spinner" />
                    <p>Loading renders...</p>
                </div>
            ) : jobs.length === 0 ? (
                <div className="gallery-empty">
                    <Image size={48} />
                    <h3>No renders yet</h3>
                    <p>Create your first render from the dashboard</p>
                </div>
            ) : (
                <>
                    <div className="gallery-grid">
                        {jobs.map(job => (
                            <div key={job.jobId} className="gallery-item">
                                <div className="item-preview">
                                    {job.status === 'complete' && job.output ? (
                                        job.type === 'image' ? (
                                            <img src={job.output.url} alt={`Render ${job.jobId}`} />
                                        ) : (
                                            <video src={job.output.url} />
                                        )
                                    ) : (
                                        <div className="item-placeholder">
                                            {job.type === 'video' ? <Video size={32} /> : <Image size={32} />}
                                        </div>
                                    )}

                                    <div className="item-type-badge">
                                        {job.type === 'video' ? <Video size={14} /> : <Image size={14} />}
                                    </div>
                                </div>

                                <div className="item-info">
                                    <div className="item-header">
                                        <span className="item-id">{job.jobId}</span>
                                        {getStatusBadge(job.status)}
                                    </div>

                                    <div className="item-meta">
                                        <span>{formatDate(job.createdAt)}</span>
                                        {job.renderTime && (
                                            <span>{job.renderTime.toFixed(1)}s</span>
                                        )}
                                    </div>

                                    {job.status === 'complete' && job.output && (
                                        <a
                                            href={job.output.url}
                                            download
                                            className="btn btn-sm btn-secondary"
                                        >
                                            <Download size={14} />
                                            Download
                                        </a>
                                    )}

                                    {job.status === 'failed' && job.error && (
                                        <p className="item-error">{job.error.message}</p>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Pagination */}
                    {pagination && pagination.pages > 1 && (
                        <div className="gallery-pagination">
                            <button
                                className="btn btn-ghost"
                                onClick={() => setPage(p => Math.max(1, p - 1))}
                                disabled={page === 1}
                            >
                                Previous
                            </button>

                            <span className="pagination-info">
                                Page {page} of {pagination.pages}
                            </span>

                            <button
                                className="btn btn-ghost"
                                onClick={() => setPage(p => Math.min(pagination.pages, p + 1))}
                                disabled={page === pagination.pages}
                            >
                                Next
                            </button>
                        </div>
                    )}
                </>
            )}
        </div>
    );
}

export default Gallery;
