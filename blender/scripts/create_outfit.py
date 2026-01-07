"""
Auto-Generate Pakistani Outfit - Kameez, Trouser, Dupatta
============================================================
This script automatically creates basic geometry for a Pakistani 3-piece outfit.
Run in Blender: Text Editor → Open → Run Script (Alt+P)

Creates:
- Kameez (long shirt) with proper proportions
- Straight trousers
- Dupatta (shawl/scarf) as a plane mesh

All pieces are:
- Properly scaled (real-world meters)
- UV unwrapped
- Assigned materials (MAT_Kameez, MAT_Trouser, MAT_Dupatta)
- Separate objects ready for texturing

Usage:
    1. Have a mannequin armature named "Armature" in the scene
    2. Run this script
    3. Adjust fit manually if needed
"""

import bpy
import bmesh
import math
from mathutils import Vector

# =============================================================================
# Configuration
# =============================================================================

CONFIG = {
    # Mannequin reference (adjust based on your model)
    'body_center': Vector((0, 0, 0)),
    'armature_name': 'Armature',
    
    # Kameez dimensions (meters)
    'kameez': {
        'shoulder_width': 0.42,
        'chest_width': 0.38,
        'waist_width': 0.32,
        'hip_width': 0.40,
        'length': 0.90,  # Total length from shoulder
        'neck_radius': 0.08,
        'sleeve_length': 0.55,
        'sleeve_width': 0.14,
        'offset_from_body': 0.015,  # Gap from body surface
    },
    
    # Trouser dimensions
    'trouser': {
        'waist_width': 0.34,
        'hip_width': 0.40,
        'thigh_width': 0.22,
        'knee_width': 0.16,
        'ankle_width': 0.12,
        'length': 0.98,
        'waist_height': 1.00,  # Height from ground
        'offset_from_body': 0.012,
    },
    
    # Dupatta dimensions
    'dupatta': {
        'length': 2.20,
        'width': 0.70,
        'subdivisions': 20,
    }
}


# =============================================================================
# Utility Functions
# =============================================================================

