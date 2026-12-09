/* Bentonville TEWT — app logic (built on the Raeford Terrain Walk engine) */
{
const T = window.TW, M = window.MGRS;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const list = v => Array.isArray(v) ? `<ul>${v.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p>${esc(v)}</p>`;
const R = 6371008.8, D = Math.PI / 180;
const BLUE = "#1f56b3", RED = "#c8231b";
const side = s => s === "c" ? RED : BLUE;
const lsGet = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };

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
const mils = deg => Math.round(((deg % 360) + 360) % 360 * 6400 / 360);
const compass = h => ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(h / 45) % 8];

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
// Line of sight with earth curvature + refraction (k=0.13). Bare earth: trees are not modeled.
function los(pr, eye, tgt) {
  const h0 = pr[0].z + eye; let maxA = -Infinity;
  return pr.map((p, i) => {
    if (i === 0) return { ...p, vis: true };
    const top = p.z - p.d * p.d / (2 * R) * (1 - 0.13);
    const vis = (top + tgt - h0) / p.d >= maxA;
    maxA = Math.max(maxA, (top - h0) / p.d);
    return { ...p, vis };
  });
}

/* ---------- map ---------- */
const map = L.map("map", { zoomControl: false, maxBounds: L.latLngBounds(T.bounds).pad(0.6), minZoom: 12, maxZoom: 19 }).fitBounds(T.bounds);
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
const hill = L.tileLayer.wms("https://elevation.nationalmap.gov/arcgis/services/3DEPElevation/ImageServer/WMSServer", { layers: "3DEPElevation:Hillshade Multidirectional", format: "image/png", transparent: true, opacity: .55, attribution: "USGS 3DEP", maxZoom: 19 });
hill.on("add", () => { const p = hill.getContainer(); if (p) p.style.mixBlendMode = "multiply"; });
const ramp = [[30, [33, 102, 172]], [38, [103, 169, 207]], [44, [209, 229, 240]], [48, [253, 219, 199]], [53, [239, 138, 98]], [58, [178, 24, 43]]];
function col(z) {
  if (z <= ramp[0][0]) return ramp[0][1];
  for (let i = 1; i < ramp.length; i++) if (z <= ramp[i][0]) { const [z0, c0] = ramp[i - 1], [z1, c1] = ramp[i], t = (z - z0) / (z1 - z0); return c0.map((v, j) => Math.round(v + (c1[j] - v) * t)); }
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
  const st = { color: "#0b2a66", weight: 1, opacity: .7, interactive: false }, stMaj = { ...st, weight: 1.8 };
  const lab = v => sp === 100 ? String(Math.floor(v / 100) % 1000).padStart(3, "0") : String(Math.floor(v / 1000) % 100).padStart(2, "0");
  const ctr = map.getCenter(), cu = M.toUTM(ctr.lat, ctr.lng, zone);
  const topN = M.toUTM(b.getNorth(), ctr.lng, zone).N, leftE = M.toUTM(ctr.lat, b.getWest(), zone).E;
  for (let E = E0; E <= E1; E += sp) {
    const pts = []; for (let N = N0; N <= N1 + sp; N += (N1 - N0) / 8 || sp) pts.push(M.fromUTM(zone, E, N));
    L.polyline(pts, (E % (sp * 10) === 0) ? stMaj : st).addTo(gridLayer);
    L.marker(M.fromUTM(zone, E, topN - (topN - cu.N) * .04), { interactive: false, icon: L.divIcon({ className: "gl", html: lab(E), iconSize: [30, 14], iconAnchor: [-3, 0] }) }).addTo(gridLayer);
  }
  for (let N = N0; N <= N1; N += sp) {
    const pts = []; for (let E = E0; E <= E1 + sp; E += (E1 - E0) / 8 || sp) pts.push(M.fromUTM(zone, E, N));
    L.polyline(pts, (N % (sp * 10) === 0) ? stMaj : st).addTo(gridLayer);
    L.marker(M.fromUTM(zone, leftE + (cu.E - leftE) * .03, N), { interactive: false, icon: L.divIcon({ className: "gl", html: lab(N), iconSize: [30, 14], iconAnchor: [0, 16] }) }).addTo(gridLayer);
  }
}
map.on("moveend zoomend", drawGrid);
const lowz = () => map.getContainer().classList.toggle("lowz", map.getZoom() < 14);
map.on("zoomend", lowz); lowz();

/* ---------- static graphics ---------- */
const tip = (layer, txt, cls = "gfx-lbl", dir = "center") => layer.bindTooltip(esc(txt), { permanent: true, direction: dir, className: cls, interactive: false });
const anchor = p => L.circleMarker(p, { radius: 0, stroke: false, interactive: false });
const arrowHead = (layer, pts, color, size = 1) => { const n = pts.length, a = pts[n - 2], b = pts[n - 1], br = bearing(a, b);
  L.polygon([dest(...b, br, 40 * size), dest(...b, br + 145, 60 * size), dest(...b, br - 145, 60 * size)], { color, fillColor: color, fillOpacity: 1, weight: 1, interactive: false }).addTo(layer); };
