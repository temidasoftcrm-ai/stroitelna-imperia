// Уникална сграда от uni_geo.py → *_web.glb (meshopt, вграден атлас + нощна карта, emissiveFactor 0 — играта я пали)
//   node nash_uni_pack.mjs <вход.glb> <атлас.webp> <нощ.webp> <изход.glb> [--nd] [--alfa]     --nd: нощта е nightdata (empirenight.js); --alfa: прозрачна решетка, двустранна
import { join } from 'path'; import { execSync } from 'child_process'; import { readFileSync, unlinkSync } from 'fs';
const G = join(execSync('npm root -g').toString().trim(), '@gltf-transform/cli/node_modules');
const { NodeIO } = await import(join(G, '@gltf-transform/core/dist/index.modern.js'));
const { ALL_EXTENSIONS } = await import(join(G, '@gltf-transform/extensions/dist/index.modern.js'));
const { MeshoptDecoder, MeshoptEncoder } = await import(join(G, 'meshoptimizer/index.js')); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [src, atl, nd, out, ...f] = process.argv.slice(2), doc = await io.read(src), m = doc.getRoot().listMaterials()[0];
const tx = (n, p) => doc.createTexture(n).setImage(new Uint8Array(readFileSync(p))).setMimeType('image/webp');
m.setBaseColorTexture(tx('atlas', atl)).setBaseColorFactor([1, 1, 1, 1]).setEmissiveTexture(tx(f.includes('--nd') ? 'nightdata' : 'nosht', nd)).setEmissiveFactor([0, 0, 0]).setMetallicFactor(0).setRoughnessFactor(0.8);
if (f.includes('--alfa')) m.setAlphaMode('MASK').setAlphaCutoff(0.4).setDoubleSided(true); else m.setAlphaMode('OPAQUE').setDoubleSided(false);
doc.createExtension(ALL_EXTENSIONS.find(e => e.EXTENSION_NAME === 'EXT_texture_webp')).setRequired(true);
await io.write(out + '.tmp.glb', doc); execSync(`gltf-transform meshopt "${out}.tmp.glb" "${out}" --level medium`); unlinkSync(out + '.tmp.glb'); console.log('ok', out);
