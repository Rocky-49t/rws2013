# Ririqia War Simulator 2013: implementation plan

A campaign FPS in TypeScript and Three.js, hosted on GitHub Pages. Two full campaigns, May to December 2013, one from each side of the same war.

**Where it stands:** All three rounds are built. Both campaigns are complete, with their interludes, the epilogue and ten side operations. Skirmish, the posters and letters and the monthly versions of the Ministry HUD are in as well. What follows is polish, from playtests: every mission of Round 2 has small things that could be better. How the last part was designed is in [section 20](#20-design-of-ririqian-chapters-3-to-5-side-operations-skirmish-and-posters).

**Contents:** [1 Decisions](#1-decisions-this-plan-follows) · [2 Vision](#2-vision) · [3 Canon](#3-canon) · [4 Cast](#4-cast) · [5 Coalition campaign](#5-coalition-campaign-somebody-elses-desert) · [6 Ririqian campaign](#6-ririqian-campaign-glorious) · [7 Maps](#7-maps) · [8 Gameplay](#8-gameplay) · [9 Arsenal](#9-arsenal) · [10 Graphics](#10-graphics) · [11 Audio](#11-audio) · [12 Interface](#12-interface-and-controls) · [13 Technology](#13-technology) · [14 Rounds](#14-implementation-rounds) · [15 Testing](#15-testing) · [16 Risks](#16-risks) · [17 Settled](#17-settled-since-the-first-version) · [18 For Round 3](#18-what-round-2-fixed-for-round-3) · [19 For chapters 3 to 5](#19-what-ririqian-chapters-1-and-2-fixed-for-the-rest) · [20 Chapters 3 to 5](#20-design-of-ririqian-chapters-3-to-5-side-operations-skirmish-and-posters)

---

## 1. Decisions this plan follows

| Topic | Decision |
|---|---|
| Rounds | Three: engine and 3 polished missions, then the Coalition campaign, then the Ririqian campaign and final polish |
| Length | About 2 hours of main missions per side, plus optional side operations |
| Mission style | Mix of linear set pieces, large open battlefields and short interludes |
| Extras | Mission replay with scores and challenges, skirmish with bots, cheat console |
| Tone | The war is played straight. The comedy comes from Rucky, his generals, propaganda and radio chatter |
| Gore | Blood hits and ragdolls, no dismemberment, with an off switch |
| Ririqian side | Starts as true believers in full propaganda framing, and decays into darkly funny, sympathetic soldiers |
| Real people | Cheney and Saddam Hussein appear by name as stylized characters in cutscenes |
| Nuclear strikes | A playable tactical strike at the front, and a short, somber Detroit scene |
| Tufflandia | Weapons only, plus one small advisor encounter in one mission. **No portal mission** |
| Rucky's fate | A complete mystery. **No escape scene.** Only vague hints of a secret science program. Epilogue in 2022 |
| Choices | The war's outcome is fixed. Choices change who survives, dialogue and small epilogues |
| Combat feel | Between Call of Duty and Battlefield, closer to Battlefield |
| Movement | Sprint, slide, vault, prone, lean, jump, crouch |
| HUD | Full, with the minimap always shown |
| Controls | Keyboard and mouse. No touch or gamepad |
| Weakest target | Intel N150 integrated graphics, 4 GB RAM, 1366 × 768, Edge or Chrome, at least 30 FPS |
| Download | About 250 MB in total, loaded per mission |

### What the prototype got wrong, and the fix

| You disliked | What changes |
|---|---|
| Graphics | Modelled and textured assets, real lighting, dust and color grading (section 10) |
| Gameplay loop | Side tasks now change the battle itself instead of filling a checklist (section 8.1) |
| Small maps | Battlefields of 2 to 6 km, several built on real terrain data (section 7) |
| Core mechanics | Rebuilt from zero: ballistics, health, AI, squad, vehicles |

You liked the *ideas* of the ship raid and the assassination. Both kinds of mission return with new stories, places and mechanics: a harbor sabotage with a boat chase (C6), and a mountain surveillance hunt with no sniper shot at the end (C10). Nothing reuses Echo-7, Dammam plaza, Radar R-12, Ar Ruwaidah, the logistics ship or the field marshal's assassination. The one nod to the old game is a coffee mug reading "Echo-7 Employee of the Month".

---

## 2. Vision

**The pitch:** one war, two versions of it. The Coalition campaign is a grounded military shooter. The Ririqian campaign begins as a victory parade that never stops, and the game itself lies to you until the lies run out.

**Three ideas carry the game:**

1. **The unreliable HUD.** On the Ririqian side, the interface is run by the Ministry of Victory. In May it counts one kill as a hundred and labels every place LIBERATED. As the war turns, it glitches, contradicts what you see, and finally shuts up and tells the truth.
2. **The same battle twice.** Riyadh, the Suez, the Raqhrad ring road and the palace are fought from both sides. Someone you meet in one campaign is someone you fight in the other.
3. **Scale.** You are one soldier inside a big battle. Tank columns, artillery and aircraft fight around you whether or not you're involved.

---

## 3. Canon

### Timeline used by the missions

| When (2013) | Event |
|---|---|
| Before May | Ririqia crushes the RLF, conquers Peggleland, and finishes six ICBMs |
| May | The invasion begins on three fronts. Northern Sadisdi Arbaria falls. The US enters the war at once |
| June | The US counteroffensive pushes the front almost back to the Ririqian border |
| Late June | Six ICBMs are launched and five are shot down. **Detroit is hit.** The US retaliates. Ririqia uses tactical warheads at the front |
| July | The front collapses and Riyadh falls. Fighting in the Hejaz, eastern Egyept and southeastern Turkey |
| August | Stalemate in the southern Arabian deserts |
| September | The Tufferverse portal opens in Libya. Tufflandian weapons arrive. Riyadh is liberated |
| October | Ririqia retreats everywhere. The Arabian Front, Warriors of Mesopotamia, Persian Fighters Front, Israeli Revolutionary Corps and Didystani-backed groups seize territory |
| November | Syria is liberated. The fight enters Ririqia |
| December | The battle of Raqhrad. The last pockets surrender on **December 21** |
| 2022 | Epilogue. The hunt continues. Much remains classified |

### Names and places

- **Raqhrad** sits exactly where Baghdad is, on the Tigris.
- **Didystan** covers Uzbekistan, Kyrgyzstan and Tajikistan. During 2013 it also conquers Turkmenistan and backs rebels in Afghanistan. Pakistan is split between warring factions.
- **Coo Tar** is Qatar. Also: Sadisdi Arbaria, Egyept, Rusesi, Chinen.
- Ririqian names lean heavily on R and Q.

### Rucky Rucky

In his 40s or 50s. Wears a military uniform, a robe or cloak, or a suit, and usually a crown with any of them. Vain, theatrical, generous when flattered and terrifying when informed. He believes in the 67,000 ICBMs because nobody dares tell him there were six.

**Rule for every scene:** nothing shows, states or implies where he goes. His last appearance on screen is before December 21. The strongest hint allowed is that **Department Q**, a secret science program, took a large share of the final budget and electricity.

### Tufflandians

Blocky in build, because their universe works that way. Roughly fifty years ahead of 2013, but they only hand over equipment twenty to thirty years ahead. Polite, nationalist, transactional, and evasive about anything they'd rather Earth didn't know.

### The Ririqian language

Your flag supplies both halves of it:

- **Spoken:** the Latin text on the flag (*"K'tharrg fleep glorgnak shizzleflop!"*) becomes the national oath, and the seed for a phrasebook of shouts, chants and radio calls.
- **Written:** the Arabic-script text decodes as *"National State of Ririqia"* typed on an Arabic keyboard layout. Every Ririqian sign will use that same rule. It reads as gibberish, stays consistent, and gives curious players a cipher to crack.

Playing as the Coalition, you hear Ririqian and only get translated subtitles when Faisal is nearby. Playing as Ririqia, everyone speaks English.

### Flags

Ririqia, Sadisdi Arbaria and the US use the flags you supplied, redrawn as sharp vector art. Turkey, Egyept, Israel and other real flags come from an open flag library (MIT license, already confirmed to be reachable). Tufflandia (plain gray), Didystan and Peggleland also follow the flags you supplied. Peggleland's unicorn is my own drawing, because the original resembled a character from a commercial game and this repository is public. I'll design the flags for the rebel groups.

---

## 4. Cast

All names are proposals and easy to change.

### Coalition

| Character | Role | Arc |
|---|---|---|
| **Cpl. Eli Marsh** | US 82nd Airborne infantry | The face of the campaign, first off the plane in May. **Dies on the Raqhrad ring road**, days before the surrender |
| **SSgt. June Kowalczyk** | M1A2 commander, tank name BAD DECISION | From Detroit. Learns about it over the radio in the middle of an offensive |
| **CPO "Wren" Halloran** | Special operations | Harbor sabotage, launcher hunting, and the search for Rucky and Department Q |
| **Sgt. Faisal al-Dosari** | Sadisdi National Guard | Defends his city, loses it, returns to it, and walks into Rucky's palace |

### Ririqia

| Character | Role | Arc |
|---|---|---|
| **Qirro Raqqim** | Conscript infantry | Promoted every time everyone above him is "permanently removed": Private, Sergeant, Lieutenant, Captain, Colonel, General, **Field Marshal** |
| **Maj. Zarqa Qirmiz** | Tank commander | Leads the great surplus tank fleet from ten thousand vehicles to one. **Dies holding the southern highway** |
| **Capt. Ruqan Qadar** | Supreme Guard commando | Close enough to Rucky to see the numbers don't add up |
| **Raqi Burqil** | Clerk, Ministry of Victory | Plays the interludes: turning disasters into triumphs, one form at a time |

### Supporting

- **Coalition squad:** Sgt. Odom (dry, tired), "Biscuit" Tran (machine gunner), Doc Villareal (medic). They persist between missions, and can be wounded or lost.
- **Tank crew:** Pruitt (gunner), Echols (driver), Tiny (loader).
- **Ririqian squad:** Old Burraq (veteran of Rycky's wars), Qiq (true believer), Rurri (sells everything).
- **Cutscenes:** Rucky Rucky, Field Marshal Saddam Hussein, President Dick Cheney, and a steadily changing table of generals. Voices are generic and don't imitate the real people. Saddam's fate is left unknown, in line with your "never found" officials.

---

## 5. Coalition campaign: *Somebody Else's Desert*

Times are targets for the main path. Optional tasks add more.

### Chapter 1: Wrong Airport (May)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| C1 | **Wrong Airport** | Marsh | Set piece | 9 |
| C2 | **Home Address** | Faisal | Open urban night | 8 |

- **C1.** Your transport lands at an air base north of Riyadh while the Ririqian spearhead is crossing the far end of the runway. Fight off the ramp, clear the terminal and hangars, then race a truck across the airfield to reopen the runway for the planes still circling. *Optional:* save the fuel farm, recover the anti-tank missiles, rescue the tower crew. Each one changes the final defense.
- **C2.** One night to get families out of a Riyadh district before it's cut off. Three households, in any order, and not enough time for a perfect run. Faisal's own home is on the map and is never marked. *Optional:* drive the APC, find a saboteur's radio.

### Chapter 2: Counteroffensive (June)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| C3 | **Tuwaiq** | Kowalczyk | Open tank battle, large | 12 |
| C4 | **The Longest Second** | Marsh | Set piece, tactical nuclear strike | 11 |
| CI | **Detroit, 4:12 p.m.** | Ray Kowalczyk | Interlude | 3 |

- **C3.** A company of Abrams against an armored division on the real Tuwaiq escarpment. Choose one of three passes. Scouting, killing air defenses and capturing a hill unlock A-10s, artillery and a flank route.
- **C4.** The offensive is winning, the border is in sight, and the radio starts breaking up. Kowalczyk hears about Detroit. Then the front itself is struck. You survive the flash, the wave and the storm, and lead whoever is left back through the dust. *Choice:* stay for a trapped crew, or get the column out.
- **CI.** A Detroit firefighter, June's brother. No weapons, no jokes, no score. Three quiet minutes.

### Chapter 3: The Long South (July–August)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| C5 | **Last Flight Out** | Faisal and Marsh | Fighting withdrawal, large | 11 |
| C6 | **Quiet Water** | Wren | Stealth, naval | 10 |
| C7 | **Scud Weather** | Wren | Open, helicopter | 11 |

- **C5.** The fall of Riyadh. The government fractures and units around you change sides. *Choice:* hold the bridge or evacuate the hospital. *Interlocks with R5.*
- **C6.** A night raid on the occupied harbor at Jeddah. Swim in, sabotage a minelaying fleet ship by ship, then escape as a boat gunner under the guns of a US destroyer.
- **C7.** Fly a Little Bird across the Empty Quarter hunting mobile launchers. Land, sneak or strike. Decoys are everywhere, and some of them are paid actors.

### Chapter 4: Thirty Years Ahead (September–October)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| C8 | **Return Address** | Marsh and Faisal | Urban assault, large | 11 |
| C9 | **The Crossing** | Kowalczyk | Combined arms | 10 |

- **C8.** Riyadh is liberated with equipment that shouldn't exist yet. This is the **one Tufflandian encounter**: three advisors guarding a crate they would rather not discuss. Faisal goes home, and what he finds depends on C2.
- **C9.** Bridge the Suez under fire with Egyeptian engineers, then break out into the Sinai to meet the Israeli Revolutionary Corps. *Same ground as R6.*

### Chapter 5: Inconsolable (November–December)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| C10 | **Department Q** | Wren | Open stealth | 11 |
| C11 | **The Ring Road** | Kowalczyk and Marsh | Combined arms, largest | 11 |
| C12 | **Nobody Home** | Faisal, then Wren | Finale | 12 |

- **C10.** A three-way war in the mountains of northwestern Iran. Follow a mysterious convoy without being seen: tap phones, plant trackers, and set the Persian Fighters Front and a Didystani company against each other. The convoy is empty except for receipts.
- **C11.** The assault on Raqhrad. Marsh dies here. *Interlocks with R11.*
- **C12.** Room by room through the palace. Faisal takes the surrender from an exhausted field marshal named Qirro. Below, Wren opens the last bunker door and finds a warm cup of tea, a humming machine nobody can identify, and no Rucky.

**Epilogue, 2022.** An investigator closes another false lead. Photographs on the wall reflect who survived your choices.

**Main path: 130 minutes.**

### Side operations (4–6 minutes each, optional)

1. **Coo Tar Air.** Escort a very wealthy evacuation that refuses to leave the falcons.
2. **Hog Season.** Mark targets for A-10s from a hilltop.
3. **Dead Letters.** Recover mail from a base lost in the strike.
4. **Return to Sender.** Field-test a Tufflandian drone with a bad manual.
5. **The Mint.** Stop a convoy that is evacuating forty tons of Rucky statues.

---

## 6. Ririqian campaign: *Glorious*

### Chapter 1: Victory by Tuesday (May)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| R1 | **The Parade** | Qirro (Private) | Set piece | 10 |
| R2 | **Ten Thousand Tanks** | Zarqa | Open tank battle, night | 11 |
| RI1 | **Form 1: Victory** | Raqi | Interlude | 2 |

- **R1.** Raqhrad, a parade in your honor, and nobody says stop. The parade drives straight across the border and into the war. Overwhelming force, soaring music, and a HUD that adores you.
- **R2.** Zarqa's columns roll through burning oil fields. You command more tanks than you could possibly need, and several have been sold.
- **RI1.** Write the report. Cross out bad words. Choose a number, and then a larger one.

### Chapter 2: Sixty-Seven Thousand (June–July)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| R3 | **Advancing Backwards** | Qirro (Sergeant) | Fighting retreat | 10 |
| R4 | **Inventory** | Ruqan | Escort and survival | 10 |
| R5 | **Pearl of the Desert** | Qirro (Lieutenant) and Zarqa | Urban assault, large | 12 |
| RI2 | **Form 67,000** | Raqi | Interlude | 2 |

- **R3.** The word "retreat" is banned. You are advancing in the direction of supplies, under A-10s, laying mines and saving stragglers. It ends with a flash on the horizon. *The other side of C4.*
- **R4.** The missiles have flown. Ruqan reaches the desert base to congratulate the crews, and finds six empty silos and a clerk weeping over the inventory. Then the American answer arrives, and the job becomes getting people out.
- **R5.** The storming of Riyadh, the high point of the empire. The first crack in Qirro's faith is a hospital. *Interlocks with C5.*

### Chapter 3: High Water (July–August)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| R6 | **The Wrong Side of the Canal** | Ruqan | Night assault, boats | 11 |
| R7 | **Goat Pass** | Qirro (Captain) | Mountain, helicopter | 11 |
| RI3 | **Form 12-B: Minor Inconvenience** | Raqi | Interlude | 2 |

- **R6.** Cross the Suez, take the far bank, and wait for a second wave that exists only on paper. Bring back whoever you can.
- **R7.** An incursion into southeastern Turkey, with a helicopter, a map drawn from memory, and a goat that knows the way.

### Chapter 4: Unknown Unknowns (September–October)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| R8 | **Night of the Lanterns** | Zarqa | Tank survival, suspense | 10 |
| R9 | **Everybody Else** | Qirro (Colonel) | Open, four factions, large | 12 |

- **R8.** First contact with Tufflandian weapons. Something is killing tanks through the dust, from too far away, without missing. Keep the engine off and move only when they aren't looking.
- **R9.** A crossroads town in northern Ririqia wanted by the Coalition, the Warriors of Mesopotamia, a Didystani company, and you. Play them against each other, bargain, or fight. *Choice:* hold the town or trade it for your trapped men.

### Chapter 5: The Cowardly Offensive (November–December)

| # | Mission | Lead | Type | Min |
|---|---|---|---|---|
| R10 | **One Tank** | Zarqa | Last stand | 10 |
| R11 | **Counteroffensive** | Qirro (General) | Siege, largest | 11 |
| R12 | **Field Marshal** | Qirro, with Ruqan | Finale | 12 |
| RI4 | **Form 1: Corrected** | Raqi | Interlude | 2 |

- **R10.** The southern highway through the marshes. Zarqa's last tank buys time for a column of refugees and deserters.
- **R11.** Rucky orders a counterattack with divisions that no longer exist. Your command wheel fills with them. They acknowledge every order, and never arrive. *Interlocks with C11.*
- **R12.** Everyone above Qirro is gone. He is handed a baton and told to win. The regime's last orders arrive from a bunker that has stopped answering. Ruqan, guarding the door, is as lost as everyone else. Qirro's final decision is how to end it, and he surrenders to a Sadisdi sergeant named Faisal.
- **RI4.** Raqi files one last report. It is true.

**Main path: 138 minutes.**

### Side operations (4–6 minutes each, optional)

1. **Statue Duty.** Move a nine-meter golden Rucky through a war zone. Scratches are treason.
2. **Morale Officer.** Film a heroic charge. It takes several takes, and the enemy is real.
3. **Spare Parts.** Steal back the engines Rurri sold.
4. **The Navy.** Command it. All of it. It is one boat.
5. **Electricity Bill.** Find out what is draining the city's power. The trail ends at a Department Q door.

---

## 7. Maps

Sixteen maps serve twenty-four missions, ten side operations, the interludes and skirmish. Maps marked **T** start from real elevation data for the actual place, which I've confirmed I can download. That data is coarse (tens of meters), so finer dunes, erosion, roads and rubble are added on top.

| Map | Size | Used by | Character |
|---|---|---|---|
| Air base **T** | 3 × 2 km | C1, side op | Runway, hangars, terminal, fuel farm |
| Riyadh | 2 × 2 km | C2, C5, C8, R5 | Three districts in three states: intact, falling, ruined |
| Tuwaiq escarpment **T** | 6 × 6 km | C3, R8, side ops | 300 m cliffs, three passes, open plain |
| Pipeline border **T** | 4 × 3 km | C4, R3 | Pumping stations, berms, then the storm |
| Detroit | 0.4 km | CI | One street and a riverside |
| Jeddah harbor | 2 × 1.5 km | C6, side op | Piers, cranes, ships, underwater approach |
| Empty Quarter **T** | 6 × 6 km | C7 | Dune seas and salt flats, seen from the air |
| Suez **T** | 5 × 3 km | C9, R6 | Canal, sand ramparts, bridging sites |
| Zagros valley **T** | 4 × 4 km | C10 | Terraced villages, snow line, switchback roads |
| Goat Pass **T** | 4 × 4 km | R7 | High ridges, a gorge, a border post |
| Oil fields | 5 × 4 km | R2 | Burning wells, pipelines, night |
| Missile base | 2 × 2 km | R4 | Silos, tunnels, administration block |
| Crossroads town | 2 × 2 km | R9, side op | Market, rail yard, four approaches |
| Southern marsh highway | 4 × 1.5 km | R10 | Causeways, reeds, wrecks |
| Raqhrad | 3 × 3 km | R1, C11, R11, side ops | River, ring road, parade avenue, monuments |
| Palace and bunker | 0.6 km | C12, R12 | Absurd luxury above, concrete below |

Cities are assembled from a modular building kit. Selected buildings can be entered, more in the areas where fighting happens.

---

## 8. Gameplay

### 8.1 The loop

1. **Brief.** A short animated war map, from an American officer or a Ririqian television presenter.
2. **Look.** Open missions begin somewhere with a view. Binoculars mark what you can see.
3. **Choose.** A route, an entry point, or which optional task to do first.
4. **Fight.** Infantry, armor and air support together.
5. **It goes wrong.** Every main mission has a turn that changes the plan.
6. **Carry it forward.** Survivors, losses and choices follow you.

**Optional tasks change the battle.** Destroying a radar gives you aircraft. Saving a fuel farm keeps your armor running. Rescuing a crew puts a second tank beside you. No task exists only to be ticked off.

### 8.2 Shooting

- Real projectiles with travel time, moderate bullet drop, and penetration through thin materials.
- Recoil patterns per weapon that can be learned, plus a small random part. Aiming time depends on weight.
- Kills take 3–5 rifle hits to the body, fewer up close or with heavier rounds. Headshots are decisive.
- Suppression affects you and the enemy. Machine guns can pin.
- Weapons can be rested on cover. Magazines, chambers and partial reloads are tracked.
- Attachments: optics, grips, suppressors and underbarrel launchers, unlocked through optional tasks.

### 8.3 Health

Four segments. The current one regenerates after a few seconds, and lost ones need a field dressing or the medic. You recover from mistakes, but not from standing in the open. Four difficulties, from *Tourist* to *Inconsolable*.

### 8.4 Movement

Sprint, tactical crouch, prone, slide, lean, jump, vault and mantle, with a stamina limit and visible weight. Limited swimming in C6 and R6.

### 8.5 Squad and support

- **One key gives a contextual order** (go there, attack that, breach this, get in). Holding it opens a wheel: move, hold, attack, regroup, cover, use smoke.
- Squadmates take cover, suppress, flank, revive you and each other, and call out what they really see.
- **Support calls** are earned, not on a timer: artillery, smoke, A-10 and fast-jet strikes, helicopter runs, resupply, a drone view.
- **Ririqian support is unreliable by design.** In May you get more than you asked for. By December you get a brass band.

### 8.6 Enemy AI

- Sight, hearing and shared alerts, with search and lost-contact behavior for stealth.
- Squads with roles that suppress, flank, retreat and use smoke. Morale can break, and enemies can surrender.
- Each faction fights differently: massed Ririqian infantry, methodical Coalition teams, ambushing rebels, well-equipped and unenthusiastic mercenaries.
- **Battle scale:** 16–40 full AI soldiers near the player depending on graphics preset, with cheaper simulated units and distant fighting beyond.
- Harming civilians or surrendered soldiers fails the mission on both sides.

### 8.7 Vehicles

- **Drivable:** main battle tanks, IFVs, APCs, trucks and technicals, and boats. **Flyable:** Little Bird (C7) and a Ririqian transport helicopter (R7). **Gunner seats:** boats, helicopters, trucks.
- Switchable first- and third-person cameras. Tanks have commander, gunner and driver positions, with crew who talk.
- Armor differs by facing. Tracks, engine, turret and optics can be damaged separately. Crews can repair in the field.
- Handling is approachable but heavy: suspension, slopes, sand and momentum all matter.
- AI allies and enemies use the same vehicles by the same rules.

### 8.8 Destruction

Breakable props, glass, fences, thin walls and cover, wall breaches from tank rounds, vehicle wrecks that stay as cover, and scripted building collapses at key moments.

### 8.9 Between missions

- **Interludes** with the Ministry of Victory: a short form-filling game where your chosen lies come back later as "facts" in briefings.
- **Replay** with score, time, accuracy and three challenges per mission.
- **Skirmish** on five maps with bots: sector control, armored clash and defense.
- **Collectibles:** Coalition letters, and Ririqian propaganda posters.
- **Cheat console** on the backtick key, with everything the prototype had and more. Using it turns off scoring for that run.

---

## 9. Arsenal

### Coalition: real equipment

- **Weapons:** M4A1, M16A4, M249, M240B, M110, M24, M9, M1014, M320, AT4, Javelin, Stinger, M67, smoke, C4, Claymore. Sadisdi forces: Steyr AUG and G3. Israeli Revolutionary Corps: Tavor and Negev.
- **Ground:** M1A2 SEP, M2A3 Bradley, Humvee, M-ATV, Al-Fahd APC, M109 howitzer, bridging vehicle. Allied: Merkava, Leopard 2A4, M60A3.
- **Air and sea:** AH-64D, UH-60M, MH-6 Little Bird, CH-47, A-10C, F-15E, C-17, Arleigh Burke destroyer, assault boats.

### Tufflandian-supplied: twenty to thirty years early

- **TUFF-9 rifle** with a sight that corrects your aim, **Lantern** optics that see through dust, **Loiterer** hunting drones, **Umbrella** active protection for vehicles.
- Slightly too square in every dimension. Manuals are translated politely and incompletely.

### Ririqia: mostly fictional, with some real imports

- **Weapons:** RQ-47 rifle, Raqqat carbine, Qirq machine gun, Long Rucky marksman rifle, Rucky's Fist launcher, Supreme Pistol (gold, officers only). Real: PKM, SVD, RPG-7, QBZ-95.
- **Tanks:** Rucky-1 main battle tank, Rucky-2 Supreme (gold trim, worse armor), Qarraq-62 surplus tank, Glorgnak heavy tank.
- **Other ground:** Raqqan IFV, Qirriq technical, Zorpnik rocket launcher, Borkle air-defense vehicle. Real: BMP-2, BTR-80, ZSU-23-4.
- **Air and sea:** Shizzleflop transport helicopter, Rucky's Wrath strike jet, Floopnar patrol boat. Real: Mi-24, Su-24.

Glorgnak, Zorpnik, Borkle, Shizzleflop and Floopnar are all words from the text on your flag.

---

## 10. Graphics

**Goal:** grounded realism carried by light, dust, scale and color. Soldiers wear helmets, goggles and scarves, which suits the setting and hides what a browser game does worst, which is faces.

### 10.1 How assets are made

- **Weapons, vehicles, buildings and characters** are modelled in Blender by script, with bevels, baked detail and proper materials, then packed into a small format of our own with three levels of detail. Blender is confirmed to run in this environment.
- **Surfaces, skies, rocks and props** come from Poly Haven (free, public domain), confirmed to be reachable.
- **Animation** combines keyframed clips with procedural aiming, foot placement, recoil and ragdolls.

### 10.2 Rendering features

Physically based materials, cascaded sun shadows, ambient occlusion, image-based light from real skies, volumetric dust and sun shafts, soft particles, heat haze, decals, wet and sandy surface blending, terrain with blended materials, instanced vegetation and rubble, bloom, automatic exposure, film-style color grading per mission, and full smoke, fire, explosion and sandstorm effects.

Textures stop at 1K on purpose. Every surface combines a tiling layer with detail computed on the graphics chip, so sharpness does not depend on huge files, and the whole game stays small enough for 4 GB machines.

### 10.3 Presets

These are targets. I can only check real frame rates with your help (section 15).

| | **Low** (Intel N150, 4 GB) | **Medium** | **High** (16 GB, dedicated GPU) | **Ultra** |
|---|---|---|---|---|
| Target | 30+ FPS at 768p | 60 FPS at 1080p | 60 FPS at 1080p–1440p | 60 FPS at 1440p+ |
| Render scale | 60–80%, dynamic | 85–100%, dynamic | 100% | 100%+ |
| Textures | 512 px | 1K | 1K | 1K |
| Shadows | 1 small cascade | 2 cascades | 3 cascades | 4, soft |
| Draw calls | under 250 | under 700 | under 1,500 | under 2,500 |
| Triangles | under 350k | under 1.2M | under 3M | under 6M |
| Full AI soldiers | 16 | 24 | 32 | 40 |
| Effects | Baked light, simple dust, color grade | + ambient occlusion, bloom | + volumetrics, soft particles, antialiasing | + reflections, heavier volumetrics, longer view |
| Memory for the tab | under 900 MB | under 1.5 GB | under 2.5 GB | under 3.5 GB |

- A **10-second benchmark** picks a preset on first launch. Every setting can also be changed on its own.
- **4 GB of RAM is the hardest limit**, tighter than the graphics chip, because Windows and the browser take most of it. Low downloads its own smaller files, streams map sections in and out, and frees everything between missions.

---

## 11. Audio

- **Voices:** generated ahead of time with Kokoro, an open-source speech model, then treated with radio, helmet and distance effects. I tested it here in both English and Ririqian. The model turned out to be available from a source this environment already allows, so **no extra site needs approval**. A test line came to about 3 KB per second, so 90 minutes of speech is about 17 MB.
- **Effects** are all synthesized by script. The free sound library planned earlier refuses automated downloads, so nothing comes from it.
- **Weapons and explosions:** layered per weapon, with separate near, far, indoor and outdoor tails. Sound arrives after light at a distance.
- **Music:** an original adaptive score that follows the fight, and Ririqian anthems of increasing desperation. The choir sings the text on the flag.
- **Mix:** voices always duck other sounds. Everything has subtitles, with speaker names and adjustable size.

---

## 12. Interface and controls

**HUD, always shown by default:** minimap, compass, objectives, health segments, stance, weapon and ammunition, squad status, support calls, hit direction, subtitles. Vehicles add a damage diagram, speed and turret direction. Every element can be resized, faded or hidden.

**Ministry of Victory HUD (Ririqian campaign):**

| When | What it does |
|---|---|
| May | Gold trim. Kills × 100. Every location LIBERATED. No damage warnings, as you are invincible |
| July | Minor disagreements with reality. Losses shown as "volunteers for heaven" |
| September | Glitches. Enemy markers labelled RUMOR. Minimap slightly flattering |
| November | Openly pleading. Objective text rewritten while you read it |
| December | Goes blank, then returns, plain and accurate |

Anything needed to play fairly, such as ammunition, real enemies on the minimap and true objectives, stays readable at every stage.

**Menu:** a war-room table with a map that follows your progress in both campaigns. Both are open from the start.

**Default keys** (all can be rebound):

| Key | Action | Key | Action |
|---|---|---|---|
| W A S D | Move or drive | 1–4 | Weapons and equipment |
| Shift | Sprint, or hold breath when aiming | G / V | Grenade / melee |
| Space | Jump, vault | T | Squad order, hold for wheel |
| C / Z | Crouch and slide / prone | X | Support calls |
| Q / E | Lean | H | Field dressing |
| Mouse | Fire, aim | M / Tab | Map / objectives |
| R / B | Reload / fire mode | F / Y | Interact / vehicle camera |

Ctrl is deliberately unused, because Ctrl+W closes the browser tab.

**Accessibility:** color-blind palettes, subtitle size, reduced camera shake, reduced flashes, hold or toggle options, aim assistance strength.

---

## 13. Technology

| Part | Choice | Reason |
|---|---|---|
| Language and build | TypeScript (strict), Vite | Fast, simple static output for GitHub Pages |
| Rendering | Three.js on **WebGL 2** | Runs on every target machine, including the N150 |
| Physics | Written for this game | Characters, vehicles, ballistics, ragdolls and debris only need simple shapes. A general engine cost more memory and time than it saved, so Rapier was dropped |
| Navigation | Recast, prebuilt per map | Reliable pathfinding without cost while loading |
| Assets | Own packed model format, KTX2 textures | Smaller downloads and, more importantly, less graphics memory |
| Saves | Browser storage, with export and import | No server needed |
| Hosting | GitHub Actions to GitHub Pages | Publishes automatically from `main` |

### Structure

```
src/
  engine/     renderer, shaders, quality presets, models, instancing, benchmark
  sim/        soldiers, squads, AI, ballistics, vehicles, support, player (no graphics)
  world/      terrain, collision, buildings, destruction, navigation data
  maps/       one file per map
  missions/   missions, cast, squad shouts
  game/       app, mission runner, saves, settings, scoring, cheats
  view/       soldiers, vehicles, first-person weapons, particles, decals, signs
  audio/      sound, music layers, voices
  ui/         HUD, Ministry HUD, menus, minimap, settings
tools/        Blender builders, maps, textures, skies, voices, sound and music
public/       finished assets
tests/        quick tests, a player that finishes missions by itself
dev/          screenshots, films, menu art
docs/         this plan
```

**Principles**

- **Missions are written as data and short scripts**, using shared pieces such as objectives, triggers, waves, dialogue and choices. New missions don't need new engine code.
- **Fixed-rate simulation** separate from the frame rate, so slow machines play the same game.
- **Everything reused is pooled**, to avoid stutter from memory cleanup.
- **Assets can be rebuilt from scripts** in the repository.
- **Checkpoints** save within missions. Refreshing the page loses minutes, not an hour.

### Download budget (about 250 MB)

| Shared models and textures | Sixteen maps | Voices | Music and effects | Code and interface |
|---|---|---|---|---|
| 85 MB | 110 MB | 17 MB | 28 MB | 10 MB |

You download one quality level, not all of them. The first playable mission should need under 60 MB.

---

## 14. Implementation rounds

### Round 1: the engine and three polished missions (built)

- Every core system: shooting, movement, health, AI, squad orders, support calls, tanks and light vehicles, destruction, effects, streaming, saves, checkpoints, audio, voices.
- All four graphics presets, the automatic benchmark, menus, settings, HUD, cheat console.
- The full asset toolchain, plus the first set of weapons, vehicles, characters and buildings.
- **C1 Wrong Airport** (infantry), **C3 Tuwaiq** (large tank battle), **R1 The Parade** (Ririqian side and the Ministry HUD).
- Automatic publishing.

*Done when* all three missions can be finished start to end, every preset works, and you've played it on your own hardware. **Your feedback on feel and frame rate shapes everything after this**, which is why these three cover infantry, tanks and the Ririqian side.

### Round 2: the Coalition campaign (built)

- C2 and C4–C12, Detroit, the epilogue, five side operations.
- Helicopters, boats, swimming, stealth, IFVs, Tufflandian equipment, choices and consequences.
- Replay, scores and challenges.
- Most of the maps, including those the Ririqian campaign shares.

*Done when* the whole Coalition campaign plays through in one save.

### Round 3: the Ririqian campaign and final polish

- **First half (built):** R2–R5, the interludes Form 1 and Form 67,000, forms that the player fills in, the May and July versions of the Ministry HUD, inflatable tanks, and lamps in dark rooms.
- **Second half (built):** R6–R12, the other two interludes, five side operations, the rest of the Ministry HUD.
- Skirmish mode and collectibles (built).
- Final balance, performance, audio mix, accessibility and bug fixing across the whole game.

*Done when* both campaigns play through from start to finish on Low and High.

---

## 15. Testing

- **Automated tests** for ballistics, damage, saves, objectives and mission logic.
- **A mission walker** that plays every mission to the end by script, to catch dead ends and broken objectives.
- **Screenshots** of every mission on every preset, reviewed after each change to visuals.
- **What I can't test here:** this environment has no real graphics chip, so it can prove that the game works and looks right but not how fast it runs. The game therefore includes a benchmark with a copyable result. After Round 1, I need that result from the N150 laptop and from your stronger machine.
- I also can't hear audio or feel the controls. Your ears and hands are the final check for both.

---

## 16. Risks

| Risk | Response |
|---|---|
| The N150 with 4 GB can't hold 30 FPS or runs out of memory | Budgets are enforced from the first day, and Low is built first rather than cut down later. Measured on your laptop after Round 1 |
| Characters or animation look stiff | Covered faces, procedural motion, ragdolls, camera distance, and time set aside for this in Round 1 |
| Large maps feel empty | Fights are placed along routes with cover, tasks and views. The battle director keeps the surroundings alive |
| Generated voices sound flat | Radio processing, short lines, careful casting, and rewriting lines that come out badly |
| Scope | Each round ends with a complete, playable game |

---

## 17. Settled since the first version

1. **Controls.** Keyboard and mouse only.
2. **Names.** Approved.
3. **Flags for Tufflandia, Didystan and Peggleland.** Supplied.
4. **"National State" and "Supreme State".** Both are used. Rucky renames the country himself, right after the invasion begins in May 2013, during R1. The flag still says *National State*, because the flags were printed first and nobody has told him.
5. **Publishing.** The work needs to reach `main`, and GitHub Pages must be switched to "GitHub Actions" once in the repository settings.

## 18. What Round 2 fixed for Round 3

The Coalition missions show or mention these things, so the Ririqian campaign has to agree with them.

**Dates (2013).** R1 May 2, C1 May 9, Coo Tar Air May 24, C3 June 11, Hog Season June 20, C2 June 27, Detroit June 29, C4 June 30, C5 July 8, C6 July 19, Dead Letters July 26, C7 August 14, C8 September 21, Return to Sender September 24, C9 October 16, C10 November 17, The Mint December 10, C11 December 16, C12 December 21. The epilogue is December 21, 2022.

**Rucky.** Nothing shows, says or implies where he goes. His last appearance on screen is before December 21. The strongest hint is that Department Q took a large share of the last budget and most of the electricity.

- He recorded forty speeches in one afternoon in November, one for each kind of weather. They keep playing after nobody is there.
- His orders stopped on Thursday, December 19. The last one said "Hold."
- In November a letter from "a department" took thirty-one tons of gold "for: the budget". The receipt says "please".

**Qirro, Ruqan and Old Burraq.**

- Qirro is a private in May and a field marshal on December 17. He saw the sea in June, "on fire". The gun with six shells on the avenue in C11 was his. He surrenders to Faisal in the palace, on a printed form that is headed "Surrender of the Enemy".
- Ruqan guards a door under the palace for sixteen days. Tea comes through the hatch at six, at noon and at six.
- Old Burraq has a blue kettle. If the player spares him at exit nine in C11, he drives home that Monday. The kettle can come home too.
- Raqqan's mother writes one word in every letter: "Eat."
- By 2022 Qirro teaches history to the third grade, in the school that used to be the palace. Ruqan is a baker, or a prisoner, or he still guards a machine in "the other basement", depending on C12.

**Who is gone.** Marsh dies at exit nine on Monday, December 16. He carried a jar of lemons from Riyadh to Raqhrad, because somebody told him that it was for guests. Faisal sells tea at exit nine in 2022, and it is free on Mondays.

**Numbers that officials will get wrong.** One real division had eleven tanks and fifty-six balloons, which makes sixty-seven. 811 people walked out of Camp Hurst before the strike. 9,011 people crossed the bridge in Riyadh. Forty tons of gold left Riyadh in July, and nine came back.

**Statues.** The Mint cast six Ruckys. Five are hollow brass with gold paint, and one of those is the water tank of a village. The only real one is lying on a sofa. *Statue Duty* moves an older one, nine meters tall.

## 19. What Ririqian chapters 1 and 2 fixed for the rest

**Dates (2013).** R2 the night of May 17, RI1 May 18, R3 June 30, R4 July 1, R5 July 8, RI2 July 16.

**R2, Ten Thousand Tanks.** Zarqa's list has forty-one tanks, and ten of them move. Colonel Qash, the quartermaster, sold a hundred and twelve, with the manual. The player puts him in Number Seven at the front, arrests him, or lets him buy two back by telephone. Whatever happens, he is promoted in the morning. Rima keeps the ledger.

**RI1, Form 1.** Supervisor Qalam rules the department. Miss Dirra writes the posters. The report becomes victory number 201, with a number of destroyed tanks that the player chooses and the Ministry then raises. The true report ends up stapled behind it, in a drawer, or in the stove.

**R3, Advancing Backwards.** Post Eleven at the pipeline doesn't answer: Corporal Ramiq Qadri and Privates Tarrin Qoss, Yurriq Qol and Qel Rasham. An American sergeant, Delgado, may be given tea and left alive. Afterwards Burraq says the word: "It was a retreat."

**R4, Inventory.** Victory Base claims sixty-seven thousand silos and thirty thousand people. It has six missiles, all flown, and sixteen people: Nirra Qalaq (inventory), Colonel Burran, the painter who painted the numbers on the lids, Chief Engineer Qoll, the cook and the crews. Ruqan's two guards are Zirro and Sarruq. He tells Rucky the truth, or a number. The lids get bombed in order, and the inventory closes with one word: "Used." The painter shows up again in C9.

**R5, Pearl of the Desert.**

- Zarqa has four real tanks and twelve inflatable ones. Qash is a general by now, and he loses his hat on the bridge.
- Captain Raqim goes out for cigarettes and doesn't come back. The Second Company was called away by "somebody with a budget".
- Rurri sold the missile battery on Thursday, so the helicopters leave in peace unless the player shoots.
- 9,011 people cross the bridge. Zarqa lets them, and Rima keeps two books: one for headquarters, and one that is right.
- Qiq is wounded and stays in Dr. Hala's hospital. Zarqa gives the generator her diesel.
- Qirro becomes a captain that evening, on the telephone, by an officer who doesn't know his name.

**RI2, Form 67,000.** July 16. Nine chairs in the department are empty, with cards that say VOLUNTEERED. The sum in the big book is 67,000 minus 6, and it has to be 67,000. Rucky calls the wrong extension about soup. Zarqa's letter names the four from Post Eleven, and Qel Rasham was Miss Dirra's nephew. Raqi files nothing, a number, or a copy in his own handwriting, which begins a second book. Everybody in the hall cheers except Miss Dirra.

**Still open threads that chapters 3 to 5 should pay off.** Raqim's cigarettes, the second book, Rima's ledger, the general without a hat, Qiq's leg, Mishari's wristwatch, and whoever has a budget.

## 20. Design of Ririqian chapters 3 to 5, side operations, skirmish and posters

**Tone.** Chapter 3 still jokes about the lies. In chapter 4 the lies start to kill people we know. In chapter 5 hardly anybody bothers to lie, and the jokes come from tired people being kind to each other.

**What the second playtest asked for:** easier fights at every level, forms that explain themselves, no silent lines. New missions are balanced so that Regular feels like a relaxed Battlefield, and extra pressure only starts at Veteran.

**The Ministry HUD.** July and August: small disagreements with reality. September: glitches, enemy markers read RUMOR. October: a line of apology now and then. November: it pleads. December: it goes blank, and comes back plain and accurate.

| | Date (2013) | Map | You are |
|---|---|---|---|
| R6 The Wrong Side of the Canal | the night of July 23 | Suez, night and dawn | Ruqan |
| R7 Goat Pass | August 9 | Goat Pass, new, real elevation | Captain Qirro |
| RI3 Form 12-B | August 20 | Ministry | Raqi |
| Morale Officer | August 26 | Edge | Private Sallur, actor |
| Spare Parts | September 5 | Pipeline | Rurri |
| R8 Night of the Lanterns | September 17 | Tuwaiq, dust and night | Zarqa |
| The Navy | October 3 | Jeddah harbor | The Grand Admiral |
| R9 Everybody Else | October 23 | Crossroads town, new | Colonel Qirro |
| Electricity Bill | November 22 | Raqhrad, blackout | Nirra Qalaq, inventory |
| Statue Duty | November 28 | Raqhrad | Zirro, driver |
| R10 One Tank | December 7 | Southern marsh highway, new | Zarqa |
| R11 Counteroffensive | December 14 to 16 | Ring road | General Qirro |
| R12 Field Marshal | December 17 to 21 | Palace and bunker | Qirro and Ruqan |
| RI4 Form 1: Corrected | December 21 | Ministry | Raqi |

**R6, The Wrong Side of the Canal.** Rucky will have breakfast in Cairro tomorrow. The first wave is Ruqan and twenty-seven guards in rubber boats. The second wave is four divisions. *Crossing:* searchlights sweep the water, and the player rows, freezes and shoots lamps out. *Far bank:* three lamps, a tower and a landing, in any order. *The second wave:* hold the bridgehead while the radio promises the 4th, the 9th, the 12th and the 67th. One boat comes. It carries a clerk who needs a signature for four divisions, and a crate of medals for the breakfast. *Dawn:* the only thing that floats is the Egyeptian ferry. Find the scattered groups along the bank before the light does, and bring back whoever you can. *Choice:* the wounded Egyeptian soldiers on the landing go across, or stay with a white flag. Rucky telephones to ask how breakfast is. Ruqan is given something quiet to do: a door.

**R7, Goat Pass.** Rucky drew the map himself, from a holiday when he was six. There is a bakery on it. Qirro's company now includes clerks who VOLUNTEERED (RI2). *Flight:* a Shizzleflop through the gorge, low, with landmarks that don't match the map. *The goat:* the pass is mined, and only the goat knows where. Follow it. *The post:* a Turkish border post, by stealth or by force, and the relay on the ridge. *The answer:* mountain troops and gunships. The helicopter is hit. *Home:* it only flies if things go overboard, and the player chooses what: the medals, the bust, the ammunition, the doors. Everybody fits. The goat stays, because it lives there. The bakery turns out to exist.

**RI3, Form 12-B: Minor Inconvenience.** Sort the morning's reports into three tubes: Victory, Larger Victory and Minor Inconvenience. Correct a photograph by painting out generals who were never there. The last one is Supervisor Qalam. Raqi gets his chair. A department asks, politely, for all the paper and most of the light.

**R8, Night of the Lanterns.** Nine tanks rest west of Riyadh in blowing dust. One burns, and nobody heard a shot. Pale beams move through the dust. They see heat, so a tank with its engine off is a rock. *Rule:* move while they look away, stop and switch off before they come back. The old balloons with a stove inside look hotter than any tank. Three crews can be brought in. Zarqa walks to one of the machines and finds out that it is very square and says "excuse me". Get behind them at sixty meters and they are only tanks. Rima crosses out names. Zarqa's count goes from nine to one, two or three.

**R9, Everybody Else.** Everybody wants a crossroads town called Tel Raqqum: the Coalition, the Warriors of Mesopotamia, a Didystani company that is paid by the day, and Colonel Qirro with thirty-one men. Thirty more of his are shut in the grain silo. Each side has something, wants something and hates somebody. Carry fuel, water, prisoners and lies between them, or shoot. *Raqim* sells cigarettes in the market. *Mishari* wants to know what time it is. *Choice:* hold the town, or trade it for the thirty.

**R10, One Tank.** One road through the marshes, and four thousand people on it. Three small bridges, one tank, a loader with a ledger, nineteen shells and then fewer. The tank fights backwards from bridge to bridge. Every shell is counted aloud. When the engine is gone, Zarqa sends the crew after the column, and Rima takes the ledger with her. The player keeps the gun until the last shell. Rima writes the last line.

**R11, Counteroffensive.** Rucky's speech for rain orders an attack by eleven divisions. The command wheel fills with them. They answer every order, beautifully, and nobody comes. Behind the voices is one girl in the telephone exchange with eleven accents. What Qirro really has: thirty people, a bus, one gun with six shells and Old Burraq's kettle. The fight moves back along the ring road over three nights. *Choice:* keep the exchange talking, or let her go home. By Monday the order says "Hold", and Qirro tells everybody to go home instead. It ends at exit nine, in the rain, on the other side of C11.

**R12, Field Marshal.** Everybody above Qirro is gone. He gets a baton, a palace and nine people. *Ruqan's part:* a door under the palace, sixteen days, tea through the hatch at six, at noon and at six, a hum, and a light that dims whenever it wants to. *Qirro's part:* orders arrive by tape. General Qash, who has found a hat, wants to blow the palace up for the newsreel. Stop him, room by room. Then find paper, a pen, a white thing that is large enough, and a sergeant. The last form is one that Raqi printed. Nothing says where Rucky is.

**RI4, Form 1: Corrected.** The same form as in May, with nobody left to correct it. Every word the player changed can be changed back. The numbers are the real ones from this save. The second book gets its last page. It closes in 2022, in a third-grade classroom.

**Side operations.** *Morale Officer:* a heroic charge in four takes, with a director who changes the war to suit the light. *Spare Parts:* Rurri steals back what Rurri sold, from customers who liked him. *The Navy:* one boat, an admiral, and a destroyer that is too polite to shoot first. *Electricity Bill:* follow the thickest cable through a dark city. *Statue Duty:* nine meters of gold on a truck, eight-meter bridges.

**Skirmish.** Five maps, either side, bots for everybody else. *Sectors:* three zones and tickets. *Armored clash:* tanks, repair points, first to the score. *Hold:* waves that grow, with supplies between them.

**Posters.** Two on every Ririqian mission, torn down and kept in a gallery, next to the Coalition's letters. Every poster has a front, which the Ministry approved, and a back, on which Miss Dirra wrote what she thought. Read in order, the backs are her story: the nephew who signs up because of a poster in May, Post Eleven, the supervisor who is painted out, the first poster that is only true, and the four names on the last one.

**Letters.** Two on every Coalition mission, in small blue mailboxes. Nora in Toledo and her brother Wes, a private whom nobody ever meets, write to each other from May to December. The Property Office wants a spoon back. A boy asks for a tank, and ends up only asking for the soldiers. A girl left her fish in Riyadh. None of it is needed to follow the war.

## Credits and licenses

Poly Haven (CC0), flag-icons (MIT), Kokoro speech model (Apache 2.0), Three.js (MIT), Recast Navigation (MIT), and public elevation data with the attribution it requires. All of these will be listed on an in-game credits screen.
