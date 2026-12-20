"""Build "Mithu", a stylised scarlet macaw, in Blender and export it as glTF (.glb).

Run with Blender:      blender -b -P character/build_macaw.py -- ui/public/models/macaw.glb
or the bpy module:     python character/build_macaw.py ui/public/models/macaw.glb

What the model contains (the web app looks for these names):
  * Armature bones: root, body, head, jaw, wing.L, wing.R, tail (jaw opens with +X rotation)
  * Shape key on the mesh: "blink"
  * Animation clips: Idle, Talk, Happy, Wave
The character faces the front (-Y in Blender, +Z in glTF) and stands on a perch.
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv
out = argv[argv.index("--") + 1] if "--" in argv else (argv[1] if len(argv) > 1 and argv[1].endswith((".glb", ".gltf")) else "macaw.glb")

# ------------------------------------------------------------------ scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30


def material(name, rgb, rough=0.55, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m


def srgb(h):  # "#rrggbb" -> linear rgb
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


MAT = {
    "red": material("Feather_Red", srgb("#e0262b")),
    "yellow": material("Feather_Yellow", srgb("#ffc21a")),
    "blue": material("Feather_Blue", srgb("#1f5fd1")),
    "green": material("Feather_Green", srgb("#2fa84f")),
    "face": material("Face_White", srgb("#f7f1ea"), 0.7),
    "beak": material("Beak_Ivory", srgb("#efe3c8"), 0.35),
    "beak_dark": material("Beak_Dark", srgb("#3a3330"), 0.4),
    "mouth": material("Mouth_Inside", srgb("#5a0f1c"), 0.6),
    "tongue": material("Tongue", srgb("#2b2b2b"), 0.5),
    "eye": material("Eye_White", srgb("#ffffff"), 0.2),
    "pupil": material("Eye_Pupil", srgb("#141414"), 0.1),
    "shine": material("Eye_Shine", srgb("#ffffff"), 0.05),
    "feet": material("Feet_Grey", srgb("#5c5f66"), 0.6),
    "wood": material("Perch_Wood", srgb("#8b5a2b"), 0.8),
}

parts = []  # (object, bone_name)


def add(obj, mat, bone, smooth=True):
    obj.data.materials.append(MAT[mat])
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    parts.append((obj, bone))
    return obj


def sphere(name, loc, scale, mat, bone, rot=(0, 0, 0), seg=18, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return add(o, mat, bone)


def cone(name, base, direction, r1, depth, mat, bone, r2=0.0, verts=14):
    d = Vector(direction).normalized()
    center = Vector(base) + d * (depth / 2)
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=center)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    return add(o, mat, bone)


def cylinder(name, loc, r, depth, rot, mat, bone):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    return add(o, mat, bone)


# ------------------------------------------------------------------ body parts
sphere("Body", (0, 0.02, 0.95), (0.48, 0.44, 0.62), "red", "body")
sphere("Belly", (0, -0.12, 0.88), (0.38, 0.32, 0.5), "red", "body")
sphere("Head", (0, -0.06, 1.72), (0.4, 0.4, 0.4), "red", "head")
sphere("Neck", (0, -0.03, 1.4), (0.33, 0.32, 0.3), "red", "head")

# white face patches, eyes with pupils and a shine dot
for side, sx in (("L", 1), ("R", -1)):
    sphere(f"Face.{side}", (0.19 * sx, -0.3, 1.74), (0.17, 0.09, 0.2), "face", "head", rot=(0, 0, math.radians(-28 * sx)))
    sphere(f"Eye.{side}", (0.2 * sx, -0.37, 1.83), (0.085, 0.085, 0.085), "eye", "head")
    sphere(f"Pupil.{side}", (0.215 * sx, -0.44, 1.84), (0.05, 0.035, 0.05), "pupil", "head")
    sphere(f"Shine.{side}", (0.2 * sx, -0.47, 1.865), (0.016, 0.01, 0.016), "shine", "head", seg=12, rings=6)

# beak: big curved upper beak (head) and dark lower beak (jaw, opens for talking)
cone("BeakUpper", (0, -0.4, 1.7), (0, -0.82, -0.57), 0.155, 0.34, "beak", "head")
sphere("BeakBridge", (0, -0.42, 1.71), (0.14, 0.1, 0.12), "beak", "head")
cone("BeakLower", (0, -0.36, 1.59), (0, -0.55, -0.83), 0.125, 0.23, "beak_dark", "jaw")
# dark mouth inside, hidden by the beak when closed and seen when Mithu talks
sphere("MouthInside", (0, -0.36, 1.565), (0.08, 0.07, 0.085), "mouth", "head")
sphere("Tongue", (0, -0.43, 1.56), (0.05, 0.05, 0.03), "tongue", "jaw")

# wings: red shoulder, yellow band, blue flight feathers
for side, sx in (("L", 1), ("R", -1)):
    bone = f"wing.{side}"
    tilt = (math.radians(8), math.radians(-12 * sx), 0)
    sphere(f"WingRed.{side}", (0.43 * sx, 0.04, 1.12), (0.15, 0.34, 0.38), "red", bone, rot=tilt)
    sphere(f"WingYellow.{side}", (0.47 * sx, 0.08, 0.86), (0.13, 0.32, 0.3), "yellow", bone, rot=tilt)
    sphere(f"WingGreen.{side}", (0.49 * sx, 0.1, 0.72), (0.11, 0.3, 0.22), "green", bone, rot=tilt)
    sphere(f"WingBlue.{side}", (0.5 * sx, 0.14, 0.5), (0.1, 0.27, 0.36), "blue", bone, rot=tilt)

# long tail: red centre feather with blue side feathers
cone("TailRed", (0, 0.28, 0.55), (0, 0.42, -1), 0.13, 1.0, "red", "tail")
cone("TailBlue.L", (0.08, 0.26, 0.58), (0.12, 0.4, -1), 0.09, 0.8, "blue", "tail")
cone("TailBlue.R", (-0.08, 0.26, 0.58), (-0.12, 0.4, -1), 0.09, 0.8, "blue", "tail")

# feet gripping a wooden perch
for side, sx in (("L", 1), ("R", -1)):
    sphere(f"Foot.{side}", (0.16 * sx, -0.08, 0.34), (0.085, 0.13, 0.06), "feet", "root")
    for t, ang in enumerate((-25, 0, 25)):
        cone(f"Toe.{side}{t}", (0.16 * sx, -0.08, 0.32), (math.sin(math.radians(ang)) * 0.6, -1, -0.55), 0.03, 0.17, "feet", "root")
cylinder("Perch", (0, -0.05, 0.25), 0.07, 1.8, (0, math.radians(90), 0), "wood", "root")

# ------------------------------------------------------------------ join into one mesh, keeping a vertex group per bone
for obj, bone in parts:
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    if obj.name.startswith(("Eye.", "Pupil.", "Shine.")):  # remember eyes for the blink shape key
        eg = obj.vertex_groups.new(name="_eye_" + obj.name.split(".")[1])
        eg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")

bpy.ops.object.select_all(action="DESELECT")
for obj, _ in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0][0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.join()
mesh_obj = bpy.context.object
mesh_obj.name = "Mithu"
mesh_obj.data.name = "MithuMesh"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# subdivision for smooth silhouettes, applied so glTF gets the final shape
mod = mesh_obj.modifiers.new("Subsurf", "SUBSURF")
mod.levels = 1
bpy.ops.object.modifier_apply(modifier="Subsurf")

# ------------------------------------------------------------------ blink shape key (squash each eye vertically)
mesh_obj.shape_key_add(name="Basis")
blink = mesh_obj.shape_key_add(name="blink")
for side, sx in (("L", 1), ("R", -1)):
    gi = mesh_obj.vertex_groups["_eye_" + side].index
    idx = [v.index for v in mesh_obj.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
    cz = sum(mesh_obj.data.vertices[i].co.z for i in idx) / len(idx)
    for i in idx:
        co = blink.data[i].co
        co.z = cz + (co.z - cz) * 0.08
for side in ("L", "R"):
    mesh_obj.vertex_groups.remove(mesh_obj.vertex_groups["_eye_" + side])

# ------------------------------------------------------------------ armature
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.object
arm.name = "MithuRig"
arm.data.name = "MithuRig"
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
eb.remove(eb[0])


def bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = eb[parent]
    return b


bone("root", (0, 0, 0), (0, 0, 0.3))
bone("body", (0, 0, 0.4), (0, 0, 1.3), "root")
bone("head", (0, -0.02, 1.38), (0, -0.02, 2.05), "body")
bone("jaw", (0, -0.35, 1.62), (0, -0.47, 1.45), "head")
bone("wing.L", (0.4, 0.02, 1.3), (0.52, 0.12, 0.4), "body")
bone("wing.R", (-0.4, 0.02, 1.3), (-0.52, 0.12, 0.4), "body")
bone("tail", (0, 0.25, 0.6), (0, 0.6, -0.2), "body")
bpy.ops.object.mode_set(mode="OBJECT")

mesh_obj.parent = arm
am = mesh_obj.modifiers.new("Armature", "ARMATURE")
am.object = arm

# ------------------------------------------------------------------ animation clips
for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"


def clip(name, frames, keys):
    """keys: {bone: [(frame, (rx, ry, rz) in degrees, (lx, ly, lz) or None), ...]}"""
    act = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = act
    for bname, ks in keys.items():
        pb = arm.pose.bones[bname]
        for f, rot, loc in ks:
            pb.rotation_euler = [math.radians(a) for a in rot]
            pb.keyframe_insert("rotation_euler", frame=f)
            if loc is not None:
                pb.location = loc
                pb.keyframe_insert("location", frame=f)
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    act.frame_range = (1, frames)
    act.use_fake_user = True
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, act)
    arm.animation_data.action = None
    return act


Z = (0, 0, 0)
clip("Idle", 90, {
    "body": [(1, Z, (0, 0, 0)), (45, (2, 0, 0), (0, 0.02, 0)), (90, Z, (0, 0, 0))],
    "head": [(1, Z, None), (30, (0, 0, 10), None), (60, (0, 0, -8), None), (90, Z, None)],
    "tail": [(1, Z, None), (45, (0, 3, 0), None), (90, Z, None)],
})
clip("Talk", 24, {
    # positive X rotation opens the lower beak (checked with test renders)
    "jaw": [(1, Z, None), (4, (46, 0, 0), None), (8, (8, 0, 0), None), (12, (40, 0, 0), None),
            (16, (5, 0, 0), None), (20, (36, 0, 0), None), (24, Z, None)],
    "head": [(1, Z, None), (6, (-6, 0, 4), None), (12, (4, 0, -3), None), (18, (-5, 0, 2), None), (24, Z, None)],
})
clip("Happy", 30, {
    "root": [(1, Z, (0, 0, 0)), (8, Z, (0, 0.12, 0)), (15, Z, (0, 0, 0)), (22, Z, (0, 0.08, 0)), (30, Z, (0, 0, 0))],
    "wing.L": [(1, Z, None), (8, (0, -45, 0), None), (15, Z, None), (22, (0, -35, 0), None), (30, Z, None)],
    "wing.R": [(1, Z, None), (8, (0, 45, 0), None), (15, Z, None), (22, (0, 35, 0), None), (30, Z, None)],
})
clip("Wave", 40, {
    "wing.L": [(1, Z, None), (8, (0, -80, 0), None), (16, (0, -55, 0), None), (24, (0, -80, 0), None),
               (32, (0, -55, 0), None), (40, Z, None)],
    "head": [(1, Z, None), (20, (0, 0, 12), None), (40, Z, None)],
})

# ------------------------------------------------------------------ export
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=out,
    export_format="GLB",
    export_yup=True,
    export_apply=False,
    export_animations=True,
    export_animation_mode="NLA_TRACKS",
    export_skins=True,
    export_morph=True,
    export_morph_normal=False,
)
print(f"[macaw] exported {out}: {len(mesh_obj.data.vertices)} vertices, clips Idle/Talk/Happy/Wave, shape key blink")
