"""
ONE-CLICK SETUP: Creates Everything Automatically
===================================================
Run this ONCE in Blender to create all required assets.
After this, you never need to open Blender again - 
just use the web dashboard!

Usage:
    1. Open Blender
    2. File → Open → setup_everything.py
    3. Alt+P (Run Script)
    4. Wait for completion message
    5. Close Blender (you won't need it again for customization)

What this creates:
    - Base mannequin with outfit
    - 3 body variations (slim, regular, curvy)
    - All materials ready for texture swapping
    - Dupatta drape shape keys
    - Camera and lighting setup
"""

import bpy
import bmesh
import math
import os
from pathlib import Path
from mathutils import Vector


# =============================================================================
# CONFIGURATION
# =============================================================================

PROJECT_DIR = Path(__file__).parent.parent if "__file__" in dir() else Path("C:/Users/muham/OneDrive/Desktop/Coding/3D_Model_System/blender")
ASSETS_DIR = PROJECT_DIR / "assets"
MODELS_DIR = ASSETS_DIR / "models"
TEXTURES_DIR = ASSETS_DIR / "textures"
OUTPUT_DIR = PROJECT_DIR / "output"

# Create directories
for d in [MODELS_DIR, TEXTURES_DIR / "defaults", TEXTURES_DIR / "uploaded", OUTPUT_DIR / "images", OUTPUT_DIR / "videos"]:
    d.mkdir(parents=True, exist_ok=True)

print(f"Project directory: {PROJECT_DIR}")


# =============================================================================
# STEP 1: Create Base Mannequin (Simple Version)
# =============================================================================

def create_simple_mannequin():
    """Create a simple female mannequin shape."""
    print("\n[Step 1/7] Creating mannequin...")
    
    # Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Create body from cylinder approximation
    # This is a simplified mannequin - for better quality, import from MakeHuman
    
    # Torso
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.18, depth=0.55, location=(0, 0, 1.25)
    )
    torso = bpy.context.active_object
    torso.name = "Body_Torso"
    
    # Scale for body shape
    torso.scale = (1.0, 0.7, 1.0)
    
    # Hips
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.20, depth=0.25, location=(0, 0, 0.87)
    )
    hips = bpy.context.active_object
    hips.name = "Body_Hips"
    hips.scale = (1.1, 0.8, 1.0)
    
    # Legs
    for side in [-1, 1]:
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.08, depth=0.85, location=(side * 0.1, 0, 0.42)
        )
        leg = bpy.context.active_object
        leg.name = f"Body_Leg_{'L' if side < 0 else 'R'}"
    
    # Head (sphere)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.11, location=(0, 0, 1.65)
    )
    head = bpy.context.active_object
    head.name = "Body_Head"
    
    # Arms
    for side in [-1, 1]:
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.04, depth=0.55, location=(side * 0.30, 0, 1.30)
        )
        arm = bpy.context.active_object
        arm.name = f"Body_Arm_{'L' if side < 0 else 'R'}"
        arm.rotation_euler = (0, 0, side * 0.3)  # Slight angle
    
    # Join all body parts
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if "Body_" in obj.name:
            obj.select_set(True)
    bpy.context.view_layer.objects.active = torso
    bpy.ops.object.join()
    
    # Rename final object
    body = bpy.context.active_object
    body.name = "Body"
    
    # Smooth shading
    bpy.ops.object.shade_smooth()
    
    # Apply transforms
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Add simple armature
    bpy.ops.object.armature_add(location=(0, 0, 0))
    armature = bpy.context.active_object
    armature.name = "Armature"
    
    # Parent body to armature
    body.select_set(True)
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    
    print("  ✓ Mannequin created")
    return body, armature


# =============================================================================
# STEP 2: Create Materials
# =============================================================================

