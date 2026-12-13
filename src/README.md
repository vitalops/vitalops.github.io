# Site source

Every page (today four are built: `index.html`, `sadi/`, `studio/` and `credits/`, plus a redirect at `inference/`; the older pages' functions stay in `pages.py`, unbuilt) and the shared files under `assets/css/` and `assets/js/site.js`, `assets/js/play.js` are generated. Edit the files here, then rebuild:

```sh
python3 src/build.py          # writes every page; needs only Python 3
```

| File | What it is |
|---|---|
| `site.py` | The page: copy, sections, site CSS, the playback and carousel scripts. |
| `app.py` | The mock app screens shown in the hero and walkthrough: fixed 1132×708 canvases, scaled by the page, never reflowed. |
| `app.css` | Styles for those screens. The app palette is scoped to `.mock` so it never leaks into the site. |
| `build.py` | Splices the three into one generated module (`_site_gen.py`, git-ignored), runs it, then hands its parts to `pages.py`. |
| `pages.py` | The company site: navigation, footer, the home page, Sadi's page, the Studio's page, product, solution and demo pages, and the Plan screen. Writes the shared CSS and JS with a content hash on each link. |
| `pages.css`, `pages.js` | Styles and the small nav and lifecycle script for those pages. |
| `photo_credits.json` | Source and licence of each photo under `assets/photos/`; the credits page is built from it. |
| `../assets/js/hw.js` | The hardware catalogue the demos share: public specs per GPU and device, the compute-capability rules for the occupancy calculator, the photo card and the memory drawing. Every figure is from a datasheet or is marked as an assumption. |
| `../assets/js/lab-shell.js` | The demo shell: a dark panel with the hardware carousel as the selector and one tab per demo (`<div data-lab-shell data-tabs="planner,kernel">`). Demos read the selection from `window.VO_LAB`. |
| `../assets/js/lab-*.js` | The six live demos (planner, batching, kernel, quant, specdec, edgefit). Hand-written; each mounts on `[data-lab="name"]` and reads `window.VO_HW`. |
| `icons/` | Lucide icons and brand marks, inlined as an SVG sprite that holds only the icons the page uses. See `icons/LICENSES.md`. |
| `og.html` | Source of the social card. |
| `tools/render_icons.py` | Renders the PNG favicons, the Apple touch icon and `assets/og.png` from `assets/vo-mark.svg` and `og.html`. |
| `tools/render_screens.mjs` | Renders each product's app screen to `assets/screens/` for the product tiles. Rerun after changing a screen. |
| `tools/check.py` | Console errors and horizontal overflow at four widths. |
| `tools/a11y.py` | axe-core, WCAG 2.2 AA, on desktop and phone. Exit code 1 on any violation. |

The tools need Playwright (`pip install playwright && playwright install chromium`); the build does not.

Conventions worth keeping:

- Site and app share no class names. A collision shows up as one side's styles bleeding into the other.
- Everything the mocks do on screen is scripted playback driven by `data-step` attributes; nothing is recorded.
- The photos under `assets/stock/` are from Pexels under the Pexels licence, which needs no attribution. The photos under `assets/photos/` are from Wikimedia Commons; several are CC BY or CC BY-SA. The footer link to the credits page was removed at the founder's request on 2026-12-06; the page is still built at `/credits/`. **Open:** those photos (the GPU in the Studio page's "How it works", among others) need attribution somewhere a reader can find it, or replacing with images that need none.
- The live demos are estimators built on first-order physics. They never quote a VitalOps result.

## Deploying

GitHub Pages serves `main` at vitalops.ai. Work on a branch, then:

```sh
(ulimit -v 3000000; python3 src/build.py)        # the laptop is a 7 GB WSL guest: cap the build
git add -A && git commit -m "..."
git checkout main && git merge --ff-only <branch> && git push origin main && git checkout <branch>
```

The push takes 15 to 45 seconds to go live. Confirm it with `curl -s "https://vitalops.ai/studio/?nc=$RANDOM"`
and a grep for the new text or the new `pages.css?v=` hash. The remote URL holds an access token: pipe push output
through `sed -E 's#https://[^@]*@#https://***@#g'` and never print it.

The founder reviews the live site, so a requested change is deployed as soon as it is built and checked in a
screenshot. Ask first before deploying something that was not asked for, or a large rewrite.

## Checking a change by eye

Serve the folder (`python3 -m http.server 8765`) and screenshot with headless Edge from WSL:

```sh
"/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --hide-scrollbars \
  --window-size=1440,800 --screenshot='C:\Users\<you>\AppData\Local\Temp\shot.png' http://localhost:8765/studio/ </dev/null
```

What was learned doing this:

- **Shoot one section on its own.** Copy the built page's `<head>` (scripts removed), the icon sprite and one
  `<section>` into a throwaway `studio/_shot.html`, screenshot it, delete it.
- **Animated or scripted states are not reliable in headless screenshots** (the virtual clock runs fast, classes set
  by script are often missed). Bake the state into the throwaway page instead (for example
  `cs-stg st-3`, with `transition:none`), and check computed styles with a script that writes into the page and
  `--dump-dom`.
- **`html{scroll-behavior:smooth}`** makes programmatic scrolling in tests slow; use `behavior:'instant'`.
- **Class collisions with `app.css`** (`.ph`, `.ask`, `.ed`, `.ag` so far) made cards vanish or jump columns. Give
  new site classes a section prefix (`cs-`, `stk-`, `ist-`, `sd-`).
- **Headless Edge will not go narrower than about 500 pixels**, so `--window-size=390,...` shows a cut-off page,
  not a phone. For a phone width, load the page in an `<iframe width="390">` inside a throwaway page in this folder
  and screenshot that. A script in the same throwaway page can read the frame's `scrollWidth` and list the elements
  that stick out, printed with `--dump-dom`. Add `--virtual-time-budget=9000` so that entrance animations finish
  before the screenshot.
- Not yet checked on the Studio page: phone widths, and the animations' pacing in a real browser.

## Sadi's page

`sadi/` is the product's page since 2026-12-13, and the home page's card and footer link to it. The Studio's page
is still built at `/studio/`, unchanged, and nothing on the home page links to it. `sadi_page()` in `pages.py`
holds the copy; the mock conversation (`SADI_TURNS`) is shared with the home page's card. The page uses the home
page's bare header and footer, a little wider (`sd-w`).

What Sadi's page may say, beyond the rules below (the hub's `DECISIONS.md`, 2026-12-12, and `sadi/plan.md`):

- **Nothing of what stands behind Sadi.** No engine name, no repository or compiler behind the answers, and
  nothing that says our tools change after a customer's session. To the reader Sadi is an expert with methods of
  its own.
- **No other company's coding agent by name, and no other company's logo.** The plan recommends none without
  permission, and the founder has not decided otherwise. "Any agent that can run a shell command" is enough.
- **Commands are shown as they will work.** They are the client's commands from the plan. Until the client is
  released they do not run, so the page's buttons lead to a call and an address, never to an install line.
- **Figures appear only inside the mock conversation**, as sample data. No prices and no console.

## What the copy may say

The site sells the product as it will be, in the present tense. Engine names behind the product (vLLM, SGLang),
build status, and "today / planned" splits stay in the hub (`vitalops/hq`, OFFERING.md). No invented results,
figures or customers; sample data inside a mock screen is fine. The guarantee line is quoted exactly: "If we don't
beat your baseline, you don't pay." Write copy through the checklist in `src/tools/llm_tells_checklist.md`.
