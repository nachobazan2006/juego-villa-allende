class_name Melee
## Zona de golpe cuerpo a cuerpo. Los blancos son cuerpos con take_hit(hit: Hit).

const NPC_LAYER := 8
const CHEST_Y := 1.25


## Cuerpos alcanzados por el golpe (sin repetir los de `already`), sin atravesar paredes.
static func targets(from: CharacterBody3D, forward: Vector3, def: AttackDef, mask: int, already: Array[Node3D]) -> Array[Node3D]:
	var out: Array[Node3D] = []
	var space := from.get_world_3d().direct_space_state
	var chest := from.global_position + Vector3.UP * CHEST_Y
	var sphere := SphereShape3D.new()
	sphere.radius = def.radius
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = sphere
	q.transform = Transform3D(Basis.IDENTITY, chest + forward * def.reach)
	q.collision_mask = mask
	q.exclude = [from.get_rid()]
	for r in space.intersect_shape(q, 8):
		var body := r["collider"] as Node3D
		if body == null or body in already or not body.has_method("take_hit"):
			continue
		var ray := PhysicsRayQueryParameters3D.create(chest, body.global_position + Vector3.UP * CHEST_Y, CellBuilder.WORLD_LAYER)
		if space.intersect_ray(ray).is_empty():
			out.append(body)
	return out


## Hacia dónde pegar: al blanco más cercano que esté más o menos adelante; si no hay, `fallback`.
static func aim(from: CharacterBody3D, fallback: Vector3, mask: int, max_dist := 2.2) -> Vector3:
	var sphere := SphereShape3D.new()
	sphere.radius = max_dist
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = sphere
	q.transform = Transform3D(Basis.IDENTITY, from.global_position + Vector3.UP * CHEST_Y)
	q.collision_mask = mask
	q.exclude = [from.get_rid()]
	var best := fallback
	var best_d := INF
	for r in from.get_world_3d().direct_space_state.intersect_shape(q, 16):
		var body := r["collider"] as Node3D
		if body == null or not body.has_method("take_hit"):
			continue
		# de un auto cuenta el punto más cercano de la carrocería, no el centro
		var spot := (body as Car).nearest(from.global_position) if body is Car else body.global_position
		var to := spot - from.global_position
		to.y = 0.0
		var d := to.length()
		if d > 0.05 and d < best_d and fallback.dot(to / d) > 0.35:
			best_d = d
			best = to / d
	return best
