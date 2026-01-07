"""
Video Renderer - Turntable Animation and Video Output
======================================================
Handles setting up turntable animations and rendering videos.
"""

import bpy
import math
import time
from pathlib import Path
from typing import Optional


class VideoRenderer:
    """
    Manages video rendering including turntable animations.
    """
    
    # Default settings
    DEFAULT_FPS = 24
    DEFAULT_DURATION = 5  # seconds
    
    def __init__(self):
        """
        Initialize the video renderer.
        """
        self.camera_name = None
        self.target_name = None
    
    def get_camera(self) -> Optional[bpy.types.Object]:
        """
        Get the active camera or find one in the scene.
        
        Returns:
            Camera object or None
        """
        # Try active camera first
        if bpy.context.scene.camera:
            return bpy.context.scene.camera
        
        # Find any camera
        for obj in bpy.data.objects:
            if obj.type == 'CAMERA':
                bpy.context.scene.camera = obj
                return obj
        
        print("[VideoRenderer] No camera found in scene")
        return None
    
    def create_turntable_rig(self, target_object: str = None) -> bpy.types.Object:
        """
        Create a camera rig for turntable animation.
        
        Args:
            target_object: Name of object to rotate around (optional)
            
        Returns:
            The created empty (rotation pivot)
        """
        # Get or create camera
        camera = self.get_camera()
        if not camera:
            # Create a camera
            bpy.ops.object.camera_add(location=(0, -4, 1.5))
            camera = bpy.context.object
            camera.name = 'TurntableCamera'
            bpy.context.scene.camera = camera
        
        # Create an empty as rotation pivot
        bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
        pivot = bpy.context.object
        pivot.name = 'TurntablePivot'
        
        # Parent camera to pivot
        camera.parent = pivot
        
        # Set camera to look at center
        camera.location = (0, -4, 1.5)
        camera.rotation_euler = (math.radians(80), 0, 0)
        
        # If target specified, position pivot at target
        if target_object:
            target = bpy.data.objects.get(target_object)
            if target:
                pivot.location = target.location
                pivot.location.z = 0  # Keep pivot at ground level
        
        self.camera_name = camera.name
        print(f"[VideoRenderer] Created turntable rig with camera: {camera.name}")
        
        return pivot
    
    def setup_turntable_animation(self, total_frames: int, 
                                   use_existing_rig: bool = True) -> bool:
        """
        Set up the turntable rotation animation.
        
        Args:
            total_frames: Total number of frames for full rotation
            use_existing_rig: Whether to use existing camera setup
            
        Returns:
            bool: True if setup was successful
        """
        print(f"[VideoRenderer] Setting up turntable animation ({total_frames} frames)")
        
        scene = bpy.context.scene
        
        # Set frame range
        scene.frame_start = 1
        scene.frame_end = total_frames
        scene.frame_current = 1
        
        # Find or create turntable pivot
        pivot = bpy.data.objects.get('TurntablePivot')
        
        if not pivot and not use_existing_rig:
            pivot = self.create_turntable_rig()
        elif not pivot:
            # Use the camera directly if no pivot
            camera = self.get_camera()
            if camera:
                # Create pivot and parent camera
                pivot = self.create_turntable_rig()
        
        if not pivot:
            print("[VideoRenderer] Failed to create turntable rig")
            return False
        
        # Clear existing animation
        pivot.animation_data_clear()
        
        # Set keyframes for 360° rotation
        pivot.rotation_euler = (0, 0, 0)
        pivot.keyframe_insert(data_path='rotation_euler', frame=1)
        
        pivot.rotation_euler = (0, 0, math.radians(360))
        pivot.keyframe_insert(data_path='rotation_euler', frame=total_frames)
        
        # Make animation linear (not eased)
        if pivot.animation_data and pivot.animation_data.action:
            for fcurve in pivot.animation_data.action.fcurves:
                for keyframe in fcurve.keyframe_points:
                    keyframe.interpolation = 'LINEAR'
        
        print(f"[VideoRenderer] Turntable animation configured: {total_frames} frames, 360°")
        return True
    
    def configure_video_output(self, output_path: str, fps: int = 24,
                                codec: str = 'H264') -> bool:
        """
        Configure render settings for video output.
        
        Args:
            output_path: Path for the output video
            fps: Frames per second
            codec: Video codec (H264, MPEG4, etc.)
            
        Returns:
            bool: True if configured successfully
        """
        scene = bpy.context.scene
        render = scene.render
        
        # Set FPS
        scene.render.fps = fps
        
        # Set output format
        render.image_settings.file_format = 'FFMPEG'
        
        # Configure FFmpeg settings
        render.ffmpeg.format = 'MPEG4'
        render.ffmpeg.codec = codec
        
        # Quality settings
        render.ffmpeg.constant_rate_factor = 'MEDIUM'  # Good quality/size balance
        render.ffmpeg.ffmpeg_preset = 'GOOD'
        
        # Audio settings (no audio for this use case)
        render.ffmpeg.audio_codec = 'NONE'
        
        # Set output path
        render.filepath = output_path
        
        print(f"[VideoRenderer] Video output configured:")
        print(f"  - Path: {output_path}")
        print(f"  - FPS: {fps}")
        print(f"  - Codec: {codec}")
        
        return True
    
    def render_video(self, output_path: str, fps: int = 24) -> str:
        """
        Render the animation to video file.
        
        Args:
            output_path: Path for the output video
            fps: Frames per second
            
        Returns:
            str: Path to rendered video
        """
        print("[VideoRenderer] Starting video render...")
        start_time = time.time()
        
        # Configure output
        self.configure_video_output(output_path, fps)
        
        # Get frame count
        scene = bpy.context.scene
        total_frames = scene.frame_end - scene.frame_start + 1
        
        # Render animation
        try:
            bpy.ops.render.render(animation=True)
            
            elapsed = time.time() - start_time
            fps_achieved = total_frames / elapsed if elapsed > 0 else 0
            
            print(f"[VideoRenderer] Video rendered successfully!")
            print(f"  - Total time: {elapsed:.2f} seconds")
            print(f"  - Frames: {total_frames}")
            print(f"  - Render speed: {fps_achieved:.2f} fps")
            print(f"  - Output: {output_path}")
            
            return output_path
            
        except Exception as e:
            print(f"[VideoRenderer] Error rendering video: {e}")
            raise
    
    def render_image_sequence(self, output_dir: str, prefix: str = 'frame_',
                               file_format: str = 'PNG') -> str:
        """
        Render animation as image sequence.
        
        Args:
            output_dir: Directory for output frames
            prefix: Filename prefix
            file_format: Image format (PNG, JPEG, etc.)
            
        Returns:
            str: Path to output directory
        """
        print("[VideoRenderer] Rendering image sequence...")
        
        scene = bpy.context.scene
        render = scene.render
        
        # Configure output
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        render.filepath = str(output_path / prefix)
        render.image_settings.file_format = file_format
        
        # Render
        bpy.ops.render.render(animation=True)
        
        print(f"[VideoRenderer] Image sequence saved to: {output_dir}")
        return str(output_dir)
    
    def create_preview_animation(self, duration: float = 2.0, 
                                  output_path: str = None) -> str:
        """
        Create a quick preview animation with reduced quality.
        
        Args:
            duration: Duration in seconds
            output_path: Output path (optional)
            
        Returns:
            str: Path to preview video
        """
        scene = bpy.context.scene
        
        # Store original settings
        original_samples = None
        original_percentage = scene.render.resolution_percentage
        
        try:
            # Reduce quality for preview
            scene.render.resolution_percentage = 50
            
            if scene.render.engine == 'CYCLES':
                original_samples = scene.cycles.samples
                scene.cycles.samples = 32
            elif scene.render.engine == 'BLENDER_EEVEE':
                original_samples = scene.eevee.taa_render_samples
                scene.eevee.taa_render_samples = 16
            
            # Setup animation
            fps = 24
            frames = int(duration * fps)
            self.setup_turntable_animation(frames)
            
            # Render
            if not output_path:
                output_path = '/tmp/preview.mp4'
            
            return self.render_video(output_path, fps)
            
        finally:
            # Restore original settings
            scene.render.resolution_percentage = original_percentage
            
            if original_samples is not None:
                if scene.render.engine == 'CYCLES':
                    scene.cycles.samples = original_samples
                elif scene.render.engine == 'BLENDER_EEVEE':
                    scene.eevee.taa_render_samples = original_samples


# Convenience functions
def setup_turntable(total_frames: int) -> bool:
    """
    Convenience function to set up turntable animation.
    
    Args:
        total_frames: Number of frames
        
    Returns:
        bool: True if successful
    """
    renderer = VideoRenderer()
    return renderer.setup_turntable_animation(total_frames)


def render_turntable_video(output_path: str, duration: float = 5.0, 
                           fps: int = 24) -> str:
    """
    Convenience function to render a turntable video.
    
    Args:
        output_path: Output file path
        duration: Video duration in seconds
        fps: Frames per second
        
    Returns:
        str: Path to rendered video
    """
    renderer = VideoRenderer()
    total_frames = int(duration * fps)
    renderer.setup_turntable_animation(total_frames)
    return renderer.render_video(output_path, fps)
