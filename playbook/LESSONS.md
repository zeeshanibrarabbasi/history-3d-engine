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
