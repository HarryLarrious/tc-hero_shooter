#ifndef HS_UI_GLSL
#define HS_UI_GLSL

// Interface glyphs say what they are with their text colour (src/ui/ui.tc):
//   R = 250, B = 200  text on the canvas, in palette colour G
//   R = 250, B = 201  a painted quad on the canvas, style G (hs_style below)
//   R = 250, B = 202  the cursor: follows the camera's look direction
//   R = 250, B = 203  a painted overlay of the whole window, style G (a title)
// The canvas is 360 units tall and as wide as the window; (0, 0) is its middle.
const float HS_CANVAS_H = 360.0;
const float HS_PER_BLOCK = 40.0;         // a text display draws 40 font pixels a block
const float HS_PER_DEGREE = 5.0;         // cursor units a degree of look: menuCursor() uses the same

vec3 hs_palette(int i) {
    if (i == 1) return vec3(0.62, 0.70, 0.78);   // quiet
    if (i == 2) return vec3(0.07, 0.09, 0.14);   // ink
    if (i == 3) return vec3(1.00, 0.42, 0.29);   // coral
    if (i == 4) return vec3(1.00, 0.80, 0.36);   // gold
    if (i == 5) return vec3(0.36, 0.90, 0.78);   // teal
    if (i == 6) return vec3(0.38, 0.44, 0.52);   // off
    return vec3(0.95, 0.97, 1.0);
}

