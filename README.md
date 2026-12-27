# Lampy TouchOSC Templates

Modern TouchOSC layouts for the **Showtec LAMPY 20** and **LAMPY 40** lighting consoles, built on the official Showtec example template and reworked for full-screen use on 3:2 displays and 4:3 iPads.

![All Faders page – LAMPY 20 template](docs/images/lampy20-all-faders.png)

> Images in this README are rendered previews of the layout files with example names and values, not screenshots from TouchOSC. Colours and corner radius may look slightly different in the app.

## Templates

| File | Console | Screen |
|---|---|---|
| [`templates/Lampy20_OSC_2256x1504_modern.tosc`](templates/Lampy20_OSC_2256x1504_modern.tosc) | LAMPY 20 (10 multi-function faders) | 3:2, such as the Surface Laptop |
| [`templates/Lampy20_OSC_iPad_2256x1692_modern.tosc`](templates/Lampy20_OSC_iPad_2256x1692_modern.tosc) | LAMPY 20 | 4:3, such as the 10.2-inch iPad |
| [`templates/Lampy40_OSC_2256x1504_modern.tosc`](templates/Lampy40_OSC_2256x1504_modern.tosc) | LAMPY 40 (30 multi-function faders) | 3:2, such as the Surface Laptop |
| [`templates/Lampy40_OSC_iPad_2256x1692_modern.tosc`](templates/Lampy40_OSC_iPad_2256x1692_modern.tosc) | LAMPY 40 | 4:3, such as the 10.2-inch iPad |

All files share the same design, grid and OSC commands. The LAMPY 40 files have one more page, **MFF 11-30**. The iPad files have the same controls with taller rows and are generated from the 3:2 files.

### Pages

- **All Faders** – Multi-function faders 1-10 and playback faders 1-10, each with its flash button and name. Above every fader are its number, on the colour of its state, and its position as a percentage. Prev Page and Next Page for the playback faders sit above them, with the playback page name and Sync in between. The right column holds MFF Mode with the current mode name, the Master fader, Back, Pause and Go.
- **MFF 11-30** *(LAMPY 40 only)* – Multi-function faders 11-20 and 21-30, in the same columns and with the same details as faders 1-10 on *All Faders*, MFF Mode with the current mode name, and Sync.
- **Virtual Executors** – The 40 virtual executors in rows of 10, with their numbers, states and names, Prev Page, Sync, Template and Next Page with the executor page name, Chase Speed, Grand Master with a red blackout button, Global FX Speed and Global FX Size.
- **Programmer** – Blind, Highlight, fixture Previous/Next, All/None, Even/Odd, 1st/2nd Half, the console command line, the 4 encoders with their push buttons, programmer keys (Record, Edit, Delete, attribute groups, Magic, Home, Fader Mode with the current mode name, Shift, Fan, Clear), MFF buttons 1-10 (green) and playback buttons 1-10 (red) with Prev Page, Next Page, Sync and the playback page name. The name and value of each encoder are above it. The command line turns red on an error, and Blind, Highlight, Fan and Clear light up while the console reports their LED as on.
- **COOL STUFF** – The original Showtec page: a pan/tilt pad with Record, Highlight, Previous, Next, Clear and Sync beside it, and virtual executors 1-20 in rows of 10, with their numbers, states and names.
- **Pan/Tilt** – A full-screen XY pad (`/lampy/programmer/pan_tilt`) for follow-spot style tracking of the selected moving heads.

![MFF 11-30 page – LAMPY 40 template](docs/images/lampy40-mff-11-30.png)

## Requirements

- **TouchOSC** (current version by Hexler, not *TouchOSC Legacy*) on Windows, macOS, iOS or Android.
- A **LAMPY** console with OSC input enabled, on the same network as the TouchOSC device.
- The layouts are 2256 × 1504 px (3:2) and 2256 × 1692 px (4:3). TouchOSC scales them to any screen; on other aspect ratios you will see bars at the sides or top.

## Setup

1. **Network** – Connect the console's Ethernet port to a router or switch and put the TouchOSC device on the same subnet (for example `192.168.1.x`). Showtec recommends a cable or a dedicated router for show-critical use, because OSC runs over UDP without delivery checks.
2. **Console** – Open *Setup → Show Settings → OSC* and turn on *OSC Input Enabled*. Note the console IP and the two ports shown on that page.
3. **TouchOSC** – Open *Connections → OSC → Connection 1* and set:
   - Protocol: **UDP**
   - Host: the console IP
   - Send Port: the port the console lists as **OSC Port (outgoing)** – 8000 by default
   - Receive Port: the port the console lists as **OSC Port (incoming)** – 9000 by default

   The console labels the ports from the remote's point of view. If nothing arrives, swap the two ports.
4. **Load the template** – Open the `.tosc` file for your console and screen and press Play.
5. **Test** – On the console's OSC page, check that the number of connected clients has gone up. Then move a fader and check *Last received command*.

Name labels (playbacks, MFFs, executors, encoder texts) stay empty until the console sends its feedback to TouchOSC. Long playback, MFF and executor names wrap onto several lines, and the text gets smaller until the whole name fits the button.

### Staying in step with the console

The templates send three messages by themselves, so that the console knows they are connected and sends them its current values:

- `/ping` when TouchOSC starts, when it comes back from the background, and every 30 seconds. The console's OSC page asks for one every 60 seconds.
- `/LAMPY` when you open a page, as the Showtec template does.
- `/lampy/sync` after the start, when you open a page, and when the console changes its playback, MFF or executor page.

