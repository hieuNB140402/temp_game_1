class_name UnitPlaceholder
extends RefCounted
## The coloured polygon stand-in a unit without art shows (see UnitActor): one tint and one tilt per pose.

const POSE_COLORS: Dictionary = {
	"idle": Color(0.84, 0.86, 0.90), "telegraph": Color(1.0, 0.85, 0.42), "strike": Color(1.0, 0.48, 0.28),
	"parry_dodge": Color(0.35, 0.88, 0.96), "hurt": Color(0.95, 0.25, 0.30), "defeated": Color(0.32, 0.30, 0.36, 0.75),
}
const TRANSFORMS: Dictionary = {   # [body rotation, weapon rotation, body drop]
	"telegraph": [-0.14, -0.75, 0.0], "strike": [0.18, 1.05, 0.0],
	"parry_dodge": [-0.08, 0.45, 0.0], "hurt": [-0.22, 0.0, 0.0], "defeated": [-0.85, 0.0, 75.0],
}


static func apply(body: Node2D, torso: Polygon2D, weapon: Polygon2D, base_tint: Color, pose_name: String) -> void:
	var pose_tint: Color = POSE_COLORS.get(pose_name, Color.WHITE)
	torso.color = base_tint.lerp(pose_tint, 0.35)
	var xf: Array = TRANSFORMS.get(pose_name, [0.0, 0.0, 0.0])
	body.rotation = float(xf[0])
	weapon.rotation = float(xf[1])
	body.position = Vector2(0.0, float(xf[2]))