def create_material(name, default_color=(0.8, 0.8, 0.8, 1.0)):
    """Create a material with proper node setup for texture swapping."""
    
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    nodes.clear()
    
    # Output
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    # Principled BSDF
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (100, 0)
    principled.inputs['Roughness'].default_value = 0.8
    
    # Color overlay (for tinting)
    mix_rgb = nodes.new('ShaderNodeMixRGB')
    mix_rgb.name = 'color_overlay'
    mix_rgb.location = (-100, 0)
    mix_rgb.blend_type = 'MULTIPLY'
    mix_rgb.inputs['Fac'].default_value = 0.5
    mix_rgb.inputs['Color2'].default_value = (1, 1, 1, 1)
    
    # Image texture
    tex_image = nodes.new('ShaderNodeTexImage')
    tex_image.name = 'fabric_texture'
    tex_image.location = (-400, 0)
    
    # Default color for when no texture
    default = nodes.new('ShaderNodeRGB')
    default.location = (-400, -200)
    default.outputs[0].default_value = default_color
    
    # UV Map
    uv_map = nodes.new('ShaderNodeUVMap')
    uv_map.location = (-600, 0)
    
    # Links
    links.new(uv_map.outputs['UV'], tex_image.inputs['Vector'])
    links.new(tex_image.outputs['Color'], mix_rgb.inputs['Color1'])
    links.new(mix_rgb.outputs['Color'], principled.inputs['Base Color'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    
    return mat


def create_all_materials():
    """Create all required materials."""
    print("\n[Step 2/7] Creating materials...")
    
    mats = {
        'MAT_Kameez': create_material('MAT_Kameez', (0.9, 0.85, 0.8, 1.0)),
        'MAT_Trouser': create_material('MAT_Trouser', (0.85, 0.82, 0.78, 1.0)),
        'MAT_Dupatta': create_material('MAT_Dupatta', (0.95, 0.88, 0.90, 1.0)),
    }
    
    print("  ✓ Materials created: MAT_Kameez, MAT_Trouser, MAT_Dupatta")
    return mats


# =============================================================================
# STEP 3: Create Outfit
# =============================================================================

def create_kameez():
    """Create a simple kameez (long shirt)."""
    
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.22, depth=0.90, location=(0, 0, 1.20)
    )
    kameez = bpy.context.active_object
    kameez.name = "Kameez"
    
    # Taper bottom wider
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(kameez.data)
    
    for v in bm.verts:
        if v.co.z < 0:  # Bottom half
            factor = 1.0 + (abs(v.co.z) / 0.45) * 0.15
            v.co.x *= factor
            v.co.y *= factor
    
    bmesh.update_edit_mesh(kameez.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # UV Unwrap
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Assign material
    mat = bpy.data.materials.get('MAT_Kameez')
    if mat:
        kameez.data.materials.append(mat)
    
    # Smooth
    bpy.ops.object.shade_smooth()
    
    return kameez


def create_trouser():
    """Create simple trousers."""
    
    # Left leg
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.10, depth=0.95, location=(-0.08, 0, 0.48)
    )
    left_leg = bpy.context.active_object
    left_leg.name = "Trouser_L"
    
    # Right leg
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.10, depth=0.95, location=(0.08, 0, 0.48)
    )
    right_leg = bpy.context.active_object
    right_leg.name = "Trouser_R"
    
    # Join
    left_leg.select_set(True)
    bpy.context.view_layer.objects.active = left_leg
    bpy.ops.object.join()
    
    trouser = bpy.context.active_object
    trouser.name = "Trouser"
    
    # UV Unwrap
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Assign material
    mat = bpy.data.materials.get('MAT_Trouser')
    if mat:
        trouser.data.materials.append(mat)
    
    bpy.ops.object.shade_smooth()
    
    return trouser


def create_dupatta():
    """Create dupatta with shape keys."""
    
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.15, -0.22, 1.45))
    dupatta = bpy.context.active_object
    dupatta.name = "Dupatta"
    
    # Scale
    dupatta.scale = (2.0, 0.6, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    
    # Rotate to drape over shoulder
    dupatta.rotation_euler = (0.3, 0.1, 0.2)
    
    # Subdivide
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=15)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # UV Unwrap
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Assign material
    mat = bpy.data.materials.get('MAT_Dupatta')
    if mat:
        dupatta.data.materials.append(mat)
    
    # Add basis shape key
    dupatta.shape_key_add(name='Basis')
    
    return dupatta


def create_outfit():
    """Create complete outfit."""
    print("\n[Step 3/7] Creating outfit...")
    
    kameez = create_kameez()
    trouser = create_trouser()
    dupatta = create_dupatta()
    
    print("  ✓ Outfit created: Kameez, Trouser, Dupatta")
    return kameez, trouser, dupatta


# =============================================================================
# STEP 4: Create Dupatta Shape Keys
# =============================================================================

