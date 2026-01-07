import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, Image as ImageIcon } from 'lucide-react';
import './TextureUploader.css';

function TextureUploader({
    label,
    type,
    texture,
    onUpload,
    onRemove,
    isLoading = false
}) {
    const onDrop = useCallback((acceptedFiles) => {
        if (acceptedFiles.length > 0) {
            onUpload(acceptedFiles[0], type);
        }
    }, [onUpload, type]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'image/*': ['.png', '.jpg', '.jpeg', '.webp']
        },
        maxFiles: 1,
        maxSize: 52428800, // 50MB
        disabled: isLoading
    });

    return (
        <div className="texture-uploader">
            <div className="texture-label">{label}</div>

            {texture ? (
                <div className="texture-preview">
                    <img
                        src={texture.url || `/api/textures/${texture._id}/preview`}
                        alt={texture.name}
                        className="texture-image"
                    />
                    <div className="texture-overlay">
                        <span className="texture-name">{texture.name}</span>
                        <button
                            className="texture-remove"
                            onClick={() => onRemove(type)}
                            disabled={isLoading}
                        >
                            <X size={16} />
                        </button>
                    </div>
                </div>
            ) : (
                <div
                    {...getRootProps()}
                    className={`texture-dropzone ${isDragActive ? 'active' : ''} ${isLoading ? 'loading' : ''}`}
                >
                    <input {...getInputProps()} />
                    {isLoading ? (
                        <div className="spinner" />
                    ) : (
                        <>
                            <div className="dropzone-icon">
                                {isDragActive ? <ImageIcon size={32} /> : <Upload size={32} />}
                            </div>
                            <p className="dropzone-text">
                                {isDragActive
                                    ? 'Drop the image here'
                                    : 'Drag & drop or click to upload'
                                }
                            </p>
                            <span className="dropzone-hint">PNG, JPG, WebP up to 50MB</span>
                        </>
                    )}
                </div>
            )}
        </div>
    );
}

export default TextureUploader;
