/* Raeford Terrain Walk — app logic */
{
const T = window.TW, M = window.MGRS;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const list = v => Array.isArray(v) ? `<ul>${v.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p>${esc(v)}</p>`;
const R = 6371008.8, D = Math.PI / 180;

/* ---------- geometry ---------- */
function dest(lat, lng, brg, d) {
  const p1 = lat * D, l1 = lng * D, b = brg * D, dr = d / R;
  const p2 = Math.asin(Math.sin(p1) * Math.cos(dr) + Math.cos(p1) * Math.sin(dr) * Math.cos(b));
  const l2 = l1 + Math.atan2(Math.sin(b) * Math.sin(dr) * Math.cos(p1), Math.cos(dr) - Math.sin(p1) * Math.sin(p2));
  return [p2 / D, l2 / D];
}
function dist(a, b) {
  const dp = (b[0] - a[0]) * D, dl = (b[1] - a[1]) * D;
  const h = Math.sin(dp / 2) ** 2 + Math.cos(a[0] * D) * Math.cos(b[0] * D) * Math.sin(dl / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
function bearing(a, b) {
  const y = Math.sin((b[1] - a[1]) * D) * Math.cos(b[0] * D);
  const x = Math.cos(a[0] * D) * Math.sin(b[0] * D) - Math.sin(a[0] * D) * Math.cos(b[0] * D) * Math.cos((b[1] - a[1]) * D);
  return (Math.atan2(y, x) / D + 360) % 360;
}
const fmtD = m => m >= 1000 ? (m / 1000).toFixed(1) + " km" : Math.round(m / 10) * 10 + " m";
const mils = deg => Math.round(deg * 6400 / 360);

/* ---------- elevation (AWS Terrain Tiles, Terrarium encoding; US source is USGS 3DEP) ---------- */
const EZ = 15, tiles = new Map();
function tileXY(lat, lng, z) {
  const n = 2 ** z, x = (lng + 180) / 360 * n, r = lat * D;
  return [x, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n];
}
function loadTile(x, y, z = EZ) {
  const k = `${z}/${x}/${y}`;
  if (!tiles.has(k)) tiles.set(k, new Promise((res, rej) => {
    const im = new Image(); im.crossOrigin = "anonymous";
    im.onload = () => { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); g.drawImage(im, 0, 0); res(g.getImageData(0, 0, 256, 256).data); };
    im.onerror = () => { tiles.delete(k); rej(new Error("elevation tile")); };
    im.src = `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${k}.png`;
  }));
  return tiles.get(k);
}
async function elev(lat, lng) {
  const [fx, fy] = tileXY(lat, lng, EZ), tx = Math.floor(fx), ty = Math.floor(fy);
  const d = await loadTile(tx, ty);
  // bilinear
  const px = (fx - tx) * 256 - .5, py = (fy - ty) * 256 - .5;
  const x0 = Math.max(0, Math.min(255, Math.floor(px))), y0 = Math.max(0, Math.min(255, Math.floor(py)));
  const x1 = Math.min(255, x0 + 1), y1 = Math.min(255, y0 + 1), ax = Math.max(0, Math.min(1, px - x0)), ay = Math.max(0, Math.min(1, py - y0));
  const v = (x, y) => { const i = (y * 256 + x) * 4; return d[i] * 256 + d[i + 1] + d[i + 2] / 256 - 32768; };
  return (v(x0, y0) * (1 - ax) + v(x1, y0) * ax) * (1 - ay) + (v(x0, y1) * (1 - ax) + v(x1, y1) * ax) * ay;
}
async function profile(lat, lng, hdg, range, step) {
  const pts = [];
  for (let d = 0; d <= range; d += step) pts.push([d, ...dest(lat, lng, hdg, d)]);
  const zs = await Promise.all(pts.map(p => elev(p[1], p[2])));
  return pts.map((p, i) => ({ d: p[0], lat: p[1], lng: p[2], z: zs[i] }));
}
// Line of sight over bare earth with earth curvature + refraction (k=0.13)
function los(pr, eye, tgt) {
  const h0 = pr[0].z + eye; let maxA = -Infinity;
  return pr.map((p, i) => {
    if (i === 0) return { ...p, vis: true };
    const drop = p.d * p.d / (2 * R) * (1 - 0.13);
    const zg = p.z - drop;
    const vis = (zg + tgt - h0) / p.d >= maxA;
    maxA = Math.max(maxA, (zg - h0) / p.d);
    return { ...p, vis };
  });
}

/* ---------- map ---------- */
const map = L.map("map", { zoomControl: false, maxBounds: L.latLngBounds(T.bounds).pad(0.6), minZoom: 12, maxZoom: 19 })
  .fitBounds(T.bounds);
L.control.zoom({ position: "bottomleft" }).addTo(map);
L.control.scale({ position: "bottomleft", imperial: false }).addTo(map);
map.attributionControl.setPrefix("");

const usgs = s => `https://basemap.nationalmap.gov/arcgis/rest/services/${s}/MapServer/tile/{z}/{y}/{x}`;
const BASES = {
  "USGS Topo": L.tileLayer(usgs("USGSTopo"), { maxNativeZoom: 16, maxZoom: 19, attribution: "USGS The National Map" }),
  "USGS Imagery + Topo": L.tileLayer(usgs("USGSImageryTopo"), { maxNativeZoom: 16, maxZoom: 19, attribution: "USGS The National Map" }),
  "Imagery (high-res)": L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", { maxNativeZoom: 19, maxZoom: 19, attribution: "Esri, Maxar, Earthstar Geographics" }),
  "Contours (OpenTopoMap)": L.tileLayer("https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", { subdomains: "abc", maxNativeZoom: 17, maxZoom: 19, attribution: "© OpenStreetMap contributors, SRTM | OpenTopoMap (CC-BY-SA)" })
};
let base = BASES["USGS Topo"].addTo(map);

const hill = L.tileLayer.wms("https://elevation.nationalmap.gov/arcgis/services/3DEPElevation/ImageServer/WMSServer", {
  layers: "3DEPElevation:Hillshade Multidirectional", format: "image/png", transparent: true, opacity: .55, attribution: "USGS 3DEP", maxZoom: 19
});
hill.on("add", () => { const p = hill.getContainer(); if (p) p.style.mixBlendMode = "multiply"; });

// Elevation tint: Terrarium tiles recoloured in the browser
const ramp = [[55, [33, 102, 172]], [62, [103, 169, 207]], [68, [209, 229, 240]], [72, [253, 219, 199]], [76, [239, 138, 98]], [80, [178, 24, 43]]];
function col(z) {
  if (z <= ramp[0][0]) return ramp[0][1];
  for (let i = 1; i < ramp.length; i++) if (z <= ramp[i][0]) {
    const [z0, c0] = ramp[i - 1], [z1, c1] = ramp[i], t = (z - z0) / (z1 - z0);
    return c0.map((v, j) => Math.round(v + (c1[j] - v) * t));
  }
  return ramp[ramp.length - 1][1];
}
const Tint = L.GridLayer.extend({
  createTile(c, done) {
    const cv = document.createElement("canvas"); cv.width = cv.height = 256;
    loadTile(c.x, c.y, c.z).then(d => {
      const g = cv.getContext("2d"), im = g.createImageData(256, 256);
      for (let i = 0; i < d.length; i += 4) { const z = d[i] * 256 + d[i + 1] + d[i + 2] / 256 - 32768; const [r, gg, b] = col(z); im.data[i] = r; im.data[i + 1] = gg; im.data[i + 2] = b; im.data[i + 3] = 255; }
      g.putImageData(im, 0, 0); done(null, cv);
    }).catch(e => done(e, cv));
    return cv;
  }
});
const tint = new Tint({ maxNativeZoom: 15, maxZoom: 19, opacity: .55, attribution: "Elevation: AWS Terrain Tiles / USGS 3DEP" });

/* ---------- MGRS grid ---------- */
const gridLayer = L.layerGroup().addTo(map);
function drawGrid() {
  gridLayer.clearLayers();
  if (!$("#o-grid").checked) return;
  const z = map.getZoom(), sp = z >= 17 ? 100 : z >= 12 ? 1000 : 10000;
  const b = map.getBounds(), zone = 17;
  const c = [b.getSouthWest(), b.getNorthEast(), b.getNorthWest(), b.getSouthEast()].map(p => M.toUTM(p.lat, p.lng, zone));
  const E0 = Math.floor(Math.min(...c.map(u => u.E)) / sp) * sp, E1 = Math.max(...c.map(u => u.E));
  const N0 = Math.floor(Math.min(...c.map(u => u.N)) / sp) * sp, N1 = Math.max(...c.map(u => u.N));
  if ((E1 - E0) / sp > 80 || (N1 - N0) / sp > 80) return;
  const st = { color: "#0b2a66", weight: 1, opacity: .7, interactive: false };
  const stMaj = { ...st, weight: 1.8 };
  const lab = (v, d) => sp === 100 ? String(Math.floor(v / 100) % 1000).padStart(3, "0") : String(Math.floor(v / 1000) % 100).padStart(2, "0");
  const ctr = map.getCenter(), cu = M.toUTM(ctr.lat, ctr.lng, zone);
  const topN = M.toUTM(b.getNorth(), ctr.lng, zone).N, leftE = M.toUTM(ctr.lat, b.getWest(), zone).E;
  for (let E = E0; E <= E1; E += sp) {
    const pts = []; for (let N = N0; N <= N1 + sp; N += (N1 - N0) / 8 || sp) pts.push(M.fromUTM(zone, E, N));
    L.polyline(pts, (E % (sp * 10) === 0) ? stMaj : st).addTo(gridLayer);
    const p = M.fromUTM(zone, E, topN - (topN - cu.N) * .04);
    L.marker(p, { interactive: false, icon: L.divIcon({ className: "gl", html: lab(E), iconSize: [30, 14], iconAnchor: [-3, 0] }) }).addTo(gridLayer);
  }
  for (let N = N0; N <= N1; N += sp) {
    const pts = []; for (let E = E0; E <= E1 + sp; E += (E1 - E0) / 8 || sp) pts.push(M.fromUTM(zone, E, N));
    L.polyline(pts, (N % (sp * 10) === 0) ? stMaj : st).addTo(gridLayer);
    const p = M.fromUTM(zone, leftE + (cu.E - leftE) * .03 + 0, N);
    L.marker(p, { interactive: false, icon: L.divIcon({ className: "gl", html: lab(N), iconSize: [30, 14], iconAnchor: [0, 16] }) }).addTo(gridLayer);
  }
}
map.on("moveend zoomend", drawGrid);
const lowz = () => map.getContainer().classList.toggle("lowz", map.getZoom() < 15);
map.on("zoomend", lowz); lowz();

/* ---------- graphics ---------- */
const G = T.graphics;
const gfx = L.layerGroup().addTo(map), water = L.layerGroup().addTo(map);
const tip = (layer, txt, cls = "gfx-lbl", dir = "center") => layer.bindTooltip(esc(txt), { permanent: true, direction: dir, className: cls, interactive: false });
const anchor = p => L.circleMarker(p, { radius: 0, stroke: false, interactive: false });
const arrow = (pts, color = "#000") => { const n = pts.length, a = pts[n - 2], b = pts[n - 1], br = bearing(a, b);
  L.polygon([dest(...b, br, 45), dest(...b, br + 145, 70), dest(...b, br - 145, 70)], { color, fillColor: color, fillOpacity: 1, weight: 1, interactive: false }).addTo(gfx); };
// boundaries
[[G.westBdy, 7, "left"], [G.eastBdy, 6, "right"], [G.northLimit, 9, "top"]].forEach(([o, k, dir]) => {
  L.polyline(o.pts, { color: "#000", weight: 3.5, opacity: .85, interactive: false }).addTo(gfx);
  L.polyline(o.pts, { color: "#fff", weight: 1.2, dashArray: "2 10", interactive: false }).addTo(gfx);
  tip(anchor(o.pts[k]).addTo(gfx), o.name, "gfx-lbl", dir);
});
// route: mounted axis then dismounted
L.polyline(G.axis.pts, { color: "#000", weight: 9, opacity: .2, interactive: false }).addTo(gfx);
L.polyline(G.axis.pts, { color: "#000", weight: 2.5, dashArray: "10 6", interactive: false }).addTo(gfx);
tip(anchor(G.axis.pts[3]).addTo(gfx), G.axis.name, "gfx-lbl minor", "left");
L.polyline(G.foot.pts, { color: "#1f56b3", weight: 3, dashArray: "2 6", interactive: false }).addTo(gfx);
arrow(G.foot.pts, "#1f56b3");
tip(anchor(G.foot.pts[3]).addTo(gfx), G.foot.name, "gfx-lbl minor", "left");
const lineWithLabel = (o, w = 2.5, dash) => { L.polyline(o.pts, { color: "#000", weight: w, dashArray: dash, interactive: false }).addTo(gfx); tip(anchor(o.pts[0]).addTo(gfx), o.name, "gfx-lbl minor", "left"); };
lineWithLabel(G.ld, 3);
G.pls.forEach(p => lineWithLabel(p, 2.5));
tip(L.polygon(G.obj.pts, { color: "#000", weight: 2.5, fillColor: "#000", fillOpacity: .05, interactive: false }).addTo(gfx), G.obj.name);
G.drainages.forEach(w => {
  L.polyline(w.pts, { color: "#1565c0", weight: 3, opacity: .75, dashArray: "6 4", interactive: false }).addTo(water);
  tip(anchor(w.pts[Math.floor(w.pts.length / 2)]).addTo(water), w.name, "h2o-lbl minor", "right");
});

/* ---------- stops ---------- */
const markers = T.stops.map((s, i) => L.marker([s.lat, s.lng], {
  icon: L.divIcon({ className: "", html: `<div class="stop-ic">${s.id}</div>`, iconSize: [34, 34], iconAnchor: [17, 17] }),
  title: s.name, zIndexOffset: 1000
}).on("click", () => openStop(i)).addTo(map));
$("#strip").innerHTML = T.stops.map((s, i) => `<button data-i="${i}"><i>${s.id}</i>${esc(s.name)}</button>`).join("");
$("#strip").addEventListener("click", e => { const b = e.target.closest("button"); if (b) openStop(+b.dataset.i); });

const objC = (() => { const p = G.obj.pts; return [p.reduce((a, q) => a + q[0], 0) / p.length, p.reduce((a, q) => a + q[1], 0) / p.length]; })();
const viewLayer = L.layerGroup().addTo(map);
const lr = L.canvas({ padding: .3 });

let cur = null; // {kind:'stop'|'pin'|'ao', i, view, tab, lat, lng, hdg}
let pin = null;

function sheetOpen(min) { $("#sheet").hidden = false; $("#sheet").classList.toggle("min", !!min); }
function closeSheet() {
  $("#sheet").hidden = true; cur = null; viewLayer.clearLayers();
  markers.forEach(m => m.getElement()?.firstChild?.classList.remove("on"));
  document.querySelectorAll("#strip button").forEach(b => b.classList.remove("on"));
  if (pin) { map.removeLayer(pin); pin = null; }
  if (location.hash) history.replaceState(null, "", location.pathname);
}

function headerFor(lat, lng, kicker, name) {
  $("#sh-kicker").textContent = kicker; $("#sh-name").textContent = name;
  const g = M.toMGRS(lat, lng).text, d = dist([lat, lng], objC), b = bearing([lat, lng], objC);
  $("#sh-meta").innerHTML = `<span><b>${esc(g)}</b></span><span id="sh-el">elev …</span>` + (d > 150 ? `<span>OBJ ${fmtD(d)} @ ${Math.round(b)}° (${mils(b)} mils)</span>` : "");
  elev(lat, lng).then(z => { const e = $("#sh-el"); if (e) e.textContent = `${Math.round(z)} m / ${Math.round(z * 3.281)} ft`; }).catch(() => {});
}

const coarse = matchMedia("(pointer: coarse)").matches;
const lsGet = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
function svURLs(lat, lng, hdg) {
  return {
    src: `https://maps.google.com/maps?q=&layer=c&cbll=${lat.toFixed(6)},${lng.toFixed(6)}&cbp=11,${Math.round(hdg)},0,0,0&output=svembed`,
    ext: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${lat.toFixed(6)},${lng.toFixed(6)}&heading=${Math.round(hdg)}&pitch=0&fov=90`
  };
}
const svIframe = src => `<div class="sv"><div class="sv-ph">Loading 360° ground view…</div><iframe allowfullscreen referrerpolicy="no-referrer-when-downgrade" src="${esc(src)}" title="Street-level 360 view"></iframe></div>`;
function svFrame(lat, lng, hdg) {
  const { src, ext } = svURLs(lat, lng, hdg);
  const dir = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(hdg / 45) % 8];
  // Phones: Google often refuses the embedded viewer, so lead with the app hand-off.
  if (coarse && lsGet("svEmbed") !== "1") {
    return `<a class="sv-go" href="${esc(ext)}" target="_blank" rel="noopener"><b>Open 360° ground view</b><span>Google Maps Street View · facing ${dir} ${Math.round(hdg)}°</span></a>
    <div class="sv-links"><button class="lnk" id="sv-try" data-src="${esc(src)}">Try it inside this page</button><span>Back-swipe returns here</span></div>`;
  }
  return svIframe(src) + `<div class="sv-links"><span>Drag to look around · imagery © Google</span><a href="${esc(ext)}" target="_blank" rel="noopener">Open in Google Maps ↗</a></div>` +
    (coarse ? `<div class="sv-links"><button class="lnk" id="sv-off">Blank? Use the Google Maps button instead</button></div>` : "");
}
document.addEventListener("click", e => {
  const t = e.target.closest("#sv-try, #sv-off"); if (!t) return;
  if (t.id === "sv-try") { lsSet("svEmbed", "1"); t.closest(".sv-links").previousElementSibling.outerHTML = svIframe(t.dataset.src); t.closest(".sv-links").outerHTML = `<div class="sv-links"><span>Loading… if it stays blank, tap below.</span><button class="lnk" id="sv-off">Use Google Maps instead</button></div>`; }
  else { lsSet("svEmbed", "0"); cur && (cur.kind === "stop" ? renderStop() : renderPin()); }
});

function losPane() {
  return `<div class="losctl">
    <label>Heading <input type="number" id="l-h" min="0" max="359" value="${Math.round(cur.hdg)}">°</label>
    <select id="l-r" aria-label="Range"><option value="1000">1 km</option><option value="2000" selected>2 km</option><option value="3000">3 km</option></select>
    <select id="l-e" aria-label="Observer"><option value="1.8">Dismount (1.8 m)</option><option value="3.0">Stryker RWS (3 m)</option><option value="10">2nd-story window (10 m)</option></select>
    <button class="btn ghost" id="l-vs">360° viewshed</button>
  </div>
  <div class="fig" id="l-fig"><svg></svg></div>
  <div class="legend"><span><i style="background:#2e7d32"></i>Visible ground</span><span><i style="background:#c8231b"></i>Masked (dead ground)</span></div>
  <p class="stat" id="l-stat"></p>
  <p class="note">Bare-earth model (USGS 3DEP via AWS Terrain Tiles). Trees and buildings are NOT included, so this shows the most you could possibly see. Use it to find folds and dead ground, then confirm on the ground.</p>`;
}

async function runLOS(draw = true) {
  if (!cur || cur.kind === "ao") return;
  const rng = +($("#l-r")?.value || 2000), eye = +($("#l-e")?.value || 1.8), tgt = 1.8;
  const { lat, lng, hdg } = cur, token = (cur.token = Math.random());
  const pr = los(await profile(lat, lng, hdg, rng, 15), eye, tgt);
  if (cur?.token !== token) return;
  // map ray
  viewLayer.clearLayers();
  const fov = 60, wedge = [[lat, lng]]; for (let a = -fov / 2; a <= fov / 2; a += 5) wedge.push(dest(lat, lng, hdg + a, Math.min(rng, 900)));
  L.polygon(wedge, { color: "#1f56b3", weight: 1, fillOpacity: .12, interactive: false }).addTo(viewLayer);
  let seg = [pr[0]];
  for (let i = 1; i < pr.length; i++) {
    seg.push(pr[i]);
    if (i === pr.length - 1 || pr[i + 1].vis !== pr[i].vis) {
      L.polyline(seg.map(p => [p.lat, p.lng]), { color: pr[i].vis ? "#2e7d32" : "#c8231b", weight: 5, opacity: .9, interactive: false, renderer: lr }).addTo(viewLayer);
      seg = [pr[i]];
    }
  }
  if (!draw) return;
  const svg = $("#l-fig svg"); if (!svg) return;
  const W = svg.clientWidth, H = svg.clientHeight, pad = { l: 38, r: 8, t: 10, b: 22 };
  const zs = pr.map(p => p.z), zmin = Math.floor(Math.min(...zs) - 2), zmax = Math.ceil(Math.max(...zs, pr[0].z + eye) + 2);
  const X = d => pad.l + d / rng * (W - pad.l - pad.r), Y = z => H - pad.b - (z - zmin) / (zmax - zmin) * (H - pad.t - pad.b);
  let s = `<rect x="${pad.l}" y="${pad.t}" width="${W - pad.l - pad.r}" height="${H - pad.t - pad.b}" fill="#f4f7fb"/>`;
  s += `<path d="M${X(0)},${Y(zmin)} ${pr.map(p => `L${X(p.d).toFixed(1)},${Y(p.z).toFixed(1)}`).join(" ")} L${X(rng)},${Y(zmin)} Z" fill="#d8d2bf"/>`;
  for (let i = 1; i < pr.length; i++) s += `<line x1="${X(pr[i - 1].d)}" y1="${Y(pr[i - 1].z)}" x2="${X(pr[i].d)}" y2="${Y(pr[i].z)}" stroke="${pr[i].vis ? "#2e7d32" : "#c8231b"}" stroke-width="3"/>`;
  const far = [...pr].reverse().find(p => p.vis && p.d > 0);
  if (far) s += `<line x1="${X(0)}" y1="${Y(pr[0].z + eye)}" x2="${X(far.d)}" y2="${Y(far.z + tgt)}" stroke="#1f56b3" stroke-dasharray="4 3" stroke-width="1.2"/>`;
  s += `<circle cx="${X(0)}" cy="${Y(pr[0].z + eye)}" r="4" fill="#1f56b3"/>`;
  for (let d = 0; d <= rng; d += 500) s += `<text x="${X(d)}" y="${H - 6}" font-size="11" text-anchor="middle" fill="#555">${d / 1000} km</text>`;
  for (const z of [zmin, Math.round((zmin + zmax) / 2), zmax]) s += `<text x="${pad.l - 4}" y="${Y(z) + 4}" font-size="11" text-anchor="end" fill="#555">${z} m</text>`;
  svg.innerHTML = s;
  const visPct = Math.round(pr.filter(p => p.vis).length / pr.length * 100);
  const firstMask = pr.find(p => !p.vis);
  $("#l-stat").textContent = `Heading ${Math.round(hdg)}° (${mils(hdg)} mils) · ${visPct}% of ground visible · ` +
    (firstMask ? `first dead ground at ${fmtD(firstMask.d)}` : `no dead ground out to ${fmtD(rng)}`) + ` · relief ${Math.round(Math.min(...zs))}–${Math.round(Math.max(...zs))} m`;
}

async function viewshed() {
  if (!cur) return;
  const { lat, lng } = cur, eye = +($("#l-e")?.value || 1.8), rng = Math.min(+($("#l-r")?.value || 2000), 2000), token = (cur.token = Math.random());
  $("#l-stat").textContent = "Computing 360° viewshed…";
  viewLayer.clearLayers();
  const rays = await Promise.all(Array.from({ length: 120 }, (_, k) => profile(lat, lng, k * 3, rng, 25).then(p => los(p, eye, 1.8))));
  if (cur?.token !== token) return;
  let vis = 0, tot = 0;
  rays.forEach(pr => {
    let seg = [pr[0]];
    for (let i = 1; i < pr.length; i++) {
      tot++; if (pr[i].vis) vis++;
      seg.push(pr[i]);
      if (i === pr.length - 1 || pr[i + 1].vis !== pr[i].vis) {
        if (pr[i].vis) L.polyline(seg.map(p => [p.lat, p.lng]), { color: "#2e7d32", weight: 4, opacity: .55, interactive: false, renderer: lr }).addTo(viewLayer);
        seg = [pr[i]];
      }
    }
  });
  L.circle([lat, lng], { radius: rng, color: "#1f56b3", weight: 1, fill: false, dashArray: "4 4", interactive: false }).addTo(viewLayer);
  $("#l-stat").textContent = `360° bare-earth viewshed to ${fmtD(rng)}: ${Math.round(vis / tot * 100)}% of sampled ground visible (green). Gaps are dead ground.`;
}

function bindLOS() {
  ["#l-h", "#l-r", "#l-e"].forEach(s => $(s)?.addEventListener("change", () => {
    if (s === "#l-h") { cur.hdg = ((+$("#l-h").value % 360) + 360) % 360; cur.hdgFromView = false; }
    runLOS();
  }));
  $("#l-vs")?.addEventListener("click", viewshed);
}

function renderStop() {
  const s = T.stops[cur.i], v = s.views[cur.view];
  cur.lat = s.lat; cur.lng = s.lng; if (cur.hdgFromView) cur.hdg = v.hdg;
  headerFor(s.lat, s.lng, `STOP ${s.id} of ${T.stops.length} · ${s.role}`, s.name);
  const o = s.oakoc;
  const panes = {
    what: `<p class="lead">${esc(v.what)}</p><p class="note">Looking ${esc(v.label.toLowerCase())} · heading ${v.hdg}° (${mils(v.hdg)} mils). Imagery may be older than what is on the ground. Describe what you actually see.</p>`,
    oakoc: `<dl class="oak"><dt>O</dt><dd><small>Observation & fields of fire</small>${esc(o.O)}</dd><dt>A</dt><dd><small>Avenues of approach</small>${esc(o.A)}</dd><dt>K</dt><dd><small>Key terrain</small>${esc(o.K)}</dd><dt>O</dt><dd><small>Obstacles</small>${esc(o.Ob)}</dd><dt>C</dt><dd><small>Cover & concealment</small>${esc(o.C)}</dd></dl>`,
    threat: `<p class="note">Threat: light infantry in the defense.</p>${list(s.threat)}`,
    offense: `<p class="note">Friendly: Stryker infantry company in the attack.</p>${list(s.offense)}`,
    los: losPane()
  };
  $("#sh-body").innerHTML =
    `<div class="views" role="tablist">${s.views.map((w, k) => `<button data-v="${k}" class="${k === cur.view ? "on" : ""}">${esc(w.label)}<small>${w.hdg}° · ${mils(w.hdg)} mils</small></button>`).join("")}</div>` +
    svFrame(s.lat, s.lng, v.hdg) +
    `<div class="tabs">${[["what", "WHAT"], ["oakoc", "OAKOC"], ["threat", "THREAT"], ["offense", "OFFENSE"], ["los", "LOS"]].map(([k, t]) => `<button data-t="${k}" class="${k === cur.tab ? "on" : ""}">${t}</button>`).join("")}</div>` +
    `<div class="pane">${panes[cur.tab]}</div>` +
    (s.obstacle ? `<div class="obs"><h3>Discussion: obstacle belt between the tree lines</h3>${list(s.obstacle)}</div>` : "") +
    `<details class="q"><summary>Discussion questions</summary><ol>${s.questions.map(q => `<li>${esc(q)}</li>`).join("")}</ol></details>`;
  $("#sh-body .views").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cur.view = +b.dataset.v; cur.hdgFromView = true; renderStop(); });
  bindTabs();
  if (cur.tab === "los") { bindLOS(); requestAnimationFrame(() => runLOS()); } else runLOS(false);
}

function bindTabs() {
  $("#sh-body .tabs")?.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return; cur.tab = b.dataset.t;
    cur.kind === "stop" ? renderStop() : renderPin();
    const tb = $("#sh-body .tabs"); if (tb) $("#sh-body").scrollTop = tb.offsetTop - 4;
  });
}

