// Боята на нашите коли (v8): лак (clearcoat) + лек отблясък по горните ръбове (покрив, рамене) —
// нощем тъмната кола не се слива с асфалта. Един материал на модел (споделя се от всички копия в трафика).
export function koliBoya(THREE, src, map, normalMap, stara = false) {   // по подразбиране — мекият лак (C4, приет); stara — боята от v8
  const m = new THREE.MeshPhysicalMaterial({ name: 'nash_koli_boya', color: src.color.clone(), map, normalMap, roughness: stara ? 0.28 : 0.42, metalness: 0.02, clearcoat: stara ? 1.0 : 0.7, clearcoatRoughness: stara ? 0.1 : 0.32 });
  const fin = src.userData && src.userData.finish;   // видът на боята от модела (extras): металик / перла / мат — без него боята е както досега
  if (fin === 'metalik') Object.assign(m, { metalness: 0.45, roughness: 0.3, clearcoat: 1.0, clearcoatRoughness: 0.08 });
  else if (fin === 'perla') Object.assign(m, { metalness: 0.12, roughness: 0.28, clearcoat: 1.0, clearcoatRoughness: 0.05, sheen: 0.6, sheenColor: new THREE.Color(0xfff0e0), sheenRoughness: 0.4 });
  else if (fin === 'mat') Object.assign(m, { metalness: 0.05, roughness: 0.85, clearcoat: 0.0 });
  m.onBeforeCompile = sh => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 nV = normalize(normal); float fr = pow(1.0 - clamp(dot(nV, normalize(vViewPosition)), 0.0, 1.0), 2.2);
        vec3 nW = normalize((vec4(nV, 0.0) * viewMatrix).xyz); float up = smoothstep(0.15, 0.9, nW.y);
        ${stara ? 'outgoingLight += vec3(0.30, 0.33, 0.40) * fr * up + diffuseColor.rgb * 0.08 * up;' : 'outgoingLight += mix(diffuseColor.rgb, vec3(0.62, 0.68, 0.8), 0.45) * 0.42 * fr * up + diffuseColor.rgb * 0.1;'} }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => (stara ? 'nash_koli_boya_v8' : 'nash_koli_boya_v12') + (fin ? '_' + fin : '');
  return m;
}
