"""
Interactive Outfit Designer
============================
A Blender add-on panel for interactive outfit customization.

Features:
- Change textures for each garment via file browser
- Adjust colors with color picker
- Switch between poses
- Change dupatta drape
- Quick render preview

Installation:
1. Open in Blender Text Editor
2. Run Script (Alt+P)
3. Panel appears in 3D View → Sidebar (N) → Fashion tab

For permanent installation, save as .py and install via:
Edit → Preferences → Add-ons → Install
"""

bl_info = {
    "name": "Interactive Fashion Designer",
    "author": "3D Fashion System",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Fashion",
    "description": "Interactive outfit customization for Pakistani 3-piece outfits",
    "category": "3D View",
}

import bpy
import os
from bpy.types import Panel, Operator, PropertyGroup
from bpy.props import StringProperty, FloatVectorProperty, EnumProperty, PointerProperty


# =============================================================================
# Properties
# =============================================================================

class FashionDesignerProperties(PropertyGroup):
    """Properties for the fashion designer panel."""
    
    # Texture paths
    kameez_texture: StringProperty(
        name="Kameez Texture",
        description="Image file for kameez fabric",
        subtype='FILE_PATH',
        update=lambda s, c: update_texture('MAT_Kameez', s.kameez_texture)
    )
    
    trouser_texture: StringProperty(
        name="Trouser Texture",
        description="Image file for trouser fabric",
        subtype='FILE_PATH',
        update=lambda s, c: update_texture('MAT_Trouser', s.trouser_texture)
    )
    
    dupatta_texture: StringProperty(
        name="Dupatta Texture",
        description="Image file for dupatta fabric",
        subtype='FILE_PATH',
        update=lambda s, c: update_texture('MAT_Dupatta', s.dupatta_texture)
    )
    
    # Colors
    kameez_color: FloatVectorProperty(
        name="Kameez Tint",
        subtype='COLOR',
        size=4,
        min=0.0, max=1.0,
        default=(1.0, 1.0, 1.0, 1.0),
        update=lambda s, c: update_color('MAT_Kameez', s.kameez_color)
    )
    
    trouser_color: FloatVectorProperty(
        name="Trouser Tint",
        subtype='COLOR',
        size=4,
        min=0.0, max=1.0,
        default=(1.0, 1.0, 1.0, 1.0),
        update=lambda s, c: update_color('MAT_Trouser', s.trouser_color)
    )
    
    dupatta_color: FloatVectorProperty(
        name="Dupatta Tint",
        subtype='COLOR',
        size=4,
        min=0.0, max=1.0,
        default=(1.0, 1.0, 1.0, 1.0),
        update=lambda s, c: update_color('MAT_Dupatta', s.dupatta_color)
    )
    
    # Pose selection
    pose_preset: EnumProperty(
        name="Pose",
        items=[
            ('standing_relaxed', 'Standing Relaxed', 'Natural standing pose'),
            ('standing_hands_front', 'Hands Front', 'Hands clasped in front'),
            ('standing_arms_wide', 'Arms Wide', 'Arms slightly away'),
            ('hands_on_hips', 'Hands on Hips', 'Confident pose'),
            ('elegant_stance', 'Elegant Stance', 'Slight body curve'),
        ],
        default='standing_relaxed',
        update=lambda s, c: apply_pose(s.pose_preset)
    )
    
    # Drape selection
    drape_preset: EnumProperty(
        name="Dupatta Drape",
        items=[
            ('drape_shoulder', 'Over Shoulder', 'Draped over one shoulder'),
            ('drape_both', 'Both Shoulders', 'Over both shoulders'),
            ('drape_flowing', 'Flowing', 'Flowing behind'),
            ('drape_wrapped', 'Wrapped', 'Wrapped around arms'),
            ('drape_head', 'Over Head', 'Formal head covering'),
        ],
        default='drape_shoulder',
        update=lambda s, c: apply_drape(s.drape_preset)
    )


# =============================================================================
# Update Functions
# =============================================================================

def update_texture(material_name, texture_path):
    """Update material texture."""
    if not texture_path:
        return
    
    material = bpy.data.materials.get(material_name)
    if not material or not material.use_nodes:
        return
    
    # Find texture node
    nodes = material.node_tree.nodes
    tex_node = nodes.get('fabric_texture')
    if not tex_node:
        for node in nodes:
            if node.type == 'TEX_IMAGE':
                tex_node = node
                break
    
    if not tex_node:
        return
    
    # Load image
    abs_path = bpy.path.abspath(texture_path)
    if os.path.exists(abs_path):
        img = bpy.data.images.load(abs_path, check_existing=True)
        tex_node.image = img
        print(f"Updated {material_name} texture: {texture_path}")


def update_color(material_name, color):
    """Update material color overlay."""
    material = bpy.data.materials.get(material_name)
    if not material or not material.use_nodes:
        return
    
    nodes = material.node_tree.nodes
    
    # Find color overlay node
    color_node = nodes.get('color_overlay')
    if color_node:
        if 'Color2' in color_node.inputs:
            color_node.inputs['Color2'].default_value = color
        elif 'B' in color_node.inputs:
            color_node.inputs['B'].default_value = color
        print(f"Updated {material_name} color")
    else:
        # Fallback to Principled BSDF
        for node in nodes:
            if node.type == 'BSDF_PRINCIPLED':
                node.inputs['Base Color'].default_value = color
                break


