# Lessons, by role
**Script** Hook in the first second, no intro. One big question opens at the start and closes at the end; every 45 to 60 seconds an answer that opens the next question. Every loop is really answered.
**Storyboard** Whatever is said happens on screen. On-screen text is captions and very important numbers only.
**3D** Nothing hides the key action (the siege tower once hid the falling wall). Bloom, fog and exposure checked on stills. Rain and fog only where the story needs them. Figures must hold up close: soldiers and workers still look like toys. Modern buildings need variety.
**Sound** Top priority. No sharp effects, no bells, no whoosh on every move, no effect twice. A real licensed track; code-made music was refused. Judge music on the picture.
**Voice** Chosen by the owner on 30 Dec 2026: Kokoro bm_george, British, speed 0.95. Use it for the whole channel.
**Editor** Numbers never touch flags, towers or captions. Text stays 1 second after its last word.
**Channel** Each video has its own structure and look of place. YouTube refuses pay for videos that feel made from one template.

## From the owner, after the first Dura draft (rejected)
- **3D artist, storyboard:** the look is the open, epic Tyre world: sea, reflections, storm, fleets, big armies, low warm sun. No empty desert, no cutaway diagrams, no flat plans. Compare every new shot with the approved Tyre film before showing anything.
- **3D artist, characters:** never toy figures. Soldiers come from `tools/human.py` (real body, armour, blended walk and run). Add poses there; faces must be lit.
- **Script:** he got bored in the long one. Keep to about 3 minutes until retention proves more. Open the big question in the first ten seconds and close it only in the last line; inside, answer one question and open the next every 15 to 25 seconds.
- **QA:** never send a small or rough draft. Drafts are for us; he sees only final quality.
- **Sound:** the direction is right; keep one different piece of music per chapter, with its big entry landing on a picture event.

## From the owner, Tyre version 1 ("very good, but the army has a glitch")
- **3D artist, crowds:** never loop or delete people inside the frame. Men in front must walk out past the lens and those behind take their place. Match walking speed to the stride (speed = stride per cycle x steps), or feet slide.
- **3D artist, objects:** ships, tents, towers may not appear, vanish or jump inside a shot; things that burn or fall carry their fire with them; stones do not float through the sky.
- **QA:** stills are not enough. Before the final render make a small full draft, look at four frames a second of every shot, and run the jump detector (block difference between neighbouring frames away from cuts).
- **Camera:** day and night passing must be a soft wave, never a flicker.

## Film 03, full Tyre (8.5 min)
- Story: every chapter ends on a question that the next one answers; one small request from chapter 1 (to pray in the temple) is only closed in chapter 6, one secret from the first 30 seconds (the sea floor) only in chapter 7; the last line opens the next film.
- Editor: leave 1 to 3 silent seconds after the biggest actions, so the picture and sound can work alone.
- 3D: render the picture clean, captions and logo go on afterwards. Close fires need a small light (1/15 of the far value) or faces burn out.
- 3D: check where the camera stands against the ground height before shots under water.
- QA: whole film at 4 pictures a second by eye, then the jump finder at 12 a second, then full-size stills of every close shot.
- Sound: under water the music is dulled and the sea gets a low weight; it comes back on the cut.

## From the owner, full Tyre version 1 ("story very good, but I will not upload with these faults")
- **Sound:** music must never stop or start with the cut. Long cues (20 for 8.5 minutes), 3 to 5 seconds of equal-power crossfade, the old track goes dull while the new one arrives, one slow hand on the fader (about 6 dB lower under the voice, 0.8 s ramps), no silences made on purpose. Tracks with real pauses inside are not used as beds. Check with `src/audio/cont.py`.
- **3D artist, ships:** a ship needs 90 units of width and 98 of length in a fleet; through a 56-wide harbour mouth only single file. Run `src/03/hits.py` on every shot; only wanted collisions may stay in the list.
- **3D artist, walls:** a wall that ships attack rises straight out of the water. The beam stops on the face of the stone, the wall breaks block by block, the blocks lie down on real ground, dust has the colour of the stone and never hides the picture.
- **Storyboard, opening:** something must change on the screen every 2 to 3 seconds in the first 30 seconds: street, flood, island out of the sea, the man, the fall, the breach, the fire ship.
- **Humour:** dry and dark, on the words of the narrator, told by the picture alone. The joke must be readable at phone size: one gag per shot, camera still, bodies in profile.
- **Editor:** re-render only changed shots (`src/03/changed.py`, `render_changed.py`), the rest is taken from the last clean version.

## Film 03, version 4 (1 Jan 2027)
- Everybody is tied to what is under him: deck of a ship, drawn land, wall, rubble (`src/03/stand.js`). Steps come from the way covered, never from time.
- Crowds on a road walk a closed loop (out loaded, back empty). No wrap-around, no distance culling per frame: nobody appears or vanishes.
- Audits before rendering: `folk.py` (who pops, step speed), `stand.py` (nothing under), `hits.py` (ships), `crush` (people in each other or in things). After rendering: `check_render.py jump` at 24 fps, then `tri.py` for each hit, and sheets at 1–2 fps.
- Look at a full-size still of wide water shots: small thumbnails hide stripes.
- Old-film time ranges must start and end inside one old shot, otherwise one frame of another scene flashes at the cut (`/tmp/si.py` idea: list the scene of every frame).
- Fire: upright flame tongues from noise, real CC0 recordings for the sound, never made-up crackle.