function openStop(i) {
  if (pin) { map.removeLayer(pin); pin = null; }
  const keepTab = cur && cur.kind === "stop" ? cur.tab : "what";
  cur = { kind: "stop", i, view: 0, tab: keepTab, hdgFromView: true };
  markers.forEach((m, k) => m.getElement()?.firstChild?.classList.toggle("on", k === i));
  document.querySelectorAll("#strip button").forEach((b, k) => b.classList.toggle("on", k === i));
  document.querySelector(`#strip button[data-i="${i}"]`)?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  sheetOpen(false);
  renderStop();
  const s = T.stops[i], z = Math.max(map.getZoom(), 16);
  // keep the stop visible above the sheet on phones
  const wide = innerWidth >= 900, off = wide ? [-240, 0] : [0, innerHeight * .3];
  const p = map.project([s.lat, s.lng], z).add(L.point(-off[0], off[1]));
  map.setView(map.unproject(p, z), z);
  history.replaceState(null, "", `#stop-${s.id}`);
}

function renderPin() {
  headerFor(cur.lat, cur.lng, "DROPPED PIN", "Ground check");
  $("#sh-body").innerHTML =
    `<div class="views">${[0, 90, 180, 270].map(h => `<button data-h="${h}" class="${Math.round(cur.hdg) === h ? "on" : ""}">${["North", "East", "South", "West"][h / 90]}<small>${h}°</small></button>`).join("")}<button data-h="obj">Toward OBJ<small>${Math.round(bearing([cur.lat, cur.lng], objC))}°</small></button></div>` +
    svFrame(cur.lat, cur.lng, cur.hdg) +
    `<div class="tabs" style="grid-template-columns:1fr 1fr"><button data-t="los" class="${cur.tab === "los" ? "on" : ""}">LOS PROFILE</button><button data-t="what" class="${cur.tab !== "los" ? "on" : ""}">NOTES</button></div>` +
    `<div class="pane">${cur.tab === "los" ? losPane() : `<p>Use this pin to check any point: grid, elevation, ground view and line of sight. Drag the pin to move it.</p><p class="note">No 360° imagery? Street View only covers roads and some trails. Move the pin onto the nearest road.</p>`}</div>`;
  $("#sh-body .views").addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    cur.hdg = b.dataset.h === "obj" ? bearing([cur.lat, cur.lng], objC) : +b.dataset.h; renderPin();
  });
  bindTabs();
  if (cur.tab === "los") { bindLOS(); requestAnimationFrame(() => runLOS()); } else runLOS(false);
}

