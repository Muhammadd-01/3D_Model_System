"""
Create Dupatta Shape Keys
==========================
Adds shape keys to the Dupatta mesh for different drape variations.

Shape Keys Created:
1. Basis - Flat default position
2. drape_shoulder - Draped over one shoulder
3. drape_both - Draped over both shoulders
4. drape_flowing - Flowing behind
5. drape_wrapped - Wrapped around arms
6. drape_head - Over head (formal)

Run in Blender after creating the outfit.
"""

import bpy
import bmesh
import math
from mathutils import Vector, noise


def get_dupatta():
    """Get the Dupatta object from scene."""
    dupatta = bpy.data.objects.get('Dupatta')
    if not dupatta:
        raise ValueError("Dupatta object not found! Run create_outfit.py first.")
    return dupatta


def add_shape_key(obj, name, vertex_modifications):
    """
    Add a shape key with vertex modifications.
    
    Args:
        obj: The mesh object
        name: Shape key name
        vertex_modifications: Function that takes (vertex_index, position) and returns new position
    """
    # Ensure basis exists
    if not obj.data.shape_keys:
        obj.shape_key_add(name='Basis')
    
    # Add new shape key
    sk = obj.shape_key_add(name=name)
    
    # Get mesh data
    mesh = obj.data
    
    # Modify vertices
    for i, vert in enumerate(mesh.vertices):
        original_co = Vector(vert.co)
        new_co = vertex_modifications(i, original_co, len(mesh.vertices))
        sk.data[i].co = new_co
    
    print(f"Created shape key: {name}")
    return sk


def shoulder_drape_modifier(idx, pos, total_verts):
    """Drape over one shoulder - curves down from left shoulder."""
    new_pos = pos.copy()
    
    # Normalize x position (0 to 1 along length)
    x_norm = (pos.x + 1.1) / 2.2  # Assuming 2.2m length
    
    # Create curve that goes over left shoulder
    # Left side goes up and back, right side hangs down
    if x_norm < 0.3:
        # Left portion - up over shoulder
        new_pos.z += 0.15 * math.sin(x_norm / 0.3 * math.pi)
        new_pos.y -= 0.08 * x_norm
    elif x_norm < 0.5:
        # Middle - across back
        new_pos.z += 0.05
        new_pos.y += 0.15
    else:
        # Right side - hanging in front
        fall = (x_norm - 0.5) / 0.5
        new_pos.z -= 0.3 * fall
        new_pos.y -= 0.2 * fall
    
    # Add slight wave
    new_pos.z += 0.02 * math.sin(pos.x * 5)
    
    return new_pos


def both_shoulders_modifier(idx, pos, total_verts):
    """Drape over both shoulders - symmetric curve."""
    new_pos = pos.copy()
    
    x_norm = (pos.x + 1.1) / 2.2
    
    # Symmetric drape
    if x_norm < 0.2 or x_norm > 0.8:
        # Ends hanging in front
        edge_factor = min(x_norm, 1 - x_norm) / 0.2
        new_pos.z -= 0.25 * (1 - edge_factor)
        new_pos.y -= 0.15 * (1 - edge_factor)
    else:
        # Middle across shoulders/back
        center_factor = 1 - abs(x_norm - 0.5) / 0.3
        new_pos.z += 0.1 * center_factor
        new_pos.y += 0.12
    
    return new_pos


def flowing_modifier(idx, pos, total_verts):
    """Flowing behind - gentle curves with movement feel."""
    new_pos = pos.copy()
    
    x_norm = (pos.x + 1.1) / 2.2
    
    # Position behind body
    new_pos.y += 0.25
    new_pos.z -= 0.1
    
    # Add flowing wave pattern
    wave1 = math.sin(pos.x * 3 + pos.y * 2) * 0.05
    wave2 = math.sin(pos.x * 5) * 0.03
    
    new_pos.z += wave1 + wave2
    new_pos.y += math.sin(pos.x * 2) * 0.08
    
    # Edges slightly curved down
    edge_factor = 2 * abs(x_norm - 0.5)
    new_pos.z -= edge_factor * 0.1
    
    return new_pos


def wrapped_modifier(idx, pos, total_verts):
    """Wrapped around arms - curved around body."""
    new_pos = pos.copy()
    
    x_norm = (pos.x + 1.1) / 2.2
    
    # Create wrap shape
    if x_norm < 0.25:
        # Right arm wrap
        angle = (0.25 - x_norm) / 0.25 * math.pi * 0.5
        new_pos.y -= 0.3 * math.sin(angle)
        new_pos.z -= 0.2 * (1 - math.cos(angle))
    elif x_norm > 0.75:
        # Left arm wrap
        angle = (x_norm - 0.75) / 0.25 * math.pi * 0.5
        new_pos.y -= 0.3 * math.sin(angle)
        new_pos.z -= 0.2 * (1 - math.cos(angle))
    else:
        # Back section
        center = abs(x_norm - 0.5) / 0.25
        new_pos.y += 0.2 - center * 0.1
    
    return new_pos


def head_drape_modifier(idx, pos, total_verts):
    """Over head - formal covering."""
    new_pos = pos.copy()
    
    x_norm = (pos.x + 1.1) / 2.2
    
    # Raise center to cover head
    head_curve = 1 - (2 * abs(x_norm - 0.5)) ** 2
    new_pos.z += 0.35 * head_curve
    
    # Curve around head shape
    if 0.3 < x_norm < 0.7:
        new_pos.y -= 0.1 * head_curve
    
    # Sides drape down
    if x_norm < 0.3:
        new_pos.z -= 0.15 * (0.3 - x_norm) / 0.3
        new_pos.y -= 0.1
    elif x_norm > 0.7:
        new_pos.z -= 0.15 * (x_norm - 0.7) / 0.3
        new_pos.y -= 0.1
    
    return new_pos


def create_all_shape_keys():
    """Create all shape keys for the dupatta."""
    
    print("\n" + "="*50)
    print("Creating Dupatta Shape Keys")
    print("="*50 + "\n")
    
    dupatta = get_dupatta()
    
    # Ensure we're in object mode
    if bpy.context.object:
        bpy.ops.object.mode_set(mode='OBJECT')
    
    # Select dupatta
    bpy.ops.object.select_all(action='DESELECT')
    dupatta.select_set(True)
    bpy.context.view_layer.objects.active = dupatta
    
    # Clear existing shape keys (except Basis)
    if dupatta.data.shape_keys:
        key_blocks = dupatta.data.shape_keys.key_blocks
        if len(key_blocks) > 1:
            for key in list(key_blocks)[1:]:  # Skip Basis
                dupatta.shape_key_remove(key)
    
    # Create shape keys
    shape_keys = [
        ('drape_shoulder', shoulder_drape_modifier),
        ('drape_both', both_shoulders_modifier),
        ('drape_flowing', flowing_modifier),
        ('drape_wrapped', wrapped_modifier),
        ('drape_head', head_drape_modifier),
    ]
    
    for name, modifier in shape_keys:
        add_shape_key(dupatta, name, modifier)
    
    print("\n" + "="*50)
    print("Shape Keys Created Successfully!")
    print("="*50)
    print("\nAvailable shape keys:")
    for key in dupatta.data.shape_keys.key_blocks:
        print(f"  - {key.name}")
    print("\nUse these in render scripts or adjust manually in Blender.")


# Run if executed as script
if __name__ == "__main__":
    create_all_shape_keys()
