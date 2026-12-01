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

/* ---------- buildings (OSM footprints as boxes, estimated heights) ---------- */
const HT = { h: 7, m: 4.5, y: 6, r: 6, s: 7, a: 9, g: 8 };
const NAMED_HT = { "Hoke County Courthouse": 15, "Hoke County CourtHouse": 17, "Raeford Presbyterian Church": 12, "First Baptist Church": 12, "Hoke County Jail": 9, "ALPLA": 12, "Unilever": 12, "Raeford-Hoke Museum": 9, "Hoke County Administrative Offices": 9 };
const BLD = (window.TW_BLD || "").split(",").filter(Boolean).map(s => {
  const t = s[0], f = s.slice(1).split("."), name = f.slice(4).join(".");
  const lat = 34.95 + parseInt(f[0], 36) / 1e5, lng = -79.235 + parseInt(f[1], 36) / 1e5;
  const w = parseInt(f[2], 36), dpt = parseInt(f[3], 36);
  const dLat = dpt / 2 / 111000, dLng = w / 2 / (111000 * Math.cos(lat * D));
  // historic downtown core: assume two stories unless named
  const core = lat > 34.9785 && lat < 34.9845 && lng > -79.2255 && lng < -79.2225;
  const h = NAMED_HT[name] || (core && t === "y" ? 8 : HT[t] || 6);
  return { t, name, lat, lng, s: lat - dLat, n: lat + dLat, w: lng - dLng, e: lng + dLng, h };
});
const BGRID = new Map(), BG = 0.002;
BLD.forEach((b, i) => {
  for (let a = Math.floor(b.s / BG); a <= Math.floor(b.n / BG); a++) for (let c = Math.floor(b.w / BG); c <= Math.floor(b.e / BG); c++) {
    const k = a + ":" + c; if (!BGRID.has(k)) BGRID.set(k, []); BGRID.get(k).push(i);
  }
});
function bldAt(lat, lng) {
  const arr = BGRID.get(Math.floor(lat / BG) + ":" + Math.floor(lng / BG)); if (!arr) return null;
  for (const i of arr) { const b = BLD[i]; if (lat >= b.s && lat <= b.n && lng >= b.w && lng <= b.e) return b; }
  return null;
}

