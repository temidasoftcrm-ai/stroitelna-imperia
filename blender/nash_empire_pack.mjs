// empire_nash(.glb|_lod1.glb) + атлас (webp) + nightdata (lossless) → *_web.glb (meshopt); emissiveTexture 'nightdata' — чете го empirenight.js
//   node nash_empire_pack.mjs <вход.glb> <атлас.webp> <nightdata.webp> <изход.glb>
import { join } from 'path'; import { execSync } from 'child_process'; import { readFileSync, unlinkSync } from 'fs';
const G = join(execSync('npm root -g').toString().trim(), '@gltf-transform/cli/node_modules');
const { NodeIO } = await import(join(G, '@gltf-transform/core/dist/index.modern.js'));
const { ALL_EXTENSIONS } = await import(join(G, '@gltf-transform/extensions/dist/index.modern.js'));
const { MeshoptDecoder, MeshoptEncoder } = await import(join(G, 'meshoptimizer/index.js')); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [src, atl, nd, out] = process.argv.slice(2), doc = await io.read(src), R = doc.getRoot(), m = R.listMaterials()[0];
const tx = (n, f) => doc.createTexture(n).setImage(new Uint8Array(readFileSync(f))).setMimeType('image/webp');
m.setBaseColorTexture(tx('atlas_empire', atl)).setBaseColorFactor([1, 1, 1, 1]).setEmissiveTexture(tx('nightdata', nd)).setEmissiveFactor([0, 0, 0]).setMetallicFactor(0).setRoughnessFactor(0.8);
await io.write(out + '.tmp.glb', doc); execSync(`gltf-transform meshopt "${out}.tmp.glb" "${out}" --level medium`); unlinkSync(out + '.tmp.glb'); console.log('ok', out);