const places = L.layerGroup().addTo(map);
T.places.forEach(p => tip(anchor(p.ll).addTo(places), p.t, "place-lbl " + p.cls + (p.cls === "town" ? "" : " minor")));
L.marker(T.ref.ll, { interactive: false, icon: L.divIcon({ className: "", html: `<div class="bridge-ic" title="Mill Creek bridge"></div>`, iconSize: [26, 14], iconAnchor: [13, 7] }) }).addTo(places);
anchor(T.ref.ll).addTo(places).bindTooltip("MILL CREEK BRIDGE", { permanent: true, direction: "left", offset: [-16, 0], className: "gfx-lbl red-lbl", interactive: false });

/* ---------- battle phases ---------- */
const phaseLayer = L.layerGroup().addTo(map);
let phase = 1;
function unitIcon(u) {
  const c = side(u.s);
  return L.divIcon({ className: "", iconSize: [44, 30], iconAnchor: [22, 15],
    html: `<div class="unit"><span class="ech" style="color:${c}">${esc(u.e)}</span><svg viewBox="0 0 44 28" width="44" height="28"><rect x="1.5" y="1.5" width="41" height="25" fill="${u.s === "c" ? "#ffd9d5" : "#d6e4ff"}" stroke="${c}" stroke-width="2.4"/><path d="M1.5 1.5 L42.5 26.5 M42.5 1.5 L1.5 26.5" stroke="${c}" stroke-width="1.8"/></svg><b style="color:${c}">${esc(u.n)}</b></div>` });
}
function drawPhase() {
  phaseLayer.clearLayers();
  document.querySelectorAll("#phases button").forEach(b => b.setAttribute("aria-pressed", +b.dataset.p === phase));
  if (!$("#o-phase").checked) return;
  const P = T.phases.find(p => p.id === phase); if (!P) return;
  (P.lines || []).forEach(l => {
    L.polyline(l.pts, { color: side(l.s), weight: 6, opacity: l.dash ? .5 : .9, dashArray: l.dash ? "4 8" : null, lineCap: "round", interactive: false }).addTo(phaseLayer);
    if (!l.dash) L.polyline(l.pts, { color: "#fff", weight: 1.2, opacity: .8, interactive: false }).addTo(phaseLayer);
  });
  (P.arrows || []).forEach(a => {
    const c = side(a.s);
    L.polyline(a.pts, { color: c, weight: a.dash ? 3.5 : 7, opacity: .85, dashArray: a.dash ? "10 7" : null, lineCap: "butt", interactive: false }).addTo(phaseLayer);
    arrowHead(phaseLayer, a.pts, c, a.dash ? .8 : 1.3);
  });
  (P.icons || []).forEach(i => {
    const c = side(i.s);
    const html = i.k === "guns" ? `<div class="mini" style="border-color:${c};color:${c}">●●●</div>` : i.k === "hosp" ? `<div class="mini" style="border-color:${c};color:${c}">✚</div>` : `<div class="mini flag" style="border-color:${c};color:${c}">HQ</div>`;
    L.marker(i.ll, { interactive: false, icon: L.divIcon({ className: "", html: html + `<span class="mini-lbl" style="color:${c}">${esc(i.n)}</span>`, iconSize: [26, 20], iconAnchor: [13, 10] }) }).addTo(phaseLayer);
  });
  (P.units || []).forEach(u => L.marker(u.ll, { interactive: false, icon: unitIcon(u), zIndexOffset: 500 }).addTo(phaseLayer));
  (P.labels || []).forEach(l => tip(anchor(l.ll).addTo(phaseLayer), l.t, "gfx-lbl " + (l.s === "c" ? "red-lbl" : "blue-lbl")));
  $("#phase-cap").innerHTML = `<b>${esc(P.tag)} · ${esc(P.name)}</b> ${esc(P.cap)}`;
}
$("#phases").innerHTML = T.phases.map(p => `<button data-p="${p.id}"><small>${esc(p.tag)}</small>${esc(p.name)}</button>`).join("") + `<button id="cap-tg" class="cap-tg" aria-label="Show phase summary" title="Phase summary">i</button>`;
$("#phases").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.id === "cap-tg") { $("#phase-cap").hidden = !$("#phase-cap").hidden; lsSet("bvCap", $("#phase-cap").hidden ? "0" : "1"); return; }
  phase = +b.dataset.p; if (!$("#o-phase").checked) $("#o-phase").checked = true; drawPhase();
});
if (lsGet("bvCap") === "0") $("#phase-cap").hidden = true;

/* ---------- stops ---------- */
const markers = T.stops.map((s, i) => L.marker([s.lat, s.lng], {
  icon: L.divIcon({ className: "", html: `<div class="stop-ic">${s.id}</div>`, iconSize: [34, 34], iconAnchor: [17, 17] }), title: s.name, zIndexOffset: 1000
}).on("click", () => openStop(i)).addTo(map));
const routeLine = L.polyline(T.stops.map(s => [s.lat, s.lng]), { color: "#8d6e12", weight: 3, dashArray: "2 8", opacity: .9, interactive: false });
$("#strip").innerHTML = T.stops.map((s, i) => `<button data-i="${i}"><i>${s.id}</i>${esc(s.name)}</button>`).join("");
$("#strip").addEventListener("click", e => { const b = e.target.closest("button"); if (b) openStop(+b.dataset.i); });