function dropPin(ll) {
  markers.forEach(m => m.getElement()?.firstChild?.classList.remove("on"));
  document.querySelectorAll("#strip button").forEach(b => b.classList.remove("on"));
  if (pin) map.removeLayer(pin);
  pin = L.marker(ll, { draggable: true, icon: L.divIcon({ className: "", html: '<div class="pin-ic"></div>', iconSize: [22, 22], iconAnchor: [3, 21] }) }).addTo(map);
  pin.on("dragend", () => { const p = pin.getLatLng(); cur.lat = p.lat; cur.lng = p.lng; renderPin(); });
  cur = { kind: "pin", lat: ll.lat, lng: ll.lng, hdg: Math.round(bearing([ll.lat, ll.lng], objC)), tab: "los" };
  sheetOpen(false); renderPin();
  history.replaceState(null, "", location.pathname);
}
map.on("click", e => { if (!pop.hidden) { pop.hidden = true; $("#b-layers").setAttribute("aria-pressed", false); return; } dropPin(e.latlng); });

function openAO() {
  if (pin) { map.removeLayer(pin); pin = null; }
  cur = { kind: "ao" }; viewLayer.clearLayers();
  markers.forEach(m => m.getElement()?.firstChild?.classList.remove("on"));
  $("#sh-kicker").textContent = "AREA OF OPERATIONS"; $("#sh-name").textContent = "Scenario & terrain overview";
  const sc = T.scenario, o = T.aoOakoc, len = T.stops.reduce((a, s, i) => i ? a + dist([T.stops[i - 1].lat, T.stops[i - 1].lng], [s.lat, s.lng]) : 0, 0);
  $("#sh-meta").innerHTML = `<span>${T.stops.length} stops · ${fmtD(len)} start to finish</span><span>${esc(M.toMGRS(T.stops[0].lat, T.stops[0].lng).text)} → ${esc(M.toMGRS(T.stops.at(-1).lat, T.stops.at(-1).lng).text)}</span>`;
  $("#sh-body").innerHTML = `<p class="lead"><b>Friendly.</b> ${esc(sc.friendly)}</p><p><b>Enemy.</b> ${esc(sc.enemy)}</p><p><b>Boundaries.</b> ${esc(sc.boundaries)}</p><p class="note">${esc(sc.note)}</p>
    <dl class="oak"><dt>O</dt><dd><small>Observation & fields of fire</small>${list(o.O)}</dd><dt>A</dt><dd><small>Avenues of approach</small>${list(o.A)}</dd><dt>K</dt><dd><small>Key terrain</small>${list(o.K)}</dd><dt>O</dt><dd><small>Obstacles</small>${list(o.Ob)}</dd><dt>C</dt><dd><small>Cover & concealment</small>${list(o.C)}</dd></dl>
    <details class="q"><summary>How to use this app</summary><ol>
      <li>Tap a numbered stop, or use the strip at the bottom. Each stop has look directions with a 360° ground view; drag inside it to look around.</li>
      <li>WHAT = what you see that way. OAKOC, THREAT and OFFENSE are the analysis for the stop. LOS draws a line-of-sight profile for the current look direction.</li>
      <li>Tap anywhere on the map to drop a pin and check grid, elevation, ground view and line of sight there.</li>
      <li>The readout at the top gives the grid and elevation under the crosshair. Layers lets you switch to imagery, lidar hillshade or the elevation tint, and go to a grid.</li>
    </ol></details>`;
  sheetOpen(false);
  map.fitBounds(L.latLngBounds(T.stops.map(s => [s.lat, s.lng])).pad(.15), { paddingBottomRight: innerWidth >= 900 ? [470, 0] : [0, innerHeight * .6] });
  history.replaceState(null, "", "#ao");
}

