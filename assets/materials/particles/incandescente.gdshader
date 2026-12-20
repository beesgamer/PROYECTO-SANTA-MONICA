shader_type spatial;
// Chispas, pavesas y trazadoras: emiten su propia luz y se suman a lo que hay detrás.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform float energia = 6.0;

void fragment() {
	ALBEDO = COLOR.rgb * energia;
	ALPHA = COLOR.a;
}
