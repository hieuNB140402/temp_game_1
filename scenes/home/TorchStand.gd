class_name TorchStand
extends TextureRect
## The one Torch on the plinth of its board (owner, 2026-12-26: a number says how many, not five torches): burning while any is left, burnt out at none
## (Torches; art_src/ui_icons/make_torches.py). A still picture, as every resource; `flare` when the ad lights them again.

const ART: Vector2 = Vector2(96.0, 144.0)

var burns: bool = true


## `px`: screen points an art pixel takes.
func setup(px: float) -> TorchStand:
	name = "Torch"
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = ART * px
	pivot_offset = size * Vector2(0.5, 1.0)
	UiKit.crisp(self)
	burns = false
	burn(true)
	return self


func burn(on: bool) -> void:
	if on == burns: return
	burns = on
	texture = load("res://assets/sprites/ui/torch/%s.png" % ("lit" if on else "spent")) as Texture2D


func flare() -> void:
	burn(true)
	UiMotion.pulse(self, 0.12)
