// Soft shadows without steps in them. three.js looks at 17 fixed spots of its shadow picture, which shows as faint contour lines in a wide, soft edge.
// Here it is 20 spots spread over a disc, and the disc is turned a little differently for every pixel, so the edge simply fades. Call it before anything is drawn.
import { ShaderChunk as chunk } from 'three';
export function softShadows() {
  const n = 'shadowmap_pars_fragment', a = chunk[n].indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = chunk[n].indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'); if (a < 0 || b < a) return;
  chunk[n] = chunk[n].slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
    float turn = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); shadow = 0.;
    for (int i = 0; i < 20; i++) { float away = sqrt((float(i) + .5) / 20.), round_ = float(i) * 2.3999632 + turn; shadow += texture2DCompare(shadowMap, shadowCoord.xy + vec2(cos(round_), sin(round_)) * away * shadowRadius * 1.1 / shadowMapSize, shadowCoord.z); }
    shadow /= 20.;
  ` + chunk[n].slice(b);
}