If a fader or a name still differs from the console, press **Sync**. It sends the same `/lampy/sync` command.

The percentage of the Master and the name of the MFF page read `?` until the console sends them. If a Sync does not bring them, they appear as soon as they change on the console.

> The V2.1 manual lists `/lampy/sync` as a button of the remote but does not describe it. Try the template on your console before a show.

### Colours of the numbers

The number of each playback and MFF shows the position of its fader and whether it is running:

| Fader | Running | Not running |
|---|---|---|
| 100% | green | dark green |
| 1% to 99% | yellow | dark yellow |
| 0% | dark green | dark gray |

Orange means paused and yellow also means fading out, wherever the fader is. The dark colours are also used for what the console reports as running implicitly. Executors have no fader: they are green when running and dark gray when released.

## Known limitations

These commands come from the LAMPY manual - OSC chapter.

- **No Groups page** – The OSC command list in the LAMPY manual (V2.1) has no group list and no command to select a group by number, so the templates cannot show the console's groups. Groups assigned to the multi-function faders are reachable from the MFF buttons in Group mode.
- **Selection tools** – `/lampy/programmer/select/all_none`, `even_odd` and `first_second_half` were not part of the original template.
- **LAMPY software 2.2 feedback** – The states (`/lampy/pbf|mff|virtual_executor/<n>/state`) and the virtual executor pages (`/lampy/virtual_executor/page/...`) come from the TouchOSC template for LAMPY software v2.2 and are not in the V2.1 manual. On older software the numbers only show the position of the faders, those of the executors stay dark gray, and the executor page buttons do nothing.
- **MFF mode name** – LAMPY software 2.1.0 renamed `/lampy/mff/mode/name` to `/lampy/mff/page/name`, according to its release notes; the V2.1 manual still lists the old address. The labels listen to both, to `/lampy/mff/mode` as in the Showtec template, and to `/lampy/mff/page`. They are coloured for Fixture/Group/Scene and for pages 1/2/3.
- **Master fader** – `/lampy/pbf/master` comes from the Showtec template and is not in the V2.1 manual. The fader also follows `/lampy/pbf/master/value` and `/lampy/master/value`, the address in Showtec's 2022 template.
- **Playback page name** – The label above the playback faders listens to `/lampy/pbf/page/name`, taken from the TouchOSC template for LAMPY software v2.2. On older console software it keeps showing *Playback Faders*.

## Changes from the original Showtec template

- Fixed 111 misspelled receive addresses (`/lmpy/...` → `/lampy/...`), which kept playback/MFF names, the Fan and Clear LEDs and encoder texts from updating.
- Removed duplicate labels stacked on the same control.
- Rescaled and aligned every control to an 8 px grid.
- Rebuilt *All Faders* for full-width faders, added the *Pan/Tilt* page, and split MFF 11-30 into a LAMPY 40-only page.
- New dark colour scheme with outlined, rounded controls.
- Name labels wrap and shrink long names, as in the TouchOSC template for LAMPY software v2.2.
- Made every page easier to use by touch: larger page tabs, buttons and names, space between all controls, a longer Master fader, a red blackout button away from the Grand Master fader, and larger encoder push buttons that no longer overlap the encoders.
- Fixed virtual executor 6, which showed the name of executor 5, on *Virtual Executors* and *COOL STUFF*.
- Removed the MIDI notes sent by executors 1 and 2 and by the second page.
- Added the messages that keep the console connected and ask it for its current values, and a Sync button.

## Contributing

Every change to this repository starts with an issue and is delivered through a pull request linked to that issue.

1. **Open an issue** – Choose *Bug report* (something wrong in a template) or *Feature request* (new page, control or console version). Blank issues are disabled, so the forms collect the console model, TouchOSC version and platform.
2. **Wait for agreement** – A maintainer labels the issue and confirms the change before work starts. This avoids duplicate or conflicting layout edits.
3. **Fork and branch** – Create a branch named after the issue, for example `42-add-cue-list-page`.
4. **Edit the template** – Edit the 3:2 `.tosc` files in the TouchOSC editor with the grid set to 8 px, then rebuild the iPad files with `scripts/make_ipad.py`.
5. **Open a pull request** – Use the pull request template and write `Closes #<issue number>` in the description. Add a screenshot of every page you changed.
6. **Checks** – Two automated checks must pass:
   - *PR links an issue*: the description contains `Closes`, `Fixes` or `Resolves` followed by `#<number>`.
   - *Validate templates*: every `.tosc` file opens, has unique control IDs, keeps all controls inside their pages, only uses `/lampy/...` addresses and no MIDI, keeps the console connected, and shows every name, number, state, percentage and lamp on the control it belongs to. Pages shared by the LAMPY 20 and LAMPY 40 files must be identical.
7. **Review and merge** – A maintainer reviews the pull request. Merging it closes the linked issue automatically.

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## Disclaimer

Based on the TouchOSC example file published by Showtec for the LAMPY series. This is an independent community project and is not affiliated with, endorsed by or supported by Showtec, Highlite International or Hexler.
LAMPY, Showtec and TouchOSC are trademarks of their respective owners. They are used here only to identify the compatible hardware and software.
The templates are provided as is, without warranty of any kind. Test every template on your own system before using it in a live show.