def apply_pose(pose_name):
    """Apply pose preset."""
    # Import pose manager
    try:
        from . import pose_manager
        pm = pose_manager.PoseManager()
        pm.apply_pose(pose_name)
    except ImportError:
        print(f"Pose manager not available. Pose: {pose_name}")


def apply_drape(drape_name):
    """Apply dupatta drape preset."""
    dupatta = bpy.data.objects.get('Dupatta')
    if not dupatta or not dupatta.data.shape_keys:
        print("Dupatta or shape keys not found")
        return
    
    # Reset all shape keys
    for key in dupatta.data.shape_keys.key_blocks:
        if key.name != 'Basis':
            key.value = 0.0
    
    # Activate selected drape
    key = dupatta.data.shape_keys.key_blocks.get(drape_name)
    if key:
        key.value = 1.0
        print(f"Applied drape: {drape_name}")
    else:
        print(f"Shape key not found: {drape_name}")


# =============================================================================
# Operators
# =============================================================================

class FASHION_OT_quick_render(Operator):
    """Render a quick preview."""
    bl_idname = "fashion.quick_render"
    bl_label = "Quick Preview"
    bl_description = "Render a quick preview image"
    
    def execute(self, context):
        # Set to EEVEE for speed
        context.scene.render.engine = 'BLENDER_EEVEE'
        context.scene.eevee.taa_render_samples = 32
        
        # Render
        bpy.ops.render.render('INVOKE_DEFAULT')
        
        return {'FINISHED'}


class FASHION_OT_reset_colors(Operator):
    """Reset all colors to white."""
    bl_idname = "fashion.reset_colors"
    bl_label = "Reset Colors"
    bl_description = "Reset all garment colors to white"
    
    def execute(self, context):
        props = context.scene.fashion_props
        props.kameez_color = (1.0, 1.0, 1.0, 1.0)
        props.trouser_color = (1.0, 1.0, 1.0, 1.0)
        props.dupatta_color = (1.0, 1.0, 1.0, 1.0)
        
        self.report({'INFO'}, "Colors reset to white")
        return {'FINISHED'}


class FASHION_OT_apply_all(Operator):
    """Apply all current settings."""
    bl_idname = "fashion.apply_all"
    bl_label = "Apply All Settings"
    bl_description = "Force apply all current texture and color settings"
    
    def execute(self, context):
        props = context.scene.fashion_props
        
        # Apply textures
        if props.kameez_texture:
            update_texture('MAT_Kameez', props.kameez_texture)
        if props.trouser_texture:
            update_texture('MAT_Trouser', props.trouser_texture)
        if props.dupatta_texture:
            update_texture('MAT_Dupatta', props.dupatta_texture)
        
        # Apply colors
        update_color('MAT_Kameez', props.kameez_color)
        update_color('MAT_Trouser', props.trouser_color)
        update_color('MAT_Dupatta', props.dupatta_color)
        
        # Apply pose and drape
        apply_pose(props.pose_preset)
        apply_drape(props.drape_preset)
        
        self.report({'INFO'}, "All settings applied")
        return {'FINISHED'}


# =============================================================================
# Panel
# =============================================================================

class FASHION_PT_main_panel(Panel):
    """Main Fashion Designer Panel."""
    bl_label = "Fashion Designer"
    bl_idname = "FASHION_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Fashion'
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.fashion_props
        
        # Header
        layout.label(text="🎨 Interactive Outfit Designer", icon='OUTLINER_OB_ARMATURE')
        layout.separator()
        
        # Textures Section
        box = layout.box()
        box.label(text="Fabric Textures", icon='IMAGE_DATA')
        box.prop(props, "kameez_texture", text="Kameez")
        box.prop(props, "trouser_texture", text="Trouser")
        box.prop(props, "dupatta_texture", text="Dupatta")
        
        layout.separator()
        
        # Colors Section
        box = layout.box()
        row = box.row()
        row.label(text="Color Overlays", icon='COLOR')
        row.operator("fashion.reset_colors", text="", icon='LOOP_BACK')
        
        box.prop(props, "kameez_color", text="Kameez")
        box.prop(props, "trouser_color", text="Trouser")
        box.prop(props, "dupatta_color", text="Dupatta")
        
        layout.separator()
        
        # Pose Section
        box = layout.box()
        box.label(text="Model Pose", icon='ARMATURE_DATA')
        box.prop(props, "pose_preset", text="")
        
        layout.separator()
        
        # Drape Section
        box = layout.box()
        box.label(text="Dupatta Drape", icon='MESH_DATA')
        box.prop(props, "drape_preset", text="")
        
        layout.separator()
        
        # Actions
        row = layout.row(align=True)
        row.scale_y = 1.5
        row.operator("fashion.apply_all", text="Apply All", icon='CHECKMARK')
        row.operator("fashion.quick_render", text="Preview", icon='RENDER_STILL')


# =============================================================================
# Registration
# =============================================================================

classes = [
    FashionDesignerProperties,
    FASHION_OT_quick_render,
    FASHION_OT_reset_colors,
    FASHION_OT_apply_all,
    FASHION_PT_main_panel,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    
    bpy.types.Scene.fashion_props = PointerProperty(type=FashionDesignerProperties)
    print("Fashion Designer panel registered!")


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    
    del bpy.types.Scene.fashion_props


if __name__ == "__main__":
    register()