const REF = T.ref.ll;
const viewLayer = L.layerGroup().addTo(map);
const lr = L.canvas({ padding: .3 });
let cur = null; // {kind, i, view, tab, lens, obs, sv, hdg, eye}
let pin = null;
const EYES = [[1.8, "Soldier standing (1.8 m)"], [2.7, "Mounted officer (2.7 m)"], [6, "Second-floor window (6 m)"], [10, "Observer in a tree (10 m)"]];
const WF = T.wff, WFid = id => WF.find(w => w.id === id);
let myWff = WFid(lsGet("bvWff")) ? lsGet("bvWff") : "all";

function sheetOpen(min) { document.body.classList.add("sheet"); $("#sheet").hidden = false; $("#sheet").classList.toggle("min", !!min); }
function clearSel() { markers.forEach(m => m.getElement()?.firstChild?.classList.remove("on")); document.querySelectorAll("#strip button").forEach(b => b.classList.remove("on")); }
function closeSheet() {
  document.body.classList.remove("sheet"); $("#sheet").hidden = true; cur = null; viewLayer.clearLayers(); clearSel();
  if (pin) { map.removeLayer(pin); pin = null; }
  if (location.hash) history.replaceState(null, "", location.pathname + location.search);
}
function headerFor(lat, lng, kicker, name) {
  $("#sh-kicker").textContent = kicker; $("#sh-name").textContent = name;
  const g = M.toMGRS(lat, lng).text, d = dist([lat, lng], REF), b = bearing([lat, lng], REF);
  $("#sh-meta").innerHTML = `<span><b>${esc(g)}</b></span><span id="sh-el">elev …</span>` + (d > 150 ? `<span>Mill Creek bridge ${fmtD(d)} @ ${Math.round(b)}° (${mils(b)} mils)</span>` : "");
  elev(lat, lng).then(z => { const e = $("#sh-el"); if (e) e.textContent = `${Math.round(z)} m / ${Math.round(z * 3.281)} ft`; }).catch(() => { const e = $("#sh-el"); if (e) e.textContent = "elev n/a"; });
}

