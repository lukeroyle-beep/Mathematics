// Sites Dispatch authenticates the caller and supplies the verified identity headers.
// The builder supplies only the fixed Site assets and the private owner's email digest.
const tool = {
  name: 'get_research_status',
  description: 'Read the latest completed run and its verification status, the last receipt-backed review, proof links, milestone count, observation age and last known publication. Null means unknown.',
  inputSchema: {type: 'object', properties: {}, additionalProperties: false},
  annotations: {readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false}
};
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const headers = {'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff'};
function reply(status, body, type = 'text/plain; charset=utf-8') {
  return new Response(body, {status, headers: {...headers, 'Content-Type': type}});
}

async function isOwner(request, expected) {
  const email = request.headers.get('oai-authenticated-user-email')?.trim().toLowerCase();
  const id = request.headers.get('oai-authenticated-user-id')?.trim();
  if (!email || !id || email.includes(',') || id.includes(',')) return false;
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(email));
  return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, '0')).join('') === expected;
}

function dispatch(rpc, status) {
  const id = rpc?.id;
  const failure = (code, message) => ({jsonrpc: '2.0', id: typeof id === 'string' || Number.isSafeInteger(id) ? id : null,
    error: {code, message}});
  if (!object(rpc) || rpc.jsonrpc !== '2.0' || typeof rpc.method !== 'string' ||
      !(typeof id === 'string' || Number.isSafeInteger(id))) return failure(-32600, 'Invalid request');
  let result;
  switch (rpc.method) {
    case 'server/discover':
      result = {supportedVersions: ['2026-07-28'], capabilities: {tools: {}}};
      break;
    case 'tools/list':
      result = {tools: [tool]};
      break;
    case 'tools/call': {
      const p = rpc.params;
      if (!object(p) || p.name !== tool.name) return failure(-32602, 'Unknown tool');
      const args = p.arguments;
      if ((args !== undefined && (!object(args) || Object.keys(args).length)) ||
          Object.keys(p).some(k => !['name', 'arguments', '_meta'].includes(k))) {
        result = {isError: true, content: [{type: 'text', text: 'This tool takes no arguments.'}]};
      } else {
        result = {content: [{type: 'text', text: JSON.stringify(status())}]};
      }
      break;
    }
    default: return failure(-32601, 'Method not found');
  }
  return {jsonrpc: '2.0', id, result};
}

export function makeSite(assets, expectedOwner, projectStatus) {
  const read = path => {
    try { return JSON.parse(assets[path][1]); } catch { return null; }
  };
  // The dashboard serves these very same asset strings. No fetch or filesystem binding.
  const snapshot = read('/data/mac-snapshot.json'), research = read('/data/research.json');
  return {async fetch(request) {
    if (!await isOwner(request, expectedOwner)) return reply(403, 'Forbidden');
    const path = new URL(request.url).pathname;
    if (path === '/mcp') {
      if (request.method !== 'POST') return reply(405, 'Method not allowed');
      let rpc;
      try { rpc = await request.json(); } catch {
        return reply(200, JSON.stringify({jsonrpc: '2.0', id: null, error: {code: -32700, message: 'Parse error'}}), 'application/json');
      }
      return reply(200, JSON.stringify(dispatch(rpc, () => projectStatus(snapshot, research))), 'application/json');
    }
    if (!['GET','HEAD'].includes(request.method)) return reply(405, 'Method not allowed');
    const key = path === '/' ? '/index.html' : path;
    if (!Object.hasOwn(assets, key)) return reply(404, 'Not found');
    const [type, data] = assets[key];
    return reply(200, request.method === 'HEAD' ? null : data, type);
  }};
}
