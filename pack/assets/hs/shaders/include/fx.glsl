#ifndef HS_FX_GLSL
#define HS_FX_GLSL

// Effect faces: item faces the shader paints itself. Their texture is a 16x16
// marker (tools/gen_ui.py): texel (x, y) is R = 8 + 15x, G = 8 + 15y, B = 254 and
// A = 250 + kind (1 barrier, 2 smoke, 3 slowing field, 4 fire).

float hs_hash(vec3 p) {
    p = fract(p * 0.3183099 + 0.1);
    p *= 17.0;
    return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float hs_noise(vec3 x) {
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hs_hash(i), hs_hash(i + vec3(1, 0, 0)), f.x), mix(hs_hash(i + vec3(0, 1, 0)), hs_hash(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(hs_hash(i + vec3(0, 0, 1)), hs_hash(i + vec3(1, 0, 1)), f.x), mix(hs_hash(i + vec3(0, 1, 1)), hs_hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float hs_fbm(vec3 p) {
    return hs_noise(p) * 0.55 + hs_noise(p * 2.1 + 7.0) * 0.3 + hs_noise(p * 4.3 + 3.0) * 0.15;
}

int hs_fx_kind(vec4 texel) {
    ivec4 t = ivec4(round(texel * 255.0));
    if (t.b == 254 && t.a > 250 && t.a < 255 && (t.r - 8) % 15 == 0 && (t.g - 8) % 15 == 0) {
        return t.a - 250;
    }
    return 0;
}

// Where on the face this fragment is, 0..1: the marker gives the texel, the
// position inside the texel gives the rest.
vec2 hs_fx_uv(vec4 texel, vec2 atlasTexel) {
    vec2 cell = (round(texel.rg * 255.0) - 8.0) / 15.0;
    return (cell + fract(atlasTexel)) / 16.0;
}

// Distance to the nearest edge of a honeycomb, 0 at the edges.
float hs_hex(vec2 p) {
    const vec2 s = vec2(1.0, 1.7320508);
    vec4 c = floor(vec4(p, p - vec2(0.5, 1.0)) / s.xyxy) + 0.5;
    vec4 h = vec4(p - c.xy * s, p - (c.zw + 0.5) * s);
    vec2 q = abs(dot(h.xy, h.xy) < dot(h.zw, h.zw) ? h.xy : h.zw);
    return 0.5 - max(dot(q, s * 0.5), q.x);
}

vec4 hs_barrier(vec2 uv, vec3 pos, vec3 camera, float t) {
    vec3 world = pos + camera;
    vec3 n = normalize(cross(dFdx(pos), dFdy(pos)));
    vec2 p = vec2(abs(n.x) > 0.5 ? world.z : world.x, world.y);
    float edge = hs_hex(p * 1.1);
    float line = 1.0 - smoothstep(0.02, 0.07, edge);
    float cell = hs_noise(vec3(floor(p * 1.1), t * 0.7));
    float scan = smoothstep(0.86, 1.0, fract(p.y * 0.12 - t * 0.35));
    vec2 b = min(uv, 1.0 - uv);
    float rim = 1.0 - smoothstep(0.0, 0.05, min(b.x, b.y));
    float near = 1.0 - smoothstep(1.0, 9.0, length(pos));          // it lights up as you walk up to it
    vec3 colour = mix(vec3(0.16, 0.72, 0.74), vec3(0.80, 1.0, 0.98), clamp(line * 0.6 + scan * 0.6 + rim, 0.0, 1.0));
    float a = 0.20 + 0.10 * cell + line * (0.18 + 0.45 * near) + scan * 0.22 + rim * 0.5;
    return vec4(colour, clamp(a, 0.0, 0.92));
}

// A ball of cloud drawn on the faces of the cube around it. The cube's size and
// place come from how position runs along the face, so any scale works.
vec4 hs_smoke(vec2 uv, vec3 pos, vec3 camera, float t) {
    vec2 du = vec2(dFdx(uv.x), dFdy(uv.x));
    vec2 dv = vec2(dFdx(uv.y), dFdy(uv.y));
    vec3 px = dFdx(pos);
    vec3 py = dFdy(pos);
    float det = du.x * dv.y - du.y * dv.x;
    if (abs(det) < 1e-12) {
        return vec4(0.0);
    }
    vec3 T = (px * dv.y - py * dv.x) / det;
    vec3 B = (py * du.x - px * du.y) / det;
    vec3 n = normalize(cross(T, B));
    if (dot(n, pos) > 0.0) {
        n = -n;
    }
    float r = length(T) * 0.5;
    vec3 c = pos - (uv.x - 0.5) * T - (uv.y - 0.5) * B - n * r;
    vec3 dir = normalize(pos);
    float b = dot(dir, c);
    float h = r * r * 0.97 - (dot(c, c) - b * b);
    if (h < 0.0) {
        return vec4(0.0);
    }
    vec3 s = (dir * (b - sqrt(h)) - c) / r;                        // on the ball, unit sized
    float swirl = hs_fbm(s * 3.2 + vec3(t * 0.12, -t * 0.08, t * 0.05) + hs_fbm(s * 2.0 - t * 0.06) * 1.6);
    vec3 colour = mix(vec3(0.17, 0.15, 0.27), vec3(0.66, 0.62, 0.86), smoothstep(0.25, 0.75, swirl));
    colour *= 0.72 + 0.28 * s.y;
    float rim = 1.0 - smoothstep(0.0, 0.30, sqrt(h) / r);
    return vec4(mix(colour, vec3(0.80, 0.74, 1.0), rim * 0.55), 1.0);
}

vec4 hs_ground(int kind, vec2 uv, vec3 pos, vec3 camera, float t) {
    vec2 q = uv * 2.0 - 1.0;
    float d = length(q);
    vec3 w = pos + camera;
    float n = hs_fbm(vec3(w.xz * (kind == 4 ? 1.1 : 0.6), t * (kind == 4 ? 1.6 : 0.35)));
    float edge = 1.0 - smoothstep(0.90 - 0.12 * n, 0.98 - 0.12 * n, d);
    float ring = smoothstep(0.80, 0.90, d + 0.08 * n);
    if (kind == 4) {
        vec3 hot = mix(vec3(0.72, 0.10, 0.03), vec3(1.0, 0.86, 0.36), smoothstep(0.35, 0.78, n + 0.12 * sin(t * 7.0 + d * 8.0)));
        return vec4(hot + ring * 0.25, edge * (0.62 + 0.36 * n));
    }
    vec3 cold = mix(vec3(0.24, 0.18, 0.46), vec3(0.72, 0.66, 1.0), smoothstep(0.4, 0.72, n));
    return vec4(cold + ring * 0.3, edge * (0.42 + 0.35 * n + 0.2 * ring));
}

vec4 hs_fx(int kind, vec2 uv, vec3 pos, vec3 camera, float t) {
    if (kind == 1) return hs_barrier(uv, pos, camera, t);
    if (kind == 2) return hs_smoke(uv, pos, camera, t);
    return hs_ground(kind, uv, pos, camera, t);
}

#endif