/* ---------- street view ---------- */
const coarse = matchMedia("(pointer: coarse)").matches;
function svURLs(lat, lng, hdg) {
  return {
    src: `https://maps.google.com/maps?q=&layer=c&cbll=${lat.toFixed(6)},${lng.toFixed(6)}&cbp=11,${Math.round(hdg)},0,0,0&output=svembed`,
    ext: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${lat.toFixed(6)},${lng.toFixed(6)}&heading=${Math.round(hdg)}&pitch=0&fov=90`
  };
}
const svIframe = src => `<div class="sv"><div class="sv-ph">Loading 360° ground view…</div><iframe allowfullscreen referrerpolicy="no-referrer-when-downgrade" src="${esc(src)}" title="Street-level 360 view"></iframe></div>`;
function svFrame(lat, lng, hdg) {
  const { src, ext } = svURLs(lat, lng, hdg);
  if (coarse && lsGet("svEmbed") !== "1") {
    return `<a class="sv-go" href="${esc(ext)}" target="_blank" rel="noopener"><b>Open 360° ground view</b><span>Google Maps Street View from the road · facing ${compass(hdg)} ${Math.round(hdg)}°</span></a>
    <div class="sv-links"><button class="lnk" id="sv-try" data-src="${esc(src)}">Try it inside this page</button><span>Back-swipe returns here</span></div>`;
  }
  return svIframe(src) + `<div class="sv-links"><span>From the public road · drag to look around · © Google</span><a href="${esc(ext)}" target="_blank" rel="noopener">Open in Google Maps ↗</a></div>` +
    (coarse ? `<div class="sv-links"><button class="lnk" id="sv-off">Blank? Use the Google Maps button instead</button></div>` : "");
}
document.addEventListener("click", e => {
  const t = e.target.closest("#sv-try, #sv-off"); if (!t) return;
  if (t.id === "sv-try") { lsSet("svEmbed", "1"); t.closest(".sv-links").previousElementSibling.outerHTML = svIframe(t.dataset.src); t.closest(".sv-links").outerHTML = `<div class="sv-links"><span>Loading… if it stays blank, tap below.</span><button class="lnk" id="sv-off">Use Google Maps instead</button></div>`; }
  else { lsSet("svEmbed", "0"); rerender(); }
});

/* ---------- photos ---------- */
const cFile = (f, w) => `https://commons.wikimedia.org/wiki/Special:FilePath/${encodeURIComponent(f.replace(/ /g, "_"))}${w ? "?width=" + w : ""}`;
const cPage = f => `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(f.replace(/ /g, "_"))}`;
function photoStrip(s) {
  const ph = s.photos || [], mk = s.markers || [];
  if (!ph.length && !mk.length) return "";
  return `<div class="photos">` +
    (ph.length ? `<div class="ph-row">${ph.map(p => `<a class="ph" href="${esc(cPage(p.file))}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(cFile(p.file, 480))}" alt="${esc(p.cap)}" onerror="this.closest('.ph').remove()"><span>${esc(p.cap)}</span></a>`).join("")}</div>
      <p class="small">Public photos from Wikimedia Commons. Tap a photo for its author and license.</p>` : "") +
    (mk.length ? `<div class="mk"><b>Marker photos and text on site</b>${mk.map(([t, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)} ↗</a>`).join("")}</div>` : "") +
  `</div>`;
}

/* ---------- line of sight ---------- */
function losPane() {
  const opts = EYES.some(([v]) => v === cur.eye) ? EYES : [...EYES, [cur.eye, `Observer (${cur.eye} m)`]];
  return `<div class="losctl">
    <label>Heading <input type="number" id="l-h" min="0" max="359" value="${Math.round(cur.hdg)}">°</label>
    <select id="l-r" aria-label="Range"><option value="1000">1 km</option><option value="2000" selected>2 km</option><option value="3000">3 km</option></select>
    <select id="l-e" aria-label="Observer height">${opts.map(([v, t]) => `<option value="${v}" ${v === cur.eye ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>
    <button class="btn ghost" id="l-vs">360° viewshed</button>
  </div>
  <div class="fig" id="l-fig"><svg></svg></div>
  <div class="legend"><span><i style="background:#2e7d32"></i>Visible</span><span><i style="background:#c8231b"></i>Dead ground / masked</span></div>
  <p class="stat" id="l-stat"></p>
  <details class="q"><summary>What am I looking at?</summary><div class="pad">
    <p><b>LOS profile.</b> A slice of the ground along the heading. Green ground can be seen by the observer; red is dead ground. The dashed line is the line of sight to the farthest point visible.</p>
    <p><b>360° viewshed.</b> The same calculation every 3° around the observer. Colored ground is visible; gaps are dead ground.</p>
    <p><b>Limits.</b> The ground model is bare-earth USGS 3DEP, so this is the ground with every tree removed. In 1865 most of this field was pine forest, as much of it is today. Read the results as the best case for observation, then ask what the woods took away. Confirm on the ground.</p>
  </div></details>`;
}
async function runLOS(draw = true) {
  if (!cur || cur.kind === "ao") return;
  const rng = +($("#l-r")?.value || 2000), eye = +($("#l-e")?.value || cur.eye || 1.8), tgt = 1.8;
  const { lat, lng, hdg } = cur.obs, token = (cur.token = Math.random());
  let pr;
  try { pr = los(await profile(lat, lng, hdg, rng, 10), eye, tgt); } catch (e) { const st = $("#l-stat"); if (st) st.textContent = "Elevation data didn't load. Check the connection and try again."; return; }
  if (cur?.token !== token) return;
  viewLayer.clearLayers();
  const csa = cur.lens === "csa", wc = csa ? RED : BLUE;
  const fov = 60, wedge = [[lat, lng]]; for (let a = -fov / 2; a <= fov / 2; a += 5) wedge.push(dest(lat, lng, hdg + a, Math.min(rng, 900)));
  L.polygon(wedge, { color: wc, weight: 1, fillOpacity: .12, interactive: false }).addTo(viewLayer);
  if (cur.obsMoved) L.marker([lat, lng], { interactive: false, icon: L.divIcon({ className: "", html: `<div class="obs-ic" style="border-color:${wc}"></div>`, iconSize: [22, 22], iconAnchor: [11, 11] }) }).addTo(viewLayer);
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
  const zmin = Math.floor(Math.min(...pr.map(p => p.z)) - 2), zmax = Math.ceil(Math.max(...pr.map(p => p.z), pr[0].z + eye) + 2);
  const X = d => pad.l + d / rng * (W - pad.l - pad.r), Y = z => H - pad.b - (z - zmin) / (zmax - zmin) * (H - pad.t - pad.b);
  let s = `<rect x="${pad.l}" y="${pad.t}" width="${W - pad.l - pad.r}" height="${H - pad.t - pad.b}" fill="#f4f7fb"/>`;
  s += `<path d="M${X(0)},${Y(zmin)} ${pr.map(p => `L${X(p.d).toFixed(1)},${Y(p.z).toFixed(1)}`).join(" ")} L${X(rng)},${Y(zmin)} Z" fill="#d8d2bf"/>`;
  for (let i = 1; i < pr.length; i++) s += `<line x1="${X(pr[i - 1].d)}" y1="${Y(pr[i - 1].z)}" x2="${X(pr[i].d)}" y2="${Y(pr[i].z)}" stroke="${pr[i].vis ? "#2e7d32" : "#c8231b"}" stroke-width="3"/>`;
  const far = [...pr].reverse().find(p => p.vis && p.d > 0);
  if (far) s += `<line x1="${X(0)}" y1="${Y(pr[0].z + eye)}" x2="${X(far.d)}" y2="${Y(far.z + tgt)}" stroke="${wc}" stroke-dasharray="4 3" stroke-width="1.2"/>`;
  s += `<circle cx="${X(0)}" cy="${Y(pr[0].z + eye)}" r="4" fill="${wc}"/>`;
  for (let d = 0; d <= rng; d += 500) s += `<text x="${X(d)}" y="${H - 6}" font-size="11" text-anchor="middle" fill="#555">${d / 1000} km</text>`;
  for (const z of [zmin, Math.round((zmin + zmax) / 2), zmax]) s += `<text x="${pad.l - 4}" y="${Y(z) + 4}" font-size="11" text-anchor="end" fill="#555">${z} m</text>`;
  svg.innerHTML = s;
  const visPct = Math.round(pr.filter(p => p.vis).length / pr.length * 100), firstMask = pr.find(p => !p.vis);
  $("#l-stat").textContent = `${csa ? "Confederate" : "Union"} observer · ${eye} m · heading ${Math.round(hdg)}° (${mils(hdg)} mils) · ${visPct}% of ground visible · ` +
    (firstMask ? `first dead ground at ${fmtD(firstMask.d)}` : `no dead ground out to ${fmtD(rng)}`) + " · trees not modeled";
}
async function viewshed() {
  if (!cur) return;
  const { lat, lng } = cur.obs, eye = +($("#l-e")?.value || 1.8), rng = Math.min(+($("#l-r")?.value || 2000), 2000), token = (cur.token = Math.random());
  $("#l-stat").textContent = "Computing 360° viewshed…";
  let rays;
  try { rays = await Promise.all(Array.from({ length: 120 }, (_, k) => profile(lat, lng, k * 3, rng, 20).then(p => los(p, eye, 1.8)))); }
  catch (e) { $("#l-stat").textContent = "Elevation data didn't load. Check the connection and try again."; return; }
  if (cur?.token !== token) return;
  viewLayer.clearLayers();
  let vis = 0, tot = 0;
  const vc = cur.lens === "csa" ? RED : "#2e7d32";
  rays.forEach(pr => {
    let seg = [pr[0]];
    for (let i = 1; i < pr.length; i++) {
      tot++; if (pr[i].vis) vis++;
      seg.push(pr[i]);
      if (i === pr.length - 1 || pr[i + 1].vis !== pr[i].vis) {
        if (pr[i].vis) L.polyline(seg.map(p => [p.lat, p.lng]), { color: vc, weight: 4, opacity: .5, interactive: false, renderer: lr }).addTo(viewLayer);
        seg = [pr[i]];
      }
    }
  });
  L.circle([lat, lng], { radius: rng, color: "#000", weight: 1, fill: false, dashArray: "4 4", interactive: false }).addTo(viewLayer);
  $("#l-stat").textContent = `360° viewshed to ${fmtD(rng)} from ${eye} m: ${Math.round(vis / tot * 100)}% of sampled ground visible (colored) with every tree removed. Gaps are dead ground.`;
}
function bindLOS() {
  ["#l-h", "#l-r", "#l-e"].forEach(s => $(s)?.addEventListener("change", () => {
    if (s === "#l-h") cur.obs.hdg = cur.hdg = ((+$("#l-h").value % 360) + 360) % 360;
    if (s === "#l-e") cur.eye = +$("#l-e").value;
    runLOS();
  }));
  $("#l-vs")?.addEventListener("click", viewshed);
}

/* ---------- warfighting functions ---------- */
function wffChips() {
  return `<div class="chips" role="group" aria-label="My warfighting function"><button data-w="all" class="${myWff === "all" ? "on" : ""}">All</button>${WF.map(w => `<button data-w="${w.id}" class="${myWff === w.id ? "on" : ""}">${esc(w.code)}</button>`).join("")}</div>`;
}
function wffPane(s) {
  const fns = myWff === "all" ? WF : [WFid(myWff)];
  return wffChips() + (myWff !== "all" ? `<p class="note"><b>${esc(WFid(myWff).name).toUpperCase()}.</b> ${esc(WFid(myWff).def)}</p>` : `<p class="note">Pick your assigned function to see only your talking points. The app remembers it on this phone.</p>`) +
    fns.filter(w => s.wff[w.id]).map(w => `<div class="wf"><h4>${esc(w.code)} · ${esc(w.name)}${w.lead[0] === s.id ? `<em>Lead</em>` : w.lead.includes(s.id) ? `<em class="sup">Support</em>` : ""}</h4>${list(s.wff[w.id])}</div>`).join("");
}
function bindChips(re) {
  document.querySelectorAll("#sh-body .chips").forEach(c => c.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return; myWff = b.dataset.w; lsSet("bvWff", myWff); re();
  }));
}

/* ---------- stop rendering ---------- */
function rerender() { if (!cur) return; cur.kind === "stop" ? renderStop() : cur.kind === "pin" ? renderPin() : openAO(); }
function renderStop() {
  const s = T.stops[cur.i], csa = cur.lens === "csa", views = csa ? s.confederate : s.union;
  cur.view = Math.min(cur.view, views.length - 1);
  const v = views[cur.view];
  if (cur.fromView) { cur.hdg = v.hdg; cur.eye = v.eye || 1.8; }
  cur.obs = { lat: v.obs ? v.obs[0] : s.lat, lng: v.obs ? v.obs[1] : s.lng, hdg: cur.hdg };
  cur.obsMoved = !!v.obs;
  cur.sv = v.sv || v.obs || [s.lat, s.lng];
  headerFor(s.lat, s.lng, `STAND ${s.id} of ${T.stops.length} · ${s.role}`, s.name);
  const obsNote = v.obs ? `Observer at ${esc(M.toMGRS(v.obs[0], v.obs[1], 4).text)}, looking ${compass(v.hdg)} ${v.hdg}° (${mils(v.hdg)} mils). The 360° view is from the nearest road, facing the same way.` : `${esc(v.label)} · heading ${v.hdg}° (${mils(v.hdg)} mils).`;
  const panes = {
    what: `<p class="lead">${esc(v.what)}</p><p class="note">${obsNote} Imagery may be older than what is on the ground.</p>` + photoStrip(s),
    wff: wffPane(s),
    union: `<p class="note">Union: Sherman's army group. Left Wing (Slocum), Right Wing (Howard).</p>${list(s.unionNotes)}`,
    csa: `<p class="note">Confederate: Johnston's combined army.</p>${list(s.csaNotes)}`,
    los: losPane()
  };
  $("#sh-body").innerHTML =
    `<div class="lens" role="tablist" aria-label="Point of view"><button data-l="union" class="${!csa ? "on" : ""}">Union view</button><button data-l="csa" class="${csa ? "on" : ""}">Confederate view</button></div>` +
    `<div class="views">${views.map((w, k) => `<button data-v="${k}" class="${k === cur.view ? "on" : ""}">${esc(w.label)}<small>${w.hdg}° · ${mils(w.hdg)} mils</small></button>`).join("")}</div>` +
    svFrame(cur.sv[0], cur.sv[1], cur.hdg) +
    `<div class="tabs">${[["what", csa ? "CSA SEES" : "WHAT"], ["wff", "WfF"], ["union", "UNION"], ["csa", "CONFED"], ["los", "LOS"]].map(([k, t]) => `<button data-t="${k}" class="${k === cur.tab ? "on" : ""}">${t}</button>`).join("")}</div>` +
    `<div class="pane">${panes[cur.tab]}</div>` +
    `<div class="dp"><h3>Decision point</h3><p>${esc(s.dp)}</p></div>` +
    `<details class="q"><summary>Discussion questions</summary><ol>${s.questions.map(q => `<li>${esc(q)}</li>`).join("")}</ol></details>`;
  $("#sh-body .lens").addEventListener("click", e => { const b = e.target.closest("button"); if (!b || b.dataset.l === cur.lens) return; cur.lens = b.dataset.l; cur.view = 0; cur.fromView = true; renderStop(); });
  $("#sh-body .views").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cur.view = +b.dataset.v; cur.fromView = true; renderStop(); });
  bindTabs(); bindChips(renderStop);
  cur.fromView = false;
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
  const keep = cur && cur.kind === "stop" ? { tab: cur.tab, lens: cur.lens } : { tab: "what", lens: "union" };
  cur = { kind: "stop", i, view: 0, ...keep, fromView: true, eye: 1.8 };
  clearSel();
  markers[i].getElement()?.firstChild?.classList.add("on");
  document.querySelector(`#strip button[data-i="${i}"]`)?.classList.add("on");
  document.querySelector(`#strip button[data-i="${i}"]`)?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  const s = T.stops[i];
  phase = s.phase; drawPhase();
  sheetOpen(false);
  renderStop();
  const z = Math.max(Math.min(map.getZoom(), 16), 15), wide = innerWidth >= 900, off = wide ? [-240, 0] : [0, innerHeight * .3];
  const p = map.project([s.lat, s.lng], z).add(L.point(-off[0], off[1]));
  map.setView(map.unproject(p, z), z);
  history.replaceState(null, "", `#stop-${s.id}`);
}

