# Raeford Terrain Walk

A mobile-first interactive map for a terrain walk in Raeford, NC (Hoke County). The route starts at Red Springs Rd (NC-211) and Dr Willie McNeill Jr Dr and moves north mounted to M.P. Mart on E Palmer St. From there it continues on foot through town to the Hoke County Courthouse.

The AO is bounded west by Fayetteville Rd (US-401), east by Rockfish Creek and north by the southern edge of Silver City. Students analyze the ground with OAKOC for a **Stryker infantry company in the offense** against a **light infantry defense**.

## What it does

- **Map:** USGS Topo (default), USGS Imagery + Topo, high-resolution imagery and OpenTopoMap contours. Optional overlays: USGS 3DEP lidar hillshade and an elevation tint (55–80 m).
- **MGRS grid:** 1 km lines (100 m when zoomed in), with a crosshair readout of the 10-digit grid and elevation. The whole AO is in **17S PU**.
- **Stops (7):** each stop has look directions with an embedded **360° Google Street View** aimed on the heading. Tabs:
  - **WHAT:** what you see looking that way
  - **OAKOC** in course order: Obstacles (natural, existing and man-made), Avenues of approach (with corridor size), Key terrain, Observation & fields of fire, Cover & concealment (with building protection)
  - **THREAT:** how the light infantry defender uses this ground
  - **OFFENSE:** how the Stryker company plans for it
  - **LOS:** line-of-sight profile for the heading, with building footprints at estimated heights and selectable observer height (dismount, Stryker RWS, 2nd/3rd-floor window, roof), plus a 360° viewshed
- **Friendly view / Threat view:** each stop has likely enemy observer positions (tree line, window, roof). Threat view moves the observer there and points it back at the friendly approach.
- **References (AO button):** scenario, area OAKOC, avenue of approach widths (ATP 2-01.3 Table 4-2), and building protection vs 5.56 / 7.62 / .50 / 60 mm (FM 3-06.11 ch. 7).
  - **Discussion questions** for each stop
- **Dropped pin:** tap anywhere on the map for grid, elevation, ground view and line of sight.
- **Go to grid:** type `17S PU 6213 7239` or just `PU 621 723`.
- **Locate:** shows your position and grid (needs HTTPS, such as GitHub Pages).
- **Control measures** (suggested): AO boundaries, LD, AXIS 211 (mounted), the dismounted route, PL PALMER, PL RAIL, the downtown Raeford outline and the northern limit.
- **No test answers:** the app does not mark the templated obstacle. Stop 2 frames the open ground between the tree lines as a discussion of where an obstacle belt *could* go.
- Deep links: `#stop-3` opens stop 3 and `#ao` opens the scenario overview.

## Files

| File | Purpose |
|---|---|
| `index.html` | Page shell |
| `style.css` | Styling |
| `app.js` | Map, grid, Street View, LOS and UI logic |
| `mgrs.js` | MGRS / UTM conversion (no dependencies) |
| `data.js` | **All content:** scenario, AO OAKOC, references, graphics and stops. Edit this to change the walk. |
| `buildings.js` | OpenStreetMap building footprints (boxes) used for LOS; heights are estimated in `app.js` |

No build step. Leaflet loads from unpkg.

## Editing stops

Open `data.js`. Each stop looks like this:

```js
{ id: 3, name: "Old Maxton Rd junction", role: "Decision point",
  lat: 34.9590, lng: -79.2211,
  views: [ { label: "North, toward town", hdg: 355, what: "..." } ],
  oakoc: { O: "...", A: "...", K: "...", Ob: "...", C: "..." },
  threat: ["..."], offense: ["..."], questions: ["..."] }
```

To get lat/lng from a grid, open the app, use **Layers → Go to grid**, then long-press that spot in Google Maps. Or ask Claude to convert the grids. Street View only works on roads, so put each stop on the road.

## Run locally

```bash
cd raeford-terrain
python -m http.server 8000
# open http://localhost:8000
```

## Publish with GitHub Pages

1. Create an empty repo on GitHub (for example `raeford-terrain`).
2. Push:
   ```bash
   git remote add origin https://github.com/<you>/raeford-terrain.git
   git push -u origin main
   ```
3. On GitHub, go to **Settings → Pages → Build and deployment**. Set **Source: Deploy from a branch** and **Branch: main / (root)**, then save.
4. The site will be at `https://<you>.github.io/raeford-terrain/`. Share that link, or a deep link like `.../#stop-1`.

## Handing it off

- **Transfer the repo:** GitHub → **Settings → General → Danger Zone → Transfer ownership**, to a person or an organization (for example a unit or course org). Pages settings move with the repo, but the URL changes to the new owner's.
- **Or copy it:** this folder is fully self-contained, so it can go on any static host.

## Data sources and limits

- Base maps: USGS The National Map (public domain), Esri World Imagery, OpenTopoMap (CC-BY-SA, © OpenStreetMap contributors).
- Elevation: USGS 3DEP, via the AWS Terrain Tiles open dataset (used for LOS, viewshed and readout) and the 3DEP WMS hillshade.
- Ground view: Google Street View embed. Imagery may be older than what is on the ground.
- **LOS and viewshed:** bare-earth ground plus buildings at estimated heights (OSM has almost no real height data for Raeford). Trees are not modeled. Confirm on the ground.
- The scenario and control measures are a training starting point. Adjust them to your OPORD.
