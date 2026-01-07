"""
Render Engine - Main Orchestration Script
==========================================
This is the main entry point for Blender automation.
Called via command line with JSON configuration.

Usage:
    blender --background mannequin_base.blend --python render_engine.py -- config.json

Arguments (after --):
    config.json: Path to JSON configuration file

Config Format:
{
    "output_path": "/path/to/output",
    "output_name": "render_001",
    "type": "image" | "video",
    "textures": {
        "kameez": "/path/to/kameez_texture.png",
        "trouser": "/path/to/trouser_texture.png",
        "dupatta": "/path/to/dupatta_texture.png"
    },
    "colors": {
        "kameez": "#FFFFFF",
        "trouser": "#F5F5F5",
        "dupatta": "#FFE4E1"
    },
    "pose": "standing_relaxed",
    "drape": "over_shoulder",
    "quality": "high" | "medium" | "preview",
    "video_duration": 5
}
"""

import bpy
import sys
import os
import json
import time
from pathlib import Path

# Add scripts directory to path for module imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

# Import our modules
from texture_manager import TextureManager
from color_manager import ColorManager
from pose_manager import PoseManager
from drape_manager import DrapeManager
from video_renderer import VideoRenderer


class RenderEngine:
    """
    Main orchestration class for the 3D fashion model rendering system.
    Coordinates texture application, pose setting, and rendering.
    """
    
    # Material name mappings (must match Blender file)
    MATERIAL_NAMES = {
        'kameez': 'MAT_Kameez',
        'trouser': 'MAT_Trouser',
        'dupatta': 'MAT_Dupatta'
    }
    
    # Quality presets
    QUALITY_PRESETS = {
        'preview': {
            'engine': 'BLENDER_EEVEE',
            'samples': 32,
            'resolution_percentage': 50
        },
        'medium': {
            'engine': 'BLENDER_EEVEE',
            'samples': 64,
            'resolution_percentage': 100
        },
        'high': {
            'engine': 'CYCLES',
            'samples': 128,
            'resolution_percentage': 100
        },
        'production': {
            'engine': 'CYCLES',
            'samples': 256,
            'resolution_percentage': 100
        }
    }
    
    def __init__(self, config: dict):
        """
        Initialize the render engine with configuration.
        
        Args:
            config: Dictionary containing render configuration
        """
        self.config = config
        self.output_path = Path(config.get('output_path', './output'))
        self.output_name = config.get('output_name', f'render_{int(time.time())}')
        self.render_type = config.get('type', 'image')
        self.quality = config.get('quality', 'medium')
        
        # Initialize managers
        self.texture_manager = TextureManager(self.MATERIAL_NAMES)
        self.color_manager = ColorManager(self.MATERIAL_NAMES)
        self.pose_manager = PoseManager()
        self.drape_manager = DrapeManager()
        self.video_renderer = VideoRenderer()
        
        # Ensure output directory exists
        self.output_path.mkdir(parents=True, exist_ok=True)
        
        print(f"[RenderEngine] Initialized with config:")
        print(f"  - Output: {self.output_path / self.output_name}")
        print(f"  - Type: {self.render_type}")
        print(f"  - Quality: {self.quality}")
    
    def apply_textures(self) -> bool:
        """
        Apply all textures from configuration.
        
        Returns:
            bool: True if all textures applied successfully
        """
        textures = self.config.get('textures', {})
        success = True
        
        for garment, texture_path in textures.items():
            if texture_path:
                print(f"[RenderEngine] Applying {garment} texture: {texture_path}")
                if not self.texture_manager.apply_texture(garment, texture_path):
                    print(f"[RenderEngine] WARNING: Failed to apply {garment} texture")
                    success = False
        
        return success
    
    def apply_colors(self) -> bool:
        """
        Apply color overlays from configuration.
        
        Returns:
            bool: True if all colors applied successfully
        """
        colors = self.config.get('colors', {})
        success = True
        
        for garment, color_hex in colors.items():
            if color_hex:
                print(f"[RenderEngine] Applying {garment} color: {color_hex}")
                if not self.color_manager.apply_color(garment, color_hex):
                    print(f"[RenderEngine] WARNING: Failed to apply {garment} color")
                    success = False
        
        return success
    
    def apply_pose(self) -> bool:
        """
        Apply pose preset from configuration.
        
        Returns:
            bool: True if pose applied successfully
        """
        pose_name = self.config.get('pose', 'standing_relaxed')
        print(f"[RenderEngine] Applying pose: {pose_name}")
        return self.pose_manager.apply_pose(pose_name)
    
    def apply_drape(self) -> bool:
        """
        Apply dupatta drape variation from configuration.
        
        Returns:
            bool: True if drape applied successfully
        """
        drape_name = self.config.get('drape', 'over_shoulder')
        print(f"[RenderEngine] Applying drape: {drape_name}")
        return self.drape_manager.apply_drape(drape_name)
    
    def configure_render_settings(self):
        """
        Configure Blender render settings based on quality preset.
        """
        scene = bpy.context.scene
        preset = self.QUALITY_PRESETS.get(self.quality, self.QUALITY_PRESETS['medium'])
        
        # Set render engine
        scene.render.engine = preset['engine']
        
        # Set samples
        if preset['engine'] == 'CYCLES':
            scene.cycles.samples = preset['samples']
            scene.cycles.use_denoising = True
        else:
            scene.eevee.taa_render_samples = preset['samples']
        
        # Set resolution
        scene.render.resolution_x = 1080
        scene.render.resolution_y = 1920
        scene.render.resolution_percentage = preset['resolution_percentage']
        
        # Output settings
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_mode = 'RGBA'
        scene.render.image_settings.color_depth = '16'
        
        print(f"[RenderEngine] Render settings configured:")
        print(f"  - Engine: {preset['engine']}")
        print(f"  - Samples: {preset['samples']}")
        print(f"  - Resolution: {scene.render.resolution_x}x{scene.render.resolution_y}")
    
    def render_image(self) -> str:
        """
        Render a single image.
        
        Returns:
            str: Path to rendered image
        """
        output_file = self.output_path / f"{self.output_name}.png"
        
        # Set output path
        bpy.context.scene.render.filepath = str(output_file)
        
        print(f"[RenderEngine] Starting image render...")
        start_time = time.time()
        
        # Render
        bpy.ops.render.render(write_still=True)
        
        elapsed = time.time() - start_time
        print(f"[RenderEngine] Image rendered in {elapsed:.2f} seconds")
        print(f"[RenderEngine] Output: {output_file}")
        
        return str(output_file)
    
    def render_video(self) -> str:
        """
        Render a turntable video.
        
        Returns:
            str: Path to rendered video
        """
        duration = self.config.get('video_duration', 5)
        fps = 24
        total_frames = duration * fps
        
        output_file = self.output_path / f"{self.output_name}.mp4"
        
        print(f"[RenderEngine] Setting up {duration}s video ({total_frames} frames)...")
        
        # Configure video rendering
        self.video_renderer.setup_turntable_animation(total_frames)
        
        # Render video
        return self.video_renderer.render_video(str(output_file), fps)
    
    def execute(self) -> dict:
        """
        Execute the complete render pipeline.
        
        Returns:
            dict: Result containing status and output paths
        """
        result = {
            'success': False,
            'output': None,
            'errors': [],
            'warnings': []
        }
        
        try:
            print("\n" + "="*60)
            print("[RenderEngine] Starting render pipeline")
            print("="*60 + "\n")
            
            # Step 1: Apply textures
            print("[Step 1/5] Applying textures...")
            if not self.apply_textures():
                result['warnings'].append("Some textures failed to apply")
            
            # Step 2: Apply colors
            print("[Step 2/5] Applying colors...")
            if not self.apply_colors():
                result['warnings'].append("Some colors failed to apply")
            
            # Step 3: Apply pose
            print("[Step 3/5] Applying pose...")
            if not self.apply_pose():
                result['warnings'].append("Pose application failed, using default")
            
            # Step 4: Apply drape
            print("[Step 4/5] Applying drape...")
            if not self.apply_drape():
                result['warnings'].append("Drape application failed, using default")
            
            # Step 5: Configure and render
            print("[Step 5/5] Configuring render settings...")
            self.configure_render_settings()
            
            # Execute render based on type
            if self.render_type == 'video':
                result['output'] = self.render_video()
            else:
                result['output'] = self.render_image()
            
            result['success'] = True
            
            print("\n" + "="*60)
            print("[RenderEngine] Pipeline complete!")
            print(f"  Output: {result['output']}")
            print("="*60 + "\n")
            
        except Exception as e:
            error_msg = f"Render pipeline failed: {str(e)}"
            print(f"[RenderEngine] ERROR: {error_msg}")
            result['errors'].append(error_msg)
            import traceback
            traceback.print_exc()
        
        return result