/* ---------- dropped pin ---------- */
function renderPin() {
  cur.obs = { lat: cur.lat, lng: cur.lng, hdg: cur.hdg }; cur.sv = [cur.lat, cur.lng]; cur.obsMoved = false; cur.lens = "union";
  headerFor(cur.lat, cur.lng, "DROPPED PIN", "Ground check");
  const toB = Math.round(bearing([cur.lat, cur.lng], REF));
  $("#sh-body").innerHTML =
    `<div class="views">${[0, 90, 180, 270].map(h => `<button data-h="${h}" class="${Math.round(cur.hdg) === h ? "on" : ""}">${["North", "East", "South", "West"][h / 90]}<small>${h}°</small></button>`).join("")}<button data-h="${toB}">Toward Mill Creek bridge<small>${toB}°</small></button></div>` +
    svFrame(cur.lat, cur.lng, cur.hdg) +
    `<div class="tabs" style="grid-template-columns:1fr 1fr"><button data-t="los" class="${cur.tab === "los" ? "on" : ""}">LOS PROFILE</button><button data-t="what" class="${cur.tab !== "los" ? "on" : ""}">NOTES</button></div>` +
    `<div class="pane">${cur.tab === "los" ? losPane() : `<p>Use this pin to check any point: grid, elevation, ground view and line of sight. Drag the pin to move it.</p><p class="note">No 360° imagery? Street View only covers public roads, not the trails or the fields. Move the pin onto the nearest road.</p>`}</div>`;
  $("#sh-body .views").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cur.hdg = +b.dataset.h; renderPin(); });
  bindTabs();
  if (cur.tab === "los") { bindLOS(); requestAnimationFrame(() => runLOS()); } else runLOS(false);
}
function dropPin(ll) {
  clearSel();
  if (pin) map.removeLayer(pin);
  pin = L.marker(ll, { draggable: true, icon: L.divIcon({ className: "", html: '<div class="pin-ic"></div>', iconSize: [22, 22], iconAnchor: [3, 21] }) }).addTo(map);
  pin.on("dragend", () => { const p = pin.getLatLng(); cur.lat = p.lat; cur.lng = p.lng; renderPin(); });
  cur = { kind: "pin", lat: ll.lat, lng: ll.lng, hdg: Math.round(bearing([ll.lat, ll.lng], REF)), tab: "los", lens: "union", eye: 1.8 };
  sheetOpen(false); renderPin();
  history.replaceState(null, "", location.pathname + location.search);
}

