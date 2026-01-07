import { useState, useEffect, useCallback } from 'react';
import { toast } from 'react-hot-toast';
import { Sparkles, Play, Image, Video, Loader2 } from 'lucide-react';
import TextureUploader from '../components/TextureUploader';
import ColorPicker from '../components/ColorPicker';
import PresetSelector from '../components/PresetSelector';
import { texturesAPI, presetsAPI, rendersAPI, RenderWebSocket } from '../services/api';
import './Dashboard.css';

function Dashboard() {
    // Textures state
    const [textures, setTextures] = useState({
        kameez: null,
        trouser: null,
        dupatta: null
    });

    // Colors state
    const [colors, setColors] = useState({
        kameez: '#FFFFFF',
        trouser: '#FFFFFF',
        dupatta: '#FFFFFF'
    });

    // Presets state
    const [poses, setPoses] = useState([]);
    const [drapes, setDrapes] = useState([]);
    const [selectedPose, setSelectedPose] = useState('standing_relaxed');
    const [selectedDrape, setSelectedDrape] = useState('over_shoulder');

    // Render settings
    const [renderType, setRenderType] = useState('image');
    const [quality, setQuality] = useState('medium');

    // UI state
    const [isLoading, setIsLoading] = useState(false);
    const [isUploading, setIsUploading] = useState({});
    const [currentJob, setCurrentJob] = useState(null);
    const [renderResult, setRenderResult] = useState(null);

    // Load presets on mount
    useEffect(() => {
        const loadPresets = async () => {
            try {
                const [posesRes, drapesRes] = await Promise.all([
                    presetsAPI.getPoses(),
                    presetsAPI.getDrapes()
                ]);
                setPoses(posesRes.data || []);
                setDrapes(drapesRes.data || []);

                if (posesRes.data?.length > 0) {
                    setSelectedPose(posesRes.data[0].identifier);
                }
                if (drapesRes.data?.length > 0) {
                    setSelectedDrape(drapesRes.data[0].identifier);
                }
            } catch (error) {
                console.error('Failed to load presets:', error);
                toast.error('Failed to load presets');
            }
        };

        loadPresets();
    }, []);

    // Handle texture upload
    const handleTextureUpload = useCallback(async (file, type) => {
        setIsUploading(prev => ({ ...prev, [type]: true }));

        try {
            const response = await texturesAPI.upload(file, type, file.name);
            setTextures(prev => ({ ...prev, [type]: response.data }));
            toast.success(`${type} texture uploaded!`);
        } catch (error) {
            toast.error(`Failed to upload ${type} texture: ${error.message}`);
        } finally {
            setIsUploading(prev => ({ ...prev, [type]: false }));
        }
    }, []);

    // Handle texture removal
    const handleTextureRemove = useCallback((type) => {
        setTextures(prev => ({ ...prev, [type]: null }));
    }, []);

    // Handle color change
    const handleColorChange = useCallback((type, color) => {
        setColors(prev => ({ ...prev, [type]: color }));
    }, []);

    // Submit render job
    const handleSubmitRender = async () => {
        // Validate all textures are uploaded
        if (!textures.kameez || !textures.trouser || !textures.dupatta) {
            toast.error('Please upload all three textures');
            return;
        }

        setIsLoading(true);
        setRenderResult(null);

        try {
            const response = await rendersAPI.create({
                type: renderType,
                config: {
                    textures: {
                        kameez: textures.kameez._id,
                        trouser: textures.trouser._id,
                        dupatta: textures.dupatta._id
                    },
                    colors,
                    pose: selectedPose,
                    drape: selectedDrape,
                    quality,
                    videoDuration: 5
                }
            });

            setCurrentJob(response.data);
            toast.success('Render job submitted!');

            // Connect WebSocket for updates
            const ws = new RenderWebSocket(
                (data) => {
                    if (data.event === 'progress') {
                        setCurrentJob(prev => ({
                            ...prev,
                            progress: data.progress,
                            progressMessage: data.message
                        }));
                    } else if (data.event === 'complete') {
                        setCurrentJob(prev => ({ ...prev, status: 'complete' }));
                        setRenderResult(data.output);
                        setIsLoading(false);
                        toast.success('Render complete!');
                        ws.disconnect();
                    } else if (data.event === 'failed') {
                        setCurrentJob(prev => ({ ...prev, status: 'failed' }));
                        setIsLoading(false);
                        toast.error(`Render failed: ${data.error}`);
                        ws.disconnect();
                    }
                },
                (error) => {
                    console.error('WebSocket error:', error);
                }
            );

            ws.connect();
            setTimeout(() => ws.subscribe(response.data.jobId), 500);

        } catch (error) {
            toast.error(`Failed to submit render: ${error.message}`);
            setIsLoading(false);
        }
    };

    const isReady = textures.kameez && textures.trouser && textures.dupatta;

    return (
        <div className="dashboard">
            <header className="dashboard-header">
                <h1>Create Render</h1>
                <p>Upload fabric textures and customize your 3D fashion render</p>
            </header>

            <div className="dashboard-content">
                {/* Left Panel - Configuration */}
                <div className="config-panel">
                    {/* Textures Section */}
                    <section className="config-section">
                        <h2 className="section-title">
                            <span className="section-number">1</span>
                            Fabric Textures
                        </h2>
                        <div className="textures-grid">
                            <TextureUploader
                                label="Kameez (Shirt)"
                                type="kameez"
                                texture={textures.kameez}
                                onUpload={handleTextureUpload}
                                onRemove={handleTextureRemove}
                                isLoading={isUploading.kameez}
                            />
                            <TextureUploader
                                label="Trouser"
                                type="trouser"
                                texture={textures.trouser}
                                onUpload={handleTextureUpload}
                                onRemove={handleTextureRemove}
                                isLoading={isUploading.trouser}
                            />
                            <TextureUploader
                                label="Dupatta"
                                type="dupatta"
                                texture={textures.dupatta}
                                onUpload={handleTextureUpload}
                                onRemove={handleTextureRemove}
                                isLoading={isUploading.dupatta}
                            />
                        </div>
                    </section>

                    {/* Colors Section */}
                    <section className="config-section">
                        <h2 className="section-title">
                            <span className="section-number">2</span>
                            Color Overlay
                        </h2>
                        <div className="colors-grid">
                            <ColorPicker
                                label="Kameez Tint"
                                color={colors.kameez}
                                onChange={(c) => handleColorChange('kameez', c)}
                            />
                            <ColorPicker
                                label="Trouser Tint"
                                color={colors.trouser}
                                onChange={(c) => handleColorChange('trouser', c)}
                            />
                            <ColorPicker
                                label="Dupatta Tint"
                                color={colors.dupatta}
                                onChange={(c) => handleColorChange('dupatta', c)}
                            />
                        </div>
                    </section>

                    {/* Pose Section */}
                    <section className="config-section">
                        <h2 className="section-title">
                            <span className="section-number">3</span>
                            Model Pose
                        </h2>
                        <PresetSelector
                            label=""
                            presets={poses}
                            selected={selectedPose}
                            onChange={setSelectedPose}
                            type="pose"
                        />
                    </section>

                    {/* Drape Section */}
                    <section className="config-section">
                        <h2 className="section-title">
                            <span className="section-number">4</span>
                            Dupatta Drape
                        </h2>
                        <PresetSelector
                            label=""
                            presets={drapes}
                            selected={selectedDrape}
                            onChange={setSelectedDrape}
                            type="drape"
                        />
                    </section>

                    {/* Render Options */}
                    <section className="config-section">
                        <h2 className="section-title">
                            <span className="section-number">5</span>
                            Render Settings
                        </h2>

                        <div className="render-options">
                            <div className="option-group">
                                <label className="option-label">Output Type</label>
                                <div className="option-buttons">
                                    <button
                                        className={`option-btn ${renderType === 'image' ? 'active' : ''}`}
                                        onClick={() => setRenderType('image')}
                                    >
                                        <Image size={18} />
                                        <span>Image</span>
                                    </button>
                                    <button
                                        className={`option-btn ${renderType === 'video' ? 'active' : ''}`}
                                        onClick={() => setRenderType('video')}
                                    >
                                        <Video size={18} />
                                        <span>Video</span>
                                    </button>
                                </div>
                            </div>

                            <div className="option-group">
                                <label className="option-label">Quality</label>
                                <div className="option-buttons">
                                    {['preview', 'medium', 'high'].map(q => (
                                        <button
                                            key={q}
                                            className={`option-btn ${quality === q ? 'active' : ''}`}
                                            onClick={() => setQuality(q)}
                                        >
                                            {q.charAt(0).toUpperCase() + q.slice(1)}
                                        </button>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </section>
                </div>

                {/* Right Panel - Preview & Actions */}
                <div className="preview-panel">
                    <div className="preview-card">
                        <h3>Preview</h3>

                        {renderResult ? (
                            <div className="render-result">
                                {renderType === 'image' ? (
                                    <img
                                        src={renderResult.url}
                                        alt="Rendered output"
                                        className="result-image"
                                    />
                                ) : (
                                    <video
                                        src={renderResult.url}
                                        controls
                                        autoPlay
                                        loop
                                        className="result-video"
                                    />
                                )}
                                <a
                                    href={renderResult.url}
                                    download
                                    className="btn btn-secondary w-full mt-md"
                                >
                                    Download
                                </a>
                            </div>
                        ) : currentJob ? (
                            <div className="render-progress">
                                <div className="progress-spinner">
                                    <Loader2 size={48} className="animate-spin" />
                                </div>
                                <p className="progress-status">
                                    {currentJob.progressMessage || 'Processing...'}
                                </p>
                                <div className="progress">
                                    <div
                                        className="progress-bar"
                                        style={{ width: `${currentJob.progress || 0}%` }}
                                    />
                                </div>
                                <span className="progress-percent">
                                    {currentJob.progress || 0}%
                                </span>
                            </div>
                        ) : (
                            <div className="preview-placeholder">
                                <Sparkles size={48} />
                                <p>Your render will appear here</p>
                            </div>
                        )}
                    </div>

                    <button
                        className="btn btn-primary btn-lg w-full"
                        onClick={handleSubmitRender}
                        disabled={!isReady || isLoading}
                    >
                        {isLoading ? (
                            <>
                                <Loader2 size={20} className="animate-spin" />
                                Rendering...
                            </>
                        ) : (
                            <>
                                <Play size={20} />
                                Generate Render
                            </>
                        )}
                    </button>

                    {!isReady && (
                        <p className="submit-hint">
                            Upload all three textures to enable rendering
                        </p>
                    )}
                </div>
            </div>
        </div>
    );
}

export default Dashboard;