def create_material(name, base_color=(0.8, 0.8, 0.8, 1.0)):
    """Create a material with Principled BSDF and proper node setup."""
    
    # Check if material exists
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    
    # Create new material
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    # Clear default nodes
    nodes.clear()
    
    # Create nodes
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (100, 0)
    principled.inputs['Roughness'].default_value = 0.8  # Fabric-like
    
    # Color overlay node (for tinting)
    mix_rgb = nodes.new('ShaderNodeMixRGB')
    mix_rgb.name = 'color_overlay'
    mix_rgb.location = (-100, 0)
    mix_rgb.blend_type = 'MULTIPLY'
    mix_rgb.inputs['Fac'].default_value = 0.5
    mix_rgb.inputs['Color2'].default_value = (1, 1, 1, 1)
    
    # Image texture node (for fabric patterns)
    tex_image = nodes.new('ShaderNodeTexImage')
    tex_image.name = 'fabric_texture'
    tex_image.location = (-400, 0)
    
    # UV Map node
    uv_map = nodes.new('ShaderNodeUVMap')
    uv_map.location = (-600, 0)
    
    # Connect nodes
    links.new(uv_map.outputs['UV'], tex_image.inputs['Vector'])
    links.new(tex_image.outputs['Color'], mix_rgb.inputs['Color1'])
    links.new(mix_rgb.outputs['Color'], principled.inputs['Base Color'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    
    return mat


def uv_unwrap_object(obj):
    """Smart UV project an object."""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=66, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')


def parent_to_armature(obj, armature_name):
    """Parent object to armature with automatic weights."""
    armature = bpy.data.objects.get(armature_name)
    if not armature:
        print(f"Warning: Armature '{armature_name}' not found. Skipping parenting.")
        return False
    
    # Select object and armature
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature
    
    # Parent with automatic weights
    try:
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        print(f"Parented {obj.name} to {armature_name}")
        return True
    except Exception as e:
        print(f"Warning: Could not auto-weight {obj.name}: {e}")
        # Fallback: simple parent
        obj.parent = armature
        return False


# =============================================================================
# Kameez Generation
# =============================================================================

def create_kameez():
    """Create a basic kameez (long shirt) mesh."""
    
    cfg = CONFIG['kameez']
    
    # Create new mesh
    mesh = bpy.data.meshes.new('Kameez_Mesh')
    obj = bpy.data.objects.new('Kameez', mesh)
    
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    
    bm = bmesh.new()
    
    # Define cross-sections at different heights
    # Heights from bottom of kameez
    sections = [
        (0.00, cfg['hip_width'], 0.22),      # Bottom hem
        (0.20, cfg['hip_width'], 0.22),      # Hip level
        (0.45, cfg['waist_width'], 0.18),    # Waist
        (0.70, cfg['chest_width'], 0.20),    # Chest
        (0.85, cfg['shoulder_width'], 0.18), # Shoulder
    ]
    
    offset = cfg['offset_from_body']
    base_height = 0.75  # Height above ground where kameez starts
    
    # Create body section
    prev_verts = None
    for i, (rel_height, width, depth) in enumerate(sections):
        height = base_height + cfg['length'] - rel_height * cfg['length']
        
        # Create rectangular cross-section
        hw = width / 2 + offset
        hd = depth / 2 + offset
        
        verts = [
            bm.verts.new((-hw, -hd, height)),
            bm.verts.new((hw, -hd, height)),
            bm.verts.new((hw, hd, height)),
            bm.verts.new((-hw, hd, height)),
        ]
        
        # Connect to previous section
        if prev_verts:
            for j in range(4):
                j_next = (j + 1) % 4
                bm.faces.new([prev_verts[j], prev_verts[j_next], verts[j_next], verts[j]])
        
        prev_verts = verts
    
    # Add top face (shoulders)
    if prev_verts:
        bm.faces.new(prev_verts)
    
    # Add bottom hem face
    # (Would need first section verts stored)
    
    # Create simple sleeves
    sleeve_cfg = {
        'length': cfg['sleeve_length'],
        'width': cfg['sleeve_width'],
    }
    
    # Left sleeve
    for side in [-1, 1]:  # Left and right
        sleeve_start = Vector((side * (cfg['shoulder_width']/2 + 0.02), 0, base_height + cfg['length'] - 0.10))
        sleeve_end = sleeve_start + Vector((side * sleeve_cfg['length'], 0, -0.15))
        
        hw = sleeve_cfg['width'] / 2
        
        # Sleeve opening
        v1 = bm.verts.new((sleeve_start.x, -hw, sleeve_start.z))
        v2 = bm.verts.new((sleeve_start.x, hw, sleeve_start.z))
        v3 = bm.verts.new((sleeve_end.x, hw, sleeve_end.z))
        v4 = bm.verts.new((sleeve_end.x, -hw, sleeve_end.z))
        
        bm.faces.new([v1, v2, v3, v4])
    
    bm.to_mesh(mesh)
    bm.free()
    
    # Smooth shading
    for face in mesh.polygons:
        face.use_smooth = True
    
    # UV Unwrap
    uv_unwrap_object(obj)
    
    # Assign material
    mat = create_material('MAT_Kameez', (0.9, 0.85, 0.8, 1.0))
    obj.data.materials.append(mat)
    
    print("Created: Kameez")
    return obj


# =============================================================================
# Trouser Generation
# =============================================================================

def create_trouser():
    """Create basic straight trousers mesh."""
    
    cfg = CONFIG['trouser']
    
    mesh = bpy.data.meshes.new('Trouser_Mesh')
    obj = bpy.data.objects.new('Trouser', mesh)
    
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    
    bm = bmesh.new()
    
    offset = cfg['offset_from_body']
    
    # Create each leg
    for side in [-1, 1]:
        leg_offset = side * 0.08  # Distance between legs
        
        # Cross-sections from ankle to waist
        sections = [
            (0.00, cfg['ankle_width']),  # Ankle
            (0.35, cfg['knee_width']),   # Knee
            (0.70, cfg['thigh_width']),  # Upper thigh
            (1.00, cfg['hip_width'] / 2), # Crotch/hip
        ]
        
        prev_verts = None
        for rel_height, width in sections:
            height = rel_height * cfg['length']
            
            # Circular cross-section (8 vertices)
            n_verts = 8
            radius = width / 2 + offset
            
            verts = []
            for i in range(n_verts):
                angle = i * 2 * math.pi / n_verts
                x = leg_offset + radius * math.cos(angle)
                y = radius * math.sin(angle)
                z = height + 0.02  # Slightly above ground
                verts.append(bm.verts.new((x, y, z)))
            
            # Connect to previous section
            if prev_verts:
                for i in range(n_verts):
                    i_next = (i + 1) % n_verts
                    bm.faces.new([prev_verts[i], prev_verts[i_next], verts[i_next], verts[i]])
            else:
                # Bottom cap
                bm.faces.new(verts)
            
            prev_verts = verts
    
    bm.to_mesh(mesh)
    bm.free()
    
    # Smooth shading
    for face in mesh.polygons:
        face.use_smooth = True
    
    # UV Unwrap
    uv_unwrap_object(obj)
    
    # Assign material
    mat = create_material('MAT_Trouser', (0.85, 0.82, 0.78, 1.0))
    obj.data.materials.append(mat)
    
    print("Created: Trouser")
    return obj


# =============================================================================
# Dupatta Generation
# =============================================================================

def create_dupatta():
    """Create a dupatta (shawl) as a subdivided plane."""
    
    cfg = CONFIG['dupatta']
    
    # Create plane
    bpy.ops.mesh.primitive_plane_add(
        size=1,
        location=(0, -0.3, 1.55)  # Position near shoulder
    )
    
    obj = bpy.context.active_object
    obj.name = 'Dupatta'
    
    # Scale to proper dimensions
    obj.scale.x = cfg['length']
    obj.scale.y = cfg['width']
    bpy.ops.object.transform_apply(scale=True)
    
    # Subdivide for shape keys
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=cfg['subdivisions'])
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # UV Unwrap
    uv_unwrap_object(obj)
    
    # Assign material
    mat = create_material('MAT_Dupatta', (0.95, 0.90, 0.92, 1.0))
    obj.data.materials.append(mat)
    
    # Add shape key basis
    obj.shape_key_add(name='Basis')
    
    print("Created: Dupatta")
    return obj


# =============================================================================
# Main Execution
# =============================================================================

def create_outfit():
    """Create complete Pakistani 3-piece outfit."""
    
    print("\n" + "="*50)
    print("Creating Pakistani 3-Piece Outfit")
    print("="*50 + "\n")
    
    # Deselect all
    bpy.ops.object.select_all(action='DESELECT')
    
    # Create pieces
    kameez = create_kameez()
    trouser = create_trouser()
    dupatta = create_dupatta()
    
    # Try to parent to armature
    armature_name = CONFIG['armature_name']
    if bpy.data.objects.get(armature_name):
        parent_to_armature(kameez, armature_name)
        parent_to_armature(trouser, armature_name)
        # Dupatta typically not rigged (uses shape keys)
    else:
        print(f"\nNote: No armature named '{armature_name}' found.")
        print("Clothing created but not parented to skeleton.")
    
    print("\n" + "="*50)
    print("Outfit Creation Complete!")
    print("="*50)
    print("\nCreated objects:")
    print("  - Kameez (MAT_Kameez)")
    print("  - Trouser (MAT_Trouser)")
    print("  - Dupatta (MAT_Dupatta)")
    print("\nNext steps:")
    print("  1. Adjust geometry to fit your mannequin")
    print("  2. Add shape keys to dupatta (run create_dupatta_shapekeys.py)")
    print("  3. Save as base .blend file")


# Run if executed as script
if __name__ == "__main__":
    create_outfit()