/* ---------- overview ---------- */
function openAO(tab) {
  if (pin) { map.removeLayer(pin); pin = null; }
  cur = { kind: "ao", aoTab: tab || cur?.aoTab || "scn" }; viewLayer.clearLayers(); clearSel();
  $("#sh-kicker").textContent = "19–21 MARCH 1865 · JOHNSTON COUNTY, NC"; $("#sh-name").textContent = "Situation, functions & brief";
  const sc = T.scenario;
  const len = T.stops.reduce((a, s, i) => i ? a + dist([T.stops[i - 1].lat, T.stops[i - 1].lng], [s.lat, s.lng]) : 0, 0);
  $("#sh-meta").innerHTML = `<span>${T.stops.length} stands · ${fmtD(len)} straight-line</span><span>Union ~60,000 · Confederate ~21,000 engaged</span>`;
  const tabs = [["scn", "SITUATION"], ["tl", "TIMELINE"], ["wff", "WfF"], ["brief", "BRIEF"], ["help", "HOW TO"]];
  const matrix = `<div class="scroll"><table class="ref mx"><thead><tr><th>Function</th>${T.stops.map(s => `<th>${s.id}</th>`).join("")}</tr></thead><tbody>${WF.map(w => `<tr><td><b>${esc(w.code)}</b></td>${T.stops.map(s => w.lead[0] === s.id ? `<td class="L">LEAD</td>` : w.lead.includes(s.id) ? `<td class="S">sup</td>` : `<td></td>`).join("")}</tr>`).join("")}</tbody></table></div>
    <p class="small">${T.stops.map(s => `${s.id} ${esc(s.name)}`).join(" · ")}</p>`;
  const panes = {
    scn: `<p class="lead">${esc(sc.situation)}</p><h4 class="u">Union</h4><p>${esc(sc.union)}</p><h4 class="c">Confederate</h4><p>${esc(sc.confederate)}</p><h4>Johnston's concept</h4><p>${esc(sc.concept)}</p>
      <h4>Period maps</h4><div class="ph-row">${sc.maps.map(p => `<a class="ph wide" href="${esc(cPage(p.file))}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(cFile(p.file, 800))}" alt="${esc(p.cap)}" onerror="this.closest('.ph').remove()"><span>${esc(p.cap)}</span></a>`).join("")}</div>
      <p class="note">${esc(sc.note)}</p>`,
    tl: `<div class="tl">${T.timeline.map(([d, t]) => `<div><code>${esc(d)}</code>${esc(t)}</div>`).join("")}</div>`,
    wff: wffChips() + (myWff === "all" ? `<h4>Who leads where</h4>${matrix}` : "") + (myWff === "all" ? WF : [WFid(myWff)]).map(w => `<div class="wf big"><h3>${esc(w.code)} · ${esc(w.name)}</h3><p class="note">${esc(w.def)}</p>
      <h4>Talking points</h4>${list(w.pts)}<h4>Lead stands</h4><div class="go">${w.lead.map((n, k) => `<button data-go="${n}">${n} · ${esc(T.stops[n - 1].name)}${k ? "" : " (lead)"}</button>`).join("")}</div>
      <h4>Discussion questions</h4>${list(w.qs)}<h4>ARSOF today</h4>${list(w.sof)}</div>`).join(""),
    brief: `<p>Each student briefs their function at its lead stand and supports at the others. 5 to 7 minutes.</p><ol class="how">${T.brief.map(([h, t]) => `<li><b>${esc(h)}.</b> ${esc(t)}</li>`).join("")}</ol><h4>Assignment matrix</h4>${matrix}`,
    help: `<ol class="how">
      <li>Tap a numbered stand, or use the strip at the bottom. Each stand has look directions with a 360° ground view from the public road, plus public photos and links to the marker photos on site.</li>
      <li><b>Union view / Confederate view.</b> Union looks from the stand or a Union position. Confederate moves the observer to a Confederate position and points it at the Union side.</li>
      <li><b>WfF.</b> Pick your assigned function once. Every stand then shows your talking points, and the overview shows your full brief.</li>
      <li><b>Phase buttons</b> (top left) show the units, lines and attacks for each phase. Opening a stand jumps to its phase.</li>
      <li><b>LOS.</b> Pick observer height (soldier, mounted officer, second floor, tree). The ground model has no trees, so it shows the best case.</li>
      <li>Tap anywhere on the map to drop a pin and check grid, elevation, ground view and LOS there.</li>
      <li>Layers: imagery, lidar hillshade, elevation tint, MGRS grid, battle graphics, and go to a grid.</li>
      <li>Share a function directly: add <code>#wff-c2</code>, <code>#wff-mm</code>, <code>#wff-intel</code>, <code>#wff-fires</code>, <code>#wff-sust</code> or <code>#wff-prot</code> to the link.</li></ol>`
  };
  $("#sh-body").innerHTML = `<div class="tabs ao">${tabs.map(([k, t]) => `<button data-a="${k}" class="${k === cur.aoTab ? "on" : ""}">${t}</button>`).join("")}</div><div class="pane">${panes[cur.aoTab]}</div>`;
  $("#sh-body .tabs").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { openAO(b.dataset.a); $("#sh-body").scrollTop = 0; } });
  $("#sh-body .pane").addEventListener("click", e => { const b = e.target.closest("[data-go]"); if (b) openStop(+b.dataset.go - 1); });
  bindChips(() => openAO(cur.aoTab));
  sheetOpen(false);
  if (!tab) map.fitBounds(L.latLngBounds(T.stops.map(s => [s.lat, s.lng])).pad(.15), { paddingBottomRight: innerWidth >= 900 ? [470, 0] : [0, innerHeight * .6] });
  history.replaceState(null, "", cur.aoTab === "wff" && myWff !== "all" ? `#wff-${myWff}` : "#ao");
}

