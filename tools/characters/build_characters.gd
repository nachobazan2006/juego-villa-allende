extends SceneTree
## Convierte avatares y animaciones de Microsoft Rocketbox (MIT) a recursos livianos del juego:
## game/characters/<id>.scn (malla + esqueleto + texturas de 256 px) y anims.res (idle, walk, run).
##   Godot --headless --path game --script ../tools/characters/build_characters.gd -- <carpeta con .fbx y .tga>

const TEX := 256
const AVATARS := {"male_09": ["Male_Adult_09.fbx", "m017"], "male_10": ["Male_Adult_10.fbx", "m024"],
	"male_02": ["Male_Adult_02.fbx", "m003"], "male_04": ["Male_Adult_04.fbx", "m006"], "male_14": ["Male_Adult_14.fbx", "m012"],
	"female_01": ["Female_Adult_01.fbx", "f001"], "female_03": ["Female_Adult_03.fbx", "f003"], "female_05": ["Female_Adult_05.fbx", "f005"]}
const CLIPS := {"idle": ["m_idle_neutral_01.max.fbx", 8.0], "walk": ["m_walk_neutral.max.fbx", 20.0], "run": ["m_run_neutral.max.fbx", 24.0],
	"f_idle": ["f_idle_neutral_01.max.fbx", 8.0], "f_walk": ["f_walk_neutral.max.fbx", 20.0], "f_run": ["f_run_neutral.max.fbx", 24.0]}

var _src := ""


func _initialize() -> void:
	_src = OS.get_cmdline_user_args()[0]
	var bones: PackedStringArray = []
	for id: String in AVATARS:
		bones = _avatar(id, AVATARS[id][0], AVATARS[id][1])
	var lib := AnimationLibrary.new()
	for c: String in CLIPS:
		lib.add_animation(c, _clip(CLIPS[c][0], CLIPS[c][1], bones))
	print("anims: ", ResourceSaver.save(lib, "res://characters/anims.res", ResourceSaver.FLAG_COMPRESS))
	quit()


func _load(file: String) -> Node:
	var d := FBXDocument.new()
	var s := FBXState.new()
	d.append_from_file(_src.path_join(file), s)
	return d.generate_scene(s)


func _texture(file: String) -> ImageTexture:
	var im := Image.load_from_file(_src.path_join(file))
	im.resize(TEX, TEX, Image.INTERPOLATE_LANCZOS)
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


func _avatar(id: String, file: String, prefix: String) -> PackedStringArray:
	var scene := _load(file)
	var skel := scene.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var mi := skel.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var src := mi.mesh as ArrayMesh
	var im := ImporterMesh.new()
	for i in src.get_surface_count():
		var part := src.surface_get_material(i).resource_name.get_slice("_", 1)
		var m := StandardMaterial3D.new()
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
		m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		m.albedo_texture = _texture("%s_%s_color.tga" % [prefix, part])
		if part == "opacity":
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			m.alpha_scissor_threshold = 0.4
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
		var arr := src.surface_get_arrays(i)
		# sólo lo que se usa: algún avatar trae un segundo juego de UV y datos extra con los que la malla sale vacía
		for k: int in [Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
			arr[k] = null
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, m, part)
	im.generate_lods(25.0, 60.0, [])
	var out := Skeleton3D.new()
	out.name = "Esqueleto"
	var names: PackedStringArray = []
	for i in skel.get_bone_count():
		out.add_bone(skel.get_bone_name(i))
		names.append(skel.get_bone_name(i))
	for i in skel.get_bone_count():
		out.set_bone_parent(i, skel.get_bone_parent(i))
		out.set_bone_rest(i, skel.get_bone_rest(i))
	out.reset_bone_poses()
	var body := MeshInstance3D.new()
	body.name = "Cuerpo"
	body.mesh = im.get_mesh()
	body.skin = mi.skin
	out.add_child(body)
	body.owner = out
	body.skeleton = NodePath("..")  # desde 4.6 no viene por defecto
	var ps := PackedScene.new()
	ps.pack(out)
	print(id, ": ", ResourceSaver.save(ps, "res://characters/%s.scn" % id, ResourceSaver.FLAG_COMPRESS))
	return names


## Hornea rotaciones por hueso a `fps`; el avance queda afuera (lo da el CharacterBody3D). Sin huesos de la cara.
func _clip(file: String, fps: float, bones: PackedStringArray) -> Animation:
	var scene := _load(file)
	var skel := scene.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var src := (scene.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer).get_animation("Take 001")
	var out := Animation.new()
	out.length = src.length
	out.loop_mode = Animation.LOOP_LINEAR
	var n := roundi(src.length * fps)
	for b in bones:
		var i := skel.find_bone(b)
		if i < 0 or _is_face(skel, i):
			continue
		var from := src.find_track("Skeleton3D:" + b, Animation.TYPE_ROTATION_3D)
		var t := out.add_track(Animation.TYPE_ROTATION_3D)
		out.track_set_path(t, "Esqueleto:" + b)
		if from < 0:
			out.rotation_track_insert_key(t, 0.0, skel.get_bone_rest(i).basis.get_rotation_quaternion())
			continue
		for k in n + 1:
			var time := src.length * k / n
			out.rotation_track_insert_key(t, time, src.rotation_track_interpolate(from, time))
	var pos := src.find_track("Skeleton3D:Bip01", Animation.TYPE_POSITION_3D)
	var tp := out.add_track(Animation.TYPE_POSITION_3D)
	out.track_set_path(tp, "Esqueleto:Bip01")
	for k in n + 1:
		var time := src.length * k / n
		out.position_track_insert_key(tp, time, Vector3(0, src.position_track_interpolate(pos, time).y, 0))
	return out


func _is_face(skel: Skeleton3D, i: int) -> bool:
	var p := skel.get_bone_parent(i)
	while p >= 0:
		if skel.get_bone_name(p) == "Bip01 Head":
			return true
		p = skel.get_bone_parent(p)
	return false