$("#sh-close").onclick = closeSheet;
$("#sh-prev").onclick = () => cur?.kind === "stop" ? openStop((cur.i + T.stops.length - 1) % T.stops.length) : openStop(T.stops.length - 1);
$("#sh-next").onclick = () => cur?.kind === "stop" ? openStop((cur.i + 1) % T.stops.length) : openStop(0);
$("#grip").onclick = () => $("#sheet").classList.toggle("min");
$("#b-ao").onclick = openAO;

/* ---------- readout ---------- */
let roT;
function readout() {
  const c = map.getCenter();
  $("#ro-grid").textContent = M.toMGRS(c.lat, c.lng).text;
  clearTimeout(roT); roT = setTimeout(() => elev(c.lat, c.lng).then(z => $("#ro-elev").textContent = `${Math.round(z)} m · ${Math.round(z * 3.281)} ft`).catch(() => $("#ro-elev").textContent = "elev n/a"), 250);
}
map.on("move", readout);

/* ---------- layers popover ---------- */
const pop = $("#layers");
$("#b-layers").onclick = () => { pop.hidden = !pop.hidden; $("#b-layers").setAttribute("aria-pressed", !pop.hidden); };
$("#base-list").innerHTML = Object.keys(BASES).map((k, i) => `<label><input type="radio" name="base" value="${esc(k)}" ${i ? "" : "checked"}> ${esc(k)}</label>`).join("");
$("#base-list").addEventListener("change", e => { map.removeLayer(base); base = BASES[e.target.value].addTo(map); base.bringToBack(); });
const opac = () => +$("#o-op").value / 100;
$("#o-hill").onchange = e => e.target.checked ? hill.setOpacity(opac()).addTo(map) : map.removeLayer(hill);
$("#o-tint").onchange = e => e.target.checked ? tint.setOpacity(opac()).addTo(map) : map.removeLayer(tint);
$("#o-op").oninput = () => { hill.setOpacity(opac()); tint.setOpacity(opac()); };
$("#o-grid").onchange = drawGrid;
$("#o-gfx").onchange = e => e.target.checked ? gfx.addTo(map) : map.removeLayer(gfx);
$("#o-water").onchange = e => e.target.checked ? water.addTo(map) : map.removeLayer(water);
$("#goto").addEventListener("submit", e => {
  e.preventDefault();
  const ll = M.parseMGRS($("#goto-in").value);
  if (!ll) { $("#goto-msg").textContent = "Couldn't read that grid. Try 17S PU 6213 7239 or PU 621 723."; return; }
  $("#goto-msg").textContent = M.toMGRS(...ll).text;
  map.setView(ll, 17); dropPin(L.latLng(ll)); pop.hidden = true;
});