$("#sh-close").onclick = closeSheet;
$("#sh-prev").onclick = () => cur?.kind === "stop" ? openStop((cur.i + T.stops.length - 1) % T.stops.length) : openStop(T.stops.length - 1);
$("#sh-next").onclick = () => cur?.kind === "stop" ? openStop((cur.i + 1) % T.stops.length) : openStop(0);
$("#grip").onclick = () => $("#sheet").classList.toggle("min");
$("#b-ao").onclick = () => openAO();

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
map.on("click", e => { if (!pop.hidden) { pop.hidden = true; $("#b-layers").setAttribute("aria-pressed", false); return; } dropPin(e.latlng); });
$("#base-list").innerHTML = Object.keys(BASES).map((k, i) => `<label><input type="radio" name="base" value="${esc(k)}" ${i ? "" : "checked"}> ${esc(k)}</label>`).join("");
$("#base-list").addEventListener("change", e => { map.removeLayer(base); base = BASES[e.target.value].addTo(map); base.bringToBack(); });
const opac = () => +$("#o-op").value / 100;
$("#o-hill").onchange = e => e.target.checked ? hill.setOpacity(opac()).addTo(map) : map.removeLayer(hill);
$("#o-tint").onchange = e => e.target.checked ? tint.setOpacity(opac()).addTo(map) : map.removeLayer(tint);
$("#o-op").oninput = () => { hill.setOpacity(opac()); tint.setOpacity(opac()); };
$("#o-grid").onchange = drawGrid;
$("#o-phase").onchange = () => { drawPhase(); $("#phase-cap").classList.toggle("off", !$("#o-phase").checked); };
$("#o-places").onchange = e => e.target.checked ? places.addTo(map) : map.removeLayer(places);
$("#o-route").onchange = e => e.target.checked ? routeLine.addTo(map) : map.removeLayer(routeLine);
$("#goto").addEventListener("submit", e => {
  e.preventDefault();
  const ll = M.parseMGRS($("#goto-in").value);
  if (!ll) { $("#goto-msg").textContent = "Couldn't read that grid. Try 17S QV 4544 1131 or QV 454 113."; return; }
  $("#goto-msg").textContent = M.toMGRS(...ll).text;
  map.setView(ll, 17); dropPin(L.latLng(ll)); pop.hidden = true;
});

