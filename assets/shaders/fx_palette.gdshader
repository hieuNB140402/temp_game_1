shader_type canvas_item;
// An effect sheet stored as colour numbers, one byte a pixel (FxFlip: sheet.json meta "palette"): the picture is the palette's, exactly, in a quarter of the memory.
uniform sampler2D palette : filter_nearest;
varying vec4 tint;

void vertex() { tint = COLOR; }

void fragment() { COLOR = texelFetch(palette, ivec2(int(texture(TEXTURE, UV).r * 255.0 + 0.5), 0), 0) * tint; }
