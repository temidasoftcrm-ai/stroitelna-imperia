// meshopt_glb.mjs — сгъстява НАШИТЕ GLB (EXT_meshopt_compression БЕЗ квантизация, както _source/compress-heavy.mjs):
//   node blender/meshopt_glb.mjs <вход.glb> <изход.glb> [...]   (по двойки)
import { execSync } from 'child_process'; import { join } from 'path';
const G = join(execSync('npm root -g').toString().trim(), '@gltf-transform/cli/node_modules');
const { NodeIO } = await import(join(G, '@gltf-transform/core/dist/index.modern.js'));
const { ALL_EXTENSIONS, EXTMeshoptCompression } = await import(join(G, '@gltf-transform/extensions/dist/index.modern.js'));
const { reorder } = await import(join(G, '@gltf-transform/functions/dist/functions.modern.js'));
const { MeshoptDecoder, MeshoptEncoder } = await import(join(G, 'meshoptimizer/index.js'));
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) {
  const doc = await io.read(a[i]); doc.setLogger({ debug() {}, info() {}, warn() {}, error: console.error });
  await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
  await io.write(a[i + 1], doc); console.log(a[i + 1]);
}
