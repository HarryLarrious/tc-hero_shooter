#version 330
#extension GL_ARB_separate_shader_objects : require

// Vanilla 26.3 text.fsh plus the painted parts of the interface (hs:ui.glsl).

#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
#include <minecraft:fog.glsl>
#endif

#include <minecraft:globals.glsl>
#include <minecraft:dynamictransforms.glsl>
#include <minecraft:oit.glsl>
#include <hs:ui.glsl>

uniform sampler2D Sampler0;

#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
layout(location = 0) in float sphericalVertexDistance;
layout(location = 1) in float cylindricalVertexDistance;
#endif

layout(location = 2) in vec4 vertexColor;
layout(location = 3) in vec2 texCoord0;
layout(location = 4) flat in vec4 uiMark;

#ifndef OIT_ALPHA_ONLY
layout(location = 0) out vec4 fragColor;
#endif

vec4 calculateFinalColor(vec4 color) {
    #ifdef OIT_ACCUMULATE
    color = sampleColorForAccumulation(color);
    #endif

    #if !defined(IS_SEE_THROUGH) && !defined(IS_GUI)

    #ifdef OIT_ACCUMULATE
    vec4 fogColor = vec4(FogColor.rgb * color.a, FogColor.a);
    #else
    vec4 fogColor = FogColor;
    #endif

    color = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, fogColor);
    #endif

    return color;
}

void main() {
    #ifdef IS_GRAYSCALE
    vec4 texColor = texture(Sampler0, texCoord0).rrrr;
    #else
    vec4 texColor = texture(Sampler0, texCoord0);
    #endif

    vec4 color = texColor * vertexColor * ColorModulator;

    if (uiMark.x > 1.5) {
        // a painted quad: its texture is a 16x16 marker, texel (x, y) = (8 + 15x, 8 + 15y)
        vec2 cell = (round(texColor.rg * 255.0) - 8.0) / 15.0;
        vec2 uv = (cell + fract(texCoord0 * vec2(textureSize(Sampler0, 0)))) / 16.0;
        vec2 unit = vec2(length(vec2(dFdx(texCoord0.x), dFdy(texCoord0.x))), length(vec2(dFdx(texCoord0.y), dFdy(texCoord0.y)))) * vec2(textureSize(Sampler0, 0)) / 16.0;
        vec2 size = HS_CANVAS_H / ScreenSize.y / max(unit, vec2(1e-6));
        vec2 screen = (gl_FragCoord.xy - ScreenSize * 0.5) / ScreenSize.y;
        screen.y *= sign(dFdy(uv.y)) == 0.0 ? 1.0 : sign(dFdy(uv.y));
        color = hs_style(int(uiMark.y + 0.5), uv, size, screen, uiMark.zw, GameTime * 1200.0) * vec4(1.0, 1.0, 1.0, vertexColor.a * ColorModulator.a);
        if (color.a < 0.01) {
            discard;
        }
        #ifdef OIT_ALPHA_ONLY
        executeAlphaOnlyPhase(gl_FragCoord.z, color.a);
        #else
        #ifdef OIT_ACCUMULATE
        color = sampleColorForAccumulation(color);
        #endif
        fragColor = color;
        #endif
        return;
    }

    if (color.a < 0.1) {
        discard;
    }

    #ifdef OIT_ALPHA_ONLY
    executeAlphaOnlyPhase(gl_FragCoord.z, color.a);
    #else
    fragColor = calculateFinalColor(color);
    #endif
}
