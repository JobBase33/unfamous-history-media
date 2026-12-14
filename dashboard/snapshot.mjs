// Turns Windsor.ai get_data responses into db_write ops for the Posting HQ artifact,
// so post view counts get a history point every hour even when nobody opens the page.
// Usage: node dashboard/snapshot.mjs <dir>
//   <dir>/ig.json, tt.json, yt.json : the get_data responses (as returned, cache_age included)
//   <dir>/posts.jsonl              : db_list of collection "posts" (one {id,data,version} per line, or a JSON array)
// Prints {ops:[...], summary:"..."}. Send ops to db_write in batches of up to 50.
import fs from 'node:fs';
import path from 'node:path';

const dir = process.argv[2];
if (!dir) { console.error('usage: node snapshot.mjs <dir>'); process.exit(1); }
const now = Date.now();
const num = v => { const n = Number(v); return isFinite(n) ? n : 0; };
function parseDur(v) {
  if (v == null || v === '') return 0; if (typeof v === 'number') return v; v = String(v);
  const m = v.match(/^PT?(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?$/i); if (m) return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0);
  const p = v.split(':').map(Number); if (p.length > 1 && p.every(isFinite)) return p.reduce((s, x) => s * 60 + x, 0); return num(v);
}
// Same normalizers as dashboard/index.html (nIG, nTT, nYT).
const N = {
  ig: r => { const v = num(r.media_views) || num(r.media_reach); return { pf: 'ig', id: String(r.media_id), t: r.timestamp || r.date, cap: r.media_caption || '', url: r.media_permalink || '', kind: /REEL/.test(r.media_product_type || r.media_type || '') ? 'Reel' : String(r.media_type || 'Post').toLowerCase(), dur: 0, views: v, likes: num(r.media_like_count), comments: num(r.media_comments_count), shares: num(r.media_shares), saves: num(r.media_saved), avgW: num(r.media_reel_avg_watch_time) / 1000, skip: v > 0 && r.media_reel_skip_rate != null ? num(r.media_reel_skip_rate) : null, comp: null, fol: null }; },
  tt: r => ({ pf: 'tt', id: String(r.video_id), t: r.video_create_datetime || r.date, cap: r.video_caption || '', url: String(r.video_share_url || '').split('?')[0], kind: 'Video', dur: num(r.video_duration), views: num(r.video_views_count), likes: num(r.video_likes), comments: num(r.video_comments), shares: num(r.video_shares), saves: num(r.video_favorites), avgW: num(r.video_average_time_watched), comp: r.video_full_watched_rate == null ? null : num(r.video_full_watched_rate), skip: null, fol: r.video_new_followers == null ? null : num(r.video_new_followers) }),
  yt: r => { const dur = parseDur(r.video_length); const ct = String(r.creator_content_type || ''); return { pf: 'yt', id: String(r.video), t: r.published_at || r.date, cap: r.video_title || '', url: r.videourl || ('https://www.youtube.com/watch?v=' + r.video), kind: ct === 'shorts' || (dur > 0 && dur <= 180) ? 'Short' : 'Long video', dur, views: num(r.video_view_count ?? r.views), likes: num(r.video_like_count ?? r.likes), comments: num(r.video_comment_count ?? r.comments), shares: num(r.shares), saves: 0, avgW: num(r.average_view_duration), comp: r.average_view_percentage == null ? null : num(r.average_view_percentage) / 100, skip: null, fol: r.subscribers_gained == null ? null : num(r.subscribers_gained) }; },
};
function payload(file) {
  let p = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (p && p.payload) p = typeof p.payload === 'string' ? JSON.parse(p.payload) : p.payload;
  if (p && Array.isArray(p.content)) for (const c of p.content) if (c.type === 'text') { try { p = JSON.parse(c.text); break; } catch (e) {} }
  const rows = Array.isArray(p) ? p : Array.isArray(p.data) ? p.data : Array.isArray(p.result) ? p.result : [];
  const ages = p && p.cache_age && typeof p.cache_age === 'object' ? Object.values(p.cache_age).map(Number).filter(isFinite) : [];
  return { rows, age: ages.length ? Math.max(0, ...ages) : 0, pending: p && p.status === 'pending' && !p.data };
}
const existing = new Map();
const dbFile = path.join(dir, 'posts.jsonl');
if (fs.existsSync(dbFile)) {
  const txt = fs.readFileSync(dbFile, 'utf8').trim();
  let docs = [];
  if (txt.startsWith('[')) docs = JSON.parse(txt);
  else for (const line of txt.split('\n')) { const l = line.trim(); if (l.startsWith('{')) { try { docs.push(JSON.parse(l)); } catch (e) {} } }
  if (docs.length === 1 && Array.isArray(docs[0].documents)) docs = docs[0].documents;
  for (const d of docs) if (d && d.id) existing.set(d.id, d);
}
const ops = [], notes = [];
for (const pf of ['ig', 'tt', 'yt']) {
  const f = path.join(dir, pf + '.json');
  if (!fs.existsSync(f)) { notes.push(pf + ': no file'); continue; }
  const { rows, age, pending } = payload(f);
  if (pending) { notes.push(pf + ': pending'); continue; }
  const at = now - age * 1000; let n = 0;
  for (const r of rows) {
    const p = N[pf](r); if (!p.id || p.id === 'undefined') continue;
    const k = pf + '_' + p.id, o = existing.get(k), od = o && o.data;
    const hist = od && Array.isArray(od.hist) ? od.hist.slice() : [];
    if (od && (od.seen || 0) > at) continue; // stored copy is newer than this cached copy
    if (!hist.some(h => Math.abs(h[0] - at) < 6e4)) hist.push([at, p.views]);
    hist.sort((a, b) => a[0] - b[0]); while (hist.length > 40) hist.splice(1, 1);
    const data = { ...(od || {}), ...p, hist, seen: at };
    const op = { op: 'set', path: 'posts/' + k, data }; if (o && o.version) op.ifVersion = o.version;
    ops.push(op); n++;
  }
  notes.push(`${pf}: ${n} posts, data ${Math.round(age / 60)} min old`);
}
console.log(JSON.stringify({ ops, summary: notes.join('; ') }));
