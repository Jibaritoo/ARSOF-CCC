/*
  Raeford Terrain Walk — scenario + stop data
  ------------------------------------------------------------
  Edit this file to change stops, look directions, or analysis.
  - lat/lng: decimal degrees (WGS84). The app shows MGRS automatically.
  - views[].hdg: compass heading in degrees for the Street View camera
    and the line-of-sight profile.
  - Text fields accept plain text. Use an array for bullet lists.
  Elevations quoted in the text come from USGS 3DEP (bare earth).
*/
window.TW = {
  title: "Raeford Terrain Walk",
  subtitle: "Terrain analysis · OAKOC · Stryker infantry company in the offense",
  center: [34.9700, -79.2230],
  bounds: [[34.9515, -79.2420], [34.9925, -79.1990]],

  scenario: {
    friendly: "Stryker infantry company (3 × rifle platoons on M1126 ICVs, company HQ, fire support team, mortar section, medic team). Crosses the LD at Red Springs Rd / Dr Willie McNeill Jr Dr and attacks north along NC-211 (Red Springs Rd). It dismounts at M.P. Mart (E Palmer St) and clears the town on foot, south to north, to seize the Hoke County Courthouse (OBJ RAEFORD).",
    enemy: "Light infantry company(-) defending Raeford. Dismounted, with medium MGs, RPG-type AT weapons and a limited number of ATGMs, 60/82 mm mortars, small UAS for observation, and engineer effort for obstacles. Uses a security force forward along NC-211 and defends the town from its buildings.",
    boundaries: "West: Fayetteville Rd (US-401). East: Rockfish Creek. North: southern edge of Silver City. South: the LD at Dr Willie McNeill Jr Dr.",
    note: "Training scenario built for the terrain walk. Adjust the mission, task organization and graphics to match your OPORD."
  },

  // Big-picture OAKOC for the whole area of operations
  aoOakoc: {
    O: [
      "Low relief. The route climbs only from about 72 m at the start point to 79–80 m at the courthouse. The highest ground in the AO is actually along Fayetteville Rd on the western boundary, about 82 m. From there the ground falls east across town to Peddlers Branch (58–64 m) and the Rockfish Creek valley (about 55 m).",
      "Observation is set by vegetation and buildings, not by hills. The longest views are across the open farm fields around Scott Currie Rd and straight down the wide S Main St boulevard. In town, buildings cut views to a block or two.",
      "December: hardwoods are leaf-off, so you can see a little further into mixed stands. Pines are unchanged. Sunset is around 1715."
    ],
    A: [
      "Primary mounted avenue of approach: NC-211 (Red Springs Rd → S Main St). It is two-lane in the country and four lanes with a center turn lane in town. It runs along the drainage divide, so the ground under it is the driest and firmest in the AO.",
      "Scott Currie Rd and Old Maxton Rd meet NC-211 at the same junction and give approaches from the east and southwest.",
      "Lateral routes: E Palmer St, Harris Ave / E Central Ave (US-401 Business) and Prospect Ave. Both sides can use them to shift forces east–west.",
      "Fayetteville Rd (US-401) on the western boundary is a fast parallel route north–south that the enemy can use to reinforce or counterattack into the town's flank.",
      "Dismounted avenues: through the commercial blocks on both sides of S Main, and along the Peddlers Branch draw east of town toward E Central Ave."
    ],
    K: [
      "The open ground between the tree lines north of Scott Currie Rd. Whoever controls the tree lines that frame it controls movement up NC-211.",
      "The NC-211 / E Palmer St intersection (M.P. Mart): the transition from open country to town, and a lateral route both ways.",
      "The A&R railroad crossing at S Main / Harris Ave, which canalizes traffic at the south edge of downtown.",
      "The courthouse / Main St crest (79–80 m): the highest ground on the axis and the center of the town's road net.",
      "Fayetteville Rd high ground (about 82 m) on the western boundary. It overlooks the west side of town."
    ],
    Ob: [
      "Tree lines that frame the open fields along NC-211 south of town. They make natural anchors for obstacles and limit bypass routes.",
      "Peddlers Branch (east): a narrow wooded draw. It is a minor obstacle for vehicles and a concealed route for dismounts.",
      "Aberdeen & Rockfish railroad: track crossing and grade through the south edge of downtown. Verify the embankment height on the ground.",
      "Rockfish Creek (eastern boundary): a wet, wooded valley that limits movement east.",
      "Urban: curbs, fences, utility lines (low UAS and aviation hazard), parked vehicles. Deep sand off-road and saturated bottoms slow 8-wheeled vehicles."
    ],
    C: [
      "Wood lines give year-round concealment but little cover from direct fire.",
      "Masonry buildings downtown and in the commercial strips give real cover.",
      "Fields, parking lots and the wide S Main boulevard give neither. They are the kill zones.",
      "Folds of 2–4 m in the bare-earth relief occasionally give hull-down positions. The LOS profile tool shows where."
    ]
  },

  // Suggested control measures (instructor starting point)
  graphics: {
    axis: { name: "AXIS 211 (mounted)", pts: [[34.95475,-79.22045],[34.9571,-79.2209],[34.9594,-79.2213],[34.9614,-79.2217],[34.9636,-79.2224],[34.9664,-79.2234]] },
    foot: { name: "DISMOUNTED (on foot)", pts: [[34.9664,-79.2234],[34.9679,-79.2237],[34.9697,-79.2243],[34.9715,-79.2246],[34.9739,-79.2241],[34.9768,-79.2241],[34.9788,-79.2241],[34.9805,-79.2241],[34.9812,-79.2238]] },
    ld: { name: "LD", pts: [[34.9545,-79.2275],[34.9550,-79.2135]] },
    pls: [
      { name: "PL PALMER (E Palmer St)", pts: [[34.9729,-79.2422],[34.9712,-79.2402],[34.9690,-79.2371],[34.9681,-79.2357],[34.9672,-79.2337],[34.9670,-79.2308],[34.9669,-79.2234],[34.9668,-79.2173],[34.9667,-79.2118]] },
      { name: "PL RAIL", pts: [[34.9814,-79.2285],[34.9803,-79.2266],[34.9791,-79.2249],[34.9777,-79.2229],[34.9759,-79.2206],[34.9737,-79.2194],[34.9712,-79.2193],[34.9681,-79.2175],[34.9629,-79.2144],[34.9605,-79.2106]] }
    ],
    obj: { name: "OBJ RAEFORD", pts: [[34.9795,-79.2262],[34.9830,-79.2262],[34.9830,-79.2212],[34.9795,-79.2212]] },
    northLimit: { name: "NORTHERN LIMIT · S edge of Silver City", pts: [[34.99071,-79.24545],[34.9912,-79.24377],[34.99014,-79.24117],[34.99161,-79.23675],[34.99076,-79.23407],[34.98985,-79.23193],[34.98972,-79.22929],[34.99134,-79.22951],[34.99265,-79.22948],[34.994,-79.22964],[34.99333,-79.22662],[34.99366,-79.22409],[34.99392,-79.22189],[34.99234,-79.22169],[34.98969,-79.22133],[34.98974,-79.21843],[34.99157,-79.21079],[34.99285,-79.2089]] },
    westBdy: { name: "W BOUNDARY · Fayetteville Rd (US-401)", pts: [[34.9897,-79.2347],[34.9876,-79.2351],[34.9846,-79.2356],[34.9796,-79.2364],[34.9787,-79.2365],[34.9772,-79.2369],[34.9746,-79.2391],[34.9705,-79.2468],[34.9681,-79.2515],[34.9641,-79.2594]] },
    eastBdy: { name: "E BOUNDARY · Rockfish Creek", pts: [[34.99269,-79.20875],[34.98941,-79.20496],[34.98747,-79.2027],[34.98509,-79.19934],[34.98252,-79.19708],[34.98001,-79.19543],[34.9779,-79.19287],[34.9758,-79.19087],[34.97446,-79.19051],[34.97327,-79.18784],[34.97262,-79.18368]] },
    drainages: [
      { name: "Toneys Creek", pts: [[34.96432,-79.25902],[34.96155,-79.25494],[34.95957,-79.25326],[34.95912,-79.24887],[34.95948,-79.24469],[34.95628,-79.24383],[34.95434,-79.24163],[34.95248,-79.23988],[34.95079,-79.23765],[34.94657,-79.2371]] },
      { name: "Peddlers Branch", pts: [[34.96713,-79.21749],[34.96865,-79.21653],[34.97089,-79.21669],[34.97216,-79.2161],[34.97422,-79.21689],[34.975,-79.21736],[34.97631,-79.21614],[34.97747,-79.21381],[34.9782,-79.21153],[34.97946,-79.21061],[34.98141,-79.20871],[34.9825,-79.20604],[34.98256,-79.20243],[34.98342,-79.20046],[34.9829,-79.19857],[34.98252,-79.19708]] }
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
      oakoc: {
        O: "Moderate. You can see several hundred meters up the road and across the fields on the east side. Wood lines beyond them cap observation. Your RWS has fields of fire down the road; the enemy can watch the start point from those same wood lines.",
        A: "NC-211 is the mounted avenue north. Dr Willie McNeill Jr Dr gives a short lateral east. The fields on the east side may allow off-road movement when they are dry.",
        K: "The intersection, the natural start point and LD. The open lots next to it are where you can stage vehicles off the road.",
        Ob: "None significant here. Fences, ditches, the church grounds and private property limit where vehicles can leave the road.",
        C: "Buildings give limited cover. Wood lines give concealment for an attack position, but vehicles in the open lots and fields have none."
      },
      threat: [
        "The enemy's security force wants to know when and how you cross the LD. Expect an OP or small UAS watching this intersection from the wood lines to the north.",
        "Civilians, the church and homes are on the battlefield from the first meter. That constrains your fires and lets enemy observers blend in.",
        "A light infantry defender will not fight for this ground. Its job here is early warning and buying time."
      ],
      offense: [
        "Stage off the road in the open lots or on the side road, not lined up on NC-211 where you are visible from the north.",
        "Cross the LD in a formation the next kilometer of ground allows. Look at the map: where can the company actually deploy?",
        "Get sUAS or the Javelin CLU thermal sight looking at the wood lines ahead before the lead platoon moves.",
        "Confirm the reaction to contact and the reaction to an obstacle before you cross. The open ground ahead is where you'll need both."
      ],
      questions: [
        "Where would you put the company in an attack position here, and what does the enemy see of it?",
        "What formation can a Stryker company use between here and Scott Currie Rd?",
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
      oakoc: {
        O: "The best observation and fields of fire on the route: several hundred meters to over a kilometer across open fields. Whoever sits in the tree lines framing the fields can watch and fire on everything that moves up NC-211.",
        A: "NC-211 north is the main avenue. Scott Currie Rd (east) and Old Maxton Rd (west) are alternate approaches and possible bypasses. Off-road movement across the fields is possible when the ground is dry.",
        K: "The open ground between the tree lines, and the tree lines themselves. Controlling the tree lines controls the fields between them.",
        Ob: "The fields are not obstacles in themselves. But a gap between two tree lines is where a defender gets the most from an obstacle: the trees anchor both ends, so it is hard to bypass. Ditches along the road and power lines overhead add to it.",
        C: "Open fields give no cover or concealment. The tree lines give concealment and are where both sides will want to be."
      },
      obstacle: [
        "Look north. The open ground between the two tree lines is classic terrain for an obstacle belt. The trees anchor each end, the road is the only good mounted route, and the defender can cover the whole gap from the wood lines.",
        "Ask what effect the enemy would want here: disrupt, turn, fix or block. How would that shape where the company goes next?",
        "Think about the enemy's overwatch: from which tree line can it observe and fire on an obstacle in this gap? Is that position in range of your RWS and Javelins from here?",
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
        "This open ground is also a good position for the company mortar section, about 2.5 km from the objective."
      ],
      questions: [
        "Why is the open ground between two tree lines such a good place for an obstacle belt?",
        "Where would the enemy overwatch an obstacle here? Go point at it.",
        "Would you bypass or breach? What does the terrain tell you about each option?",
        "What do you need to know before committing the company across these fields?"
      ]
    },
    {
      id: 3, name: "M.P. Mart (E Palmer St)", role: "PL PALMER · dismount and transition to foot",
      lat: 34.96643, lng: -79.22376,
      views: [
        { label: "East, E Palmer St", hdg: 90, what: "E Palmer St runs east past a pine stand and a single-story metal commercial building. It leads toward the railroad and the Peddlers Branch draw about 500 m east." },
        { label: "West, E Palmer St", hdg: 270, what: "E Palmer St runs west past commercial lots, parked vehicles and pines. It bends northwest and climbs gently toward Fayetteville Rd (US-401) on the western boundary." },
        { label: "North, into town", hdg: 0, what: "A signalized intersection. NC-211 becomes S Main St and widens to multiple lanes. Light-industrial and commercial buildings and storage tanks sit on the east side among open lots. These are the first structures on the route that a defender could fortify." }
      ],
      oakoc: {
        O: "Along E Palmer St, observation runs a few hundred meters in each direction before pines and buildings cut it off. North up S Main, you can see 1 km or more. Taller industrial structures on the east side are possible enemy observation posts.",
        A: "E Palmer St is the key lateral. West, it connects to Fayetteville Rd (US-401) on the western boundary. East, it leads toward the railroad and Peddlers Branch. NC-211 / S Main continues north into town.",
        K: "The intersection: the hinge between open country and town. It makes a good phase line, and the transition point from mounted to dismounted.",
        Ob: "Buildings, fences and lot edges begin to channel vehicles. The railroad is about 500 m east and runs north into downtown.",
        C: "The first real cover on the route: masonry and metal buildings. Concealment is mixed."
      },
      threat: [
        "E Palmer St lets the enemy move laterally behind the company: from Fayetteville Rd on the west, or from the railroad side on the east, to hit a flank or rear once you are committed in town.",
        "Expect delaying fire from the industrial buildings on the east side, aimed at forcing you to dismount early and slow down.",
        "The enemy may use the high ground along Fayetteville Rd (about 82 m) to observe the west side of town."
      ],
      offense: [
        "Natural phase line (PL PALMER). Report, then transition: dismount here and clear the town on foot, with vehicles in overwatch.",
        "Block or screen E Palmer St in both directions before the dismounts move north. It is the most likely route for an enemy counterattack into your flank.",
        "Assign sectors by side of S Main. The east-side industrial area needs clearing or isolation before you pass it.",
        "Pick where the Strykers will overwatch from as the dismounts move north. What can they see, and what can see them?"
      ],
      questions: [
        "How could the enemy use E Palmer St against you? From which direction?",
        "Why dismount here and not farther north or farther south?",
        "What does the ground do as you look west toward Fayetteville Rd, and why does that matter?"
      ]
    },
    {
      id: 4, name: "S Main St / A&R railroad", role: "On foot · PL RAIL · edge of downtown",
      lat: 34.9775, lng: -79.2241,
      views: [
        { label: "North, toward the crossing", hdg: 0, what: "S Main St is four lanes with a center turn lane and ornamental streetlights. A shopping center with a large parking lot is on the east side. Low commercial buildings line the road. The A&R railroad crosses just north of Harris Ave, then the downtown blocks begin." },
        { label: "East, E Central Ave", hdg: 90, what: "E Central Ave (US-401 Business). One-story masonry storefronts at the sidewalk, parking lots and a gas station. A dense block of solid buildings." },
        { label: "South, the defender's view", hdg: 180, what: "Looking back the way you came: a wide, open boulevard with a center turn lane, open lots and low single-story commercial buildings. A long, clear field of fire for anyone set in on the south edge of downtown." }
      ],
      oakoc: {
        O: "From the downtown edge looking south, a defender has excellent observation and fields of fire down the open boulevard and across the parking lots, 600 m or more. Looking north, the attacker's view is cut off by buildings and the railroad grade.",
        A: "S Main St is the only through route north. Harris Ave and E Central Ave (US-401 Business) are laterals. Dismounts can move through the commercial blocks and along the Peddlers Branch draw to the east.",
        K: "The railroad crossing, which canalizes everything moving north. The masonry buildings just north of the tracks, which dominate the crossing.",
        Ob: "The railroad itself (grade and tracks), curbs, medians, parked vehicles and buildings.",
        C: "Masonry buildings give the defender cover and concealment. The parking lots and the boulevard give the attacker none."
      },
      threat: [
        "A likely spot for the enemy's main defense: positions on the south edge of downtown behind the railroad, with MGs in masonry buildings and AT teams covering the crossing.",
        "The enemy wants the company in the open on S Main, where short-range fire from buildings works best.",
        "Mortars can be registered on the parking lots and the crossing."
      ],
      offense: [
        "Treat the railroad as a deliberate fight, not a movement: isolate, suppress, obscure, secure, reduce.",
        "Use the RWS and Javelin from standoff to suppress buildings north of the tracks. Do not drive vehicles into the open boulevard.",
        "Move dismounts through the E Central Ave block or along the Peddlers Branch draw to gain a foothold, out of the boulevard's fields of fire.",
        "Plan smoke to cross the open lots. Plan CASEVAC from this point."
      ],
      questions: [
        "Where would you place enemy MGs to cover this boulevard? Go stand there.",
        "What is the best covered route for dismounts to reach the railroad?",
        "Is the railroad a phase line, an obstacle, or both?"
      ]
    },
    {
      id: 5, name: "Hoke County Courthouse", role: "On foot · OBJ RAEFORD · finish",
      lat: 34.98116, lng: -79.22367,
      views: [
        { label: "Courthouse", hdg: 90, what: "The Hoke County Courthouse on Main St at E Edinborough Ave. A neoclassical masonry building of two to three stories with a lawn, a bus shelter and parking on the street. The highest point on the route, at about 79–80 m." },
        { label: "North on Main St", hdg: 0, what: "N Main St continues north toward Prospect Ave and the southern edge of Silver City, our northern limit. Two-story brick commercial buildings, parking lots, and a new three-to-four-story building near Prospect Ave (under construction in the imagery), which will be the tallest structure downtown." },
        { label: "South on Main St", hdg: 180, what: "Back down Main St toward the railroad: storefronts, parking and the wide street you just walked up." },
        { label: "West, toward Fayetteville Rd", hdg: 270, what: "E/W Edinborough Ave and the blocks west toward Fayetteville Rd (US-401). The ground rises gently to about 82 m at the western boundary, a little higher than where you stand." }
      ],
      oakoc: {
        O: "The best observation in town is from the upper floors and roofs of the courthouse block and the new multi-story building to the north. They overlook Main St, the railroad crossing and the southern approaches. To the west, the slightly higher ground along Fayetteville Rd can look back into the objective.",
        A: "Main St runs north–south. Edinborough, Elwood and Central Ave run east–west. Prospect Ave just north is where NC-211 turns west toward Fayetteville Rd.",
        K: "The courthouse block: the highest ground on the axis, the center of the road net, and decisive for this scenario. The Fayetteville Rd high ground to the west matters too, because it overlooks the objective.",
        Ob: "Buildings, walls and fences, curbs, street furniture, parked vehicles.",
        C: "Masonry gives good cover. Being inside buildings conceals both sides."
      },
      threat: [
        "The enemy's depth position and likely command post. Expect it to defend from masonry buildings, with interlocking fire down the cross streets.",
        "Expect a counterattack once the company is committed in the objective: from the north along Main St, or from the west along Prospect Ave and Fayetteville Rd.",
        "Civilians and public buildings complicate fires and ROE. The enemy may use this deliberately."
      ],
      offense: [
        "Isolate the block first, with positions north toward Prospect Ave and west toward Fayetteville Rd, to cut off reinforcement and withdrawal.",
        "Clear building by building with dismounts, with vehicles in overwatch from covered positions. The RWS supports from the cross streets.",
        "Consolidate and reorganize here. Orient on the likely counterattack routes north and west, and do not push past the southern edge of Silver City.",
        "Account for civilians, protected sites and limits on fires."
      ],
      questions: [
        "What makes this the decisive terrain? Is it decisive for the enemy too?",
        "Where would a counterattack come from, and where do you orient the company to meet it?",
        "Which buildings would you occupy to consolidate, and why?",
        "Looking back over the whole walk: where was the enemy's best ground, and where was yours?"
      ]
    }
  ]
};
