import { HexColorPicker, HexColorInput } from 'react-colorful';
import { useState } from 'react';
import './ColorPicker.css';

function ColorPicker({ label, color, onChange }) {
    const [isOpen, setIsOpen] = useState(false);

    return (
        <div className="color-picker">
            <div className="color-picker-label">{label}</div>

            <div className="color-picker-trigger" onClick={() => setIsOpen(!isOpen)}>
                <div
                    className="color-swatch"
                    style={{ backgroundColor: color }}
                />
                <span className="color-value">{color.toUpperCase()}</span>
            </div>

            {isOpen && (
                <div className="color-picker-popover">
                    <div className="color-picker-cover" onClick={() => setIsOpen(false)} />
                    <div className="color-picker-content">
                        <HexColorPicker color={color} onChange={onChange} />
                        <div className="color-input-wrapper">
                            <span className="color-hash">#</span>
                            <HexColorInput
                                color={color}
                                onChange={onChange}
                                className="color-input"
                            />
                        </div>

                        {/* Preset colors */}
                        <div className="color-presets">
                            {['#FFFFFF', '#F5F5F5', '#FFE4E1', '#E6E6FA', '#F0FFF0', '#FFF8DC', '#F5DEB3', '#DDA0DD'].map(preset => (
                                <button
                                    key={preset}
                                    className="color-preset"
                                    style={{ backgroundColor: preset }}
                                    onClick={() => {
                                        onChange(preset);
                                        setIsOpen(false);
                                    }}
                                />
                            ))}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default ColorPicker;
