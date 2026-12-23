# Gauntlet

Thirty rounds of looking for something wrong, fixing it, and looking again. Each round takes one angle.

| # | Angle | What was wrong | What changed | Checked by |
|---|---|---|---|---|
| 1 | Listen comes first on every screen | The Listen button fell below the fold at 320×568 and on a phone held sideways | Smaller dial on short screens, and a two-column hero when sideways | Seen at 320×568, 360×640, 375×667, 667×375, 812×375 |
| 2 | The listener drawing | Yellow gap behind the ear, a seam on the forehead, hem petals too small | Redrew all three | Seen at 390 |
| 3 | Alignment and big screens | The hero didn't line up with the sections below, and the page looked small on a 2560 px screen | One shared width; type and art scale up from 1800 px | Seen at 1024, 1280, 1440, 2560 |
| 4 | Footer and floating player | The large हरिनाम ran into the text, and the player could cover a Listen button | Moved the lettering; the player shows only when no other Listen button is on screen | Seen at 390 and 1440 |
| 5 | Contrast | Two text colours measured 3.40 and 3.83 | Recoloured; the lowest is now 4.72 | Measured on every text element |
| 6 | Headings and keyboard order | Headings sat inside buttons | Moved them out | Read back the heading list and focus order |
| 7 | Sound | Ticks in the recording looked like clicks in the audio | They came from the recorder. Nothing clips; peaks are 0.34 to 0.73 | Rendered offline and measured |
| 8 | Placeholders | Bracketed names and [DECIDE] made the page confusing | Srikar Valluri and Ankith Krishna are in, the FAQ has answers, and unknown facts say "to be announced" | No bracket left in the text; seen at 390 and 1280 |
| 9 | Floating player | Nothing. It appears once the hero button leaves the screen, goes when the footer button arrives, and stays when paused | No change | Scrolled through every section while playing |
| 10 | Tapping fast | Tapping an instrument gave no visible response | The picture rings, like a struck cymbal | 12 fast form changes, 8 instrument taps and 10 play and pause taps, no errors |
| 11 | No JavaScript | Listen did nothing and said nothing, and a solid ring covered the beads | A plain message in its place, and dead controls hidden | Seen with JavaScript off |
| 12 | First tap | On a phone four times slower than the test PC, the first tap froze the page for 2.9 seconds | Sounds are made a different way, one at a time while the page is idle | About 0.07 s once ready, about 0.6 s if tapped the moment the page opens |
| 13 | Weight | The main picture took 3.9 s on slow 4G, and 723 KB loaded up front | Smaller kartal; the turning earring and lamp load as you get near | 1.2 s and 247 KB |
| 14 | Text at 200% | The headline and names ran off the screen | Headings stop at the screen edge, and pairs stack | Nothing wider than the screen at 390 |
| 15 | High-contrast mode | Listen lost its shape and the slider lost its track | Both have outlines; the cloth pattern goes | Seen in forced colours |
| 16 | Tablets and sideways phones | Musicians' names and text didn't line up on desktop | Names sit beside their windows from 960 px | Seen at 768, 844×390, 1024, 1280 |
| 17 | Link preview | There wasn't one. The first try read as "01" | A picture with the kartal alone, and a home-screen icon | Looked at the picture |
| 18 | Page left asleep | On waking, every missed note would play at once | It carries on from now | Read through the code; not tested on a real phone |
| 19 | Other audio rates | The fix in round 12 broke Listen on 48 kHz devices | The echo is built at the device's own rate | Sound measured at 44.1, 48 and 96 kHz |
| 20 | The 108th bead | Nothing. It goes from 108 back to 1 | No change | Ran japa quickly from bead 104 to bead 4 |
| 21 | The turning earring | A screen reader heard only "33" | It says which side you are looking at | Dragged it and used the arrow keys |
| 22 | Firefox and Safari | Firefox is clean. Safari's test engine crashes on this PC, even on an empty page | Fallbacks for older Safari. **Safari itself is untested** | Firefox at 390 and 1440 |
| 23 | The lamp, lit | Nothing. It says it is a preview, on the page and in the player | No change | Seen at 390 and 1280 |
| 24 | Keyboard only | The focus ring was gold on gold | Dark ring on the light sections, and the player no longer hides what has focus | Tabbed through all 23 stops |
| 25 | Markup and leftovers | Two unused style rules | Removed. No duplicate names, missing labels or broken links | Checked by script |
| 26 | The brief, line by line | All there and in order. The [DECIDE] answers were replaced on request | No change | Read side by side |
| 27 | Are the facts true? | "The same names… 108 to a round" wrapped badly | Reworded. The musicians' lines come from their public posts | Both links open |
| 28 | Reading the code | An instrument tapped just after Pause was cut off, and fast switching stacked sounds | Each start has its own channel, and the last one fades | 30 fast switches peak at 0.58, with no clipping |
| 29 | Reading the whole page | The two names sat at different heights on desktop, and "Questions" dropped to its own line in the phone footer | Both lined up; the turning earring also starts loading sooner | Seen in full at 390 and 1440 |
| 30 | The live page | Nothing | No change | The published files match this folder; no overflow or errors at 390 and 1440, and sound plays at all three audio rates |