/* ---------- my location ---------- */
let watch = null, me = null, meAcc = null, firstFix = true;
const locMsg = t => { $("#loc-msg").textContent = t; $("#loc-msg").hidden = !t; if (t) setTimeout(() => { $("#loc-msg").hidden = true; }, 5000); };
$("#b-loc").onclick = () => {
  const b = $("#b-loc");
  if (watch !== null) { navigator.geolocation.clearWatch(watch); watch = null; me && map.removeLayer(me); meAcc && map.removeLayer(meAcc); me = meAcc = null; b.setAttribute("aria-pressed", false); return; }
  if (!navigator.geolocation) { locMsg("Location is not available in this browser."); return; }
  b.setAttribute("aria-pressed", true); firstFix = true;
  watch = navigator.geolocation.watchPosition(p => {
    const ll = [p.coords.latitude, p.coords.longitude];
    if (!me) { me = L.marker(ll, { icon: L.divIcon({ className: "", html: '<div class="me-ic"></div>', iconSize: [18, 18], iconAnchor: [9, 9] }), zIndexOffset: 2000 }).addTo(map); meAcc = L.circle(ll, { radius: p.coords.accuracy, color: "#1e88e5", weight: 1, fillOpacity: .1, interactive: false }).addTo(map); }
    me.setLatLng(ll).bindTooltip(`You: ${M.toMGRS(...ll).text} (±${Math.round(p.coords.accuracy)} m)`); meAcc.setLatLng(ll).setRadius(p.coords.accuracy);
    if (firstFix) { map.setView(ll, Math.max(map.getZoom(), 16)); firstFix = false; }
  }, err => { b.setAttribute("aria-pressed", false); watch = null; locMsg("Couldn't get your location: " + err.message); }, { enableHighAccuracy: true, maximumAge: 5000 });
};

/* ---------- start ---------- */
drawGrid(); readout(); drawPhase();
const h = location.hash.match(/^#stop-(\d+)$/), hw = location.hash.match(/^#wff-(\w+)$/);
if (h && T.stops.findIndex(s => s.id === +h[1]) >= 0) openStop(T.stops.findIndex(s => s.id === +h[1]));
else if (hw && WFid(hw[1])) { myWff = hw[1]; lsSet("bvWff", myWff); openAO("wff"); }
else if (location.hash === "#ao") openAO();
addEventListener("resize", () => { if (cur && cur.tab === "los") runLOS(); });
}
