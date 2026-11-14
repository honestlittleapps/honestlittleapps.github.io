// Honest Little Apps idea lists: static guides plus RSS feeds that release each idea on its date.
// Pinterest reads the feeds daily; rows live in pins.json in the GitHub repo, so adding a dated row schedules a Pin.
const SRC = "https://raw.githubusercontent.com/honestlittleapps/honestlittleapps.github.io/main/pin-ideas/pins.json";
const IMG = "https://raw.githubusercontent.com/honestlittleapps/honestlittleapps.github.io/main/pin-ideas/img/";
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const day = (start, add) => { const d = new Date(start + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + add); return d.toISOString().slice(0, 10); };
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    const m = u.pathname.match(/^\/feeds\/([a-z0-9-]+)\.xml$/);
    if (!m) return env.ASSETS.fetch(req);
    // Newest copy wins: the one in the GitHub repository, or the one bundled with this deployment ("rev" in pins.json).
    let R = null, B = null;
    try {
      const r = await fetch(SRC, { cf: { cacheTtl: 900, cacheEverything: true } });
      if (r.ok) R = await r.json();
    } catch (e) {}
    try { B = await (await env.ASSETS.fetch(new URL("/data/pins.json", u))).json(); } catch (e) {}
    const D = R && B ? ((R.rev || 0) >= (B.rev || 0) ? R : B) : (R || B);
    if (!D) return new Response("Feed source unavailable", { status: 503 });
    const b = D.boards.find(x => x.slug === m[1]);
    if (!b) return new Response("Not found", { status: 404 });
    const base = D.canonical || u.origin;
    const today = new Date(Date.now() - 5 * 3600e3).toISOString().slice(0, 10); // Eastern (standard) date
    const items = [];
    b.pins.forEach((p, i) => {
      const d = p.date || day(b.start, i * b.every);
      if (d > today || p.rss === false) return;
      const a = D.apps[String(p.app)];
      const desc = (p.d + " From Honest Little Apps, makers of " + a.name + " for iPhone: " + a.line + ".").slice(0, 495);
      const link = base + "/" + b.slug + "/?pin=" + p.id + "#" + p.id;
      const img = IMG + p.id + ".jpg";
      items.push([d, "<item><title>" + esc(p.t) + "</title><link>" + esc(link) + '</link><guid isPermaLink="false">hla-idea-' + esc(p.id) + "</guid><pubDate>" +
        new Date(d + "T09:00:00Z").toUTCString() + "</pubDate><description>" + esc(desc) + '</description><enclosure url="' + img + '" length="' + (p.sz || 0) +
        '" type="image/jpeg"/><media:content url="' + img + '" type="image/jpeg" medium="image" width="1000" height="1500"/></item>']);
    });
    items.sort((x, y) => (x[0] < y[0] ? 1 : -1));
    const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>Honest Little Apps: ' + esc(b.board) +
      "</title><link>" + base + "/" + b.slug + "/</link><description>" + esc(b.desc) + "</description><language>en-us</language><lastBuildDate>" +
      new Date(today + "T09:00:00Z").toUTCString() + "</lastBuildDate>" + items.map(x => x[1]).join("") + "</channel></rss>\n";
    return new Response(xml, { headers: { "content-type": "application/rss+xml; charset=utf-8", "cache-control": "public, max-age=900", "x-feed": "dynamic", "x-rev": String(D.rev || 0) + (D === R ? "-repo" : "-bundled") } });
  },
};
