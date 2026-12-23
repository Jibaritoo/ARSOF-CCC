# Bentonville TEWT

A mobile-first interactive map for a TEWT at Bentonville Battlefield State Historic Site (Johnston County, NC), 19–21 March 1865. Students each take one warfighting function and brief it at its lead stand. Built on the same engine as the [Raeford Terrain Walk](../raeford-terrain/).

## What it does

- **Map:** USGS Topo (default), USGS Imagery + Topo, high-resolution imagery and OpenTopoMap contours. Optional USGS 3DEP lidar hillshade and an elevation tint (30–58 m).
- **MGRS grid:** 1 km lines (100 m zoomed in) with a crosshair readout of grid and elevation. The battlefield is in **17S QV**.
- **Battle phases (top left):** 19 Mar AM (contact), 19 Mar 1445 (assault), 20 Mar (Right Wing arrives), 21 Mar (Mower and withdrawal). Each shows unit symbols with echelon, front lines and attack arrows in Union blue and Confederate red. Opening a stand jumps to its phase.
- **Stands (5):** Cole Plantation, Harper House, Morris Farm, Goldsborough Road, Mower's Charge & Mill Creek Bridge. Each stand has:
  - **Union view / Confederate view.** Union looks from the stand or a Union position; Confederate moves the observer to a Confederate position and points it at the Union side.
  - **360° Google Street View** from the public road (Harper House Rd, Bentonville Rd, Devils Racetrack Rd), aimed on the heading.
  - **Public photos** from Wikimedia Commons where they exist, plus links to the historical-marker pages (HMDB) with on-site photos and full marker text.
  - Tabs: **WHAT** (what you see), **WfF** (talking points by function; each student picks theirs once), **UNION**, **CONFED**, **LOS** (line-of-sight profile and 360° viewshed).
  - A **decision point** and discussion questions.
- **Brief button:** situation and forces, period maps, timeline, all six warfighting functions (definitions, talking points, lead stands, questions, ARSOF tie-in), brief format and the assignment matrix.
- **Dropped pin:** tap anywhere for grid, elevation, ground view and LOS.
- **Deep links:** `#stop-3` opens stand 3, `#ao` opens the brief, `#wff-fires` opens a function (`c2`, `mm`, `intel`, `fires`, `sust`, `prot`). Send each student the link for their function.

## Files

| File | Purpose |
|---|---|
| `index.html` | Page shell |
| `style.css` | Styling (Raeford styles plus Bentonville additions) |
| `app.js` | Map, grid, phases, Street View, photos, LOS and UI logic |
| `mgrs.js` | MGRS / UTM conversion (same as Raeford) |
| `data.js` | **All content:** situation, timeline, warfighting functions, phases (unit positions) and stands. Edit this to change the TEWT. |

## Data sources and limits

- Stand locations come from the Bentonville Battlefield driving-tour markers (HMDB coordinates).
- **Unit positions are approximate**, drawn after the NC Historic Sites driving-tour maps. They are for orientation and discussion. Adjust them in `data.js` → `phases`.
- Street View only covers public roads, not the trails or the fields. Each stand is on or next to a road.
- Photos load from Wikimedia Commons (each links to its author and license). If a photo is removed there, it disappears from the app instead of showing a broken image.
- **LOS** uses bare-earth USGS 3DEP. Trees are not modeled, and most of this ground was pine forest in 1865. Treat it as the best case for observation.
