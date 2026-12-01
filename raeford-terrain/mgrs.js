/* Minimal WGS84 UTM / MGRS conversion (no dependencies). */
(function () {
  const a = 6378137, f = 1 / 298.257223563, k0 = 0.9996;
  const e2 = f * (2 - f), ep2 = e2 / (1 - e2);
  const D = Math.PI / 180;
  const BANDS = "CDEFGHJKLMNPQRSTUVWX";

  function zoneOf(lat, lon) {
    let z = Math.floor((lon + 180) / 6) + 1;
    if (lat >= 56 && lat < 64 && lon >= 3 && lon < 12) z = 32;
    return z;
  }
  function bandOf(lat) { return BANDS[Math.min(19, Math.max(0, Math.floor((lat + 80) / 8)))]; }

  function toUTM(lat, lon, forceZone) {
    const zone = forceZone || zoneOf(lat, lon);
    const lon0 = ((zone - 1) * 6 - 180 + 3) * D;
    const phi = lat * D, lam = lon * D;
    const N = a / Math.sqrt(1 - e2 * Math.sin(phi) ** 2);
    const T = Math.tan(phi) ** 2, C = ep2 * Math.cos(phi) ** 2;
    const A = Math.cos(phi) * (lam - lon0);
    const M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * phi
      - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * Math.sin(2 * phi)
      + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * Math.sin(4 * phi)
      - (35 * e2 ** 3 / 3072) * Math.sin(6 * phi));
    const E = k0 * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep2) * A ** 5 / 120) + 500000;
    let No = k0 * (M + N * Math.tan(phi) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep2) * A ** 6 / 720));
    if (lat < 0) No += 10000000;
    return { zone, band: bandOf(lat), E, N: No };
  }

  function fromUTM(zone, E, N, south) {
    const x = E - 500000, y = south ? N - 10000000 : N;
    const lon0 = ((zone - 1) * 6 - 180 + 3) * D;
    const M = y / k0;
    const mu = M / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256));
    const e1 = (1 - Math.sqrt(1 - e2)) / (1 + Math.sqrt(1 - e2));
    const phi1 = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * Math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * Math.sin(4 * mu)
      + (151 * e1 ** 3 / 96) * Math.sin(6 * mu) + (1097 * e1 ** 4 / 512) * Math.sin(8 * mu);
    const N1 = a / Math.sqrt(1 - e2 * Math.sin(phi1) ** 2);
    const T1 = Math.tan(phi1) ** 2, C1 = ep2 * Math.cos(phi1) ** 2;
    const R1 = a * (1 - e2) / (1 - e2 * Math.sin(phi1) ** 2) ** 1.5;
    const Dd = x / (N1 * k0);
    const lat = phi1 - (N1 * Math.tan(phi1) / R1) * (Dd * Dd / 2 - (5 + 3 * T1 + 10 * C1 - 4 * C1 * C1 - 9 * ep2) * Dd ** 4 / 24
      + (61 + 90 * T1 + 298 * C1 + 45 * T1 * T1 - 252 * ep2 - 3 * C1 * C1) * Dd ** 6 / 720);
    const lon = lon0 + (Dd - (1 + 2 * T1 + C1) * Dd ** 3 / 6 + (5 - 2 * C1 + 28 * T1 - 3 * C1 * C1 + 8 * ep2 + 24 * T1 * T1) * Dd ** 5 / 120) / Math.cos(phi1);
    return [lat / D, lon / D];
  }

  const COLS = ["ABCDEFGH", "JKLMNPQR", "STUVWXYZ"];
  const ROWS = "ABCDEFGHJKLMNPQRSTUV";
  function sq100k(zone, E, N) {
    const set = ((zone - 1) % 6) + 1;
    const col = COLS[(set - 1) % 3][Math.floor(E / 100000) - 1];
    const off = set % 2 === 0 ? 5 : 0;
    const row = ROWS[(Math.floor(N / 100000) + off) % 20];
    return col + row;
  }

  function toMGRS(lat, lon, digits) {
    digits = digits || 5;
    const u = toUTM(lat, lon);
    const e = Math.floor(u.E % 100000), n = Math.floor(u.N % 100000);
    const div = 10 ** (5 - digits);
    const pad = v => String(Math.floor(v / div)).padStart(digits, "0");
    return { zone: u.zone, band: u.band, sq: sq100k(u.zone, u.E, u.N), e: pad(e), n: pad(n),
      text: `${u.zone}${u.band} ${sq100k(u.zone, u.E, u.N)} ${pad(e)} ${pad(n)}` };
  }

  // Parse "17S PU 62139 72394", "17SPU6213972394", or "PU 621 723" (assumes 17S)
  function parseMGRS(s, defZone, defBand) {
    s = s.toUpperCase().replace(/\s+/g, "");
    let m = s.match(/^(\d{1,2})([C-HJ-NP-X])([A-HJ-NP-Z]{2})(\d*)$/);
    let zone, band, sq, digits;
    if (m) { zone = +m[1]; band = m[2]; sq = m[3]; digits = m[4]; }
    else {
      m = s.match(/^([A-HJ-NP-Z]{2})(\d*)$/);
      if (!m) return null;
      zone = defZone || 17; band = defBand || "S"; sq = m[1]; digits = m[2];
    }
    if (digits.length % 2 || digits.length > 10) return null;
    const h = digits.length / 2;
    const scale = 10 ** (5 - h);
    const e = h ? +digits.slice(0, h) * scale : 0, n = h ? +digits.slice(h) * scale : 0;
    const set = ((zone - 1) % 6) + 1;
    const colIdx = COLS[(set - 1) % 3].indexOf(sq[0]);
    const off = set % 2 === 0 ? 5 : 0;
    const rowIdx = (ROWS.indexOf(sq[1]) - off + 20) % 20;
    if (colIdx < 0 || rowIdx < 0) return null;
    const E = (colIdx + 1) * 100000 + e + scale / 2 * (h ? 1 : 0);
    let N = rowIdx * 100000 + n + scale / 2 * (h ? 1 : 0);
    const bandLat = (BANDS.indexOf(band)) * 8 - 80;
    const minN = toUTM(bandLat, (zone - 1) * 6 - 180 + 3, zone).N;
    while (N < minN - 100000) N += 2000000;
    return fromUTM(zone, E, N, bandLat < 0);
  }

  window.MGRS = { toUTM, fromUTM, toMGRS, parseMGRS, zoneOf };
})();
