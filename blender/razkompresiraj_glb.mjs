// razkompresiraj_glb.mjs — маха meshopt от GLB (само за рендера на колажите: Blender не чете EXT_meshopt_compression)
//   node blender/razkompresiraj_glb.mjs <вход.glb> <изход.glb> [...]   (по двойки)
import { execSync } from 'child_process'; import { join } from 'path';
const G = join(execSync('npm root -g').toString().trim(), '@gltf-transform/cli/node_modules');
const { NodeIO } = await import(join(G, '@gltf-transform/core/dist/index.modern.js'));
const { ALL_EXTENSIONS } = await import(join(G, '@gltf-transform/extensions/dist/index.modern.js'));
const { MeshoptDecoder } = await import(join(G, 'meshoptimizer/index.js')); await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const d = await io.read(a[i]); for (const e of d.getRoot().listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose(); await io.write(a[i + 1], d); console.log(a[i + 1]); }
