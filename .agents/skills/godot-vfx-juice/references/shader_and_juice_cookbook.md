# Godot 4 Shader & Game-Feel Cookbook (Dark Fantasy)

## 1. `hit_flash.gdshader` (Damage & Parry Flash)
Attach as a `ShaderMaterial` (with `resource_local_to_scene = true`) to each `UnitActor` sprite.

```glsl
shader_type canvas_item;

uniform vec4 flash_color : source_color = vec4(1.0, 0.96, 0.9, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    vec4 tex = texture(TEXTURE, UV);
    vec3 mixed = mix(tex.rgb, flash_color.rgb, flash_amount);
    COLOR = vec4(mixed, tex.a);
}
```

## 2. `telegraph_glow.gdshader` (Parryable Gold vs Unblockable Red Outline)
Supports both outline glow AND integrated `flash_amount` so a single `ShaderMaterial` can drive both telegraph outlines and hit-flash on `UnitActor`.

```glsl
shader_type canvas_item;

uniform vec4 outline_color : source_color = vec4(1.0, 0.91, 0.54, 1.0);
uniform float outline_width : hint_range(0.0, 10.0) = 0.0;
uniform float outline_intensity : hint_range(0.0, 2.5) = 1.4;
uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    vec4 base = texture(TEXTURE, UV);
    vec2 px = TEXTURE_PIXEL_SIZE * outline_width;

    float neighbor_alpha = 0.0;
    if (outline_width > 0.01) {
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(px.x, 0.0)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(-px.x, 0.0)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(0.0, px.y)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(0.0, -px.y)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(px.x, px.y)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(-px.x, px.y)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(px.x, -px.y)).a);
        neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, UV + vec2(-px.x, -px.y)).a);
    }

    float outline_mask = clamp(neighbor_alpha - base.a, 0.0, 1.0);
    vec3 body_rgb = mix(base.rgb, flash_color.rgb, flash_amount);
    vec4 body_col = vec4(body_rgb, base.a);
    vec4 glow_col = vec4(outline_color.rgb * outline_intensity, outline_mask * outline_color.a);

    COLOR = mix(glow_col, body_col, base.a);
}
```

## 3. Safe Hit-Stop Pattern (Godot 4 GDScript)
```gdscript
var _hit_stop_token: int = 0

func trigger_hit_stop(duration_sec: float = 0.06, time_scale: float = 0.05) -> void:
    _hit_stop_token += 1
    var my_token: int = _hit_stop_token
    Engine.time_scale = clampf(time_scale, 0.01, 1.0)
    await get_tree().create_timer(duration_sec, true, false, true).timeout
    if my_token == _hit_stop_token:
        Engine.time_scale = 1.0

func _exit_tree() -> void:
    Engine.time_scale = 1.0
```

## 4. Camera2D Decay Shake Pattern
```gdscript
var _shake_intensity: float = 0.0
var _shake_decay: float = 0.0

func request_shake(intensity: float, duration_sec: float) -> void:
    _shake_intensity = maxf(_shake_intensity, intensity)
    _shake_decay = _shake_intensity / maxf(duration_sec, 0.01)

func _process(delta: float) -> void:
    if _shake_intensity > 0.05:
        camera.offset = Vector2(
            randf_range(-_shake_intensity, _shake_intensity),
            randf_range(-_shake_intensity, _shake_intensity)
        )
        _shake_intensity = maxf(0.0, _shake_intensity - _shake_decay * delta)
    elif camera.offset != Vector2.ZERO:
        camera.offset = Vector2.ZERO
```

## 5. Procedural Key-Pose Motion Presets
- **Idle Breathing:** Looping `Tween` scaling `scale.y` between `1.0` and `1.03` (`1.1s` each way, `TRANS_SINE`, `EASE_IN_OUT`), anchored at feet (`offset.y = -height/2` or bottom-pivot node).
- **Attack Dash:** `position.x` toward target in `0.12s` (`TRANS_EXPO`, `EASE_OUT`) → swap to `strike.png` → emit hit impact → return in `0.20s` (`TRANS_QUAD`, `EASE_IN_OUT`).
- **Hurt Recoil:** Quick horizontal knockback `-22px` in `0.06s` + `flash_amount = 1.0` fading to `0.0` in `0.08s`, then return to home position in `0.14s`.
- **Parry Sparks (`GPUParticles2D`):** `amount = 24`, `lifetime = 0.28`, `explosiveness = 0.92`, `spread = 160.0`, initial velocity `260..520`, gravity `Vector3(0, 600, 0)`, additive color ramp `#FFFFFF -> #FFE98A -> #E86A17 -> transparent`.
- **Guard Break Shards (`GPUParticles2D`):** `amount = 28`, `lifetime = 0.45`, `explosiveness = 0.95`, `spread = 180.0`, angular velocity `-360..360`, color ramp `#FFFFFF -> #66F0FF -> #1E4B7A -> transparent`.