float hs_rand(vec2 p) {
    return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

// Signed distance to a box with its top-right and bottom-left corners cut.
float hs_cut_box(vec2 p, vec2 size, float cut) {
    vec2 q = abs(p - size * 0.5) - size * 0.5;
    float d = max(q.x, q.y);
    d = max(d, ((p.x - size.x) - p.y + cut) * 0.7071);
    return max(d, ((p.y - size.y) - p.x + cut) * 0.7071);
}

// The backdrop: night sky over the dock, long slats of light sliding past,
// drifting motes and a far horizon. It leans a little against the cursor.
vec3 hs_backdrop(vec2 p, vec2 look, float t) {
    vec2 q = p + look * 0.0016;
    vec3 c = mix(vec3(0.035, 0.055, 0.105), vec3(0.09, 0.17, 0.24), smoothstep(0.65, -0.6, q.y));
    c += vec3(0.62, 0.22, 0.12) * exp(-pow((q.y - 0.30) * 5.0, 2.0)) * 0.32;
    for (int i = 0; i < 4; i++) {
        float f = float(i);
        vec2 s = q * (1.0 + f * 0.45) + look * 0.0009 * f;
        float x = s.x + s.y * 0.55 + t * (0.012 + 0.009 * f) + f * 3.7;
        float id = floor(x * (1.3 + f * 0.6));
        float w = fract(x * (1.3 + f * 0.6));
        float r = hs_rand(vec2(id, f));
        float band = step(0.62, r) * smoothstep(0.0, 0.015, w) * (1.0 - smoothstep(0.30 + 0.5 * r, 0.32 + 0.5 * r, w));
        vec3 tint = r > 0.9 ? vec3(1.0, 0.42, 0.29) : r > 0.8 ? vec3(0.36, 0.90, 0.78) : vec3(0.30, 0.44, 0.60);
        c += tint * band * (r > 0.8 ? 0.085 : 0.045);
    }
    vec2 g = (q + vec2(t * 0.008, t * 0.016)) * 16.0;
    float m = hs_rand(floor(g));
    vec2 o = fract(g) - vec2(0.2 + 0.6 * hs_rand(floor(g) + 3.0), 0.2 + 0.6 * hs_rand(floor(g) + 8.0));
    c += vec3(0.8, 0.95, 1.0) * step(0.90, m) * smoothstep(0.045, 0.0, length(o)) * (0.35 + 0.35 * sin(t * 2.0 + m * 90.0));
    return c * (1.0 - 0.45 * dot(p, p));
}

// Paint style `s` at `uv` (0..1, y down) of a quad `size` canvas units big;
// `screen` is the place in the window (-0.5..0.5 of its height from the middle).
vec4 hs_style(int s, vec2 uv, vec2 size, vec2 screen, vec2 look, float t) {
    vec2 p = uv * size;
    if (s == 0) {
        return vec4(hs_backdrop(screen, look, t), 1.0);
    }
    if (s == 20) {                                               // flash: white, faded by the title
        return vec4(1.0);
    }
    if (s == 21) {                                               // scope
        float d = length(screen);
        float ring = smoothstep(0.415, 0.42, d);
        float hair = 1.0 - smoothstep(0.0008, 0.0016, min(abs(screen.x), abs(screen.y)));
        float dot_ = 1.0 - smoothstep(0.0025, 0.004, d);
        float mil = (1.0 - smoothstep(0.004, 0.005, abs(screen.x))) * (1.0 - smoothstep(0.0008, 0.0016, abs(fract(screen.y * 14.0) - 0.5) / 14.0)) * step(0.02, screen.y) * step(screen.y, 0.3);
        vec3 c = mix(vec3(0.0), vec3(1.0, 0.25, 0.18), dot_);
        return vec4(c, max(max(ring, hair * step(0.012, d) * 0.9), max(dot_, mil * 0.8)));
    }
    if (s == 22) {                                               // hurt or low: red at the rim
        return vec4(0.75, 0.05, 0.05, smoothstep(0.30, 0.85, length(screen * vec2(0.62, 1.0))) * 0.75);
    }
    float cut = min(7.0, size.y * 0.32);
    float d = hs_cut_box(p, size, s == 3 ? 10.0 : cut);
    float inside = 1.0 - smoothstep(-0.6, 0.1, d);
    float rim = inside * smoothstep(-1.5, -0.7, d);
    float sheen = smoothstep(0.10, 0.0, abs(fract((p.x + p.y) / (size.x + 90.0) - t * 0.35) - 0.5) - 0.02);
    vec3 fill = vec3(0.07, 0.10, 0.155);
    vec3 edge = vec3(0.27, 0.36, 0.46);
    float a = 0.90;
    if (s == 2 || s == 7) {                                      // hovered, and the big play button
        fill = mix(vec3(0.93, 0.32, 0.20), vec3(1.0, 0.50, 0.30), uv.x) + sheen * (s == 7 ? 0.16 : 0.10);
        edge = vec3(1.0, 0.78, 0.62);
        a = 1.0;
    } else if (s == 3) {                                         // plain panel
        fill = vec3(0.045, 0.065, 0.11);
        edge = vec3(0.16, 0.23, 0.31);
        a = 0.86;
    } else if (s == 5) {                                         // hovered card
        fill = mix(vec3(0.13, 0.20, 0.28), vec3(0.34, 0.15, 0.13), uv.y) + sheen * 0.06;
        edge = vec3(1.0, 0.46, 0.32);
        a = 0.97;
    } else if (s == 4) {                                         // card
        fill = mix(vec3(0.10, 0.145, 0.21), vec3(0.055, 0.075, 0.12), uv.y);
    } else if (s == 6) {                                         // chosen card
        fill = mix(vec3(0.17, 0.19, 0.22), vec3(0.30, 0.22, 0.10), uv.y);
        edge = vec3(1.0, 0.80, 0.36);
        a = 0.97;
    } else if (s == 8) {                                         // can't be pressed
        fill = vec3(0.055, 0.07, 0.10);
        edge = vec3(0.12, 0.15, 0.20);
        a = 0.75;
    } else if (s == 9) {                                         // a rule under a heading
        return vec4(mix(vec3(1.0, 0.42, 0.29), vec3(0.36, 0.90, 0.78), uv.x), (1.0 - uv.x) * 0.9);
    }
    vec3 c = mix(fill, edge, rim);
    if (s == 1) {                                                // a coral tick at a button's left end
        c = mix(c, vec3(1.0, 0.42, 0.29), step(p.x, 2.5) * inside);
    }
    return vec4(c, a * inside);
}

vec2 hs_look(mat4 view) {
    vec3 f = -vec3(view[0][2], view[1][2], view[2][2]);
    return degrees(vec2(atan(-f.x, f.z), asin(clamp(-f.y, -1.0, 1.0))));
}

#endif