async function profile(lat, lng, hdg, range, step, withB) {
  const pts = [];
  for (let d = 0; d <= range; d += step) pts.push([d, ...dest(lat, lng, hdg, d)]);
  const zs = await Promise.all(pts.map(p => elev(p[1], p[2])));
  return pts.map((p, i) => { const b = withB && p[0] > 20 ? bldAt(p[1], p[2]) : null; return { d: p[0], lat: p[1], lng: p[2], z: zs[i], bh: b ? b.h : 0, bn: b ? b.name : "" }; });
}
// Line of sight with earth curvature + refraction (k=0.13). Buildings add height to the surface.
function los(pr, eye, tgt) {
  const h0 = pr[0].z + eye; let maxA = -Infinity;
  return pr.map((p, i) => {
    if (i === 0) return { ...p, vis: true };
    const drop = p.d * p.d / (2 * R) * (1 - 0.13), top = p.z + p.bh - drop;
    const vis = (top + (p.bh ? 0 : tgt) - h0) / p.d >= maxA;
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
const ramp = [[55, [33, 102, 172]], [62, [103, 169, 207]], [68, [209, 229, 240]], [72, [253, 219, 199]], [76, [239, 138, 98]], [80, [178, 24, 43]]];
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
const lowz = () => map.getContainer().classList.toggle("lowz", map.getZoom() < 15);
map.on("zoomend", lowz); lowz();

/* ---------- graphics ---------- */
const G = T.graphics;
const gfx = L.layerGroup().addTo(map), water = L.layerGroup().addTo(map), mcoo = L.layerGroup(), blds = L.layerGroup();
const tip = (layer, txt, cls = "gfx-lbl", dir = "center") => layer.bindTooltip(esc(txt), { permanent: true, direction: dir, className: cls, interactive: false });
const anchor = p => L.circleMarker(p, { radius: 0, stroke: false, interactive: false });
const arrow = (layer, pts, color = "#000", size = 1) => { const n = pts.length, a = pts[n - 2], b = pts[n - 1], br = bearing(a, b);
  L.polygon([dest(...b, br, 45 * size), dest(...b, br + 145, 70 * size), dest(...b, br - 145, 70 * size)], { color, fillColor: color, fillOpacity: 1, weight: 1, interactive: false }).addTo(layer); };
[[G.westBdy, 7, "left"], [G.eastBdy, 6, "right"], [G.northLimit, 9, "top"]].forEach(([o, k, dir]) => {
  L.polyline(o.pts, { color: "#000", weight: 3.5, opacity: .85, interactive: false }).addTo(gfx);
  L.polyline(o.pts, { color: "#fff", weight: 1.2, dashArray: "2 10", interactive: false }).addTo(gfx);
  tip(anchor(o.pts[k]).addTo(gfx), o.name, "gfx-lbl", dir);
});
L.polyline(G.axis.pts, { color: "#000", weight: 9, opacity: .2, interactive: false }).addTo(gfx);
L.polyline(G.axis.pts, { color: "#000", weight: 2.5, dashArray: "10 6", interactive: false }).addTo(gfx);
tip(anchor(G.axis.pts[3]).addTo(gfx), G.axis.name, "gfx-lbl minor", "left");
L.polyline(G.foot.pts, { color: "#1f56b3", weight: 3, dashArray: "2 6", interactive: false }).addTo(gfx);
arrow(gfx, G.foot.pts, "#1f56b3");
tip(anchor(G.foot.pts[3]).addTo(gfx), G.foot.name, "gfx-lbl minor", "left");
const lineWithLabel = o => { L.polyline(o.pts, { color: "#000", weight: 2.5, interactive: false }).addTo(gfx); tip(anchor(o.pts[0]).addTo(gfx), o.name, "gfx-lbl minor", "left"); };
lineWithLabel(G.ld); G.pls.forEach(lineWithLabel);
tip(L.polygon(G.town.pts, { color: "#000", weight: 1.5, dashArray: "6 5", fill: false, interactive: false }).addTo(gfx), G.town.name, "gfx-lbl minor", "center");
G.drainages.forEach(w => {
  L.polyline(w.pts, { color: "#1565c0", weight: 3, opacity: .75, dashArray: "6 4", interactive: false }).addTo(water);
  tip(anchor(w.pts[Math.floor(w.pts.length / 2)]).addTo(water), w.name, "h2o-lbl minor", "right");
});
// MCOO-style: avenues of approach (blue friendly / red threat) and mobility corridors (black, echelon symbol)
G.aas.forEach(a => {
  const c = a.side === "threat" ? "#c8231b" : "#1f56b3";
  L.polyline(a.pts, { color: c, weight: 16, opacity: .25, lineCap: "butt", interactive: false }).addTo(mcoo);
  arrow(mcoo, a.pts, c, 1.8);
  tip(anchor(a.pts[1]).addTo(mcoo), a.lbl, "gfx-lbl aa-lbl" + (a.side === "threat" ? " red" : " blue"), "right");
});
G.corridors.forEach(m => {
  L.polyline(m.pts, { color: "#000", weight: 3, interactive: false }).addTo(mcoo);
  arrow(mcoo, m.pts, "#000", .8);
  tip(anchor(m.pts[Math.floor(m.pts.length / 2)]).addTo(mcoo), `${m.ech} ${m.lbl}`, "gfx-lbl mc-lbl", "left");
});
// buildings by estimated height
const bldCanvas = L.canvas({ padding: .2 });
BLD.forEach(b => {
  const c = b.h >= 12 ? "#c8231b" : b.h >= 8 ? "#e08a1e" : b.h >= 6.5 ? "#9c8b6e" : "#bdb7a6";
  const r = L.rectangle([[b.s, b.w], [b.n, b.e]], { renderer: bldCanvas, color: "#3a3a3a", weight: .6, fillColor: c, fillOpacity: .75 }).addTo(blds);
  r.bindTooltip(`${b.name ? esc(b.name) + "<br>" : ""}est. ${b.h} m (${b.h >= 12 ? "3+ stories" : b.h >= 8 ? "2 stories" : "1 story"})`);
});

/* ---------- stops ---------- */
const markers = T.stops.map((s, i) => L.marker([s.lat, s.lng], {
  icon: L.divIcon({ className: "", html: `<div class="stop-ic">${s.id}</div>`, iconSize: [34, 34], iconAnchor: [17, 17] }), title: s.name, zIndexOffset: 1000
}).on("click", () => openStop(i)).addTo(map));
$("#strip").innerHTML = T.stops.map((s, i) => `<button data-i="${i}"><i>${s.id}</i>${esc(s.name)}</button>`).join("");
$("#strip").addEventListener("click", e => { const b = e.target.closest("button"); if (b) openStop(+b.dataset.i); });

const CH = [T.stops.at(-1).lat, T.stops.at(-1).lng]; // courthouse
const viewLayer = L.layerGroup().addTo(map);
const lr = L.canvas({ padding: .3 });
let cur = null; // {kind, i, view, tab, lens, lat, lng, hdg, eye}
let pin = null;
const EYES = [[1.8, "Dismount (1.8 m)"], [3, "Stryker RWS (3 m)"], [5, "2nd-floor window (5 m)"], [8.5, "3rd-floor window (8.5 m)"], [12, "Industrial roof (12 m)"], [14, "3-story roof (14 m)"]];

function sheetOpen(min) { $("#sheet").hidden = false; $("#sheet").classList.toggle("min", !!min); }
function clearSel() { markers.forEach(m => m.getElement()?.firstChild?.classList.remove("on")); document.querySelectorAll("#strip button").forEach(b => b.classList.remove("on")); }
function closeSheet() {
  $("#sheet").hidden = true; cur = null; viewLayer.clearLayers(); clearSel();
  if (pin) { map.removeLayer(pin); pin = null; }
  if (location.hash) history.replaceState(null, "", location.pathname + location.search);
}
function headerFor(lat, lng, kicker, name) {
  $("#sh-kicker").textContent = kicker; $("#sh-name").textContent = name;
  const g = M.toMGRS(lat, lng).text, d = dist([lat, lng], CH), b = bearing([lat, lng], CH);
  $("#sh-meta").innerHTML = `<span><b>${esc(g)}</b></span><span id="sh-el">elev …</span>` + (d > 150 ? `<span>Courthouse ${fmtD(d)} @ ${Math.round(b)}° (${mils(b)} mils)</span>` : "");
  elev(lat, lng).then(z => { const e = $("#sh-el"); if (e) e.textContent = `${Math.round(z)} m / ${Math.round(z * 3.281)} ft`; }).catch(() => {});
}

/* ---------- street view ---------- */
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
  if (coarse && lsGet("svEmbed") !== "1") {
    return `<a class="sv-go" href="${esc(ext)}" target="_blank" rel="noopener"><b>Open 360° ground view</b><span>Google Maps Street View · facing ${compass(hdg)} ${Math.round(hdg)}°</span></a>
    <div class="sv-links"><button class="lnk" id="sv-try" data-src="${esc(src)}">Try it inside this page</button><span>Back-swipe returns here</span></div>`;
  }
  return svIframe(src) + `<div class="sv-links"><span>Drag to look around · imagery © Google</span><a href="${esc(ext)}" target="_blank" rel="noopener">Open in Google Maps ↗</a></div>` +
    (coarse ? `<div class="sv-links"><button class="lnk" id="sv-off">Blank? Use the Google Maps button instead</button></div>` : "");
}
document.addEventListener("click", e => {
  const t = e.target.closest("#sv-try, #sv-off"); if (!t) return;
  if (t.id === "sv-try") { lsSet("svEmbed", "1"); t.closest(".sv-links").previousElementSibling.outerHTML = svIframe(t.dataset.src); t.closest(".sv-links").outerHTML = `<div class="sv-links"><span>Loading… if it stays blank, tap below.</span><button class="lnk" id="sv-off">Use Google Maps instead</button></div>`; }
  else { lsSet("svEmbed", "0"); rerender(); }
});

/* ---------- line of sight ---------- */
function losPane() {
  const opts = EYES.some(([v]) => v === cur.eye) ? EYES : [...EYES, [cur.eye, `Observer (${cur.eye} m)`]];
  return `<div class="losctl">
    <label>Heading <input type="number" id="l-h" min="0" max="359" value="${Math.round(cur.hdg)}">°</label>
    <select id="l-r" aria-label="Range"><option value="1000">1 km</option><option value="2000" selected>2 km</option><option value="3000">3 km</option></select>
    <select id="l-e" aria-label="Observer height">${opts.map(([v, t]) => `<option value="${v}" ${v === cur.eye ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>
    <label class="chk sm"><input type="checkbox" id="l-b" ${cur.bld !== false ? "checked" : ""}> Buildings</label>
    <button class="btn ghost" id="l-vs">360° viewshed</button>
  </div>
  <div class="fig" id="l-fig"><svg></svg></div>
  <div class="legend"><span><i style="background:#2e7d32"></i>Visible</span><span><i style="background:#c8231b"></i>Dead ground / masked</span><span><i style="background:#8d8676"></i>Building (est.)</span></div>
  <p class="stat" id="l-stat"></p>
  <details class="q"><summary>What am I looking at?</summary><div class="pad">
    <p><b>LOS profile.</b> A slice of the ground along the heading. Green ground can be seen by the observer; red is dead ground. The dashed line is the line of sight to the farthest point you can see. The observer height sets how high the eye is: a dismount, a Stryker RWS, a window, or a roof.</p>
    <p><b>360° viewshed.</b> The same calculation run in every direction around the observer, every 3°. Green on the map is ground the observer can see; gaps are dead ground. Use it to answer: where can I move without being seen from here, and what can I cover from here?</p>
    <p><b>Limits.</b> The ground model is bare-earth USGS 3DEP. Buildings come from OpenStreetMap footprints with <i>estimated</i> heights (one story about 6 m, two stories about 8 m, the courthouse about 15 m). Trees are not modeled, so in the pines you will see far less than shown. Confirm on the ground.</p>
  </div></details>`;
}
async function runLOS(draw = true) {
  if (!cur || cur.kind === "ao") return;
  const rng = +($("#l-r")?.value || 2000), eye = +($("#l-e")?.value || cur.eye || 1.8), tgt = 1.8, withB = $("#l-b") ? $("#l-b").checked : cur.bld !== false;
  const { lat, lng, hdg } = cur.obs, token = (cur.token = Math.random());
  const pr = los(await profile(lat, lng, hdg, rng, 10, withB), eye, tgt);
  if (cur?.token !== token) return;
  viewLayer.clearLayers();
  const threat = cur.lens === "threat", wc = threat ? "#c8231b" : "#1f56b3";
  const fov = 60, wedge = [[lat, lng]]; for (let a = -fov / 2; a <= fov / 2; a += 5) wedge.push(dest(lat, lng, hdg + a, Math.min(rng, 900)));
  L.polygon(wedge, { color: wc, weight: 1, fillOpacity: .12, interactive: false }).addTo(viewLayer);
  if (threat) L.marker([lat, lng], { interactive: false, icon: L.divIcon({ className: "", html: `<div class="thr-obs"></div>`, iconSize: [22, 22], iconAnchor: [11, 11] }) }).addTo(viewLayer);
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
  const tops = pr.map(p => p.z + p.bh), zmin = Math.floor(Math.min(...pr.map(p => p.z)) - 2), zmax = Math.ceil(Math.max(...tops, pr[0].z + eye) + 2);
  const X = d => pad.l + d / rng * (W - pad.l - pad.r), Y = z => H - pad.b - (z - zmin) / (zmax - zmin) * (H - pad.t - pad.b);
  let s = `<rect x="${pad.l}" y="${pad.t}" width="${W - pad.l - pad.r}" height="${H - pad.t - pad.b}" fill="#f4f7fb"/>`;
  pr.forEach((p, i) => { if (p.bh && i) s += `<rect x="${X(p.d - 5).toFixed(1)}" y="${Y(p.z + p.bh).toFixed(1)}" width="${Math.max(1, X(10) - X(0)).toFixed(1)}" height="${(Y(p.z) - Y(p.z + p.bh)).toFixed(1)}" fill="#8d8676"/>`; });
  s += `<path d="M${X(0)},${Y(zmin)} ${pr.map(p => `L${X(p.d).toFixed(1)},${Y(p.z).toFixed(1)}`).join(" ")} L${X(rng)},${Y(zmin)} Z" fill="#d8d2bf"/>`;
  for (let i = 1; i < pr.length; i++) s += `<line x1="${X(pr[i - 1].d)}" y1="${Y(pr[i - 1].z + pr[i - 1].bh)}" x2="${X(pr[i].d)}" y2="${Y(pr[i].z + pr[i].bh)}" stroke="${pr[i].vis ? "#2e7d32" : "#c8231b"}" stroke-width="3"/>`;
  const far = [...pr].reverse().find(p => p.vis && p.d > 0);
  if (far) s += `<line x1="${X(0)}" y1="${Y(pr[0].z + eye)}" x2="${X(far.d)}" y2="${Y(far.z + (far.bh || tgt))}" stroke="${wc}" stroke-dasharray="4 3" stroke-width="1.2"/>`;
  s += `<circle cx="${X(0)}" cy="${Y(pr[0].z + eye)}" r="4" fill="${wc}"/>`;
  for (let d = 0; d <= rng; d += 500) s += `<text x="${X(d)}" y="${H - 6}" font-size="11" text-anchor="middle" fill="#555">${d / 1000} km</text>`;
  for (const z of [zmin, Math.round((zmin + zmax) / 2), zmax]) s += `<text x="${pad.l - 4}" y="${Y(z) + 4}" font-size="11" text-anchor="end" fill="#555">${z} m</text>`;
  svg.innerHTML = s;
  const visPct = Math.round(pr.filter(p => p.vis).length / pr.length * 100), firstMask = pr.find(p => !p.vis), firstB = pr.find(p => p.bh && p.d > 20);
  $("#l-stat").textContent = `${threat ? "Threat" : "Friendly"} observer · ${eye} m · heading ${Math.round(hdg)}° (${mils(hdg)} mils) · ${visPct}% of ground visible · ` +
    (firstMask ? `first dead ground at ${fmtD(firstMask.d)}` : `no dead ground out to ${fmtD(rng)}`) + (firstB ? ` · first building at ${fmtD(firstB.d)}${firstB.bn ? " (" + firstB.bn + ")" : ""}` : "");
}
async function viewshed() {
  if (!cur) return;
  const { lat, lng } = cur.obs, eye = +($("#l-e")?.value || 1.8), rng = Math.min(+($("#l-r")?.value || 2000), 2000), withB = $("#l-b") ? $("#l-b").checked : true, token = (cur.token = Math.random());
  $("#l-stat").textContent = "Computing 360° viewshed…";
  viewLayer.clearLayers();
  const rays = await Promise.all(Array.from({ length: 120 }, (_, k) => profile(lat, lng, k * 3, rng, 20, withB).then(p => los(p, eye, 1.8))));
  if (cur?.token !== token) return;
  let vis = 0, tot = 0;
  const vc = cur.lens === "threat" ? "#c8231b" : "#2e7d32";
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
  $("#l-stat").textContent = `360° viewshed to ${fmtD(rng)} from ${eye} m: ${Math.round(vis / tot * 100)}% of sampled ground visible (colored). Gaps are dead ground — places this observer cannot see.`;
}
function bindLOS() {
  ["#l-h", "#l-r", "#l-e", "#l-b"].forEach(s => $(s)?.addEventListener("change", () => {
    if (s === "#l-h") cur.obs.hdg = cur.hdg = ((+$("#l-h").value % 360) + 360) % 360;
    if (s === "#l-e") cur.eye = +$("#l-e").value;
    if (s === "#l-b") cur.bld = $("#l-b").checked;
    runLOS();
  }));
  $("#l-vs")?.addEventListener("click", viewshed);
}

/* ---------- stop rendering ---------- */
function oakocHTML(o) {
  const ob = o.Ob || {};
  const obsHTML = (ob.natural ? `<h4>Natural / existing terrain</h4>${list(ob.natural)}` : "") + (ob.existing ? `<h4>Existing man-made</h4>${list(ob.existing)}` : "") + (ob.manmade ? `<h4>Man-made (existing and what the enemy can add)</h4>${list(ob.manmade)}` : "") + (ob.effects ? `<p class="note">${esc(ob.effects)}</p>` : "");
  return `<dl class="oak">
    <dt>O</dt><dd><small>Obstacles</small>${obsHTML}</dd>
    <dt>A</dt><dd><small>Avenues of approach</small>${list(o.A)}</dd>
    <dt>K</dt><dd><small>Key terrain</small>${list(o.K)}</dd>
    <dt>O</dt><dd><small>Observation & fields of fire</small>${list(o.O)}</dd>
    <dt>C</dt><dd><small>Cover & concealment</small>${list(o.C)}</dd></dl>`;
}
function rerender() { if (!cur) return; cur.kind === "stop" ? renderStop() : cur.kind === "pin" ? renderPin() : openAO(); }
function setObs() {
  const s = T.stops[cur.i];
  if (cur.lens === "threat" && s.threatViews?.length) {
    const v = s.threatViews[Math.min(cur.view, s.threatViews.length - 1)];
    if (cur.fromView) { cur.hdg = v.hdg; cur.eye = v.eye; }
    cur.obs = { lat: v.obs[0], lng: v.obs[1], hdg: cur.hdg };
    cur.sv = v.sv || v.obs;
  } else {
    const v = s.views[Math.min(cur.view, s.views.length - 1)];
    if (cur.fromView) cur.hdg = v.hdg;
    cur.obs = { lat: s.lat, lng: s.lng, hdg: cur.hdg };
    cur.sv = [s.lat, s.lng];
  }
}
function renderStop() {
  const s = T.stops[cur.i], threat = cur.lens === "threat", views = threat ? s.threatViews || [] : s.views;
  cur.view = Math.min(cur.view, views.length - 1);
  setObs();
  const v = views[cur.view];
  headerFor(s.lat, s.lng, `STOP ${s.id} of ${T.stops.length} · ${s.role}`, s.name);
  const panes = {
    what: `<p class="lead">${esc(v.what)}</p>` + (threat ? `<p class="note">Threat observer at ${esc(M.toMGRS(v.obs[0], v.obs[1], 4).text)}, ${v.eye} m above ground, looking ${compass(v.hdg)} ${v.hdg}° (${mils(v.hdg)} mils). The 360° view is from the nearest road, facing the same way. Open the LOS tab to see what this observer sees.</p>` : `<p class="note">${esc(v.label)} · heading ${v.hdg}° (${mils(v.hdg)} mils). Imagery may be older than what is on the ground. Describe what you actually see.</p>`),
    oakoc: oakocHTML(s.oakoc),
    threat: `<p class="note">Threat: light infantry in the defense.</p>${list(s.threat)}`,
    offense: `<p class="note">Friendly: Stryker infantry company in the attack.</p>${list(s.offense)}`,
    los: losPane()
  };
  $("#sh-body").innerHTML =
    `<div class="lens" role="tablist" aria-label="Point of view"><button data-l="friendly" class="${!threat ? "on" : ""}">Friendly view</button><button data-l="threat" class="${threat ? "on" : ""}">Threat view</button></div>` +
    `<div class="views">${views.map((w, k) => `<button data-v="${k}" class="${k === cur.view ? "on" : ""}">${esc(w.label)}<small>${w.hdg}° · ${mils(w.hdg)} mils${w.eye ? " · " + w.eye + " m" : ""}</small></button>`).join("")}</div>` +
    svFrame(cur.sv[0], cur.sv[1], cur.hdg) +
    `<div class="tabs">${[["what", threat ? "THREAT SEES" : "WHAT"], ["oakoc", "OAKOC"], ["threat", "THREAT"], ["offense", "OFFENSE"], ["los", "LOS"]].map(([k, t]) => `<button data-t="${k}" class="${k === cur.tab ? "on" : ""}">${t}</button>`).join("")}</div>` +
    `<div class="pane">${panes[cur.tab]}</div>` +
    (s.obstacle ? `<div class="obs"><h3>Discussion: obstacle belt between the tree lines</h3>${list(s.obstacle)}</div>` : "") +
    `<details class="q"><summary>Discussion questions</summary><ol>${s.questions.map(q => `<li>${esc(q)}</li>`).join("")}</ol></details>`;
  $("#sh-body .lens").addEventListener("click", e => { const b = e.target.closest("button"); if (!b || b.dataset.l === cur.lens) return; cur.lens = b.dataset.l; cur.view = 0; cur.fromView = true; if (cur.lens === "friendly") cur.eye = 1.8; renderStop(); });
  $("#sh-body .views").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cur.view = +b.dataset.v; cur.fromView = true; renderStop(); });
  bindTabs();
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
  const keep = cur && cur.kind === "stop" ? { tab: cur.tab, lens: cur.lens } : { tab: "what", lens: "friendly" };
  cur = { kind: "stop", i, view: 0, ...keep, fromView: true, eye: 1.8 };
  if (cur.lens === "threat" && !T.stops[i].threatViews?.length) cur.lens = "friendly";
  clearSel();
  markers[i].getElement()?.firstChild?.classList.add("on");
  document.querySelector(`#strip button[data-i="${i}"]`)?.classList.add("on");
  document.querySelector(`#strip button[data-i="${i}"]`)?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  sheetOpen(false);
  renderStop();
  const s = T.stops[i], z = Math.max(map.getZoom(), 16), wide = innerWidth >= 900, off = wide ? [-240, 0] : [0, innerHeight * .3];
  const p = map.project([s.lat, s.lng], z).add(L.point(-off[0], off[1]));
  map.setView(map.unproject(p, z), z);
  history.replaceState(null, "", `#stop-${s.id}`);
}

/* ---------- dropped pin ---------- */
function renderPin() {
  cur.obs = { lat: cur.lat, lng: cur.lng, hdg: cur.hdg }; cur.sv = [cur.lat, cur.lng];
  headerFor(cur.lat, cur.lng, "DROPPED PIN", "Ground check");
  const toCH = Math.round(bearing([cur.lat, cur.lng], CH));
  $("#sh-body").innerHTML =
    `<div class="views">${[0, 90, 180, 270].map(h => `<button data-h="${h}" class="${Math.round(cur.hdg) === h ? "on" : ""}">${["North", "East", "South", "West"][h / 90]}<small>${h}°</small></button>`).join("")}<button data-h="${toCH}">Toward courthouse<small>${toCH}°</small></button></div>` +
    svFrame(cur.lat, cur.lng, cur.hdg) +
    `<div class="tabs" style="grid-template-columns:1fr 1fr"><button data-t="los" class="${cur.tab === "los" ? "on" : ""}">LOS PROFILE</button><button data-t="what" class="${cur.tab !== "los" ? "on" : ""}">NOTES</button></div>` +
    `<div class="pane">${cur.tab === "los" ? losPane() : `<p>Use this pin to check any point: grid, elevation, ground view and line of sight. Drag the pin to move it. Pick a window or roof height in the LOS tab to see what an observer in a building here could see.</p><p class="note">No 360° imagery? Street View only covers roads. Move the pin onto the nearest road.</p>`}</div>`;
  $("#sh-body .views").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cur.hdg = +b.dataset.h; renderPin(); });
  bindTabs();
  if (cur.tab === "los") { bindLOS(); requestAnimationFrame(() => runLOS()); } else runLOS(false);
}
function dropPin(ll) {
  clearSel();
  if (pin) map.removeLayer(pin);
  pin = L.marker(ll, { draggable: true, icon: L.divIcon({ className: "", html: '<div class="pin-ic"></div>', iconSize: [22, 22], iconAnchor: [3, 21] }) }).addTo(map);
  pin.on("dragend", () => { const p = pin.getLatLng(); cur.lat = p.lat; cur.lng = p.lng; renderPin(); });
  cur = { kind: "pin", lat: ll.lat, lng: ll.lng, hdg: Math.round(bearing([ll.lat, ll.lng], CH)), tab: "los", lens: "friendly", eye: 1.8 };
  sheetOpen(false); renderPin();
  history.replaceState(null, "", location.pathname + location.search);
}

