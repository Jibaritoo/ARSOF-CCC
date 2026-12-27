/*
  Bentonville TEWT — scenario, stands, warfighting functions and battle graphics
  ------------------------------------------------------------
  Edit this file to change the walk.
  - lat/lng: decimal degrees (WGS84). The app shows MGRS automatically (17S QV).
  - union[] / confederate[]: look directions for each lens. A view with `obs`
    moves the observer (and the LOS tool) to that point. `eye` is observer height in meters.
    `sv` (road point) and `svHdg` add a Google Street View link to a view.
  - wff: talking points by warfighting function (c2, mm, intel, fires, sust, prot).
  - photos: Wikimedia Commons file names (shown through Special:FilePath).
  - markers: historical-marker pages (HMDB) with on-site photos and full text.
  Stand coordinates come from the Bentonville Battlefield driving-tour markers.
  Unit positions in `phases` are approximate, after the NC Historic Sites
  driving-tour maps. Confirm on the ground.
*/
window.TW = {
  title: "Bentonville TEWT",
  center: [35.325, -78.300],
  bounds: [[35.296, -78.332], [35.356, -78.272]],
  ref: { name: "Mill Creek bridge", ll: [35.35055, -78.30348] },

  scenario: {
    situation: "March 1865. Sherman's army group (about 60,000) is marching from Fayetteville toward Goldsboro in two wings on separate roads: Slocum's Left Wing (XIV and XX Corps) on the Goldsborough Road, Howard's Right Wing (XV and XVII Corps) to the south and east. Goldsboro is where the railroads from the coast meet and where Schofield's army waits with supplies.",
    union: "Left Wing (Slocum): XIV Corps (Davis) leads east on the Goldsborough Road with Carlin's and Morgan's divisions; XX Corps (Williams) follows. Right Wing (Howard): XV Corps (Logan) and XVII Corps (Blair), a day's march away. Sherman travels with the Right Wing on 19 March.",
    confederate: "Gen. Joseph E. Johnston, about 21,000 engaged, assembled from four commands that had rarely fought together: Hoke's division (Army of Northern Virginia, with the NC Junior Reserves) under Bragg; Stewart's remnant Army of Tennessee; Hardee's corps from the Carolina garrisons (McLaws, Taliaferro); and Hampton's cavalry.",
    concept: "Hardee's delay at Averasboro (16 March) widened the gap between Sherman's wings. Johnston concentrates near Bentonville to strike the Left Wing alone and defeat it before the Right Wing can help. Hampton chooses the ground: a hook-shaped line north and east of the Cole plantation.",
    note: "Positions on the map are approximate and simplified for discussion. Use them to orient, then confirm on the ground with the battlefield's own tour maps.",
    maps: [
      { file: "Battle of Bentonville map.png", cap: "Battle of Bentonville, 19 March 1865. U.S. War Department atlas, 1895 (public domain)." },
      { file: "Battle of Bentonville, March 19, 1865. LOC 99447460-1.jpg", cap: "Manuscript map of the first day. Library of Congress (public domain)." }
    ]
  },

  timeline: [
    ["16 MAR", "Hardee delays the Left Wing at Averasboro."],
    ["18 MAR", "Johnston concentrates around Bentonville; Hampton selects the ground. Sherman camps with the Left Wing two miles west, then rides to join the Right Wing."],
    ["19 MAR · morning", "Carlin's division makes contact at the Cole plantation and runs into Hoke's entrenched line. Morgan's division builds log breastworks south of the road."],
    ["19 MAR · about 1445", "The Confederate right wing attacks, routs Carlin and drives into the Union rear. Morgan holds, fighting front and rear."],
    ["19 MAR · late afternoon to dark", "XX Corps and massed Union guns at the Morris farm stop the last Confederate assaults. Harper House fills with wounded."],
    ["20 MAR", "Howard's Right Wing arrives from the east after a running fight at Flowers' crossroads. Johnston bends his line into a bridgehead covering Mill Creek and stays to evacuate his wounded."],
    ["21 MAR · afternoon", "Mower's division breaks through on the Confederate left and gets within about 200 yards of Johnston's headquarters. Hardee counterattacks; Sherman recalls Mower."],
    ["21–22 MAR · night", "Johnston withdraws across Mill Creek bridge toward Smithfield and burns the bridge."],
    ["23 MAR", "Sherman reaches Goldsboro and joins Schofield."],
    ["26 APR", "Johnston surrenders to Sherman at Bennett Place, Durham."]
  ],

  wff: [
    { id: "c2", code: "C2", name: "Command and Control", lead: [1, 3, 5],
      def: "The tasks and systems that let a commander direct forces and synchronize combat power toward the mission.",
      pts: [
        "Johnston fought with a patchwork: Stewart's Army of Tennessee, Hardee's corps, Bragg's troops under Hoke, and Hampton's cavalry. Four senior commanders, little time together, no common staff routines.",
        "Bragg called for help early on 19 March and Johnston sent McLaws' division to him. The main attack slipped to about 1445.",
        "Slocum's first estimate was cavalry. Once Carlin hit entrenched infantry he went to the defense and sent couriers to Sherman for the Right Wing.",
        "On 21 March Sherman recalled Mower instead of reinforcing him. He later wrote that he should have followed up. His priority was the Goldsboro link-up."
      ],
      qs: ["What did Johnston's command arrangement cost him in tempo on 19 March?", "Was Slocum right to defend rather than push through?", "Should Sherman have reinforced Mower? Tie your answer to his operational objective."],
      sof: ["Commanding a coalition of partner forces in UW or FID: command relationships, liaison and common SOPs decide tempo.", "Mission command: where intent would have let subordinates act without waiting for orders."] },
    { id: "mm", code: "M2", name: "Movement and Maneuver", lead: [1, 3, 4],
      def: "The tasks and systems that move and employ forces to gain a position of relative advantage over the enemy.",
      pts: [
        "Sherman marched in two wings on separate roads through mud and swamp. Averasboro widened the gap between them.",
        "Johnston's concept: concentrate about 21,000 against the roughly 30,000 of the Left Wing and defeat it before the Right Wing could help.",
        "The hook: Hoke fixed the column frontally on the road while the Army of Tennessee waited in the pines on its flank.",
        "The Union recovered by falling back to the Morris farm, where XX Corps arrived and the assaults spent themselves.",
        "On 21 March Mower moved through swamp around the Confederate left and nearly reached Mill Creek bridge."
      ],
      qs: ["Where is the decisive point on this ground?", "Was the Confederate attack too late, or too broad?", "What does Mower's move show about a force with one bridge at its back?"],
      sof: ["Relative superiority for a smaller force comes from surprise, terrain and timing, and decays fast once lost.", "Infiltration through terrain the enemy considers impassable."] },
    { id: "intel", code: "INT", name: "Intelligence", lead: [1, 2, 4],
      def: "The tasks and systems that build understanding of the enemy, terrain, weather and civil considerations.",
      pts: [
        "Hampton's cavalry scouted the Union march, reported the wings separated, and chose the ground at the Cole plantation.",
        "Confederate march times were underestimated. Hardee's corps reached its position late, which delayed the attack.",
        "Sherman expected Johnston would not stand and fight. Slocum's early reports read as cavalry until prisoners and entrenchments told a different story.",
        "Weather was intelligence too: flooding on Mill Creek upstream stopped Wheeler's cavalry from striking the Union rear on 19 March."
      ],
      qs: ["What indicators should have told Slocum he faced Johnston's whole army?", "How did Johnston's early information advantage erode during the day?", "What collection would you task on 18 March, on either side?"],
      sof: ["Special reconnaissance and terrain analysis: Hampton is the SR element shaping the commander's plan.", "Confirmation bias at the commander's level, and the value of information from the local population."] },
    { id: "fires", code: "FIRES", name: "Fires", lead: [3, 1, 5],
      def: "The tasks and systems that create and converge effects against the enemy across all domains.",
      pts: [
        "Massed Union guns at the Morris farm (more than 20, in several batteries on both sides of the road) broke repeated Confederate assaults with canister and case shot at close range.",
        "Confederate artillery was limited and the pine woods restricted it further. The attack relied on infantry shock.",
        "Woods limited observation, so most fire was direct. Open fields were the killing ground.",
        "On 20 March Confederate guns burned the Cole farmhouse to stop Union sharpshooters using it.",
        "In the swamp on 21 March, Mower's division outran its artillery support."
      ],
      qs: ["How did terrain shape where fires could be effective?", "Where would you site guns at the Morris farm, and why?", "How do you keep an enemy fixed with fires while you maneuver?"],
      sof: ["Joint fires for a small element in contact: JTAC and JFO placement, observation and terrain masking.", "Fires as protection for a unit reconstituting under pressure."] },
    { id: "sust", code: "SUST", name: "Sustainment", lead: [2, 4, 5],
      def: "The support that maintains freedom of action, extends operational reach and prolongs endurance.",
      pts: [
        "Sherman's army lived largely off the land through foraging, with wagon and pontoon trains on each wing. Pioneers corduroyed roads; mud set the pace.",
        "The operational objective was a sustainment objective: Goldsboro, where rail lines from the coast and Schofield's forces waited.",
        "The Harper House became the XIV Corps field hospital. About 500 Union wounded were treated there, and 45 Confederate wounded after the battle.",
        "Johnston was thin on transport and ammunition and could not sustain a long fight. He stayed on 20 March partly to move his wounded out over Mill Creek bridge, his only line of communication."
      ],
      qs: ["How did the need to reach Goldsboro shape Sherman's choices on 20 and 21 March?", "What force protection risks did foraging create?", "Trace a casualty from the Cole field to the Harper House. Where does the chain break?"],
      sof: ["Austere sustainment in UW: the auxiliary, local procurement and the population's tolerance.", "Casualty evacuation planning and prolonged field care when evacuation is far away."] },
    { id: "prot", code: "PROT", name: "Protection", lead: [3, 4, 5],
      def: "The tasks and systems that preserve the force so the commander can apply maximum combat power.",
      pts: [
        "Both armies entrenched fast. Morgan's division built log breastworks hours before the attack, and they held when attacked from front and rear.",
        "Carlin advanced with limited security on his wooded left, the side the Confederates attacked.",
        "The Michigan Engineers dug works near the Harper House on 19 March to protect the hospital and trains.",
        "Johnston's bridgehead on 20 March oriented everything on protecting Mill Creek bridge, his escape route.",
        "Hardee's scratch counterattack on 21 March saved the bridge. His 16-year-old son Willie was mortally wounded in the charge."
      ],
      qs: ["What protection measures would have prevented Carlin's rout?", "How did Johnston protect his withdrawal, and at what cost?", "Priority of work: what should a unit in contact do first?"],
      sof: ["Security of the withdrawal route for any small element operating forward.", "Survivability positions and early warning for a team on unfamiliar ground."] }
  ],

  brief: [
    ["Orient", "North, the key terrain, and where we stand on the map. Point to it on the ground."],
    ["Facts", "What happened here, in two minutes or less. Units, times, results."],
    ["Analyze through your function", "What your function did well or badly for each side, and why."],
    ["Decision point", "Put the group in the commander's seat with the stand's decision. Take two answers, then reveal what happened."],
    ["Today", "Connect it to an ARSOF problem: a UW campaign, a partner force, a team in contact."]
  ],

  // Battle phases: unit symbols, lines and arrows. side "u" = Union (blue), "c" = Confederate (red).
  phases: [
    { id: 1, tag: "19 MAR · AM", name: "Contact",
      cap: "Morning, 19 March. Carlin's division of XIV Corps probes east along the Goldsborough Road into Hoke's entrenched line at the Cole plantation. Morgan builds breastworks south of the road. The Army of Tennessee waits in the pines north of the road; Hardee is still marching in.",
      units: [
        { s: "u", e: "XX", n: "Carlin 1/XIV", ll: [35.3131, -78.3045] },
        { s: "u", e: "XX", n: "Morgan 2/XIV", ll: [35.3108, -78.3020] },
        { s: "u", e: "XXX", n: "XX Corps (march column)", ll: [35.3040, -78.3185] },
        { s: "c", e: "XX", n: "Hoke", ll: [35.3150, -78.2968] },
        { s: "c", e: "XXX", n: "Army of Tennessee (Stewart)", ll: [35.3205, -78.3065] },
        { s: "c", e: "XXX", n: "Hardee (en route)", ll: [35.3290, -78.2990] }
      ],
      lines: [
        { s: "c", pts: [[35.3118, -78.2988], [35.3148, -78.2996], [35.3172, -78.2984], [35.3190, -78.2995]] },
        { s: "c", pts: [[35.3190, -78.2995], [35.3203, -78.3040], [35.3190, -78.3100], [35.3165, -78.3140]] },
        { s: "u", pts: [[35.3120, -78.3005], [35.3098, -78.3030]], dash: 1 }
      ],
      arrows: [
        { s: "u", pts: [[35.3040, -78.3180], [35.3084, -78.3094], [35.3135, -78.3030]] },
        { s: "c", pts: [[35.3400, -78.2960], [35.3330, -78.2985], [35.3240, -78.3000]], dash: 1 }
      ],
      labels: [{ s: "c", t: "HOOK", ll: [35.3218, -78.3080] }] },
    { id: 2, tag: "19 MAR · 1445", name: "Assault",
      cap: "About 1445 to dark, 19 March. The Confederate right wing sweeps south across the road, routs Carlin and drives into the Union rear. Morgan holds his breastworks facing both ways. XX Corps forms at the Morris farm, and massed guns stop the last assaults.",
      units: [
        { s: "u", e: "XXX", n: "XX Corps (Williams)", ll: [35.3065, -78.3150] },
        { s: "u", e: "XX", n: "Morgan", ll: [35.3110, -78.3015] },
        { s: "u", e: "XX", n: "Carlin (routed)", ll: [35.3060, -78.3105] },
        { s: "c", e: "XXX", n: "Army of Tennessee", ll: [35.3140, -78.3080] },
        { s: "c", e: "XXX", n: "Hardee", ll: [35.3172, -78.3045] },
        { s: "c", e: "XX", n: "Hoke", ll: [35.3150, -78.2968] }
      ],
      lines: [
        { s: "u", pts: [[35.3110, -78.3165], [35.3082, -78.3138], [35.3048, -78.3108]] },
        { s: "u", pts: [[35.3122, -78.3002], [35.3100, -78.3028]] }
      ],
      arrows: [
        { s: "c", pts: [[35.3200, -78.3090], [35.3150, -78.3115], [35.3105, -78.3135]] },
        { s: "c", pts: [[35.3195, -78.3040], [35.3135, -78.3075], [35.3090, -78.3115]] },
        { s: "c", pts: [[35.3170, -78.3010], [35.3125, -78.3040], [35.3105, -78.3040]] },
        { s: "c", pts: [[35.3140, -78.2985], [35.3118, -78.2995]] },
        { s: "u", pts: [[35.3125, -78.3050], [35.3075, -78.3125]], dash: 1 }
      ],
      icons: [
        { k: "guns", ll: [35.3083, -78.3133], n: "Union guns" },
        { k: "hosp", ll: [35.3024, -78.3215], n: "XIV Corps hospital" }
      ],
      labels: [
        { s: "u", t: "BREASTWORKS", ll: [35.3096, -78.3000] },
        { s: "c", t: "HIGH TIDE", ll: [35.3092, -78.3080] }
      ] },
    { id: 3, tag: "20 MAR", name: "Right Wing arrives",
      cap: "20 March. Howard's Right Wing arrives from the east after a running fight with Confederate cavalry at Flowers' crossroads. Johnston pulls Hoke back about 500 yards north of the road and bends his line into a bridgehead covering Bentonville and Mill Creek bridge.",
      units: [
        { s: "u", e: "XXX", n: "XX Corps", ll: [35.3075, -78.3160] },
        { s: "u", e: "XXX", n: "XIV Corps", ll: [35.3110, -78.3105] },
        { s: "u", e: "XXX", n: "XV Corps (Logan)", ll: [35.3195, -78.2850] },
        { s: "u", e: "XXX", n: "XVII Corps (Blair)", ll: [35.3330, -78.2820] },
        { s: "c", e: "XX", n: "Hoke", ll: [35.3240, -78.2935] },
        { s: "c", e: "XXX", n: "Army of Tennessee", ll: [35.3190, -78.3070] },
        { s: "c", e: "XXX", n: "Hardee", ll: [35.3345, -78.2930] }
      ],
      lines: [
        { s: "c", pts: [[35.3145, -78.3130], [35.3190, -78.3040], [35.3212, -78.2965], [35.3290, -78.2915], [35.3380, -78.2885], [35.3440, -78.2880]] },
        { s: "u", pts: [[35.3178, -78.2870], [35.3260, -78.2860], [35.3380, -78.2845]] },
        { s: "u", pts: [[35.3120, -78.3165], [35.3060, -78.3115]] }
      ],
      arrows: [
        { s: "u", pts: [[35.3230, -78.2620], [35.3200, -78.2740], [35.3185, -78.2845]] },
        { s: "u", pts: [[35.3060, -78.2700], [35.3150, -78.2790], [35.3220, -78.2850]], dash: 1 }
      ],
      icons: [
        { k: "hq", ll: [35.3175, -78.2810], n: "Sherman HQ" },
        { k: "hq", ll: [35.3459, -78.2972], n: "Johnston HQ", s: "c" }
      ],
      labels: [{ s: "c", t: "BRIDGEHEAD", ll: [35.3290, -78.2960] }, { s: "u", t: "FLOWERS' X-RDS ►", ll: [35.3225, -78.2700] }] },
    { id: 4, tag: "21 MAR", name: "Mower and withdrawal",
      cap: "21 March. Mower's division of XVII Corps breaks through on the Confederate left and gets within about 200 yards of Johnston's headquarters. Hardee counterattacks with the 8th Texas Cavalry and whatever he can gather; Sherman recalls Mower. That night Johnston crosses Mill Creek bridge toward Smithfield and burns it.",
      units: [
        { s: "u", e: "XX", n: "Mower 1/XVII", ll: [35.3455, -78.2900] },
        { s: "u", e: "XXX", n: "XVII Corps", ll: [35.3330, -78.2820] },
        { s: "u", e: "XXX", n: "XV Corps", ll: [35.3200, -78.2850] },
        { s: "c", e: "XXX", n: "Hardee", ll: [35.3420, -78.3025] },
        { s: "c", e: "XX", n: "Hoke", ll: [35.3240, -78.2935] }
      ],
      lines: [
        { s: "c", pts: [[35.3145, -78.3130], [35.3190, -78.3040], [35.3212, -78.2965], [35.3290, -78.2915], [35.3380, -78.2885], [35.3430, -78.2890]] },
        { s: "u", pts: [[35.3178, -78.2870], [35.3260, -78.2860], [35.3380, -78.2845]] }
      ],
      arrows: [
        { s: "u", pts: [[35.3420, -78.2830], [35.3455, -78.2880], [35.3470, -78.2930]] },
        { s: "c", pts: [[35.3415, -78.3010], [35.3445, -78.2975], [35.3462, -78.2945]] },
        { s: "c", pts: [[35.3500, -78.3020], [35.3488, -78.2985], [35.3472, -78.2955]] },
        { s: "u", pts: [[35.3450, -78.2905], [35.3425, -78.2850]], dash: 1 },
        { s: "c", pts: [[35.3400, -78.2990], [35.3480, -78.3020], [35.3506, -78.3035], [35.3590, -78.3075]], dash: 1 }
      ],
      icons: [{ k: "hq", ll: [35.3459, -78.2972], n: "Johnston HQ", s: "c" }],
      labels: [{ s: "c", t: "COUNTERATTACK", ll: [35.3418, -78.2985] }, { s: "c", t: "NIGHT WITHDRAWAL ▲", ll: [35.3555, -78.3110] }] }
  ],

  // Static map labels
  places: [
    { t: "GOLDSBOROUGH ROAD (today Harper House Rd)", ll: [35.3058, -78.3168], cls: "road" },
    { t: "◄ TO AVERASBORO", ll: [35.3005, -78.3285], cls: "road" },
    { t: "TO COX'S BRIDGE · GOLDSBORO ►", ll: [35.3225, -78.2770], cls: "road" },
    { t: "▲ TO SMITHFIELD", ll: [35.3555, -78.3060], cls: "road" },
    { t: "Mill Creek", ll: [35.3530, -78.3140], cls: "water" },
    { t: "BENTONVILLE", ll: [35.3480, -78.2925], cls: "town" },
    { t: "Cole plantation", ll: [35.3170, -78.3040], cls: "farm" },
    { t: "Morris farm", ll: [35.3070, -78.3080], cls: "farm" },
    { t: "Harper farm", ll: [35.3010, -78.3235], cls: "farm" }
  ],

  stops: [
    {
      id: 1, name: "Cole Plantation", role: "19 Mar · contact and the hook", phase: 1,
      lat: 35.31492, lng: -78.30018,
      union: [
        { label: "East, up the Goldsborough Road", hdg: 55, what: "You are standing where Carlin's division ran into Hoke. The road runs northeast toward Bass Rd, where Hoke's division and the NC Junior Reserves blocked it from entrenchments in the wood line. The Cole house stood in this field until Confederate guns burned it on 20 March." },
        { label: "North, across the Cole field", hdg: 330, what: "The open field north of the road. Carlin's brigades attacked across it in the morning. The Army of Tennessee waited in the pines along the far wood line, on the Union left flank. Look for how little the wood line lets you see." },
        { label: "Southwest, the Union approach", hdg: 230, what: "The Left Wing came up this road from the Harper farm. This is the view a brigade commander had of his own rear: one road, a column of wagons, and woods on both sides." }
      ],
      confederate: [
        { label: "Hoke's line, looking down the road", obs: [35.31476, -78.29958], eye: 1.8, hdg: 240, what: "Hoke's division across the Goldsborough Road, looking west into the Cole field. The Union column had to come straight at these works on the only road." },
        { label: "Army of Tennessee, in the pines", obs: [35.3195, -78.3050], eye: 1.8, hdg: 165, what: "A Confederate position in the woods north of the field, looking south at the open ground and the road. This is the flank Carlin left lightly covered." }
      ],
      wff: {
        c2: ["Slocum's first read was cavalry. Brief how that estimate drove Carlin's hasty attacks.", "Four senior Confederate commanders and no one clearly running the main effort. Ask the group who was in charge of the attack."],
        mm: ["Walk the geometry of the hook from this spot: Hoke fixes the front, the Army of Tennessee waits on the flank.", "Hardee's corps was still marching in. Without it the trap was not set."],
        intel: ["Union foragers bumped Confederate cavalry early. Which reports should have changed the picture?", "Hampton chose this ground. Cavalry as the commander's eyes."],
        fires: ["Woods limited fields of fire to the road and the farm fields. Where would observers stand?", "Atkins' Confederate guns and the Junior Reserves pinned Hobart's brigade near the Cole house."],
        sust: ["The Left Wing was strung out on one muddy road with its trains behind. What does that do to reinforcement?"],
        prot: ["Carlin's wooded left flank was lightly covered. That is where the blow came."]
      },
      unionNotes: ["Slocum expected cavalry and attacked to clear the road.", "Carlin's brigades hit entrenched infantry; Morgan's division, south of the road, started digging.", "Couriers rode to find Sherman with the Right Wing."],
      csaNotes: ["Hoke's division fixes the Union column on the road from prepared works.", "The Army of Tennessee waits north of the field to strike the column's left flank.", "Hardee's late arrival delays the attack until about 1445."],
      dp: "You are Slocum at noon. Lead elements report entrenched infantry and prisoners say Johnston's whole army is here. Attack, defend, or fall back? What do you send Sherman?",
      questions: ["What size unit can fight across this field abreast?", "Where would you have put Carlin's security on the left?", "What does the enemy see of the Union column from the wood line?"],
      photos: [{ file: "BENTONVILLE BATTLEGROUND STATE HISTORIC SITE.jpg", cap: "Preserved earthworks on the battlefield (1971)" }, { file: "Battle of Bentonville, left of action LCCN2004661157.jpg", cap: "Period drawing, left of the action (Library of Congress)" }, { file: "Battle of Bentonville map.png", cap: "War Department atlas map, 1895. Shows 19 March positions." }, { file: "Henry Warner Slocum.jpg", cap: "Maj. Gen. Henry Slocum, Union Left Wing" }, { file: "Braxton Bragg.jpg", cap: "Gen. Braxton Bragg, Confederate command including Hoke" }, { url: "https://tile.loc.gov/storage-services/service/pnp/cwpb/07500/07540r.jpg", page: "https://www.loc.gov/pictures/item/2018670389/", cap: "Lt. Gen. Wade Hampton, who chose this ground" }],
      markers: [["Fighting at the Cole Plantation", "https://www.hmdb.org/m.asp?m=222904"], ["Confederate Line Crossing the Goldsboro Road", "https://www.hmdb.org/m.asp?m=222908"], ["NC Junior Reserve Line", "https://www.hmdb.org/m.asp?m=222920"]]
    },
    {
      id: 2, name: "Harper House", role: "19–21 Mar · XIV Corps field hospital", phase: 2,
      lat: 35.3022, lng: -78.3222,
      union: [
        { label: "The Harper House and yard", hdg: 30, sv: [35.30208, -78.32262], svHdg: 70, what: "John Harper's two-story farmhouse, built about 1855, behind the Union line on the Goldsborough Road. The XIV Corps used it as its field hospital for three days. Picture wounded arriving from the east, surgeons in the house, and amputations in the yard." },
        { label: "Northeast, toward the fighting", hdg: 50, what: "The road east toward the Morris farm and the Cole plantation, about 1 and 2 km away. Couriers, ambulances and stragglers came back along it. The Michigan Engineers' works are a short walk north." },
        { label: "Southwest, the Union rear", hdg: 230, what: "The road back toward Averasboro: the trains, the XX Corps column, and the way out if the line broke." }
      ],
      confederate: [
        { label: "Confederate high tide, looking at the Union rear", obs: [35.3088, -78.3089], eye: 1.8, hdg: 225, what: "The farthest Confederate advance on 19 March, about 1.3 km northeast of the house, looking back toward the Union rear. Check the LOS: they could not see the hospital or the trains through the woods." }
      ],
      wff: {
        sust: ["Brief the casualty chain: aid stations at the line, ambulances, this field hospital, then onward with the trains toward Goldsboro.", "About 500 Union wounded were treated here; 45 Confederate wounded were treated after the battle. Discuss medical load and triage."],
        c2: ["The Left Wing's rear area. Couriers rode to Sherman for help. Compare a mounted courier's time-distance with today's reporting."],
        prot: ["What protects a hospital sited this close to the fight, and what happens if the line falls back past it?", "The Michigan Engineers dug works north of the house on 19 March."],
        intel: ["Wounded prisoners were an intelligence source. What would you ask them?"],
        mm: ["If the Morris farm line broke, where was the next position?"],
        fires: ["Union batteries covered the eastern approaches forward of the house. Fires protecting a rear area."]
      },
      unionNotes: ["The house becomes the XIV Corps hospital and a headquarters.", "Engineers dig works to protect the hospital, trains and the road.", "The XX Corps column passes here on its way to the Morris farm."],
      csaNotes: ["The Confederate assault on 19 March was aimed at the Union rear along this road.", "Twenty Confederates who died in the house are buried beside the Harper family cemetery."],
      dp: "You are the XIV Corps surgeon. Wounded arrive faster than you can treat them and the line may fall back past you. Stay or displace?",
      questions: ["Where would you put the next aid station forward?", "How far is this from the Cole field by road, and how long would a wagon take?", "What does a hospital this close to the line do to the commander's options?"],
      photos: [
        { file: "Harper House at Bentonville Battlefield.jpg", cap: "Harper House" },
        { file: "The Harper House at the Bentonville Battlefield.jpg", cap: "Harper House" },
        { file: "Harper House (21600308670).jpg", cap: "Harper House" },
        { file: "Unknown Confederate Soldier (21629169849).jpg", cap: "Confederate cemetery near the house" }
      ],
      markers: [["Harper House (Civil War Trails)", "https://www.hmdb.org/m.asp?m=222866"], ["Confederate Cemetery", "https://www.hmdb.org/m.asp?m=34407"], ["Confederate Hospital", "https://www.hmdb.org/m.asp?m=218735"]]
    },
    {
      id: 3, name: "Morris Farm", role: "19 Mar · Confederate high tide", phase: 2,
      lat: 35.3084, lng: -78.3094,
      union: [
        { label: "Union gun line, looking at the attack", obs: [35.3080, -78.3135], eye: 1.8, hdg: 55, what: "About 400 yards west of the tour stop, Union batteries stood on both sides of a ravine north of the road, with more guns south of it. From here they fired canister and case shot into the Confederate assaults coming out of the woods to the northeast." },
        { label: "Northeast, the direction of the assaults", hdg: 50, what: "The Confederate attacks came from the woods northeast of you, toward the XX Corps on the Morris farm. Look at how much open ground an attacker had to cross once out of the trees." }
      ],
      confederate: [
        { label: "High tide, looking at the guns", obs: [35.3088, -78.3089], eye: 1.8, hdg: 245, what: "The farthest point of the Confederate advance on 19 March, looking west-southwest at the Union guns and the XX Corps line. This is what a regimental commander saw at the moment the attack stalled." }
      ],
      wff: {
        mm: ["The attack went in hours later than planned. What did those hours cost Johnston?", "Morgan's troops fought facing both ways, crossing their works to meet attacks from front and rear."],
        prot: ["Breastworks built hours earlier saved Morgan's division. Priority of work in the defense."],
        fires: ["Massed guns broke the assaults across open fields at close range. Point out the killing ground.", "Find the ravine north of the road and talk about siting guns behind it."],
        c2: ["Union commanders fed arriving XX Corps brigades into gaps. How do you integrate units arriving piecemeal?", "Johnston had sent McLaws to Bragg, weakening the main attack."],
        intel: ["Confederate commanders could not see the field through the pines. How did that shape their decisions to keep attacking?"],
        sust: ["Ammunition resupply to batteries firing canister into the evening."]
      },
      unionNotes: ["XX Corps arrives and forms on the Morris farm late in the afternoon.", "The guns cover the retreating XIV Corps troops and then stop the assaults.", "Morgan's division, cut off to the east, holds its breastworks."],
      csaNotes: ["Repeated assaults out of the woods across open ground.", "By dark the attack has spent itself; casualties are heavy and units are mixed.", "The tactical draw ends Johnston's chance to defeat the Left Wing alone."],
      dp: "You are Morgan. Confederates are now behind you. Hold the works, or break out west to the XX Corps?",
      questions: ["Where is the key terrain on the Morris farm?", "Why did the assaults keep going after the first ones failed?", "What would you do differently with the Confederate artillery?"],
      photos: [{ file: "Battle of Bentonville, engagement on the right LCCN2004661158.jpg", cap: "\"Engagement on the right,\" period sketch (Library of Congress)" }, { url: "https://files.nc.gov/historic-sites/styles/inline_large/public/images/2024-01/US%20Army%20at%20Bentonville%20March%2019PnG_0.png?VersionId=sgH1rV6minGo3oVpDhWe1efWM_YiZNO6&itok=ccrGiD0M", page: "https://historicsites.nc.gov/all-sites/bentonville-battlefield/history", cap: "Union defenses on the Morris farm, 19 March. William Waud, Harper's Weekly, 15 April 1865 (via NC Historic Sites)" }, { url: "https://tile.loc.gov/storage-services/service/pnp/cwpb/07200/07268r.jpg", page: "https://www.loc.gov/pictures/item/2018670118/", cap: "Brig. Gen. Alpheus Williams, XX Corps" }],
      markers: [["Union Artillery at the Morris Farm", "https://www.hmdb.org/m.asp?m=222911"], ["Confederate High Tide", "https://www.hmdb.org/m.asp?m=222903"], ["The Confederate Assault on the Morris Farm", "https://www.hmdb.org/m.asp?m=286230"]]
    },
    {
      id: 4, name: "Goldsborough Road", role: "20 Mar · the Right Wing arrives", phase: 3,
      lat: 35.31755, lng: -78.28682,
      union: [
        { label: "West-northwest, toward Hoke's new line", hdg: 290, what: "The tour stop where the Union wings met. The road disappears into the woods to the west-northwest. On 20 March Hoke pulled back about 500 yards north of the road and turned to face this way, toward Howard's Right Wing." },
        { label: "East, toward Flowers' farm", hdg: 90, what: "The direction the Right Wing came from. Confederate cavalry under Law fought a running battle along this road to buy time for Hoke to dig in, and made a stand at Flowers' crossroads." }
      ],
      confederate: [
        { label: "Hoke's line, facing east", obs: [35.3190, -78.2950], eye: 1.8, hdg: 95, what: "A Confederate position in Hoke's new line, looking east toward the arriving XV Corps." }
      ],
      wff: {
        mm: ["Sherman now had about 60,000 against about 21,000. Why didn't Johnston leave?", "The Right Wing's march: route, road condition and time to close."],
        c2: ["Sherman arrived and took direct control. His priority was the Goldsboro link-up, not destroying Johnston."],
        intel: ["What did Johnston need to know about Sherman's intent to stay another day?"],
        prot: ["The bridgehead's shape: everything orients on protecting Mill Creek bridge."],
        sust: ["Johnston stayed partly to move his wounded across the bridge. Sustainment shaping a tactical decision.", "Sherman set his headquarters about 400 yards behind XV Corps."],
        fires: ["Skirmish and artillery fire along the new front. Using fire to fix an enemy."]
      },
      unionNotes: ["Howard's Right Wing closes from the east; XV Corps deploys across the road, XVII Corps to its right.", "The two wings join and entrench; skirmishing all day."],
      csaNotes: ["Cavalry delays the Right Wing at Flowers' crossroads.", "Hoke pulls back north of the road and faces east; the line becomes a bridgehead around Bentonville."],
      dp: "You are Sherman on the evening of 20 March. Johnston is pinned against a creek with one bridge. Destroy him, or press on to Goldsboro?",
      questions: ["Where is Johnston's weak point now?", "What does the Right Wing's arrival change for each side's sustainment?", "If you were Johnston, would you have stayed?"],
      photos: [{ file: "Battle of Bentonville map.png", cap: "War Department atlas map, 1895. Shows 19 March positions." }, { file: "Battle of Bentonville, March 19, 1865. LOC 99447460-1.jpg", cap: "Manuscript map of 19 March (Library of Congress)" }, { file: "Oliver Otis Howard.jpg", cap: "Maj. Gen. Oliver Howard, Union Right Wing" }],
      markers: [["Sherman's Right Wing Arrives at Bentonville", "https://www.hmdb.org/m.asp?m=222927"]]
    },
    {
      id: 5, name: "Mower's Charge & Mill Creek Bridge", role: "21 Mar · the bridge and the withdrawal", phase: 4,
      lat: 35.34663, lng: -78.29387,
      union: [
        { label: "West-northwest, toward Mill Creek bridge", hdg: 297, what: "The village of Bentonville, a naval-stores market in 1865. Johnston's headquarters stood near here. Mill Creek bridge, his only line of retreat, is about 1 km west-northwest. Mower's division got within about 200 yards of the headquarters." },
        { label: "East, Mower's approach", hdg: 100, what: "Mower's division came out of the swamp to the east, through ground the defenders thought too wet to cross." }
      ],
      confederate: [
        { label: "Mill Creek bridge, looking toward the village", obs: [35.35055, -78.30348], eye: 1.8, hdg: 117, what: "The bridge site on today's Devils Racetrack Rd, looking back toward the village. Hardee gathered the 8th Texas Cavalry and other units here and counterattacked toward Mower." }
      ],
      wff: {
        c2: ["Sherman recalled Mower rather than reinforcing him, and later wrote that he should have followed up. Debate it."],
        mm: ["Mower's route ran through swamp the defenders thought impassable.", "A night withdrawal of a whole army across one bridge."],
        prot: ["Hardee's scratch counterattack protected the army's escape. His son Willie was mortally wounded in it."],
        intel: ["Did Union commanders know how close Mower was to the bridge?"],
        fires: ["Mower outran his artillery in the swamp."],
        sust: ["After the battle Sherman moved to Goldsboro to refit and join Schofield. Logistics set the end state."]
      },
      unionNotes: ["Mower turns a reconnaissance into a full attack on the Confederate left.", "Without support, he is recalled and entrenches on Scout Rd.", "Sherman does not renew the attack and marches for Goldsboro."],
      csaNotes: ["Hardee leads a counterattack with cavalry and whatever infantry he can gather.", "That night the army withdraws over Mill Creek toward Smithfield and burns the bridge."],
      dp: "You are Mower near the bridge with one division and no word from your corps commander. Push for the bridge or consolidate?",
      questions: ["What would have happened to Johnston's army if the bridge fell?", "How do you protect a single crossing site with no reserve?", "What does this stand teach about the cost of being right too early?"],
      photos: [{ url: "https://files.nc.gov/historic-sites/styles/inline_large/public/images/2024-01/Bentonville_0.jpg?VersionId=lst26xBt_eBadbWnuPLk2HjW.bnnxUyq&itok=XV1-oOC4", page: "https://historicsites.nc.gov/all-sites/bentonville-battlefield/history", cap: "Mower's attack on the Confederate left, 21 March. Frank Leslie's Illustrated Newspaper (via NC Historic Sites)" }, { file: "Battle of Bentonville map.png", cap: "War Department atlas map, 1895. Shows 19 March positions." }, { file: "Portrait of Maj. Gen. Joseph A. Mower, officer of the Federal Army LOC cwpb.06128.jpg", cap: "Maj. Gen. Joseph Mower" }, { file: "William J. Hardee.jpg", cap: "Lt. Gen. William Hardee, who led the counterattack" }, { file: "Joseph E Johnston.jpg", cap: "Gen. Joseph Johnston, Confederate commander" }],
      markers: [["Mower's Charge Reaches Johnston's Headquarters", "https://www.hmdb.org/m.asp?m=222957"], ["Hardee's Counterattack", "https://www.hmdb.org/m.asp?m=222953"], ["Village of Bentonville", "https://www.hmdb.org/m.asp?m=222958"], ["Mill Creek", "https://www.hmdb.org/m.asp?m=34668"]]
    }
  ]
};