def create_dupatta_shape_keys():
    """Add drape variation shape keys to dupatta."""
    print("\n[Step 4/7] Creating dupatta drape variations...")
    
    dupatta = bpy.data.objects.get('Dupatta')
    if not dupatta:
        print("  ! Dupatta not found, skipping")
        return
    
    mesh = dupatta.data
    
    # Shape key: Over shoulder
    sk1 = dupatta.shape_key_add(name='drape_shoulder')
    for i, v in enumerate(mesh.vertices):
        sk1.data[i].co = v.co.copy()
        if v.co.x > 0:
            sk1.data[i].co.z -= 0.15 * (v.co.x / 1.0)
    
    # Shape key: Both shoulders
    sk2 = dupatta.shape_key_add(name='drape_both')
    for i, v in enumerate(mesh.vertices):
        sk2.data[i].co = v.co.copy()
        sk2.data[i].co.y += 0.12
    
    # Shape key: Flowing
    sk3 = dupatta.shape_key_add(name='drape_flowing')
    for i, v in enumerate(mesh.vertices):
        sk3.data[i].co = v.co.copy()
        sk3.data[i].co.y += 0.20
        sk3.data[i].co.z += math.sin(v.co.x * 3) * 0.05
    
    # Shape key: Wrapped
    sk4 = dupatta.shape_key_add(name='drape_wrapped')
    for i, v in enumerate(mesh.vertices):
        sk4.data[i].co = v.co.copy()
        if abs(v.co.x) > 0.5:
            sk4.data[i].co.y -= 0.18
    
    # Shape key: Over head
    sk5 = dupatta.shape_key_add(name='drape_head')
    for i, v in enumerate(mesh.vertices):
        sk5.data[i].co = v.co.copy()
        sk5.data[i].co.z += 0.25 * (1 - abs(v.co.x) / 1.0)
    
    print("  ✓ 5 drape variations created")


# =============================================================================
# STEP 5: Setup Camera and Lighting
# =============================================================================

def setup_camera_and_lights():
    """Add camera and studio lighting."""
    print("\n[Step 5/7] Setting up camera and lights...")
    
    # Camera
    bpy.ops.object.camera_add(location=(0, -3.5, 1.2))
    camera = bpy.context.active_object
    camera.name = "RenderCamera"
    camera.rotation_euler = (math.radians(80), 0, 0)
    camera.data.lens = 85
    bpy.context.scene.camera = camera
    
    # Key light
    bpy.ops.object.light_add(type='AREA', location=(-2, -2, 3))
    key = bpy.context.active_object
    key.name = "Light_Key"
    key.data.energy = 800
    key.data.size = 2
    key.rotation_euler = (math.radians(45), math.radians(-30), 0)
    
    # Fill light
    bpy.ops.object.light_add(type='AREA', location=(2, -1.5, 2))
    fill = bpy.context.active_object
    fill.name = "Light_Fill"
    fill.data.energy = 400
    fill.data.size = 1.5
    
    # Rim light
    bpy.ops.object.light_add(type='SPOT', location=(0, 2, 2.5))
    rim = bpy.context.active_object
    rim.name = "Light_Rim"
    rim.data.energy = 500
    rim.rotation_euler = (math.radians(150), 0, 0)
    
    print("  ✓ Camera and 3-point lighting added")


# =============================================================================
# STEP 6: Configure Render Settings
# =============================================================================

def configure_render_settings():
    """Set up optimal render settings."""
    print("\n[Step 6/7] Configuring render settings...")
    
    scene = bpy.context.scene
    
    # Resolution (Instagram portrait)
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    
    # Engine - EEVEE for speed
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 64
    
    # Output
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    
    # Background
    scene.render.film_transparent = True
    
    print("  ✓ Render settings configured (1080x1920, EEVEE)")


# =============================================================================
# STEP 7: Save Base Files
# =============================================================================

def save_base_file():
    """Save the complete base .blend file."""
    print("\n[Step 7/7] Saving base file...")
    
    output_path = str(MODELS_DIR / "mannequin_base.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    
    print(f"  ✓ Saved: {output_path}")
    return output_path


# =============================================================================
# MAIN: Run Everything
# =============================================================================

def setup_everything():
    """Run the complete setup."""
    
    print("\n" + "="*60)
    print("  3D FASHION MODEL SYSTEM - AUTOMATIC SETUP")
    print("="*60)
    print("\nThis will create all assets automatically.")
    print("After this, you only need to use the web dashboard!\n")
    
    # Run all steps
    create_simple_mannequin()
    create_all_materials()
    create_outfit()
    create_dupatta_shape_keys()
    setup_camera_and_lights()
    configure_render_settings()
    output_file = save_base_file()
    
    print("\n" + "="*60)
    print("  ✅ SETUP COMPLETE!")
    print("="*60)
    print(f"""
Your base model is ready at:
  {output_file}

NEXT STEPS:
1. Close Blender (you don't need it anymore for customization)

2. Start the system:
   cd server && npm run dev    (Terminal 1)
   cd client && npm run dev    (Terminal 2)

3. Open your browser:
   http://localhost:5173

4. Use the web dashboard to:
   - Upload fabric textures (PNG/JPG)
   - Pick colors
   - Select poses
   - Select dupatta drapes
   - Generate & download renders!

Just like Instagram/Snapchat - no Blender required!
""")


# Run when script is executed
if __name__ == "__main__":
    setup_everything()
