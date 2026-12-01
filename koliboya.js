// Боята на нашите коли (v8): лак (clearcoat) + лек отблясък по горните ръбове (покрив, рамене) —
// нощем тъмната кола не се слива с асфалта. Един материал на модел (споделя се от всички копия в трафика).
export function koliBoya(THREE, src, map, normalMap, stara = false) {   // по подразбиране — мекият лак (C4, приет); stara — боята от v8
  const m = new THREE.MeshPhysicalMaterial({ name: 'nash_koli_boya', color: src.color.clone(), map, normalMap, roughness: stara ? 0.28 : 0.42, metalness: 0.02, clearcoat: stara ? 1.0 : 0.7, clearcoatRoughness: stara ? 0.1 : 0.32 });
  m.onBeforeCompile = sh => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 nV = normalize(normal); float fr = pow(1.0 - clamp(dot(nV, normalize(vViewPosition)), 0.0, 1.0), 2.2);
        vec3 nW = normalize((vec4(nV, 0.0) * viewMatrix).xyz); float up = smoothstep(0.15, 0.9, nW.y);
        ${stara ? 'outgoingLight += vec3(0.30, 0.33, 0.40) * fr * up + diffuseColor.rgb * 0.08 * up;' : 'outgoingLight += mix(diffuseColor.rgb, vec3(0.62, 0.68, 0.8), 0.45) * 0.42 * fr * up + diffuseColor.rgb * 0.1;'} }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => stara ? 'nash_koli_boya_v8' : 'nash_koli_boya_v12';
  return m;
}
