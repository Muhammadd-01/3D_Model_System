import { Check } from 'lucide-react';
import './PresetSelector.css';

function PresetSelector({ label, presets, selected, onChange, type = 'pose' }) {
    return (
        <div className="preset-selector">
            <div className="preset-label">{label}</div>

            <div className="preset-grid">
                {presets.map((preset) => (
                    <button
                        key={preset.identifier}
                        className={`preset-item ${selected === preset.identifier ? 'selected' : ''}`}
                        onClick={() => onChange(preset.identifier)}
                    >
                        <div className="preset-thumbnail">
                            {preset.thumbnail ? (
                                <img src={preset.thumbnail} alt={preset.name} />
                            ) : (
                                <div className="preset-placeholder">
                                    {type === 'pose' ? '🧍' : '🧣'}
                                </div>
                            )}
                            {selected === preset.identifier && (
                                <div className="preset-check">
                                    <Check size={14} />
                                </div>
                            )}
                        </div>
                        <span className="preset-name">{preset.name}</span>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default PresetSelector;
