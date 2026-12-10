import {freshness, progress, validateSnapshot} from './core.js';

const commit = s => typeof s === 'string' && /^[0-9a-f]{40}$/.test(s);
const repo = 'https://github.com/lukeroyle-beep/Mathematics/blob/';
const privateLink = /^https:\/\/a398769-research\.luke-royle\.chatgpt\.site\/reviews\/\d{4}-\d{2}-\d{2}(?:-[a-z0-9-]+)?\/(?:proof\.txt|independent-controls\.json)$/;
const proofPath = /^(?:[A-Za-z0-9_-]+\/)+[A-Za-z0-9_-]+\.(?:md|json|lean)$/;
const iso = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$/;
function validTime(s, now) {
  if (typeof s !== 'string' || !iso.test(s) || !(Date.parse(s) <= now)) return false;
  return new Date(s).toISOString().slice(0, 19) === s.slice(0, 19);
}
const linksMatch = (links, check) => Array.isArray(links) && links.length > 0 &&
  links.length <= 12 && links.every(link => typeof link === 'string' && check(link));

function verifiedReview(snapshot, now) {
  const r = snapshot.verifiedReview;
  if (!r || typeof r.findingId !== 'string' || !validTime(r.completedAt, now) || !commit(r.sourceCommit) ||
      !/^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$/.test(r.findingId)) return null;
  const finding = snapshot.autonomy?.findings?.find(f => f.id === r.findingId);
  const prefix = repo + r.sourceCommit + '/research/a398769/';
  if ((finding && (finding.status !== 'reviewed' || finding.sourceRevision !== r.sourceCommit)) ||
      !linksMatch(r.proofLinks, link => link.startsWith(prefix) && proofPath.test(link.slice(prefix.length)) &&
        (!finding || finding.evidence.some(ref => ref.url === link)))) return null;
  const s = r.supplement;
  const supplement = s && commit(s.sourceCommit) && linksMatch(s.proofLinks, link => privateLink.test(link))
    ? {sourceCommit: s.sourceCommit, proofLinks: [...s.proofLinks]} : null;
  return {findingId: r.findingId, completedAt: r.completedAt, sourceCommit: r.sourceCommit,
    proofLinks: [...r.proofLinks], supplement};
}

export function milestoneScore(research) {
  const rows = research?.milestones;
  if (!Array.isArray(rows) || rows.length !== 5 || new Set(rows.map(r => r?.id)).size !== 5 ||
      !rows.every(r => r && /^M[1-5]$/.test(r.id) && typeof r.verified === 'boolean' &&
        (!r.verified || (Array.isArray(r.evidence) && r.evidence.length &&
          r.evidence.every(ref => typeof ref?.url === 'string' &&
            /^https:\/\/github\.com\/lukeroyle-beep\/Mathematics\/blob\/[0-9a-f]{40}\/(?:[\w-]+\/)*[\w.-]+(?:#L\d+(?:-L\d+)?)?$/.test(ref.url)))))) {
    return {percent: null, count: null, total: 5};
  }
  return progress(research);
}

export function researchStatus(snapshot, research, now = Date.now()) {
  const output = {latestCompletedRun: null, lastVerifiedReview: null, verifiedMilestoneCount: milestoneScore(research).count,
    observedAt: null, snapshotAgeSeconds: null, freshness: 'unknown', latestVerifiedSitePublication: null};
  try {
    validateSnapshot(snapshot, null, now);
  } catch {
    return output;
  }
  const state = freshness(snapshot, now);
  if (Number.isFinite(state.age)) {
    output.observedAt = snapshot.producedAt;
    output.snapshotAgeSeconds = Math.floor(state.age);
    output.freshness = state.kind;
  }
  output.lastVerifiedReview = verifiedReview(snapshot, now);
  const run = snapshot.latestCompletedRun;
  if (run && validTime(run.completedAt, now) && ['verified', 'unverified'].includes(run.reviewStatus)) {
    const validReview = output.lastVerifiedReview && Date.parse(output.lastVerifiedReview.completedAt) <= Date.parse(run.completedAt);
    output.latestCompletedRun = {completedAt: run.completedAt,
      reviewStatus: run.reviewStatus === 'verified' && validReview ? 'verified' : 'unverified'};
  }
  const p = snapshot.verifiedPublication;
  if (p && validTime(p.publishedAt, now) && Number.isSafeInteger(p.version) && p.version > 0) {
    output.latestVerifiedSitePublication = {version: p.version, publishedAt: p.publishedAt};
  }
  return output;
}
