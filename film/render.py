import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
s.render.resolution_x=640
s.render.resolution_y=360
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=72
s.world=bpy.data.worlds.new('World')
s.world.color=(0.08,0.12,0.2)
def mat(name,c):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;n.clear()
 e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1)
 o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
def ball(name,loc,scale,c):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat(name,c));return o
body=ball('Original ocean spirit',(0,0,0),(1.1,.45,.55),(.08,.55,.75))
eye=ball('Eye',(.55,-.38,.15),(.09,.06,.11),(.015,.025,.05));eye.parent=body;eye.matrix_parent_inverse=body.matrix_world.inverted()
for f in (1,36,72):
 body.location.z=.35*math.sin((f-1)/71*math.tau);body.location.x=(f-36)/45;body.keyframe_insert(data_path='location',frame=f)
for i in range(12):
 ball('Bubble',(math.sin(i*2)*3,.7,math.cos(i*1.7)*1.5),(.05,.05,.05),(.35,.8,.85))
bpy.ops.object.camera_add(location=(0,-8,1))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=7;s.camera=cam
s.render.image_settings.file_format='PNG';s.render.filepath='//frames/'
s.render.filepath='/tmp/film-frames/frame_'
bpy.ops.render.render(animation=True)