/* ---------- area overview ---------- */
function openAO(tab) {
  if (pin) { map.removeLayer(pin); pin = null; }
  cur = { kind: "ao", aoTab: tab || cur?.aoTab || "scn" }; viewLayer.clearLayers(); clearSel();
  $("#sh-kicker").textContent = "AREA OF OPERATIONS"; $("#sh-name").textContent = "Scenario, OAKOC & references";
  const sc = T.scenario, o = T.aoOakoc, W = T.widths, P = T.protection;
  const len = T.stops.reduce((a, s, i) => i ? a + dist([T.stops[i - 1].lat, T.stops[i - 1].lng], [s.lat, s.lng]) : 0, 0);
  $("#sh-meta").innerHTML = `<span>${T.stops.length} stops · ${fmtD(len)} start to finish</span><span>${esc(M.toMGRS(T.stops[0].lat, T.stops[0].lng).text)} → ${esc(M.toMGRS(...CH).text)}</span>`;
  const tabs = [["scn", "SCENARIO"], ["oak", "AO OAKOC"], ["aa", "AA WIDTHS"], ["prot", "BUILDINGS"], ["help", "HOW TO"]];
  const panes = {
    scn: `<p class="lead"><b>Friendly.</b> ${esc(sc.friendly)}</p><p><b>Enemy.</b> ${esc(sc.enemy)}</p><p><b>Boundaries.</b> ${esc(sc.boundaries)}</p><p class="note">${esc(sc.note)}</p>`,
    oak: oakocHTML({ Ob: o.Ob, A: o.A, K: o.K, O: o.O, C: o.C }),
    aa: `<p>Mobility corridors are classed by the distance between the terrain features that bound them. Typical widths:</p>
      <table class="ref"><thead><tr><th>Unit</th><th>Typical corridor width</th><th>Notes</th></tr></thead><tbody>${W.rows.map(r => `<tr><td>${esc(r[0])}</td><td class="num">${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join("")}</tbody></table>
      <p class="note">${esc(W.note)} Source: ${esc(W.source)}</p>
      <h4>Applied to this route</h4>${list(W.raeford)}
      <p class="note">On the map (Layers → Mobility corridors): black arrows are mobility corridors marked with the echelon symbol (• squad, ••• platoon, I company); broad blue arrows are friendly avenues of approach, red are threat. Colors follow the ATP 2-01.3 MCOO convention.</p>`,
    prot: `<p>What the buildings on this route will and won't stop. Construction is inferred from age and appearance — confirm on the ground.</p>
      <div class="scroll"><table class="ref prot"><thead><tr><th>Construction</th><th>5.56</th><th>7.62</th><th>.50 cal</th><th>60 mm frag (nearby burst)</th><th>60 mm on the roof</th></tr></thead><tbody>${P.table.map(r => `<tr><td><b>${esc(r.type)}</b></td><td>${esc(r.e556)}</td><td>${esc(r.e762)}</td><td>${esc(r.e50)}</td><td>${esc(r.frag)}</td><td>${esc(r.roof)}</td></tr>`).join("")}</tbody></table></div>
      <h4>Rules of thumb</h4>${list(P.rules)}<p class="note">Source: ${esc(P.source)}</p>`,
    help: `<ol class="how">
      <li>Tap a numbered stop, or use the strip at the bottom. Each stop has look directions with a 360° ground view.</li>
      <li><b>Friendly view / Threat view.</b> Friendly shows what you see from the road. Threat moves the observer to a likely enemy position (tree line, window, roof) at its height, and points it back at you.</li>
      <li>WHAT (or THREAT SEES) describes the view. OAKOC, THREAT and OFFENSE are the analysis. LOS draws the line of sight for the current observer and heading.</li>
      <li><b>LOS.</b> Pick the observer height (dismount, Stryker RWS, 2nd or 3rd-floor window, roof). Buildings are included with estimated heights. 360° viewshed shows everything that observer can see.</li>
      <li>Tap anywhere on the map to drop a pin and check grid, elevation, ground view and LOS there.</li>
      <li>Layers: imagery, lidar hillshade, elevation tint, mobility corridors, buildings by estimated height, and go to a grid.</li></ol>`
  };
  $("#sh-body").innerHTML = `<div class="tabs ao">${tabs.map(([k, t]) => `<button data-a="${k}" class="${k === cur.aoTab ? "on" : ""}">${t}</button>`).join("")}</div><div class="pane">${panes[cur.aoTab]}</div>`;
  $("#sh-body .tabs").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { openAO(b.dataset.a); $("#sh-body").scrollTop = 0; } });
  sheetOpen(false);
  if (!tab) map.fitBounds(L.latLngBounds(T.stops.map(s => [s.lat, s.lng])).pad(.15), { paddingBottomRight: innerWidth >= 900 ? [470, 0] : [0, innerHeight * .6] });
  history.replaceState(null, "", "#ao");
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
$("#o-gfx").onchange = e => e.target.checked ? gfx.addTo(map) : map.removeLayer(gfx);
$("#o-water").onchange = e => e.target.checked ? water.addTo(map) : map.removeLayer(water);
$("#o-mcoo").onchange = e => e.target.checked ? mcoo.addTo(map) : map.removeLayer(mcoo);
$("#o-bld").onchange = e => e.target.checked ? blds.addTo(map) : map.removeLayer(blds);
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
