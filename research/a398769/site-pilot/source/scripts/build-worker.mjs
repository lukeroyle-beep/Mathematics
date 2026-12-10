// Build the Sites ESM entry point from the existing dashboard output.
// Only the listed public-facing asset families enter the private Worker.
import {readFileSync, readdirSync, mkdirSync, writeFileSync, renameSync} from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const dashboard = path.join(root, 'dashboard');
const dist = path.join(root, 'dist');
execFileSync('python3', ['-B', path.join(root,'scripts/check-pilot-inputs.py')]);
const assets = {};
const files = /^(?:index\.html|styles\.css|(?:app|core|research-status)\.js|data\/(?:mac-snapshot|research)\.json|evidence\/(?:[a-z0-9-]+|objects\/[0-9a-f]{64})\.json|reviews\/\d{4}-\d{2}-\d{2}(?:-[a-z0-9-]+)?\/(?:controls\.json|independent-controls\.json|update\.json|proof\.txt))$/;
const mime = {'.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.json':'application/json', '.txt':'text/plain'};
function collect(relative) {
  for (const entry of readdirSync(path.join(dashboard, relative), {withFileTypes:true})) {
    const name = path.posix.join(relative, entry.name);
    if (entry.isDirectory()) { collect(name); continue; }
    if (!entry.isFile() || !files.test(name)) throw Error('Unregistered Site asset: ' + name);
    assets['/' + name] = [mime[path.extname(name)] + '; charset=utf-8', readFileSync(path.join(dashboard, name), 'utf8')];
  }
}
collect('');
const config = JSON.parse(readFileSync(path.join(root,'.openai/hosting.json')));
if (config.project_id !== 'appgprj_6b0fe2005e4c8191982e890b4127db58' || config.static ||
    !config.capabilities?.includes('mcp')) throw Error('Invalid private Site build manifest');
const owner = readFileSync(path.join(root,'.openai/research-owner.sha256'),'utf8').trim();
if (!/^[a-f0-9]{64}$/.test(owner)) throw Error('Missing pinned Site owner');
const handler = readFileSync(path.join(root,'worker/handler.js'),'utf8');
const core = assets['/core.js'][1];
const status = assets['/research-status.js'][1].replace(/^import [^\n]+ from '\.\/core\.js';\n/, '');
const output = [core, status, handler, 'const siteAssets = ' + JSON.stringify(assets) + ';',
  'export default makeSite(siteAssets, ' + JSON.stringify(owner) + ', researchStatus);'].join('\n');
// No raw status or source can be served as a static asset ahead of the identity check.
mkdirSync(dist, {recursive:true});
if (readdirSync(dist).some(name => name !== 'server')) throw Error('Unexpected file in Worker output');
const server = path.join(dist,'server');
mkdirSync(server,{recursive:true});
if (readdirSync(server).some(name => !['index.js', 'index.js.tmp'].includes(name))) throw Error('Unexpected server file');
writeFileSync(path.join(server,'index.js.tmp'),output);
renameSync(path.join(server,'index.js.tmp'),path.join(server,'index.js'));
const built = (await import(pathToFileURL(path.join(server,'index.js')))).default;
const denied = await built.fetch(new Request('https://fixture.invalid/mcp', {method:'POST'}));
if (denied.status !== 403) throw Error('Packaged entry point failed the anonymous access check');
