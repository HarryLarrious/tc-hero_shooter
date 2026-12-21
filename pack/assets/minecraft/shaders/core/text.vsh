#version 330
#extension GL_ARB_separate_shader_objects : require

// Vanilla 26.3 text.vsh plus the interface (hs:ui.glsl): marked glyphs of text
// displays at the player's eye are placed straight on a canvas over the window,
// whatever way the camera turns; the cursor glyph goes where the camera looks.

#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
#include <minecraft:fog.glsl>
#include <minecraft:sample_lightmap.glsl>
#endif

#include <minecraft:globals.glsl>
#include <minecraft:dynamictransforms.glsl>
#include <minecraft:projection.glsl>
#include <hs:ui.glsl>

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
layout(location = 3) in ivec2 UV2;
#endif

#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
uniform sampler2D Sampler2;
layout(location = 0) out float sphericalVertexDistance;
layout(location = 1) out float cylindricalVertexDistance;
#endif

layout(location = 2) out vec4 vertexColor;
layout(location = 3) out vec2 texCoord0;
// x: 0 plain, 1 canvas text, 2 painted; y: style. zw: look, in degrees
layout(location = 4) flat out vec4 uiMark;

#ifndef IS_GUI
// Canvas place (y down, from the middle) to clip space, `depth` blocks in front
// of the camera. Up and depth come from ProjMat, so any convention works.
vec4 canvas(vec2 at, float depth) {
    vec2 ndc = at * 2.0 / vec2(HS_CANVAS_H * ScreenSize.x / ScreenSize.y, HS_CANVAS_H);
    vec4 up = ProjMat * vec4(0.0, 1.0, -1.0, 1.0);
    ndc.y *= -sign(up.y / up.w);
    vec4 front = ProjMat * vec4(0.0, 0.0, -depth, 1.0);
    return vec4(ndc, front.z / front.w, 1.0);
}
#endif

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    uiMark = vec4(0.0);
    vec4 tint = Color;
    ivec3 mark = ivec3(round(Color.rgb * 255.0));
    if (mark.r == 250 && mark.b >= 200 && mark.b <= 203) {
#ifdef IS_GUI
        if (mark.b == 203) {
            uiMark = vec4(2.0, float(mark.g), 0.0, 0.0);
        }
#else
        vec2 look = hs_look(ModelViewMat);
        vec2 at = vec2(Position.x, -Position.y) * HS_PER_BLOCK;
        uiMark = vec4(mark.b == 201 ? 2.0 : 1.0, float(mark.g), look);
        if (mark.b == 202) {
            vec2 edge = 0.5 * vec2(HS_CANVAS_H * ScreenSize.x / ScreenSize.y, HS_CANVAS_H);
            at += clamp(look * HS_PER_DEGREE, -edge, edge);
        }
        gl_Position = canvas(at, mark.b == 202 ? 0.06 : 0.25 - clamp(Position.z, -0.1, 0.17));
        if (mark.b != 201) {
            tint = vec4(hs_palette(mark.b == 202 ? 0 : mark.g), Color.a);
        }
#endif
    }

#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
    bool ui = uiMark.x > 0.5;
    sphericalVertexDistance = ui ? 0.0 : fog_spherical_distance(Position);
    cylindricalVertexDistance = ui ? 0.0 : fog_cylindrical_distance(Position);
    vertexColor = ui ? tint : Color * sample_lightmap(Sampler2, UV2);
#else
    vertexColor = tint;
#endif
    texCoord0 = UV0;
}