/* ---------- my location ---------- */
let watch = null, me = null, meAcc = null, firstFix = true;
$("#b-loc").onclick = () => {
  const b = $("#b-loc");
  if (watch !== null) { navigator.geolocation.clearWatch(watch); watch = null; me && map.removeLayer(me); meAcc && map.removeLayer(meAcc); me = meAcc = null; b.setAttribute("aria-pressed", false); return; }
  if (!navigator.geolocation) { alert("Location is not available in this browser."); return; }
  b.setAttribute("aria-pressed", true); firstFix = true;
  watch = navigator.geolocation.watchPosition(p => {
    const ll = [p.coords.latitude, p.coords.longitude];
    if (!me) { me = L.marker(ll, { icon: L.divIcon({ className: "", html: '<div class="me-ic"></div>', iconSize: [18, 18], iconAnchor: [9, 9] }), zIndexOffset: 2000 }).addTo(map); meAcc = L.circle(ll, { radius: p.coords.accuracy, color: "#1e88e5", weight: 1, fillOpacity: .1, interactive: false }).addTo(map); }
    me.setLatLng(ll).bindTooltip(`You: ${M.toMGRS(...ll).text} (±${Math.round(p.coords.accuracy)} m)`); meAcc.setLatLng(ll).setRadius(p.coords.accuracy);
    if (firstFix) { map.setView(ll, Math.max(map.getZoom(), 16)); firstFix = false; }
  }, err => { b.setAttribute("aria-pressed", false); watch = null; alert("Couldn't get your location: " + err.message); }, { enableHighAccuracy: true, maximumAge: 5000 });
};

/* ---------- start ---------- */
const h = location.hash.match(/^#stop-(\d+)$/);
drawGrid(); readout();
if (h && T.stops.findIndex(s => s.id === +h[1]) >= 0) openStop(T.stops.findIndex(s => s.id === +h[1]));
else if (location.hash === "#ao") openAO();
addEventListener("resize", () => { if (cur && cur.tab === "los") runLOS(); });
}
