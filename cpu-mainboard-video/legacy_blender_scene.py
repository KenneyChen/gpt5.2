import bpy, math, os
from mathutils import Vector

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

FPS = 24
END = 288  # 12 seconds
bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'
bpy.context.scene.display.shading.light = 'STUDIO'
bpy.context.scene.display.shading.color_type = 'MATERIAL'
bpy.context.scene.display.shading.show_shadows = True
bpy.context.scene.display.shading.show_cavity = True
bpy.context.scene.display.shading.cavity_type = 'WORLD'
bpy.context.scene.display.shading.background_type = 'WORLD'
bpy.context.scene.render.resolution_x = 960
bpy.context.scene.render.resolution_y = 540
bpy.context.scene.render.resolution_percentage = 100
bpy.context.scene.render.film_transparent = False
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.filepath = '/workspace/render/frame_'
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = END

def mat(name, color, metallic=0.0, rough=0.45, emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metallic; bs.inputs['Roughness'].default_value=rough
    if emission:
        bs.inputs['Emission Color'].default_value=(*emission,1); bs.inputs['Emission Strength'].default_value=2.5
    return m

green=mat('PCB green',(0.025,0.16,0.09),0.1,0.3)
edge=mat('PCB edge',(0.04,0.35,0.18),0.1,0.35)
black=mat('Socket dark',(0.008,0.01,0.015),0.1,0.25)
gold=mat('Gold contacts',(0.9,0.48,0.06),0.8,0.2)
silver=mat('Metal',(0.35,0.4,0.45),0.8,0.22)
cyan=mat('Guide glow',(0.02,0.65,0.95),0.2,0.25,(0.02,0.65,0.95))
white=mat('Label',(0.85,0.95,1.0),0,0.35)

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod=o.modifiers.new('Soft edges','BEVEL'); mod.width=bevel; mod.segments=3
    o.data.materials.append(material); return o

def cyl(name, loc, radius, depth, material, vertices=32, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot or (0,0,0))
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

def text_obj(body, loc, size=0.22, color=white, rot=(math.radians(68),0,0)):
    cu=bpy.data.curves.new(body,'FONT'); cu.body=body; cu.align_x='CENTER'; cu.size=size; cu.extrude=0.008
    o=bpy.data.objects.new(body,cu); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(color); return o

# board and decorative traces
board=cube('Motherboard',(0,0,0),(5.7,3.6,0.18),green,0.18)
for x in [-4.5,-3.2,3.2,4.5]: cyl('Mounting hole',(x, y:=0,0.22),0.18,0.05,black,32)
for i in range(-4,5): cube('Trace',(i*0.9, -2.6,0.21),(0.04,0.55,0.015),edge)
for i in range(-3,4): cube('Trace',(4.6, i*0.7,0.21),(0.55,0.035,0.015),edge)

# socket body and opening
socket=cube('CPU socket',(0,0,0.35),(2.55,1.8,0.18),black,0.08)
opening=cube('Socket opening',(0,0,0.56),(2.2,1.45,0.05),mat('Socket inside',(0.025,0.035,0.04),0,0.3),0.03)
# rows of socket contact pins
for x in [(-2.0+i*0.22) for i in range(19)]:
    for y in [(-1.25+j*0.22) for j in range(12)]:
        cyl('Contact pin',(x,y,0.66),0.027,0.13,gold,10)
# socket rim and hinge
for loc,sc in [((0,1.62,0.72),(2.55,0.10,0.10)),((0,-1.62,0.72),(2.55,0.10,0.10)),((2.35,0,0.72),(0.10,1.62,0.10)),((-2.35,0,0.72),(0.10,1.62,0.10))]: cube('Socket rim',loc,sc,silver,0.03)

# CPU package, parent for components
cpu=cube('CPU',(0,0,3.3),(2.12,1.35,0.22),black,0.12)
top=cube('CPU heat spreader',(0,0,3.55),(1.95,1.18,0.08),silver,0.08); top.parent=cpu; top.location=(0,0,0.30)
label=cube('CPU label',(0,0,3.65),(0.95,0.48,0.018),black,0.03); label.parent=cpu; label.location=(0,0,0.40)
text=text_obj('CPU',(0,0,3.68),0.34,white,rot=(0,0,0)); text.parent=cpu; text.location=(0,0,0.44); text.rotation_euler=(0,0,0)
# gold pads on bottom visible during descent
for x in [(-1.75+i*0.22) for i in range(17)]:
    for y in [(-1.0+j*0.22) for j in range(10)]:
        pad=cube('Gold contact',(x,y,3.04),(0.065,0.065,0.018),gold,0.01); pad.parent=cpu; pad.location=(x,y,-0.27)
# alignment notch at one corner: cyan triangle-like marker
notch=cube('Alignment notch',(1.55,-0.93,3.58),(0.22,0.10,0.09),cyan,0.04); notch.parent=cpu; notch.location=(1.55,-0.93,0.28)

# lever, animated rotate about hinge point
hinge=cyl('Lever hinge',(2.72,0,0.9),0.18,3.0,silver,32,rot=(0,math.radians(90),0))
lever=cube('Socket lever',(2.72,0,1.55),(0.12,1.5,0.11),silver,0.06)
lever.rotation_euler[0]=math.radians(-55)
lever.keyframe_insert('rotation_euler',index=0,frame=1); lever.keyframe_insert('rotation_euler',index=0,frame=216)
lever.rotation_euler[0]=math.radians(18); lever.keyframe_insert('rotation_euler',index=0,frame=264); lever.keyframe_insert('rotation_euler',index=0,frame=288)

# CPU animation: hover, align, lower, lock
cpu.location=(0,0,0)
cpu.keyframe_insert('location',frame=1)
cpu.location=(0.0,0.0,0.0); cpu.keyframe_insert('location',frame=48)
cpu.location=(0.0,0.0,-1.3); cpu.keyframe_insert('location',frame=144)
cpu.location=(0.0,0.0,-1.8); cpu.keyframe_insert('location',frame=204)
cpu.location=(0.0,0.0,-1.82); cpu.keyframe_insert('location',frame=288)
for fc in cpu.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation='BEZIER'

# arrows / guides as glowing rods showing alignment
guide=cyl('Alignment guide',(0,0,2.05),0.035,2.5,cyan,16)
guide.scale=(1,1,1); guide.keyframe_insert('scale',frame=48); guide.scale=(1,1,0.01); guide.keyframe_insert('scale',frame=180)

# explanatory 3D labels in scene
text_obj('CPU',(-3.7,0,4.0),0.34)
text_obj('SOCKET',(3.25,0,1.0),0.28)
text_obj('GOLD CONTACTS',(0,-2.5,0.85),0.24)
text_obj('ALIGNMENT NOTCH',(1.3,-2.5,2.1),0.22)

# Camera and lights
bpy.ops.object.camera_add(location=(8.8,-10.8,9.4))
cam=bpy.context.object; bpy.context.scene.camera=cam
def track(obj, point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
track(cam,(0,0,0.9)); cam.data.lens=52
bpy.ops.object.light_add(type='AREA', location=(1,-3,11)); bpy.context.object.data.energy=1300; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=6
bpy.ops.object.light_add(type='AREA', location=(-7,-2,5)); bpy.context.object.data.energy=900; bpy.context.object.data.size=5
track(bpy.context.object,(0,0,1))
bpy.ops.object.light_add(type='AREA', location=(6,6,5)); bpy.context.object.data.energy=1100; bpy.context.object.data.size=4
track(bpy.context.object,(0,0,1))

# world
bpy.context.scene.world.color=(0.004,0.008,0.015)
bpy.context.scene.view_settings.look='AgX - Medium High Contrast'

# Title cards as 3D text at start/end
title=text_obj('CPU TO MOTHERBOARD', (0,1.8,5.4),0.36,white,rot=(0,0,0))
title.keyframe_insert('scale',frame=1); title.scale=(1,1,1); title.keyframe_insert('scale',frame=24)

os.makedirs('/workspace/render',exist_ok=True)
bpy.context.scene.render.filepath='/workspace/render/frame_'
bpy.ops.render.render(animation=True)
