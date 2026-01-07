"""
Pose Manager - Armature Pose Control
=====================================
Handles applying pose presets to the mannequin armature.

Poses are defined as JSON files containing bone rotations,
or can be applied from a pose library in the .blend file.
"""

import bpy
import json
import math
from pathlib import Path
from typing import Optional, Dict, Any


class PoseManager:
    """
    Manages pose application for the mannequin armature.
    """
    
    # Default armature name (must match Blender file)
    ARMATURE_NAME = 'Armature'
    
    # Built-in pose presets (bone rotations in degrees)
    BUILT_IN_POSES = {
        'standing_relaxed': {
            'description': 'Natural standing pose with arms at sides',
            'bones': {
                'spine': {'rotation': (0, 0, 0)},
                'spine.001': {'rotation': (0, 0, 0)},
                'upper_arm.L': {'rotation': (0, 0, 5)},
                'upper_arm.R': {'rotation': (0, 0, -5)},
                'forearm.L': {'rotation': (0, 0, 0)},
                'forearm.R': {'rotation': (0, 0, 0)},
            }
        },
        'standing_hands_front': {
            'description': 'Hands clasped in front of body',
            'bones': {
                'spine': {'rotation': (0, 0, 0)},
                'upper_arm.L': {'rotation': (20, 0, 30)},
                'upper_arm.R': {'rotation': (20, 0, -30)},
                'forearm.L': {'rotation': (0, 0, 45)},
                'forearm.R': {'rotation': (0, 0, -45)},
            }
        },
        'standing_arms_wide': {
            'description': 'Arms slightly away from body',
            'bones': {
                'spine': {'rotation': (0, 0, 0)},
                'upper_arm.L': {'rotation': (0, 0, 25)},
                'upper_arm.R': {'rotation': (0, 0, -25)},
                'forearm.L': {'rotation': (0, 0, 10)},
                'forearm.R': {'rotation': (0, 0, -10)},
            }
        },
        'slight_turn_left': {
            'description': 'Body rotated 15 degrees to the left',
            'bones': {
                'spine': {'rotation': (0, 0, 15)},
                'spine.001': {'rotation': (0, 0, 5)},
                'head': {'rotation': (0, 0, -10)},  # Head looks forward
            }
        },
        'slight_turn_right': {
            'description': 'Body rotated 15 degrees to the right',
            'bones': {
                'spine': {'rotation': (0, 0, -15)},
                'spine.001': {'rotation': (0, 0, -5)},
                'head': {'rotation': (0, 0, 10)},
            }
        },
        'hands_on_hips': {
            'description': 'Confident pose with hands on hips',
            'bones': {
                'spine': {'rotation': (0, 0, 0)},
                'upper_arm.L': {'rotation': (0, -45, 60)},
                'upper_arm.R': {'rotation': (0, 45, -60)},
                'forearm.L': {'rotation': (0, 0, 90)},
                'forearm.R': {'rotation': (0, 0, -90)},
            }
        },
        'elegant_stance': {
            'description': 'Elegant pose with slight body curve',
            'bones': {
                'spine': {'rotation': (3, 0, 5)},
                'spine.001': {'rotation': (2, 0, 3)},
                'upper_arm.L': {'rotation': (0, 0, 15)},
                'upper_arm.R': {'rotation': (0, 0, -10)},
                'thigh.L': {'rotation': (0, 0, 2)},
                'thigh.R': {'rotation': (0, 0, -5)},
            }
        },
        'arms_crossed': {
            'description': 'Arms crossed in front',
            'bones': {
                'upper_arm.L': {'rotation': (45, 0, 45)},
                'upper_arm.R': {'rotation': (45, 0, -45)},
                'forearm.L': {'rotation': (0, 0, 90)},
                'forearm.R': {'rotation': (0, 0, -90)},
            }
        }
    }
    
    def __init__(self, armature_name: str = None, presets_dir: str = None):
        """
        Initialize the pose manager.
        
        Args:
            armature_name: Name of the armature object in Blender
            presets_dir: Directory containing custom pose presets
        """
        self.armature_name = armature_name or self.ARMATURE_NAME
        self.presets_dir = Path(presets_dir) if presets_dir else None
    
    def get_armature(self) -> Optional[bpy.types.Object]:
        """
        Get the armature object from the scene.
        
        Returns:
            Armature object if found, None otherwise
        """
        armature = bpy.data.objects.get(self.armature_name)
        
        if not armature:
            # Try to find any armature
            for obj in bpy.data.objects:
                if obj.type == 'ARMATURE':
                    print(f"[PoseManager] Using fallback armature: {obj.name}")
                    self.armature_name = obj.name
                    return obj
            
            print(f"[PoseManager] Armature not found: {self.armature_name}")
            return None
        
        return armature
    
    def degrees_to_radians(self, degrees: tuple) -> tuple:
        """
        Convert rotation from degrees to radians.
        
        Args:
            degrees: Rotation tuple in degrees (X, Y, Z)
            
        Returns:
            tuple: Rotation in radians
        """
        return tuple(math.radians(d) for d in degrees)
    
    def load_pose_from_file(self, pose_path: str) -> Optional[dict]:
        """
        Load a pose preset from a JSON file.
        
        Args:
            pose_path: Path to the pose JSON file
            
        Returns:
            dict: Pose data or None
        """
        path = Path(pose_path)
        
        if not path.exists():
            print(f"[PoseManager] Pose file not found: {pose_path}")
            return None
        
        try:
            with open(path, 'r') as f:
                pose_data = json.load(f)
            print(f"[PoseManager] Loaded pose from: {pose_path}")
            return pose_data
        except Exception as e:
            print(f"[PoseManager] Error loading pose file: {e}")
            return None
    
    def get_pose_data(self, pose_name: str) -> Optional[dict]:
        """
        Get pose data from built-in presets or file.
        
        Args:
            pose_name: Name of the pose or path to pose file
            
        Returns:
            dict: Pose data or None
        """
        # Check built-in poses first
        if pose_name in self.BUILT_IN_POSES:
            return self.BUILT_IN_POSES[pose_name]
        
        # Check if it's a file path
        if Path(pose_name).exists():
            return self.load_pose_from_file(pose_name)
        
        # Check presets directory
        if self.presets_dir:
            pose_file = self.presets_dir / f"{pose_name}.json"
            if pose_file.exists():
                return self.load_pose_from_file(str(pose_file))
        
        print(f"[PoseManager] Pose not found: {pose_name}")
        return None
    
    def apply_pose(self, pose_name: str) -> bool:
        """
        Apply a pose to the armature.
        
        Args:
            pose_name: Name of the pose preset
            
        Returns:
            bool: True if pose was applied successfully
        """
        print(f"[PoseManager] Applying pose: {pose_name}")
        
        # Get armature
        armature = self.get_armature()
        if not armature:
            return False
        
        # Get pose data
        pose_data = self.get_pose_data(pose_name)
        if not pose_data:
            return False
        
        # Ensure we're in pose mode
        bpy.context.view_layer.objects.active = armature
        
        # Store current mode
        original_mode = bpy.context.object.mode if bpy.context.object else 'OBJECT'
        
        try:
            bpy.ops.object.mode_set(mode='POSE')
            
            bones_data = pose_data.get('bones', pose_data)
            
            for bone_name, bone_data in bones_data.items():
                bone = armature.pose.bones.get(bone_name)
                
                if not bone:
                    print(f"[PoseManager] Bone not found: {bone_name}")
                    continue
                
                # Apply rotation
                if 'rotation' in bone_data:
                    rotation_degrees = bone_data['rotation']
                    rotation_radians = self.degrees_to_radians(rotation_degrees)
                    bone.rotation_mode = 'XYZ'
                    bone.rotation_euler = rotation_radians
                
                # Apply location (if present)
                if 'location' in bone_data:
                    bone.location = bone_data['location']
                
                # Apply scale (if present)
                if 'scale' in bone_data:
                    bone.scale = bone_data['scale']
            
            # Update the scene
            bpy.context.view_layer.update()
            
            print(f"[PoseManager] Successfully applied pose: {pose_name}")
            return True
            
        except Exception as e:
            print(f"[PoseManager] Error applying pose: {e}")
            return False
            
        finally:
            # Restore original mode
            try:
                bpy.ops.object.mode_set(mode=original_mode)
            except:
                pass
    
    def reset_pose(self) -> bool:
        """
        Reset all bones to their rest position.
        
        Returns:
            bool: True if reset was successful
        """
        armature = self.get_armature()
        if not armature:
            return False
        
        bpy.context.view_layer.objects.active = armature
        
        try:
            bpy.ops.object.mode_set(mode='POSE')
            bpy.ops.pose.select_all(action='SELECT')
            bpy.ops.pose.transforms_clear()
            bpy.ops.object.mode_set(mode='OBJECT')
            
            print("[PoseManager] Pose reset to rest position")
            return True
            
        except Exception as e:
            print(f"[PoseManager] Error resetting pose: {e}")
            return False
    
    def get_current_pose(self) -> Dict[str, Any]:
        """
        Get the current pose as a dictionary.
        
        Returns:
            dict: Current pose data
        """
        armature = self.get_armature()
        if not armature:
            return {}
        
        pose_data = {'bones': {}}
        
        for bone in armature.pose.bones:
            rotation_degrees = tuple(math.degrees(r) for r in bone.rotation_euler)
            
            # Only include bones with non-zero rotation
            if any(abs(r) > 0.001 for r in rotation_degrees):
                pose_data['bones'][bone.name] = {
                    'rotation': rotation_degrees
                }
        
        return pose_data
    
    def save_current_pose(self, output_path: str, pose_name: str = None, 
                          description: str = None) -> bool:
        """
        Save the current pose to a JSON file.
        
        Args:
            output_path: Path to save the pose file
            pose_name: Optional name for the pose
            description: Optional description
            
        Returns:
            bool: True if saved successfully
        """
        pose_data = self.get_current_pose()
        
        if pose_name:
            pose_data['name'] = pose_name
        if description:
            pose_data['description'] = description
        
        try:
            with open(output_path, 'w') as f:
                json.dump(pose_data, f, indent=2)
            print(f"[PoseManager] Saved pose to: {output_path}")
            return True
        except Exception as e:
            print(f"[PoseManager] Error saving pose: {e}")
            return False
    
    def list_available_poses(self) -> list:
        """
        List all available pose presets.
        
        Returns:
            list: List of pose names
        """
        poses = list(self.BUILT_IN_POSES.keys())
        
        if self.presets_dir and self.presets_dir.exists():
            for pose_file in self.presets_dir.glob('*.json'):
                poses.append(pose_file.stem)
        
        return poses


# Convenience function
def apply_pose(pose_name: str, armature_name: str = None) -> bool:
    """
    Convenience function to apply a pose.
    
    Args:
        pose_name: Name of the pose preset
        armature_name: Optional armature name
        
    Returns:
        bool: True if successful
    """
    manager = PoseManager(armature_name)
    return manager.apply_pose(pose_name)
