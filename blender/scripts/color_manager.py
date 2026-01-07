"""
Color Manager - Color Overlay and Tint Control
===============================================
Handles color overlay/tint application to garment materials.

Requires materials to have a Mix RGB node named 'color_overlay'
that multiplies the fabric texture with a color input.
"""

import bpy
from typing import Optional, Tuple


class ColorManager:
    """
    Manages color overlay and tint application for garment materials.
    """
    
    def __init__(self, material_names: dict):
        """
        Initialize the color manager.
        
        Args:
            material_names: Dictionary mapping garment types to material names
        """
        self.material_names = material_names
        self.color_node_name = 'color_overlay'
    
    def hex_to_rgb(self, hex_color: str) -> Tuple[float, float, float, float]:
        """
        Convert hex color to RGBA tuple (0-1 range).
        
        Args:
            hex_color: Hex color string (e.g., '#FF5733' or 'FF5733')
            
        Returns:
            tuple: (R, G, B, A) with values 0-1
        """
        # Remove '#' if present
        hex_color = hex_color.lstrip('#')
        
        # Parse hex values
        try:
            r = int(hex_color[0:2], 16) / 255.0
            g = int(hex_color[2:4], 16) / 255.0
            b = int(hex_color[4:6], 16) / 255.0
            a = 1.0
            
            # Handle alpha if present
            if len(hex_color) == 8:
                a = int(hex_color[6:8], 16) / 255.0
            
            return (r, g, b, a)
        except (ValueError, IndexError) as e:
            print(f"[ColorManager] Invalid hex color: {hex_color}, error: {e}")
            return (1.0, 1.0, 1.0, 1.0)  # Return white as fallback
    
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
            print(f"[ColorManager] Unknown garment type: {garment}")
            return None
        
        material = bpy.data.materials.get(material_name)
        
        if not material:
            print(f"[ColorManager] Material not found: {material_name}")
            return None
        
        return material
    
    def get_color_node(self, material: bpy.types.Material) -> Optional[bpy.types.ShaderNode]:
        """
        Get the color overlay node from a material.
        
        Args:
            material: The material to search
            
        Returns:
            Mix RGB node if found, None otherwise
        """
        if not material.use_nodes:
            print(f"[ColorManager] Material {material.name} does not use nodes")
            return None
        
        nodes = material.node_tree.nodes
        color_node = nodes.get(self.color_node_name)
        
        if not color_node:
            # Try to find any Mix RGB node
            for node in nodes:
                if node.type == 'MIX_RGB' or node.type == 'MIX':
                    print(f"[ColorManager] Using fallback color node: {node.name}")
                    return node
            
            print(f"[ColorManager] No color overlay node found in {material.name}")
            return None
        
        return color_node
    
    def apply_color(self, garment: str, color: str) -> bool:
        """
        Apply a color overlay to a garment's material.
        
        Args:
            garment: Garment type ('kameez', 'trouser', 'dupatta')
            color: Hex color string (e.g., '#FF5733')
            
        Returns:
            bool: True if color was applied successfully
        """
        print(f"[ColorManager] Applying color {color} to {garment}")
        
        # Get material
        material = self.get_material(garment)
        if not material:
            return False
        
        # Get color node
        color_node = self.get_color_node(material)
        if not color_node:
            # Fallback: try to set base color directly on Principled BSDF
            return self._apply_to_principled_bsdf(material, color)
        
        # Convert color
        rgba = self.hex_to_rgb(color)
        
        # Apply to Mix RGB node
        # In Blender 4.0+, MixRGB nodes use different input structure
        try:
            if hasattr(color_node, 'inputs'):
                # Try Color2 input (for Mix RGB)
                if 'Color2' in color_node.inputs:
                    color_node.inputs['Color2'].default_value = rgba
                elif 'B' in color_node.inputs:
                    color_node.inputs['B'].default_value = rgba
                elif len(color_node.inputs) > 2:
                    # Fallback to third input
                    color_node.inputs[2].default_value = rgba
            
            print(f"[ColorManager] Successfully applied {color} to {garment}")
            return True
            
        except Exception as e:
            print(f"[ColorManager] Error applying color: {e}")
            return self._apply_to_principled_bsdf(material, color)
    
    def _apply_to_principled_bsdf(self, material: bpy.types.Material, 
                                   color: str) -> bool:
        """
        Fallback: Apply color directly to Principled BSDF base color.
        
        Args:
            material: The material to modify
            color: Hex color string
            
        Returns:
            bool: True if successful
        """
        try:
            nodes = material.node_tree.nodes
            
            for node in nodes:
                if node.type == 'BSDF_PRINCIPLED':
                    rgba = self.hex_to_rgb(color)
                    node.inputs['Base Color'].default_value = rgba
                    print(f"[ColorManager] Applied color to Principled BSDF")
                    return True
            
            print(f"[ColorManager] No Principled BSDF found")
            return False
            
        except Exception as e:
            print(f"[ColorManager] Fallback failed: {e}")
            return False
    
    def set_overlay_strength(self, garment: str, strength: float) -> bool:
        """
        Set the color overlay strength (mix factor).
        
        Args:
            garment: Garment type
            strength: Mix factor (0.0 = no overlay, 1.0 = full overlay)
            
        Returns:
            bool: True if successful
        """
        material = self.get_material(garment)
        if not material:
            return False
        
        color_node = self.get_color_node(material)
        if not color_node:
            return False
        
        try:
            if 'Fac' in color_node.inputs:
                color_node.inputs['Fac'].default_value = strength
            elif 'Factor' in color_node.inputs:
                color_node.inputs['Factor'].default_value = strength
            else:
                color_node.inputs[0].default_value = strength
            
            print(f"[ColorManager] Set overlay strength to {strength} for {garment}")
            return True
            
        except Exception as e:
            print(f"[ColorManager] Error setting strength: {e}")
            return False
    
    def get_current_color(self, garment: str) -> Optional[str]:
        """
        Get the current color for a garment as hex string.
        
        Args:
            garment: Garment type
            
        Returns:
            str: Hex color string or None
        """
        material = self.get_material(garment)
        if not material:
            return None
        
        color_node = self.get_color_node(material)
        if not color_node:
            return None
        
        try:
            if 'Color2' in color_node.inputs:
                rgba = color_node.inputs['Color2'].default_value
            elif 'B' in color_node.inputs:
                rgba = color_node.inputs['B'].default_value
            else:
                rgba = color_node.inputs[2].default_value
            
            # Convert to hex
            r = int(rgba[0] * 255)
            g = int(rgba[1] * 255)
            b = int(rgba[2] * 255)
            
            return f"#{r:02X}{g:02X}{b:02X}"
            
        except Exception:
            return None
    
    def apply_hsv_adjustment(self, garment: str, hue: float = 0.5, 
                             saturation: float = 1.0, 
                             value: float = 1.0) -> bool:
        """
        Apply HSV adjustment to a garment (requires Hue Saturation Value node).
        
        Args:
            garment: Garment type
            hue: Hue shift (0-1, 0.5 = no change)
            saturation: Saturation multiplier (1.0 = no change)
            value: Value/brightness multiplier (1.0 = no change)
            
        Returns:
            bool: True if successful
        """
        material = self.get_material(garment)
        if not material:
            return False
        
        nodes = material.node_tree.nodes
        
        # Find HSV node
        hsv_node = None
        for node in nodes:
            if node.type == 'HUE_SAT':
                hsv_node = node
                break
        
        if not hsv_node:
            print(f"[ColorManager] No HSV node found for {garment}")
            return False
        
        try:
            hsv_node.inputs['Hue'].default_value = hue
            hsv_node.inputs['Saturation'].default_value = saturation
            hsv_node.inputs['Value'].default_value = value
            
            print(f"[ColorManager] Applied HSV adjustment to {garment}")
            return True
            
        except Exception as e:
            print(f"[ColorManager] Error applying HSV: {e}")
            return False


# Convenience functions
def apply_color(garment: str, color: str, material_names: dict = None) -> bool:
    """
    Convenience function to apply a color.
    
    Args:
        garment: Garment type
        color: Hex color string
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
    
    manager = ColorManager(material_names)
    return manager.apply_color(garment, color)


def apply_all_colors(colors: dict, material_names: dict = None) -> dict:
    """
    Apply multiple colors at once.
    
    Args:
        colors: Dictionary of {garment: hex_color}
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
    
    manager = ColorManager(material_names)
    results = {}
    
    for garment, color in colors.items():
        results[garment] = manager.apply_color(garment, color)
    
    return results
