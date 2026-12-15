"""Minimal studio-grade headless Blender (bpy) template (Blender 3.6 - 4.x safe)."""
import sys
import math
import argparse
import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="render.png")
    parser.add_argument("--glb", default="")
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--res", type=int, nargs=2, default=[1280, 720])
    return parser.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(samples: int, res_x: int, res_y: int, transparent: bool = False):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"

    # AgX on Blender 4.x, Filmic fallback on 3.x
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
    scene.view_settings.exposure = 0.0


def add_area_light(name: str, loc, rot_deg, energy: float, size: float, color=(1, 1, 1)):
    light_data = bpy.data.lights.new(name=name, type="AREA")
    light_data.energy = energy
    light_data.size = size
    light_data.color = color
    light_obj = bpy.data.objects.new(name=name, object_data=light_data)
    bpy.context.collection.objects.link(light_obj)
    light_obj.location = Vector(loc)
    light_obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return light_obj


def setup_studio_lights():
    # Key light (warm-neutral softbox)
    add_area_light("Key", (3.2, -3.0, 3.6), (52, 0, 44), energy=260, size=2.4, color=(1.0, 0.97, 0.93))
    # Fill light (cool softbox)
    add_area_light("Fill", (-3.8, -2.2, 2.2), (65, 0, -58), energy=95, size=3.2, color=(0.86, 0.92, 1.0))
    # Rim light (crisp silhouette separator)
    add_area_light("Rim", (-0.8, 3.6, 3.2), (125, 0, -15), energy=220, size=1.4, color=(0.95, 0.98, 1.0))


def setup_camera(location=(0.0, -4.2, 1.5), target=(0.0, 0.0, 0.6), lens=65.0):
    target_empty = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target_empty)
    target_empty.location = Vector(target)

    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = lens
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = target_empty
    cam_data.dof.aperture_fstop = 4.0

    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector(location)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam_obj
    return cam_obj


def make_pbr_material(name: str, base_color=(0.18, 0.22, 0.28, 1.0), metallic=0.1, roughness=0.35):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def main():
    args = parse_args()
    clear_scene()
    setup_render(args.samples, args.res[0], args.res[1])
    setup_studio_lights()
    setup_camera()

    # Replace with procedural/imported hero geometry
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.65, location=(0, 0, 0.65))
    hero = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    hero.data.materials.append(make_pbr_material("HeroMat", (0.12, 0.45, 0.78, 1.0), 0.2, 0.28))

    bpy.context.scene.render.filepath = args.output
    bpy.ops.render.render(write_still=True)

    if args.glb:
        bpy.ops.export_scene.gltf(
            filepath=args.glb,
            export_format="GLB",
            export_apply=True,
            export_draco_mesh_compression_enable=True,
        )


if __name__ == "__main__":
    main()