def load_config_from_args() -> dict:
    """
    Load configuration from command line arguments.
    Arguments after '--' are passed to the script.
    
    Returns:
        dict: Configuration dictionary
    """
    # Find arguments after '--'
    try:
        idx = sys.argv.index('--')
        args = sys.argv[idx + 1:]
    except ValueError:
        args = []
    
    if not args:
        print("[RenderEngine] No config file provided, using defaults")
        return {}
    
    config_path = args[0]
    
    if not os.path.exists(config_path):
        print(f"[RenderEngine] WARNING: Config file not found: {config_path}")
        return {}
    
    print(f"[RenderEngine] Loading config from: {config_path}")
    
    with open(config_path, 'r') as f:
        return json.load(f)


def main():
    """
    Main entry point when script is run directly.
    """
    print("\n" + "#"*60)
    print("# 3D Fashion Model Render Engine")
    print("# Version 1.0.0")
    print("#"*60 + "\n")
    
    # Load configuration
    config = load_config_from_args()
    
    # Create and execute render engine
    engine = RenderEngine(config)
    result = engine.execute()
    
    # Write result to JSON for the calling process
    result_path = Path(config.get('output_path', './output')) / 'result.json'
    with open(result_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"[RenderEngine] Result written to: {result_path}")
    
    # Exit with appropriate code
    sys.exit(0 if result['success'] else 1)


# Execute when run as script
if __name__ == "__main__":
    main()
