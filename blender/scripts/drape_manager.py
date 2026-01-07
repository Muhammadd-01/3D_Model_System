"""
Drape Manager - Dupatta Position Control
=========================================
Handles dupatta drape variations using shape keys.

The dupatta mesh should have pre-created shape keys for each
drape variation. This module activates/blends between them.
"""

import bpy
from typing import Optional, Dict, List


class DrapeManager:
    """
    Manages dupatta drape positioning using shape keys.
    """
    
    # Default dupatta object name (must match Blender file)
    DUPATTA_OBJECT_NAME = 'Dupatta'
    
    # Shape key name mappings
    DRAPE_SHAPE_KEYS = {
        'over_shoulder': 'drape_shoulder',
        'over_both_shoulders': 'drape_both',
        'wrapped': 'drape_wrapped',
        'flowing': 'drape_flowing',
        'over_head': 'drape_head',
        'draped_arm': 'drape_arm',
        'front_cascade': 'drape_cascade'
    }
    
    def __init__(self, dupatta_name: str = None):
        """
        Initialize the drape manager.
        
        Args:
            dupatta_name: Name of the dupatta object in Blender
        """
        self.dupatta_name = dupatta_name or self.DUPATTA_OBJECT_NAME
    
    def get_dupatta_object(self) -> Optional[bpy.types.Object]:
        """
        Get the dupatta mesh object from the scene.
        
        Returns:
            Dupatta object if found, None otherwise
        """
        dupatta = bpy.data.objects.get(self.dupatta_name)
        
        if not dupatta:
            # Try to find by partial name match
            for obj in bpy.data.objects:
                if 'dupatta' in obj.name.lower() and obj.type == 'MESH':
                    print(f"[DrapeManager] Using fallback dupatta: {obj.name}")
                    self.dupatta_name = obj.name
                    return obj
            
            print(f"[DrapeManager] Dupatta object not found: {self.dupatta_name}")
            return None
        
        return dupatta
    
    def get_shape_keys(self, obj: bpy.types.Object) -> Optional[bpy.types.Key]:
        """
        Get the shape key data from an object.
        
        Args:
            obj: The mesh object
            
        Returns:
            Shape key data or None
        """
        if not obj.data.shape_keys:
            print(f"[DrapeManager] No shape keys found on {obj.name}")
            return None
        
        return obj.data.shape_keys
    
    def reset_all_shape_keys(self, obj: bpy.types.Object) -> bool:
        """
        Reset all shape keys to zero.
        
        Args:
            obj: The mesh object
            
        Returns:
            bool: True if successful
        """
        shape_keys = self.get_shape_keys(obj)
        if not shape_keys:
            return False
        
        for key_block in shape_keys.key_blocks:
            if key_block.name != 'Basis':
                key_block.value = 0.0
        
        return True
    
    def apply_drape(self, drape_name: str, blend_factor: float = 1.0) -> bool:
        """
        Apply a drape variation by activating its shape key.
        
        Args:
            drape_name: Name of the drape preset
            blend_factor: How much to apply (0.0 to 1.0)
            
        Returns:
            bool: True if drape was applied successfully
        """
        print(f"[DrapeManager] Applying drape: {drape_name} (factor: {blend_factor})")
        
        # Get dupatta object
        dupatta = self.get_dupatta_object()
        if not dupatta:
            return False
        
        # Get shape keys
        shape_keys = self.get_shape_keys(dupatta)
        if not shape_keys:
            # Fallback: try object-based drape (separate meshes)
            return self._apply_object_drape(drape_name)
        
        # Get shape key name
        shape_key_name = self.DRAPE_SHAPE_KEYS.get(drape_name, drape_name)
        
        # Find the shape key
        key_block = shape_keys.key_blocks.get(shape_key_name)
        
        if not key_block:
            # Try direct name match
            key_block = shape_keys.key_blocks.get(drape_name)
        
        if not key_block:
            print(f"[DrapeManager] Shape key not found: {shape_key_name}")
            print(f"[DrapeManager] Available keys: {[k.name for k in shape_keys.key_blocks]}")
            return False
        
        # Reset other shape keys first
        self.reset_all_shape_keys(dupatta)
        
        # Apply the selected drape
        key_block.value = blend_factor
        
        # Update the scene
        bpy.context.view_layer.update()
        
        print(f"[DrapeManager] Successfully applied drape: {drape_name}")
        return True
    
    def _apply_object_drape(self, drape_name: str) -> bool:
        """
        Fallback: Apply drape using separate mesh objects.
        
        If shape keys aren't used, the system can have separate
        dupatta mesh objects for each drape variation.
        
        Args:
            drape_name: Name of the drape preset
            
        Returns:
            bool: True if successful
        """
        print(f"[DrapeManager] Trying object-based drape for: {drape_name}")
        
        # Hide all dupatta variations
        for obj in bpy.data.objects:
            if 'dupatta' in obj.name.lower() and obj.type == 'MESH':
                obj.hide_render = True
                obj.hide_viewport = True
        
        # Show the selected variation
        variation_names = [
            f"Dupatta_{drape_name}",
            f"dupatta_{drape_name}",
            f"Dupatta.{drape_name}",
            drape_name
        ]
        
        for name in variation_names:
            obj = bpy.data.objects.get(name)
            if obj:
                obj.hide_render = False
                obj.hide_viewport = False
                print(f"[DrapeManager] Activated dupatta object: {name}")
                return True
        
        # If no variation found, show the base dupatta
        dupatta = self.get_dupatta_object()
        if dupatta:
            dupatta.hide_render = False
            dupatta.hide_viewport = False
            print(f"[DrapeManager] Using base dupatta (variation not found)")
            return True
        
        return False
    
    def blend_drapes(self, drapes: Dict[str, float]) -> bool:
        """
        Blend multiple drapes together.
        
        Args:
            drapes: Dictionary of {drape_name: blend_factor}
            
        Returns:
            bool: True if successful
        """
        dupatta = self.get_dupatta_object()
        if not dupatta:
            return False
        
        shape_keys = self.get_shape_keys(dupatta)
        if not shape_keys:
            return False
        
        # Reset all first
        self.reset_all_shape_keys(dupatta)
        
        # Apply each drape
        for drape_name, factor in drapes.items():
            shape_key_name = self.DRAPE_SHAPE_KEYS.get(drape_name, drape_name)
            key_block = shape_keys.key_blocks.get(shape_key_name)
            
            if key_block:
                key_block.value = factor
                print(f"[DrapeManager] Applied {drape_name}: {factor}")
            else:
                print(f"[DrapeManager] Shape key not found: {shape_key_name}")
        
        bpy.context.view_layer.update()
        return True
    
    def get_current_drape(self) -> Dict[str, float]:
        """
        Get the current drape shape key values.
        
        Returns:
            dict: Current drape values
        """
        dupatta = self.get_dupatta_object()
        if not dupatta:
            return {}
        
        shape_keys = self.get_shape_keys(dupatta)
        if not shape_keys:
            return {}
        
        result = {}
        for key_block in shape_keys.key_blocks:
            if key_block.name != 'Basis' and key_block.value > 0.001:
                result[key_block.name] = key_block.value
        
        return result
    
    def list_available_drapes(self) -> List[str]:
        """
        List all available drape presets.
        
        Returns:
            list: Available drape names
        """
        drapes = list(self.DRAPE_SHAPE_KEYS.keys())
        
        # Also check actual shape keys if available
        dupatta = self.get_dupatta_object()
        if dupatta:
            shape_keys = self.get_shape_keys(dupatta)
            if shape_keys:
                for key_block in shape_keys.key_blocks:
                    if key_block.name != 'Basis' and key_block.name not in drapes:
                        drapes.append(key_block.name)
        
        return drapes
    
    def adjust_dupatta_position(self, location_offset: tuple = (0, 0, 0),
                                 rotation_offset: tuple = (0, 0, 0)) -> bool:
        """
        Fine-tune dupatta position with location/rotation offsets.
        
        Args:
            location_offset: (X, Y, Z) location adjustment
            rotation_offset: (X, Y, Z) rotation adjustment in degrees
            
        Returns:
            bool: True if successful
        """
        import math
        
        dupatta = self.get_dupatta_object()
        if not dupatta:
            return False
        
        try:
            # Apply location offset
            dupatta.location.x += location_offset[0]
            dupatta.location.y += location_offset[1]
            dupatta.location.z += location_offset[2]
            
            # Apply rotation offset (convert to radians)
            dupatta.rotation_euler.x += math.radians(rotation_offset[0])
            dupatta.rotation_euler.y += math.radians(rotation_offset[1])
            dupatta.rotation_euler.z += math.radians(rotation_offset[2])
            
            bpy.context.view_layer.update()
            
            print(f"[DrapeManager] Adjusted position: loc={location_offset}, rot={rotation_offset}")
            return True
            
        except Exception as e:
            print(f"[DrapeManager] Error adjusting position: {e}")
            return False


# Convenience function
def apply_drape(drape_name: str, blend_factor: float = 1.0,
                dupatta_name: str = None) -> bool:
    """
    Convenience function to apply a drape.
    
    Args:
        drape_name: Name of the drape preset
        blend_factor: How much to apply (0.0 to 1.0)
        dupatta_name: Optional dupatta object name
        
    Returns:
        bool: True if successful
    """
    manager = DrapeManager(dupatta_name)
    return manager.apply_drape(drape_name, blend_factor)
