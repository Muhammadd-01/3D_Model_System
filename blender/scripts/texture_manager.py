"""
Texture Manager - Dynamic Texture Swapping
==========================================
Handles loading and applying fabric textures to garment materials.

Requires materials to have an Image Texture node named 'fabric_texture'
connected to the Principled BSDF shader.
"""

import bpy
from pathlib import Path
from typing import Optional


class TextureManager:
    """
    Manages texture loading and application for garment materials.
    """
    
    def __init__(self, material_names: dict):
        """
        Initialize the texture manager.
        
        Args:
            material_names: Dictionary mapping garment types to material names
                          e.g., {'kameez': 'MAT_Kameez', ...}
        """
        self.material_names = material_names
        self.texture_node_name = 'fabric_texture'
    
    def get_material(self, garment: str) -> Optional[bpy.types.Material]:
        """
        Get the material for a specific garment.
        
        Args:
            garment: Garment type ('kameez', 'trouser', 'dupatta')
            
        Returns:
            Material if found, None otherwise
        """
        material_name = self.material_names.get(garment)
        
        if not material_name:
            print(f"[TextureManager] Unknown garment type: {garment}")
            return None
        
        material = bpy.data.materials.get(material_name)
        
        if not material:
            print(f"[TextureManager] Material not found: {material_name}")
            return None
        
        return material
    
    def get_texture_node(self, material: bpy.types.Material) -> Optional[bpy.types.ShaderNodeTexImage]:
        """
        Get the texture node from a material.
        
        Args:
            material: The material to search
            
        Returns:
            Image texture node if found, None otherwise
        """
        if not material.use_nodes:
            print(f"[TextureManager] Material {material.name} does not use nodes")
            return None
        
        nodes = material.node_tree.nodes
        texture_node = nodes.get(self.texture_node_name)
        
        if not texture_node:
            # Try to find any Image Texture node
            for node in nodes:
                if node.type == 'TEX_IMAGE':
                    print(f"[TextureManager] Using fallback texture node: {node.name}")
                    return node
            
            print(f"[TextureManager] No texture node found in {material.name}")
            return None
        
        return texture_node
    
    def load_image(self, image_path: str) -> Optional[bpy.types.Image]:
        """
        Load an image file into Blender.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Loaded image if successful, None otherwise
        """
        path = Path(image_path)
        
        if not path.exists():
            print(f"[TextureManager] Image file not found: {image_path}")
            return None
        
        # Check if image is already loaded
        for img in bpy.data.images:
            if img.filepath and Path(bpy.path.abspath(img.filepath)) == path:
                print(f"[TextureManager] Reusing cached image: {img.name}")
                img.reload()  # Ensure it's up to date
                return img
        
        # Load new image
        try:
            image = bpy.data.images.load(str(path))
            image.colorspace_settings.name = 'sRGB'  # Correct color space for fabrics
            print(f"[TextureManager] Loaded image: {image.name}")
            return image
        except Exception as e:
            print(f"[TextureManager] Failed to load image: {e}")
            return None
    
    def apply_texture(self, garment: str, texture_path: str) -> bool:
        """
        Apply a texture to a garment's material.
        
        Args:
            garment: Garment type ('kameez', 'trouser', 'dupatta')
            texture_path: Path to the texture image file
            
        Returns:
            bool: True if texture was applied successfully
        """
        print(f"[TextureManager] Applying texture to {garment}")
        
        # Get material
        material = self.get_material(garment)
        if not material:
            return False
        
        # Get texture node
        texture_node = self.get_texture_node(material)
        if not texture_node:
            return False
        
        # Load image
        image = self.load_image(texture_path)
        if not image:
            return False
        
        # Apply to node
        texture_node.image = image
        
        print(f"[TextureManager] Successfully applied {texture_path} to {garment}")
        return True
    
    def set_texture_mapping(self, garment: str, scale: tuple = (1, 1, 1), 
                           rotation: tuple = (0, 0, 0)) -> bool:
        """
        Adjust texture mapping for a garment.
        
        Args:
            garment: Garment type
            scale: Texture scale (X, Y, Z)
            rotation: Texture rotation in radians (X, Y, Z)
            
        Returns:
            bool: True if mapping was adjusted
        """
        material = self.get_material(garment)
        if not material:
            return False
        
        nodes = material.node_tree.nodes
        
        # Look for Mapping node
        mapping_node = nodes.get('texture_mapping')
        if not mapping_node:
            for node in nodes:
                if node.type == 'MAPPING':
                    mapping_node = node
                    break
        
        if mapping_node:
            mapping_node.inputs['Scale'].default_value = scale
            mapping_node.inputs['Rotation'].default_value = rotation
            print(f"[TextureManager] Updated mapping for {garment}: scale={scale}")
            return True
        
        print(f"[TextureManager] No mapping node found for {garment}")
        return False
    
    def get_current_texture(self, garment: str) -> Optional[str]:
        """
        Get the current texture path for a garment.
        
        Args:
            garment: Garment type
            
        Returns:
            str: Path to current texture, or None
        """
        material = self.get_material(garment)
        if not material:
            return None
        
        texture_node = self.get_texture_node(material)
        if not texture_node or not texture_node.image:
            return None
        
        return bpy.path.abspath(texture_node.image.filepath)
    
    def clear_texture(self, garment: str) -> bool:
        """
        Remove the texture from a garment (set to None).
        
        Args:
            garment: Garment type
            
        Returns:
            bool: True if texture was cleared
        """
        material = self.get_material(garment)
        if not material:
            return False
        
        texture_node = self.get_texture_node(material)
        if texture_node:
            texture_node.image = None
            print(f"[TextureManager] Cleared texture from {garment}")
            return True
        
        return False


# Convenience functions for direct use
def apply_texture(garment: str, texture_path: str, 
                  material_names: dict = None) -> bool:
    """
    Convenience function to apply a texture.
    
    Args:
        garment: Garment type
        texture_path: Path to texture file
        material_names: Optional material name mapping
        
    Returns:
        bool: True if successful
    """
    if material_names is None:
        material_names = {
            'kameez': 'MAT_Kameez',
            'trouser': 'MAT_Trouser',
            'dupatta': 'MAT_Dupatta'
        }
    
    manager = TextureManager(material_names)
    return manager.apply_texture(garment, texture_path)


def apply_all_textures(textures: dict, material_names: dict = None) -> dict:
    """
    Apply multiple textures at once.
    
    Args:
        textures: Dictionary of {garment: texture_path}
        material_names: Optional material name mapping
        
    Returns:
        dict: Results for each garment
    """
    if material_names is None:
        material_names = {
            'kameez': 'MAT_Kameez',
            'trouser': 'MAT_Trouser',
            'dupatta': 'MAT_Dupatta'
        }
    
    manager = TextureManager(material_names)
    results = {}
    
    for garment, texture_path in textures.items():
        results[garment] = manager.apply_texture(garment, texture_path)
    
    return results
