/*
  Raeford Terrain Walk — scenario + stop data
  ------------------------------------------------------------
  Edit this file to change stops, look directions, or analysis.
  - lat/lng: decimal degrees (WGS84). The app shows MGRS automatically.
  - views[]: FRIENDLY look directions (Street View camera on the road + LOS heading).
  - threatViews[]: THREAT observer positions (obs = where the enemy observer is,
    eye = observer height above ground in meters, sv = road point for Street View).
  - oakoc follows the course order: Obstacles, Avenues of approach, Key terrain,
    Observation & fields of fire, Cover & concealment.
  Elevations in the text come from USGS 3DEP (bare earth).
*/
window.TW = {
  title: "Raeford Terrain Walk",
  center: [34.9700, -79.2230],
  bounds: [[34.9515, -79.2420], [34.9925, -79.1990]],

  scenario: {
    friendly: "Stryker infantry company (3 × rifle platoons on M1126 ICVs, company HQ, fire support team, mortar section, medic team). Crosses the LD at Red Springs Rd / Dr Willie McNeill Jr Dr, attacks north mounted along NC-211 to M.P. Mart on E Palmer St, dismounts, and clears Raeford on foot from south to north to the Hoke County Courthouse.",
    enemy: "Light infantry company(-) defending Raeford. Dismounted, with medium MGs, RPG-type AT weapons and a few ATGMs, 60/82 mm mortars, small UAS for observation, and engineer effort for obstacles. Uses a security force forward along NC-211 and defends the town from its buildings.",
    boundaries: "West: Fayetteville Rd (US-401). East: Rockfish Creek. North: southern edge of Silver City. South: the LD at Dr Willie McNeill Jr Dr.",
    note: "Training scenario built for the terrain walk. Adjust the mission, task organization and graphics to match your OPORD."
  },

  // Area-wide OAKOC, in course order
  aoOakoc: {
    Ob: {
      natural: [
        "Wood lines that frame the open farm fields along NC-211 south of town. They are not obstacles to dismounts, but for 8-wheeled vehicles they are close to severely restricted (tight pine spacing, stumps, ditches).",
        "Toneys Creek and Big Middle Swamp (west) and Peddlers Branch (east): wet, wooded drainages. Restricted for wheels, slow for dismounts, and good concealed routes.",
        "Rockfish Creek valley on the eastern boundary: wet bottom about 20 m below the town. Severely restricted for vehicles except at the bridges.",
        "Deep sand off the hardball in the Sandhills soil. In dry weather it supports wheels; after rain the low ground turns soft and ruts quickly."
      ],
      existing: [
        "The Aberdeen & Rockfish railroad: track and grade across S Main at the south edge of downtown, then running southeast between S Main and Peddlers Branch.",
        "Curbs, medians, drainage ditches along Red Springs Rd, chain-link and post-and-rail fences, utility poles and overhead lines (a hazard to UAS and aviation), parked vehicles, the gas-station canopies.",
        "Buildings themselves. Downtown blocks are continuous brick fronts with few gaps, which channels movement into the streets."
      ],
      manmade: [
        "Concertina wire (single, double or triple-standard) across sidewalks, alleys and the gaps between buildings, tied into walls so dismounts can't bypass it.",
        "Hand-emplaced AT mines and AP mines in the road shoulders, in a lane gap, or in the soft ground next to a roadblock, where a vehicle will try to bypass.",
        "IEDs and command-detonated charges in culverts, under the railroad crossing, or in parked cars along Main St.",
        "Vehicle roadblocks: cars, pickups or a box truck dragged across the lanes. Set on fire, they add smoke and heat and hide the defender behind them.",
        "Abatis and felled trees across Red Springs Rd where the wood lines come to the shoulder.",
        "Rubble and debris from collapsed storefronts, dumpsters, Jersey barriers, steel cable strung across the road at windshield height, tire spikes or caltrops.",
        "Fuel or tire fires to create obscuration, and the deliberate burning of a building to deny it to the attacker.",
        "Booby-trapped doors and stairwells in the buildings a defender expects the attacker to use as footholds."
      ],
      effects: "Light infantry cannot build a complex obstacle system quickly. Expect a small number of obstacles placed where terrain already does most of the work: gaps between tree lines, the railroad crossing, intersections, and covered by direct fire from buildings. Ask what effect each one is for: disrupt, turn, fix or block."
    },
    A: [
      "Primary mounted avenue of approach: NC-211 (Red Springs Rd → S Main St). It is two-lane in the country, widens to four lanes with a center turn lane in town, and runs along the drainage divide, so the ground under it is the driest and firmest in the AO.",
      "Scott Currie Rd (east) and Old Maxton Rd (west) meet NC-211 at the same junction: alternate approaches and possible bypasses.",
      "Lateral routes: E Palmer St, Harris Ave / E Central Ave (US-401 Business), Elwood Ave, Edinborough Ave, Prospect Ave.",
      "Fayetteville Rd (US-401) on the western boundary is a fast north–south route the enemy can use to reinforce or counterattack into the town's west flank.",
      "Dismounted avenues: the commercial blocks on both sides of S Main, the railroad corridor, and the Peddlers Branch draw east of town toward E Central Ave.",
      "Width is the limiting factor everywhere on this route. See the avenue of approach width table: Raeford's roads support platoon and squad corridors, not company or battalion."
    ],
    K: [
      "The open ground between the tree lines north of Scott Currie Rd, and the tree lines that frame it.",
      "The NC-211 / E Palmer St intersection (M.P. Mart): the hinge between open country and town.",
      "The railroad crossing at S Main and E Central Ave, which canalizes traffic at the south edge of downtown.",
      "The courthouse block (79–80 m): the highest ground on the axis, the center of the road net, and the tallest structures in town (historic three-story courthouse and the new multi-story county building).",
      "The Fayetteville Rd high ground (about 82 m) on the western boundary, which looks back into the west side of downtown."
    ],
    O: [
      "Low relief. The route climbs only from about 72 m at the start point to 79–80 m at the courthouse. The highest ground is along Fayetteville Rd on the western boundary (about 82 m). From there the ground falls east to Peddlers Branch (58–64 m) and the Rockfish Creek valley (about 55 m).",
      "In the country, observation is set by vegetation: long views across the open fields at Scott Currie Rd, very short ones in the pines.",
      "In town, observation is set by buildings. A ground observer sees a block or two; an observer on an upper floor or roof sees much further. Use the LOS tool with the 2nd-story, 3rd-story and rooftop observer heights to compare.",
      "December: hardwoods are leaf-off, so you can see further into mixed stands. Pines are unchanged. Sunset is around 1715."
    ],
    C: [
      "Wood lines give year-round concealment but little cover from direct fire.",
      "Building construction decides cover in town. See the building protection table: the historic brick buildings downtown are the only structures on the route that give real protection against small arms, and none of them stops sustained .50 cal.",
      "Fields, parking lots and the wide S Main boulevard give neither cover nor concealment. They are the kill zones.",
      "Folds of 2–4 m in the ground occasionally give hull-down positions. The LOS profile shows where."
    ]
  },

  // Doctrine reference: avenue of approach / mobility corridor widths
  widths: {
    source: "ATP 2-01.3 (Intelligence Preparation of the Battlefield), Table 4-2.",
    rows: [
      ["Division", "6 km", "Brigade-size corridors no more than 10 km apart"],
      ["Brigade", "3 km", "Battalion-size corridors no more than 6 km apart"],
      ["Battalion", "1.5 km", "Company-size corridors no more than 2 km apart"],
      ["Company", "500 m", "Platoon-size corridors (see note)"],
      ["Platoon", "about 100–300 m *", "Planning figure, not in Table 4-2"],
      ["Squad", "about 25–50 m *", "Planning figure, not in Table 4-2"]
    ],
    note: "ATP 2-01.3 gives typical corridor widths (for a mechanized force) down to company only. The platoon and squad figures marked * are planning estimates based on formation frontages, offered for discussion. An avenue of approach is normally made up of two or more mobility corridors for the next smaller unit.",
    raeford: [
      "Red Springs Rd south of Scott Currie Rd: two lanes between tree lines a few hundred meters apart. Mounted, it is a single-file road march; as a corridor it is platoon-size at best.",
      "Open fields north of Scott Currie Rd: tree line to tree line is roughly 400–600 m. This is the only place on the route that approaches a company-size corridor.",
      "S Main St from E Palmer St to the courthouse: a four-lane street plus parking lots, roughly 60–120 m building to building. A platoon corridor; a company has to move platoons in sequence.",
      "Side streets (Elwood, Edinborough, Harris, Central east of Main): two-lane streets 10–20 m wide between buildings. Squad corridors.",
      "The railroad corridor and the Peddlers Branch draw: dismounted squad corridors."
    ]
  },

  // Weapons effects / protection reference (FM 3-06.11, chapter 7, 2002)
  protection: {
    source: "FM 3-06.11 Combined Arms Operations in Urban Terrain, ch. 7 (2002). Round counts are from its tables. Construction types are inferred from age and appearance; verify on the ground.",
    rules: [
      "5.56 mm: barriers that stop it at under 50 m include one layer of well-packed sandbags, a 2-inch non-reinforced concrete wall, a sand-filled cinder block, and a brick veneer. Wood-frame buildings and single cinder block walls offer little protection.",
      "7.62 mm: also defeats a hollow cinder block, both sides of a car body and wood-frame buildings.",
      ".50 cal: penetrates all the commonly found urban barriers except a sand-filled 55-gallon drum. Sustained fire breaches most typical urban walls, but not thick reinforced concrete or dense stone.",
      "60 mm mortar: cannot penetrate most rooftops, even on delay. Fragments from an HE round landing 10 feet away will not penetrate a single sandbag layer or a single-layer brick wall.",
      "81 mm mortar on delay can penetrate the roofs of light buildings. Both 60 and 81 mm seldom penetrate more than the upper stories.",
      "Mortar dead space behind a building is only about half the building's height (about five times the height for low-angle artillery)."
    ],
    table: [
      { type: "Historic brick downtown (1900–1925, load-bearing walls, about 9–14 in.)", e556: "Stops single rounds. About 70 rounds for a loophole in 9-in. double brick.", e762: "Double brick (9 in.) penetrated after about 45 rounds.", e50: "Triple brick (12 in.) holed in about 15 rounds; 50 rounds for a large hole.", frag: "Yes. Brick stops 60 mm fragments.", roof: "Roof usually stops or detonates a 60 mm; the top floor is not safe. Use the ground floor." },
      { type: "Concrete block with brick veneer (modern strip and medical offices)", e556: "Stops single rounds. About 60 rounds for a loophole (12-in. block + veneer).", e762: "About 30 rounds for a 6-in. hole.", e50: "About 25 rounds for a 10-in. hole.", frag: "Yes.", roof: "Light roofs (metal deck or wood truss): a 60 mm usually detonates on the roof. 81 mm on delay can come through." },
      { type: "Metal pre-engineered building (industrial, warehouses, shops)", e556: "No. Thin steel skin; even a 3/8-in. steel door is penetrated by one round.", e762: "No.", e50: "No.", frag: "Little.", roof: "Thin metal roof gives no real overhead protection." },
      { type: "Wood frame (houses, older outbuildings)", e556: "Little.", e762: "No. Easily penetrated.", e50: "No.", frag: "Little.", roof: "Shingle roof will usually detonate a 60 mm, but blast and fragments reach the top floor." },
      { type: "Modern steel frame with glass and panel cladding (new county building)", e556: "Glass and panels: no. Concrete floors and stair cores: yes.", e762: "Cladding: no.", e50: "Cladding: no.", frag: "Interior rooms away from glass: yes.", roof: "Concrete floor slabs give the best overhead protection on the route." },
      { type: "Vehicles", e556: "A car body may stop a round that enters but not always.", e762: "No. Penetrates both sides of a car.", e50: "No.", frag: "Engine block only.", roof: "None." }
    ]
  },

  // Control measures and terrain graphics
  graphics: {
    axis: { name: "AXIS 211 (mounted)", pts: [[34.95475,-79.22045],[34.9571,-79.2209],[34.9594,-79.2213],[34.9614,-79.2217],[34.9636,-79.2224],[34.9664,-79.2234]] },
    foot: { name: "DISMOUNTED (on foot)", pts: [[34.9668,-79.2236],[34.9679,-79.2237],[34.9697,-79.2243],[34.9715,-79.2246],[34.9739,-79.2241],[34.9768,-79.2241],[34.9788,-79.2241],[34.9800,-79.2241],[34.9810,-79.2241]] },
    ld: { name: "LD", pts: [[34.9545,-79.2275],[34.9550,-79.2135]] },
    pls: [
      { name: "PL PALMER (E Palmer St)", pts: [[34.9729,-79.2422],[34.9712,-79.2402],[34.9690,-79.2371],[34.9681,-79.2357],[34.9672,-79.2337],[34.9670,-79.2308],[34.9669,-79.2234],[34.9668,-79.2173],[34.9667,-79.2118]] },
      { name: "PL RAIL", pts: [[34.9814,-79.2285],[34.9803,-79.2266],[34.9791,-79.2249],[34.9777,-79.2229],[34.9759,-79.2206],[34.9737,-79.2194],[34.9712,-79.2193],[34.9681,-79.2175],[34.9629,-79.2144],[34.9605,-79.2106]] }
    ],
    town: { name: "DOWNTOWN RAEFORD", pts: [[34.9776,-79.2275],[34.9845,-79.2275],[34.9845,-79.2195],[34.9776,-79.2195]] },
    northLimit: { name: "NORTHERN LIMIT · S edge of Silver City", pts: [[34.99071,-79.24545],[34.9912,-79.24377],[34.99014,-79.24117],[34.99161,-79.23675],[34.99076,-79.23407],[34.98985,-79.23193],[34.98972,-79.22929],[34.99134,-79.22951],[34.99265,-79.22948],[34.994,-79.22964],[34.99333,-79.22662],[34.99366,-79.22409],[34.99392,-79.22189],[34.99234,-79.22169],[34.98969,-79.22133],[34.98974,-79.21843],[34.99157,-79.21079],[34.99285,-79.2089]] },
    westBdy: { name: "W BOUNDARY · Fayetteville Rd (US-401)", pts: [[34.9897,-79.2347],[34.9876,-79.2351],[34.9846,-79.2356],[34.9796,-79.2364],[34.9787,-79.2365],[34.9772,-79.2369],[34.9746,-79.2391],[34.9705,-79.2468],[34.9681,-79.2515],[34.9641,-79.2594]] },
    eastBdy: { name: "E BOUNDARY · Rockfish Creek", pts: [[34.99269,-79.20875],[34.98941,-79.20496],[34.98747,-79.2027],[34.98509,-79.19934],[34.98252,-79.19708],[34.98001,-79.19543],[34.9779,-79.19287],[34.9758,-79.19087],[34.97446,-79.19051],[34.97327,-79.18784],[34.97262,-79.18368]] },
    drainages: [
      { name: "Toneys Creek", pts: [[34.96432,-79.25902],[34.96155,-79.25494],[34.95957,-79.25326],[34.95912,-79.24887],[34.95948,-79.24469],[34.95628,-79.24383],[34.95434,-79.24163],[34.95248,-79.23988],[34.95079,-79.23765],[34.94657,-79.2371]] },
      { name: "Peddlers Branch", pts: [[34.96713,-79.21749],[34.96865,-79.21653],[34.97089,-79.21669],[34.97216,-79.2161],[34.97422,-79.21689],[34.975,-79.21736],[34.97631,-79.21614],[34.97747,-79.21381],[34.9782,-79.21153],[34.97946,-79.21061],[34.98141,-79.20871],[34.9825,-79.20604],[34.98256,-79.20243],[34.98342,-79.20046],[34.9829,-79.19857],[34.98252,-79.19708]] }
    ],
    // Mobility corridors (black, with echelon symbol) and avenues of approach (blue friendly, red threat)
    corridors: [
      { ech: "•••", lbl: "PLT MC", pts: [[34.9550,-79.2206],[34.9575,-79.2210],[34.9590,-79.2212]] },
      { ech: "I", lbl: "CO MC", pts: [[34.9600,-79.2214],[34.9625,-79.2220],[34.9650,-79.2229]] },
      { ech: "•••", lbl: "PLT MC", pts: [[34.9675,-79.2238],[34.9715,-79.2247],[34.9760,-79.2242],[34.9785,-79.2241]] },
      { ech: "•••", lbl: "PLT MC", pts: [[34.9790,-79.2241],[34.9800,-79.2241],[34.9808,-79.2241]] },
      { ech: "•", lbl: "SQD MC", pts: [[34.9700,-79.2195],[34.9735,-79.2193],[34.9765,-79.2215],[34.9785,-79.2236]] },
      { ech: "•", lbl: "SQD MC", pts: [[34.9705,-79.2168],[34.9745,-79.2172],[34.9772,-79.2148],[34.9786,-79.2125]] },
      { ech: "•", lbl: "SQD MC", pts: [[34.9790,-79.2195],[34.9790,-79.2220],[34.9790,-79.2236]] }
    ],
    aas: [
      { side: "friendly", lbl: "AA 1 (CO)", pts: [[34.9560,-79.2195],[34.9630,-79.2210],[34.9700,-79.2232],[34.9765,-79.2232],[34.9805,-79.2232]] },
      { side: "threat", lbl: "Threat AA (CATK from W)", pts: [[34.9890,-79.2340],[34.9840,-79.2350],[34.9805,-79.2330],[34.9795,-79.2275]] },
      { side: "threat", lbl: "Threat lateral (E Palmer St)", pts: [[34.9725,-79.2410],[34.9690,-79.2365],[34.9671,-79.2300],[34.9670,-79.2255]] }
    ]
  },

  stops: [
    {
      id: 1, name: "Start point", role: "Red Springs Rd × Dr Willie McNeill Jr Dr · LD · mounted",
      lat: 34.95475, lng: -79.22045,
      views: [
        { label: "North, up NC-211", hdg: 355, what: "NC-211 (Red Springs Rd) runs north as a two-lane road. A fenced commercial or storage lot with vehicles sits on the west side. Open fields with a few small buildings and signs sit on the east side. Pine and hardwood wood lines frame the view a few hundred meters out on both sides, and utility lines follow the road." },
        { label: "East, Dr Willie McNeill Jr Dr", hdg: 85, what: "A narrow side road heading east. A brick church with a white steeple stands on the left. Single-story homes, mailboxes, a post-and-rail fence and open grass fields lie along it. The wood line is about 300–500 m out." }
      ],
      threatViews: [
        { label: "Enemy OP, tree line to the north", obs: [34.9612, -79.2196], eye: 1.8, hdg: 190, sv: [34.9614, -79.2217], what: "An enemy observer in the tree line east of the road, about 750 m north, looking back down NC-211 at the LD. From the road the camera shows roughly what that observer sees: the open fields and the LD area beyond." }
      ],
      oakoc: {
        Ob: {
          natural: ["No major natural obstacles at the LD. The wood lines a few hundred meters out on both sides start to close the road in to the north.", "Roadside ditches along Red Springs Rd limit where an 8-wheeled vehicle can leave the hardball, especially after rain."],
          manmade: ["Existing: fences around the storage lot and homes, the church grounds, mailboxes, utility poles and overhead lines.", "Possible enemy additions this far forward are minimal: a disrupting obstacle such as a burning vehicle or a few mines on the shoulder to slow you crossing the LD, covered by an OP rather than by a defending force."]
        },
        A: [
          "NC-211 is the only mounted avenue north. It is a two-lane road, roughly 7 m of pavement plus shoulders.",
          "Corridor size: the wood lines a few hundred meters apart make this a platoon-size corridor at best. A company crosses the LD in column, platoon by platoon.",
          "Dr Willie McNeill Jr Dr gives a short lateral east. The fields on the east side may allow off-road movement when they are dry.",
          "Dismounts can move parallel to the road along the field edges and wood lines."
        ],
        K: [
          "The intersection itself: the natural start point and LD, and the only open ground here to stage vehicles off the road.",
          "The wood lines to the north. Whoever holds them sees the LD."
        ],
        O: [
          "You can see several hundred meters up the road and across the fields on the east side; wood lines cap observation beyond that.",
          "The RWS has fields of fire straight up the road; laterally, only as far as the fields reach.",
          "Switch to the threat lens: from the tree line to the north, an enemy observer watches the whole LD area at about 750 m, a range where a light infantry observer can call mortars without being seen."
        ],
        C: [
          "Homes and the church are wood frame or brick veneer: concealment, and little protection beyond 5.56.",
          "Wood lines give concealment for an attack position; vehicles in the open lots and fields have none.",
          "Fold of the ground: the LOS profile shows the road is nearly flat here, so there is no hull-down terrain at the LD."
        ]
      },
      threat: [
        "The enemy's security force wants to know when and how you cross the LD. Expect an OP or small UAS watching this intersection from the wood lines to the north.",
        "Civilians, the church and homes are on the battlefield from the first meter. That constrains your fires and lets enemy observers blend in.",
        "A light infantry defender will not fight for this ground. Its job here is early warning and buying time."
      ],
      offense: [
        "Stage off the road in the open lots or on the side road, not lined up on NC-211 where you are visible from the north.",
        "Cross the LD in a formation the corridor allows: column, platoon by platoon.",
        "Get sUAS or the Javelin CLU thermal sight looking at the wood lines ahead before the lead platoon moves.",
        "Confirm the reaction to contact and the reaction to an obstacle before you cross. The open ground ahead is where you'll need both."
      ],
      questions: [
        "Where would you put the company in an attack position here, and what does the enemy see of it?",
        "What size unit can move abreast between here and Scott Currie Rd?",
        "What is the first terrain feature the enemy must watch to know you have crossed the LD?"
      ]
    },
    {
      id: 2, name: "Scott Currie Rd", role: "Open ground between the tree lines · obstacle discussion",
      lat: 34.95943, lng: -79.22126,
      views: [
        { label: "North, between the tree lines", hdg: 355, what: "The road widens with turn lanes at the junction. North of it, wide-open farm fields run along both sides of NC-211. Tree lines frame the fields several hundred meters out on the east and west. Power lines run along the east side. This is the most open stretch on the route." },
        { label: "East, Scott Currie Rd", hdg: 90, what: "A mowed field with scattered farm equipment and a tree line about 200–300 m out. Scott Currie Rd leads east. Beyond the trees, the ground falls toward the head of the Peddlers Branch draw." },
        { label: "West, Old Maxton Rd", hdg: 265, what: "A pine and hardwood wood line beyond dry grass margins. Old Maxton Rd runs southwest through it toward the Toneys Creek bottom." }
      ],
      threatViews: [
        { label: "Enemy overwatch, west tree line", obs: [34.9640, -79.2262], eye: 1.8, hdg: 150, sv: [34.9636, -79.2224], what: "An enemy position inside the west tree line at the north end of the fields, looking south-southeast across the open ground toward the junction. Use the LOS tool from here: the fields are almost entirely visible." },
        { label: "Enemy overwatch, east tree line", obs: [34.9640, -79.2185], eye: 1.8, hdg: 215, sv: [34.9636, -79.2224], what: "An enemy position in the east tree line, looking south-southwest across the fields and the road. Together with the west position, it covers the whole gap with crossing fire." }
      ],
      oakoc: {
        Ob: {
          natural: ["The tree lines that frame the fields on the east and west. For dismounts they are cover and concealment; for 8-wheeled vehicles they are close to severely restricted. They funnel all mounted movement into the open gap.", "Soft field ground after rain, and the roadside ditches."],
          manmade: ["Existing: power lines along the east side, utility poles, field fences, the turn lanes and curbing at the junction.", "Discussion: this gap between two tree lines is where a defender gets the most from an obstacle belt. The trees anchor both ends so it can't be bypassed easily, and the wood lines give covered positions to overwatch it. Think through what a light infantry unit could put here: concertina across the road and shoulders, hand-emplaced AT mines in the lanes and AP mines in the bypass, a roadblock of vehicles, felled trees, all covered by fire."]
        },
        A: [
          "NC-211 north is the main mounted avenue. Scott Currie Rd (east) and Old Maxton Rd (west) are alternate approaches and possible bypasses.",
          "Corridor size: tree line to tree line is roughly 400–600 m, the only stretch on the route that approaches a company-size corridor (500 m per ATP 2-01.3). This is where the company can deploy with platoons abreast.",
          "Off-road movement across the fields is possible in dry weather; after rain, wheels will rut and slow.",
          "Dismounted avenues run along both tree lines, covered and concealed."
        ],
        K: [
          "The tree lines that frame the fields. Whoever holds them controls movement through the gap.",
          "The junction itself: it controls three roads (NC-211, Scott Currie Rd, Old Maxton Rd)."
        ],
        O: [
          "The best observation and longest fields of fire on the route: several hundred meters to over a kilometer across open fields.",
          "Friendly lens: from the junction, the LOS profile north shows almost all of the ground visible, apart from small dips. Your RWS and Javelins out-range anything the enemy has here.",
          "Threat lens: from either tree line the enemy sees and can fire on everything in the gap, with crossing fields of fire that meet in the middle of the fields.",
          "Leaf-off hardwoods mixed into the pines let you see a little way into the tree lines in December. Thermal optics see much further."
        ],
        C: [
          "Open fields give no cover or concealment.",
          "The tree lines give concealment and some cover behind larger trunks, but pine trunks will not stop .50 cal.",
          "Field equipment and the few buildings near the junction are metal or wood frame: concealment only."
        ]
      },
      obstacle: [
        "Look north. The open ground between the two tree lines is classic terrain for an obstacle belt. The trees anchor each end, the road is the only good mounted route, and the defender can cover the whole gap from the wood lines.",
        "Ask what effect the enemy would want here: disrupt, turn, fix or block. How would that shape where the company goes next?",
        "Think about the enemy's overwatch: from which tree line can it observe and fire on an obstacle in this gap? Switch to the threat lens and run the LOS from each tree line.",
        "Think about your options: bypass on Scott Currie Rd or Old Maxton Rd, or breach on NC-211. What does each cost in time and exposure?"
      ],
      threat: [
        "Open fields and long ranges favor the Stryker's RWS and Javelin. A light infantry defender will avoid a direct-fire fight in the open here.",
        "Instead, expect it to use this ground to slow and channel the company: observers in the tree lines, mortars registered on the fields, and engineer effort where the tree lines narrow the gap.",
        "It may use Scott Currie Rd or Old Maxton Rd to hit your flank, or to pull its security force back into town."
      ],
      offense: [
        "This is where the company can deploy out of column. Get platoons into overwatch at the field edges before committing across the open.",
        "Reconnoiter the gap between the tree lines before you enter it, with sUAS, thermal optics and dismounted eyes. Find the enemy's overwatch first.",
        "If you find an obstacle, plan the breach as SOSRA (suppress, obscure, secure, reduce, assault): RWS and Javelin from the tree lines, smoke from the mortars, and dismounts securing the far side.",
        "Decide early whether Scott Currie Rd or Old Maxton Rd is a bypass, and whether the enemy has already covered it.",
        "This open ground is also a good position for the company mortar section, about 2.5 km from the courthouse."
      ],
      questions: [
        "Why is the open ground between two tree lines such a good place for an obstacle belt?",
        "Where would the enemy overwatch an obstacle here? Go point at it.",
        "Would you bypass or breach? What does the terrain tell you about each option?",
        "Is this the only place on the route where the company can fight with platoons abreast?"
      ]
    },
    {
      id: 3, name: "M.P. Mart (E Palmer St)", role: "PL PALMER · dismount and transition to foot",
      lat: 34.9668, lng: -79.2236,
      views: [
        { label: "East, E Palmer St", hdg: 90, what: "E Palmer St runs east past a pine stand and a single-story metal commercial building. It leads toward the railroad and the Peddlers Branch draw about 500 m east." },
        { label: "West, E Palmer St", hdg: 270, what: "E Palmer St runs west past commercial lots, parked vehicles and pines. It bends northwest and climbs gently toward Fayetteville Rd (US-401) on the western boundary." },
        { label: "North, into town", hdg: 0, what: "A signalized intersection. NC-211 becomes S Main St and widens to multiple lanes. Large industrial plants (ALPLA and Unilever) with storage tanks sit on the east side among open lots. These are the first large structures on the route." }
      ],
      threatViews: [
        { label: "Enemy on an industrial roof, NE", obs: [34.9690, -79.2222], eye: 12, hdg: 200, sv: [34.9690, -79.2240], what: "An enemy observer or sniper on the roof of the industrial plant north-east of the intersection, about 12 m up, looking south-southwest at M.P. Mart and the approach. Run the LOS from here and compare it with a ground observer." },
        { label: "Enemy coming east on E Palmer St", obs: [34.9671, -79.2300], eye: 1.8, hdg: 90, sv: [34.9671, -79.2300], what: "An enemy element moving east along E Palmer St from the Fayetteville Rd side, looking down the street toward the intersection and your dismount point." }
      ],
      oakoc: {
        Ob: {
          natural: ["The head of the Peddlers Branch draw about 500 m east: wooded, wet in places, a minor obstacle to vehicles.", "Pine stands along E Palmer St east of the intersection."],
          manmade: ["Existing: the industrial plants' fences, gates and loading yards; storage tanks; the gas station canopy; curbs and signal poles at the intersection; the railroad about 500 m east.", "Likely enemy additions: a vehicle roadblock or burning vehicles at the intersection to stop mounted movement into town, wire across E Palmer St to protect its own lateral, mines in the soft ground beside any roadblock."]
        },
        A: [
          "E Palmer St is the key lateral. West, it connects to Fayetteville Rd (US-401) on the western boundary; east, it leads toward the railroad and Peddlers Branch.",
          "S Main St continues north into town: the platoon corridor that the company will clear on foot.",
          "Corridor size: two-lane E Palmer St is a squad-to-platoon corridor; S Main north of here, with its open lots, is a platoon corridor.",
          "Threat avenue: E Palmer St from the west is the most likely route for an enemy counterattack into your flank once you dismount."
        ],
        K: [
          "The intersection: the hinge between open country and town, and the transition point from mounted to dismounted.",
          "The industrial plants on the east side: the tallest structures this far south, dominating the road north and the intersection."
        ],
        O: [
          "Along E Palmer St, observation runs a few hundred meters each way before pines and buildings cut it off.",
          "North up S Main, you can see 1 km or more.",
          "Threat lens: a rooftop observer on the industrial plant (about 12 m up) sees the whole intersection and the open lots south of it. Compare the LOS from the roof with the LOS from ground level."
        ],
        C: [
          "Industrial plants are metal pre-engineered buildings: concealment, but no protection from small arms or mortar fragments.",
          "The gas station is block or metal with a steel canopy: concealment from the air only.",
          "Vehicles in the lots: a car body stops some 5.56 but not 7.62 or .50. Engine blocks are the only reliable cover in a vehicle.",
          "This is a poor place to stay under indirect fire: no brick or concrete overhead cover."
        ]
      },
      threat: [
        "E Palmer St lets the enemy move laterally behind the company: from Fayetteville Rd on the west, or from the railroad side on the east, to hit a flank or rear once you are committed in town.",
        "Expect delaying fire from the industrial roofs aimed at forcing you to dismount early and slow down.",
        "The enemy may use the high ground along Fayetteville Rd (about 82 m) to observe the west side of town."
      ],
      offense: [
        "Natural phase line (PL PALMER). Report, then transition: dismount here and clear the town on foot, with vehicles in overwatch.",
        "Block or screen E Palmer St in both directions before the dismounts move north.",
        "Assign sectors by side of S Main. The east-side industrial area needs clearing or isolation before you pass it.",
        "Pick where the Strykers will overwatch from as the dismounts move north. What can they see, and what can see them?"
      ],
      questions: [
        "How could the enemy use E Palmer St against you? From which direction?",
        "Why dismount here and not farther north or farther south?",
        "What protection do the buildings here give against small arms and mortars?"
      ]
    },
    {
      id: 4, name: "Hoke Family Medical Center", role: "On foot · S Main medical cluster",
      lat: 34.9721, lng: -79.2245,
      views: [
        { label: "East, medical center", hdg: 90, what: "An open grass lot and a large parking lot in front of a single-story brick medical building with a hipped-roof entrance. Other single-story medical offices (Goshen Medical Center, the eye clinic, pharmacy, dialysis) cluster on both sides of S Main here. A tree line sits behind them." },
        { label: "North, up S Main", hdg: 0, what: "S Main runs north with a center turn lane. A two-story red-brick building with white trim stands on the west side; low commercial buildings, utility poles and trees line the street toward downtown, about 700 m away." },
        { label: "South, the way you came", hdg: 180, what: "Looking back south toward M.P. Mart: open lots, low buildings and the industrial plants on the east side." }
      ],
      threatViews: [
        { label: "Enemy at the downtown edge, looking south", obs: [34.9790, -79.2243], eye: 5, hdg: 180, sv: [34.9788, -79.2241], what: "An enemy MG team in a second-story window at the south edge of downtown, about 700 m north, looking down S Main at the medical cluster. Run the LOS: S Main is straight, so the street itself is a long open field of fire." }
      ],
      oakoc: {
        Ob: {
          natural: ["None of note. The ground is open and nearly flat between the buildings."],
          manmade: ["Existing: parking lots with curbs and islands, low walls, signage, utility poles, parked cars and ambulances.", "Possible enemy additions: wire and debris across S Main at the north end of the cluster, cars pushed across the lanes. Because these are protected medical sites, the enemy may also position near them to deter your fires (see civil considerations)."]
        },
        A: [
          "S Main St is a two-lane road with a center turn lane here, with open lots on both sides: a platoon corridor, 100 m or more building to building.",
          "The parking lots behind the buildings on both sides give dismounted squads parallel routes north, off the street.",
          "Side streets to the west lead toward residential blocks and the Hoke County Social Services and Board of Education buildings."
        ],
        K: [
          "Not decisive terrain. The two-story brick building on the west side is the tallest structure near here and overlooks the street.",
          "Civil considerations: a cluster of medical facilities (family medical center, Goshen Medical Center, dialysis, pharmacy, eye clinic, pediatrics). These are protected sites with civilians and patients inside. They shape where you can fire and where you can't."
        ],
        O: [
          "S Main is straight from here to downtown: about 700 m of open street. The threat lens shows an enemy in a second-story window at the downtown edge can see almost the whole street.",
          "Laterally, observation is limited to the lots and the first row of buildings.",
          "From a second-story window here, you could see further north up the street than from the ground. Compare LOS at dismount and second-story heights."
        ],
        C: [
          "Single-story medical offices are mostly brick veneer over block or frame: they stop single 5.56 rounds but not 7.62 or .50. Light roofs give little overhead protection.",
          "The two-story brick building on the west side is the best cover nearby.",
          "Open lots and the street give no cover. Move through the backs of the lots and along building walls, not down the street."
        ]
      },
      threat: [
        "The enemy can use the straight 700 m of S Main as a long field of fire from the downtown edge.",
        "It may avoid positioning in the medical buildings themselves but stay close to them, so your fires risk hitting protected sites.",
        "Expect it to cover the street with an MG and pull back into downtown as you close."
      ],
      offense: [
        "Move dismounts along the backs of the lots and the building lines on both sides, not up the middle of S Main.",
        "Strykers overwatch from covered positions to the south; the RWS can suppress windows at the downtown edge from 600–700 m.",
        "Plan fire control measures around the medical sites: no-fire areas or restricted fire, and how you'll clear them if the enemy uses them.",
        "Consider smoke to cross the open stretch toward downtown."
      ],
      questions: [
        "What does the enemy at the downtown edge see of you here?",
        "How do the medical facilities change your plan for fires?",
        "Which buildings here give real cover against 7.62 and .50 cal?"
      ]
    },
    {
      id: 5, name: "S Main St × E Central Ave", role: "On foot · Charters of Freedom · railroad depot",
      lat: 34.97877, lng: -79.22408,
      views: [
        { label: "West, depot and Charters of Freedom", hdg: 270, what: "A small one-story red-brick depot building with a hipped roof (the 1910 Aberdeen & Rockfish passenger depot, now the Chamber of Commerce), a brick plaza with benches and the Charters of Freedom monument, and the railroad tracks running right behind it. Road signs mark the US-401 / NC-211 split." },
        { label: "North, into downtown", hdg: 0, what: "A wide intersection. A gas station with a canopy on the corner, low one- and two-story commercial buildings, and the start of the downtown blocks on N Main." },
        { label: "East, E Central Ave", hdg: 90, what: "E Central Ave (US-401 Business): one-story masonry storefronts at the sidewalk, parking lots and a gas station. A dense block of solid buildings toward the Sheriff's Office and Rescue Squad." },
        { label: "South, the open boulevard", hdg: 180, what: "Looking back the way you came: a wide boulevard with a center turn lane, open lots and low single-story commercial buildings. A long, clear field of fire for anyone set in on the south edge of downtown." }
      ],
      threatViews: [
        { label: "Enemy MG, 2nd floor north of the tracks", obs: [34.9795, -79.2243], eye: 5, hdg: 180, sv: [34.97877, -79.22408], what: "An enemy MG in a second-story window just north of the railroad, looking south down S Main. Run the LOS: the street and the parking lots south of the crossing are almost all visible." },
        { label: "Enemy on the new county building, upper floor", obs: [34.9807, -79.2244], eye: 13, hdg: 175, sv: [34.9800, -79.2241], what: "An enemy observer on an upper floor of the new multi-story county building north of Elwood Ave, about 13 m up, looking south over the intersection. Compare this LOS with the second-story position." }
      ],
      oakoc: {
        Ob: {
          natural: ["None. Downtown sits on the crest; the low ground is east toward Peddlers Branch."],
          manmade: ["Existing: the railroad tracks and crossing, the depot and plaza, curbs, medians, signal and sign poles, the gas station canopy and pumps.", "Likely enemy additions: an obstacle at the railroad crossing (wire, cars, debris, mines in the bypass) to stop vehicles at the edge of the kill zone; wire across the alleys between storefronts; burning vehicles in the intersection for obscuration and to block the street."]
        },
        A: [
          "S Main / N Main is the only through route north: a four-lane street, a platoon corridor building to building.",
          "E Central Ave (east) and the US-401 / Harris Ave split (west) are laterals: squad-to-platoon corridors.",
          "The railroad corridor is a dismounted squad avenue that leads into downtown from the southeast, partly covered by the grade.",
          "Corridor note: from here north, a Stryker company cannot fight abreast. Expect platoons in sequence, with squads clearing both sides of the street."
        ],
        K: [
          "The railroad crossing: it canalizes everything moving north.",
          "The masonry buildings just north of the tracks, which dominate the crossing and the boulevard to the south.",
          "The intersection itself: control of US-401 Business east and west."
        ],
        O: [
          "A defender at the downtown edge looking south has excellent observation and fields of fire down the boulevard and across the parking lots, 600 m or more.",
          "Looking north, the attacker's view is cut off by buildings and the railroad grade.",
          "Threat lens: compare a second-story window (5 m) with the upper floor of the new county building (about 13 m). Height turns short urban fields of fire into long ones."
        ],
        C: [
          "The depot is a one-story brick building (1910): the walls stop 5.56 and some 7.62, but not sustained .50. A light roof gives little protection from mortars.",
          "The storefronts on E Central Ave are masonry: good small-arms cover behind the side walls, none behind plate-glass fronts.",
          "The gas station: concealment only, and a fire hazard.",
          "Parking lots and the boulevard: no cover at all."
        ]
      },
      threat: [
        "A likely spot for the enemy's main defense: positions on the south edge of downtown behind the railroad, with MGs in second-story windows and AT teams covering the crossing.",
        "The enemy wants the company in the open on S Main, where short-range fire from buildings works best.",
        "Mortars can be registered on the parking lots and the crossing. The open lots are where the enemy expects you to bunch up."
      ],
      offense: [
        "Treat the railroad as a deliberate fight, not a movement: suppress, obscure, secure, reduce.",
        "Suppress buildings north of the tracks from standoff with RWS and Javelin. Do not drive vehicles into the open boulevard.",
        "Move dismounts through the E Central Ave block or along the railroad corridor to gain a foothold, out of the boulevard's fields of fire.",
        "Plan smoke to cross the open lots. Plan CASEVAC from this point."
      ],
      questions: [
        "Where would you place enemy MGs to cover the boulevard? Go stand there.",
        "Is the railroad a phase line, an obstacle, or both?",
        "Which building gives the best foothold, and what does it protect you from?"
      ]
    },
    {
      id: 6, name: "Elwood Ave × N Main St", role: "On foot · downtown core",
      lat: 34.98001, lng: -79.22409,
      views: [
        { label: "North on N Main", hdg: 0, what: "N Main in the downtown core: a wide street with signals and parking. A new modern three-to-four-story building (steel, glass and panel cladding) stands on the west side; a row of two- and three-story historic brick buildings lines the east side. The courthouse block is just ahead." },
        { label: "East, E Elwood Ave", hdg: 90, what: "E Elwood Ave: a two-lane street running east past brick commercial buildings, offices and the post office area toward the residential blocks." },
        { label: "West, W Elwood Ave", hdg: 270, what: "W Elwood Ave: a two-lane street running west past county offices and the backs of the Main St buildings toward Fayetteville Rd." },
        { label: "South, back to the crossing", hdg: 180, what: "Looking back toward E Central Ave and the railroad: the street you just cleared." }
      ],
      threatViews: [
        { label: "Enemy on the courthouse roof", obs: [34.98116, -79.22362], eye: 14, hdg: 200, sv: [34.98116, -79.22410], what: "An enemy observer on the roof of the three-story historic courthouse, about 14 m up, looking south-southwest down Main toward Elwood Ave. The roof sees over the one- and two-story buildings." },
        { label: "Enemy in a 3rd-floor window, east side", obs: [34.9803, -79.2237], eye: 8.5, hdg: 220, sv: [34.98001, -79.22409], what: "An enemy rifleman in a third-floor window of a historic brick building on the east side of N Main, looking southwest across the intersection." }
      ],
      oakoc: {
        Ob: {
          natural: ["None. The street sits on the crest of the drainage divide."],
          manmade: ["Existing: continuous building fronts with few gaps, curbs, parked cars, signal poles, construction equipment and fencing around the new building.", "Likely enemy additions: wire across the side streets and alleys to channel you into N Main; vehicles across Elwood Ave; booby-trapped doors in the buildings you'd use as footholds; rubble from a deliberately damaged storefront."]
        },
        A: [
          "N Main is a platoon corridor between continuous building fronts.",
          "E and W Elwood Ave are two-lane side streets: squad corridors.",
          "The alleys and the backs of the Main St buildings are squad routes that let you clear without using the street.",
          "Width note: the street is the only route wide enough for a vehicle. In practice, squads clear building to building on both sides while vehicles stay back in overwatch."
        ],
        K: [
          "The historic three-story brick buildings on the east side of N Main: the best observation and cover in this block.",
          "The new multi-story county building on the west side: the tallest structure in town and a dominant observation point.",
          "The courthouse block just north, which the enemy can use to cover this intersection."
        ],
        O: [
          "At ground level you see a block or two in each direction.",
          "Threat lens: from the courthouse roof (about 14 m), the enemy sees over the low buildings down Main toward the crossing. From a third-floor window (about 8.5 m), it covers the intersection.",
          "For you: taking an upper floor in the first block gives your own overwatch north toward the courthouse."
        ],
        C: [
          "Historic brick (1900–1925, load-bearing walls): the best cover on the route against 5.56 and 7.62, but .50 cal holes triple brick in about 15 rounds. Stay off the top floor under mortar fire; ground floors are safest.",
          "New county building: glass and panel cladding stop nothing; concrete floors and stair cores are good cover and the best overhead protection in town.",
          "Storefront glass gives concealment only."
        ]
      },
      threat: [
        "The enemy can cover this intersection from the courthouse roof and from upper-floor windows on both sides of the street.",
        "It will try to keep you in the street: wire and obstacles in the alleys and side streets, fire down N Main.",
        "Expect it to fall back from building to building toward the courthouse and its reserve."
      ],
      offense: [
        "Clear from the backs of the buildings, through walls or alleys, rather than up the street.",
        "Take upper floors early: they give you observation and fields of fire toward the courthouse.",
        "Use the RWS from covered positions down the side streets to suppress upper windows.",
        "Mark cleared buildings; control the flow of squads by side of the street."
      ],
      questions: [
        "Which buildings would you take first, and why?",
        "What does the courthouse roof see? What can you do about it?",
        "Which walls here stop 7.62? Which stop .50?"
      ]
    },
    {
      id: 7, name: "Hoke County Courthouse", role: "On foot · finish",
      lat: 34.98116, lng: -79.22410,
      views: [
        { label: "North on N Main", hdg: 0, what: "N Main continues north toward Prospect Ave and the southern edge of Silver City, the northern limit. The new multi-story county building stands beside the historic courthouse, with older brick buildings beyond." },
        { label: "East, the historic courthouse", hdg: 90, what: "The Hoke County Courthouse (1912): three stories, tan brick, with a pedimented portico of Ionic columns, set back behind a lawn and a brick plaza at E Edinborough Ave." },
        { label: "South on Main", hdg: 180, what: "Back down Main toward Elwood Ave and the railroad: the street you just walked up." },
        { label: "West, toward Fayetteville Rd", hdg: 270, what: "W Edinborough Ave and the county offices, the post office and churches west of Main. The ground rises gently to about 82 m at Fayetteville Rd, a little higher than where you stand." }
      ],
      threatViews: [
        { label: "Enemy on the courthouse roof, looking south", obs: [34.98116, -79.22362], eye: 14, hdg: 190, sv: [34.98116, -79.22410], what: "The defender's best position in town: the courthouse roof, about 14 m up, looking south over downtown. Run the LOS and compare with a ground-level observer at the same spot." },
        { label: "Enemy counterattack from the west", obs: [34.9810, -79.2330], eye: 1.8, hdg: 90, sv: [34.9810, -79.2290], what: "An enemy element on the higher ground near Fayetteville Rd, about 800 m west, looking east into the courthouse block." }
      ],
      oakoc: {
        Ob: {
          natural: ["None. The courthouse sits on the crest of the drainage divide."],
          manmade: ["Existing: the lawn and plaza, low walls, steps, fences and construction fencing around the new building, parked vehicles, the county jail behind the courthouse.", "Likely enemy additions: wire on the approaches to the courthouse doors, the plaza and the alley; vehicles across N Main north of the courthouse to protect a withdrawal; booby-traps in the entrances you'd use."]
        },
        A: [
          "N Main (platoon corridor), E and W Edinborough Ave (squad corridors).",
          "Prospect Ave just north is where NC-211 turns west toward Fayetteville Rd: the enemy's likely withdrawal and counterattack route.",
          "From the west, the ground rises to Fayetteville Rd. A counterattack from that side comes slightly downhill into the courthouse block."
        ],
        K: [
          "The courthouse block: highest ground on the axis, center of the road net, symbolic and governmental importance.",
          "The new multi-story county building: the tallest structure in town and the best observation point.",
          "Civil considerations: the county jail, administrative offices, the public library and J.W. McLauchlin Elementary School just north-east all affect fires and clearance."
        ],
        O: [
          "From the courthouse roof (about 14 m) and the upper floors of the new county building you can see over most of downtown and down Main to the railroad.",
          "At ground level, observation stops at the next block.",
          "To the west, the slightly higher ground along Fayetteville Rd can look back into the courthouse block. Run the threat-lens LOS from there."
        ],
        C: [
          "Historic courthouse: three-story tan brick with load-bearing walls. It stops 5.56 and 7.62 well, but sustained .50 cal will breach it. Its roof will usually stop a 60 mm round, but the third floor is not safe under mortar fire; the ground floor and interior rooms are.",
          "New county building: concrete floors and core give the best overhead protection in town; the glass and panel skin stops nothing.",
          "The lawn and plaza in front of the courthouse are open ground: no cover."
        ]
      },
      threat: [
        "The enemy's depth position and likely command post. Expect it to defend from the courthouse and neighboring masonry buildings, with interlocking fire down the cross streets.",
        "Expect a counterattack once the company is committed here: from the north along Main, or from the west along Prospect Ave and the higher ground near Fayetteville Rd.",
        "Civilians and public buildings (jail, school, offices) complicate fires and ROE. The enemy may use this deliberately."
      ],
      offense: [
        "Isolate the block first, with positions north toward Prospect Ave and west toward Fayetteville Rd.",
        "Clear building by building with dismounts, with vehicles in overwatch from covered positions.",
        "Consolidate here. Put observers on the upper floors and orient on the counterattack routes north and west. Do not push past the southern edge of Silver City.",
        "Account for civilians, protected sites and limits on fires."
      ],
      questions: [
        "What makes this the decisive terrain? Is it decisive for the enemy too?",
        "Where would a counterattack come from, and where do you orient the company to meet it?",
        "Which floors of which buildings would you occupy to consolidate, and what do they protect you from?",
        "Looking back over the whole walk: where was the enemy's best ground, and where was yours?"
      ]
    }
  ]
};
