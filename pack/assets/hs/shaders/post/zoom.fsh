#version 330
#extension GL_ARB_separate_shader_objects : require

// Aiming: the middle of the picture, magnified (tools/gen_ui.py makes a
// post effect for every zoom a gun has).

uniform sampler2D InSampler;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};

layout(std140) uniform ZoomConfig {
    float Zoom;
};

layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;

void main() {
    vec2 at = (texCoord - 0.5) / Zoom + 0.5;
    vec3 c = texture(InSampler, at).rgb;
    // win back some of the edge the magnifying softens
    vec2 px = 0.75 / InSize;
    vec3 around = (texture(InSampler, at + vec2(px.x, 0.0)).rgb + texture(InSampler, at - vec2(px.x, 0.0)).rgb + texture(InSampler, at + vec2(0.0, px.y)).rgb + texture(InSampler, at - vec2(0.0, px.y)).rgb) * 0.25;
    fragColor = vec4(clamp(c + (c - around) * min(1.2, Zoom - 1.0), 0.0, 1.0), 1.0);
}
