"""
Create Body Variations
=======================
Creates 3 separate .blend files with different mannequin body types:
- base_model_slim.blend
- base_model_regular.blend  
- base_model_curvy.blend

The script applies proportional edits to the body mesh while keeping 
clothing aligned. This is a template-based approach, not physical simulation.

Run AFTER having a complete base.blend with:
- Mannequin body mesh named "Body"
- Armature named "Armature"
- Kameez, Trouser, Dupatta objects
"""

import bpy
import os
from mathutils import Vector

# =============================================================================
# Configuration
# =============================================================================

OUTPUT_DIR = bpy.path.abspath("//")  # Same directory as current .blend
if not OUTPUT_DIR or OUTPUT_DIR == "":
    OUTPUT_DIR = "C:/3D_Model_System/blender/assets/models/"

BODY_VARIATIONS = {
    'slim': {
        'description': 'Slim body type',
        'transforms': {
            # Scaling factors for different body regions
            'torso_scale': Vector((0.92, 0.90, 1.0)),
            'hips_scale': Vector((0.90, 0.88, 1.0)),
            'arms_scale': Vector((0.95, 0.95, 1.0)),
            'legs_scale': Vector((0.93, 0.93, 1.0)),
        },
        'vertex_groups': {
            # Vertex group name: scale factor
            'Torso': 0.92,
            'Hips': 0.90,
            'UpperArm': 0.95,
            'Thigh': 0.93,
        }
    },
    'regular': {
        'description': 'Average body type',
        'transforms': {
            'torso_scale': Vector((1.0, 1.0, 1.0)),
            'hips_scale': Vector((1.0, 1.0, 1.0)),
            'arms_scale': Vector((1.0, 1.0, 1.0)),
            'legs_scale': Vector((1.0, 1.0, 1.0)),
        },
        'vertex_groups': {
            'Torso': 1.0,
            'Hips': 1.0,
            'UpperArm': 1.0,
            'Thigh': 1.0,
        }
    },
    'curvy': {
        'description': 'Curvy body type',
        'transforms': {
            'torso_scale': Vector((1.05, 1.08, 1.0)),
            'hips_scale': Vector((1.12, 1.15, 1.0)),
            'arms_scale': Vector((1.05, 1.05, 1.0)),
            'legs_scale': Vector((1.08, 1.08, 1.0)),
        },
        'vertex_groups': {
            'Torso': 1.05,
            'Hips': 1.12,
            'UpperArm': 1.05,
            'Thigh': 1.08,
        }
    }
}


# =============================================================================
# Functions
# =============================================================================

def get_body_mesh():
    """Find the body mesh in the scene."""
    # Try common names
    for name in ['Body', 'body', 'Mannequin', 'Female', 'Mesh']:
        obj = bpy.data.objects.get(name)
        if obj and obj.type == 'MESH':
            return obj
    
    # Fallback: find first mesh that might be a body
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and 'body' in obj.name.lower():
            return obj
    
    raise ValueError("Could not find body mesh. Name it 'Body' and try again.")


def apply_body_variation_simple(body_obj, variation_name):
    """
    Apply body variation using simple scaling approach.
    
    For more accurate results, create proper vertex groups in the mesh.
    """
    variation = BODY_VARIATIONS.get(variation_name)
    if not variation:
        raise ValueError(f"Unknown variation: {variation_name}")
    
    print(f"Applying variation: {variation_name} - {variation['description']}")
    
    # Ensure object mode
    if bpy.context.object:
        bpy.ops.object.mode_set(mode='OBJECT')
    
    # Simple approach: scale entire body mesh slightly
    if variation_name == 'slim':
        body_obj.scale = Vector((0.95, 0.92, 1.0))
    elif variation_name == 'curvy':
        body_obj.scale = Vector((1.05, 1.08, 1.0))
    else:
        body_obj.scale = Vector((1.0, 1.0, 1.0))
    
    # Apply scale
    bpy.context.view_layer.objects.active = body_obj
    body_obj.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    
    print(f"Applied simple scaling for {variation_name}")


def scale_clothing_to_match(variation_name):
    """Scale clothing objects to match body variation."""
    
    variation = BODY_VARIATIONS.get(variation_name)
    
    clothing = ['Kameez', 'Trouser', 'Dupatta']
    
    for cloth_name in clothing:
        obj = bpy.data.objects.get(cloth_name)
        if not obj:
            print(f"Warning: {cloth_name} not found, skipping")
            continue
        
        # Apply same scale factor as body
        if variation_name == 'slim':
            scale_factor = 0.95
        elif variation_name == 'curvy':
            scale_factor = 1.07
        else:
            scale_factor = 1.0
        
        # Scale X and Y, keep Z (height)
        obj.scale.x *= scale_factor
        obj.scale.y *= scale_factor * 1.02  # Slightly more depth
        
        # Apply
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.transform_apply(scale=True)
        obj.select_set(False)
        
        print(f"Scaled {cloth_name} for {variation_name}")


def save_variation(variation_name):
    """Save current scene as variation file."""
    
    output_path = os.path.join(OUTPUT_DIR, f"base_model_{variation_name}.blend")
    
    # Ensure directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print(f"Saved: {output_path}")


def reset_scene():
    """Reset scene to original state (reload file)."""
    bpy.ops.wm.revert_mainfile()


def create_all_variations():
    """Create all body variation files."""
    
    print("\n" + "="*60)
    print("Creating Body Variations")
    print("="*60 + "\n")
    
    # Check we have required objects
    try:
        body = get_body_mesh()
        print(f"Found body mesh: {body.name}")
    except ValueError as e:
        print(f"Error: {e}")
        print("Please ensure you have a body mesh named 'Body' in the scene.")
        return
    
    # Save current file first
    if bpy.data.filepath:
        bpy.ops.wm.save_mainfile()
        original_file = bpy.data.filepath
    else:
        print("Please save your .blend file first!")
        return
    
    # Create each variation
    for variation_name in BODY_VARIATIONS.keys():
        print(f"\n--- Creating {variation_name} variation ---")
        
        # Reload original file
        bpy.ops.wm.open_mainfile(filepath=original_file)
        
        # Get body again (references invalid after reload)
        body = get_body_mesh()
        
        # Apply variation
        apply_body_variation_simple(body, variation_name)
        
        # Scale clothing
        scale_clothing_to_match(variation_name)
        
        # Save
        save_variation(variation_name)
    
    # Reload original
    bpy.ops.wm.open_mainfile(filepath=original_file)
    
    print("\n" + "="*60)
    print("All Variations Created!")
    print("="*60)
    print("\nCreated files:")
    for name in BODY_VARIATIONS.keys():
        print(f"  - base_model_{name}.blend")


# Alternative: Interactive function to apply single variation
def apply_variation(variation_name):
    """
    Apply a single body variation to current scene.
    Use this when you want to manually save.
    
    Usage in Blender Python console:
        import create_body_variations as cbv
        cbv.apply_variation('slim')
    """
    try:
        body = get_body_mesh()
        apply_body_variation_simple(body, variation_name)
        scale_clothing_to_match(variation_name)
        print(f"\nApplied '{variation_name}' variation.")
        print("Remember to save your file!")
    except Exception as e:
        print(f"Error: {e}")


# Run if executed as script
if __name__ == "__main__":
    create_all_variations()
