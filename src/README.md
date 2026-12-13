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

## Sadi's pages

`sadi/` is the product's page since 2026-12-13, and the home page's card and footer link to it. The Studio's page
is still built at `/studio/`, unchanged, and nothing on the home page links to it (the founder's choice).
`sadi_page()` in `pages.py` holds the copy. Sadi's pages use the home page's bare header and footer, a little
wider (`sd-w`), with "Sign in" and "Start free trial" in the top bar.

Its parts, and where each lives:

- **The first screen is a mock Claude Code session** (`SADI_SESSION`, `sadi_term()`). The founder asked for it on
  2026-12-13, to show that we ship no agent or app of our own and that Sadi talks to whichever coding agent the
  customer uses. **It is drawn as Claude Code looks in a terminal with a light theme, with only what Claude Code
  draws** (the founder, the same day): the person's message on a grey row, a bullet before each thing the agent
  says or runs, a tool call as `Bash(...)`, its output under a corner mark with the rest folded away ("+4 lines
  (ctrl+o to expand)"), bold where the agent's own words use it, and the prompt between two rules with
  "? for shortcuts" under it. A command's output is plain text there: no colour, no picture, no name tag. The
  commands are the client's own (`ask`, and `job submit` with the results file the client writes). This was
  drawn from knowing Claude Code, not from a screenshot of a light terminal; compare it with a real one when in
  doubt. **The whole first screen, the mascot and the row of agents included, fits a laptop window of 1280 by
  600.** Its sizes follow the window's height as well as its width, and the session is kept to about thirteen
  lines. Check both when the session's text changes. The home page's card shows a shorter cut of the same
  session.
- **The mascot** is a small blue flame with a face (`SADI_FLAME`, `sadi_flame()`); Sadi Carnot's one book was on
  the motive power of fire. The build also writes it to `assets/sadi.svg`. **It is never drawn inside the
  session's window**, since Claude Code cannot show it there. It is always shown whole: half hidden behind the window's
  edge it read as a mistake. **On the first screen it stands at the window's bottom right corner, in front**
  (the founder, who was shown it on the top edge and at the bottom left and chose this). The window's content
  makes no room for it; only the session's last line wraps early. It sways and blinks in CSS.
- **On the first screen the mascot is a button** (`sadi_why()`). Pointing at it, focusing it or tapping it opens
  a card titled "Why this name?" with a portrait of Sadi Carnot. The story is the founder's (2026-12-13): the
  compiler was named Carnot because it closes the gap between a GPU kernel and the ideal one, and the product
  people talk to got his first name. The portrait is Boilly's painting of 1813, in the public domain, from
  Wikimedia Commons (`assets/photos/sadi-carnot.webp`, listed in `photo_credits.json`). Its credit sits under the
  picture, small and a shade lighter than the story (the founder). The portrait floats at the right and the story
  wraps around it. While the card is open the mascot reads it: its eyes go up and cross from left to right three
  times, then come back to the visitor (`sd-read`; not with reduced motion). The card opens with CSS
  alone; the script adds a tap to pin it and Escape to close it.
- **The Carnot curve** is the site's one ornament (the founder, 2026-12-13: "here and there as abstract art, keep
  it subtle", and as the border of some panels "instead plain rectangles with round corners"). It is the graph of
  a Carnot cycle, pressure against volume: two isotherms joined by two adiabats. **Every curve is computed from
  those two equations** (`kc_corner()`, `kc_plot()` in `pages.py`); none is drawn by hand.
  - *The corner.* Three panels on Sadi's page (the optimizations desk, the results card, the closing card) have a
    top right corner that follows an isotherm whose asymptotes are the panel's top and right edges. Fainter
    isotherms lie inside it; the closing card also has adiabats, and one cell of the mesh, which is one Carnot
    cycle, drawn a little stronger. `kc_css()` writes the cut (a CSS polygon sampled from the same curve) after
    `pages.css`, with smaller copies for narrow windows. On the two dark panels the fill is on `::before` and the
    shadow is a blurred shape on `::after`: a `box-shadow` draws the square corner back in.
  - *The graph.* The home page's top has the graph the usual way up, faint, in the empty half beside the lede,
    with one cycle picked out. It is hidden below 1120 pixels, where there is no empty half.
  - To give another panel the corner: add a `kc_corner()` call, a row in `kc_css()`, the drawing as the panel's
    first child, and the `--kc-*` colours. Check that nothing in the panel's top right 250 pixels is cut.
  - Keep it to a few places. The session window and the panels that mock other tools stay plain.
- **The top bar on Sadi's page stays at the top of the window and lists the page's sections** (`SADI_NAV`,
  `SADI_NAV_JS`): How it works, Optimizations, Carnot, Headroom, Security, FAQ. ("Results" read as a benchmark; the section shows the example session's figures.) They are the plain names a product
  page's bar carries; a first set that repeated the old labels ("What it tunes", "Behind Sadi", "On your
  machines") the founder found cringey. The section in view is
  underlined. The founder asked for it when the small labels over the headings went: with nothing in their
  place the page read "like a flat text file". Below 900 pixels the bar has two rows, and only the row of
  sections stays. Check the bar's room when a name changes. A new section gets an `id` and a line in `SADI_NAV`. The home page, the trial page and the
  sign-in page keep the plain bar.
- **"Works with"** (`SADI_AGENTS`): Claude Code, Codex, Cursor, Antigravity (Google's, added 2026-12-13) and
  opencode, each with its mark from `icons/brands` drawn in the page's own ink. The founder asked for them by
  name. The row claims that Sadi works with them, and no partnership. The trial form's picker uses the same list.
- **"Optimizations"** (`sadi_tunes()`, `SADI_METRICS`, `SADI_KNOBS`, the section with the id `tunes`) is a desk,
  not a table. On top, seven places on a GPU are drawn as lanes; a lane in use shows a block for the prompt being
  read (prefill) and then its tokens. Picking one of four numbers (tokens per minute, time to first token, time
  per token, users per GPU) changes the picture the way that number improves, and marks what the number measures.
  Under it is a row of seven dials for what Sadi has the customer's agent change (kernels, fusion, occupancy, HBM
  traffic, batching, prefill, the KV cache); the dials that move the picked number turn up. One line of words
  shows at a time: the picked number's, or a dial's when it is pointed at. Until someone touches it, it steps
  through the numbers while in view. **Keep it a picture.** The first try was three columns of boxes with a
  sentence in each, and the founder called it "big table of walls of text". He named most of the entries.
  **Which dial goes with which number was drafted from general knowledge of serving a model on a GPU, not from a
  Carnot document.** The picture has no scale and no figures. Carnot has no prefill and no cache carried between
  steps yet (the hub's `TODO.md`); the page speaks of the product as it will be, as the rest of the site does.
- **Carnot's panel** (`carnot_stage()`) is the animation from the Studio's "How it works", shared by both pages.
  On the Studio's page `pages.js` steps it through its stages; Sadi's page has a few lines of script of its own
  for that, since it loads no shared script.
- **The picture under "Sadi has no way in"** (`sadi_locked_out()`) is one dark room, the customer's side. Sadi is
  outside it, at a barred window. Inside, the customer's agent (a small prompt) takes a job from Sadi through the
  bars, carries it to the machines and brings the results back; then Sadi leans on the bars and they hold. **The
  agent is an actor in it, never a line between Sadi and the machines** (the founder). One loop is ten seconds
  of CSS; with reduced motion it rests with the job in the agent's hands. To look at a moment of it, pause the
  animations with a negative delay.
- **"What you see"** is one card: a track drawn to scale with the four numbers on it (today, predicted, measured,
  fastest possible), and the four named under it with their values. The measured mark is the mascot (the
  founder): it travels from today and comes to rest inside the predicted ring. The figures are the hero session's, and the
  build fails if they stop matching it. The track plays when it scrolls into view; without the script it shows
  where things ended.
- **The three computers** under "How it works" carry marks in each company's own colour (`sadi_mark()`): the
  coding agents in the laptop's box, the mascot in Sadi's, and AWS, Azure, Google Cloud and Modal in the GPU
  machine's, as places such a machine may be. The laptop and the GPU machine are joined by one arrow with two heads,
  labelled "SSH": jobs and results both travel that way (the founder).
- **`sadi/trial/`** (`sadi_trial_page()`) is the form behind every "Start free trial". A trial starts by
  onboarding: a person sets the account up and writes back. The form opens the visitor's mail client with an
  email to `hello@vitalops.ai`, their answers filled in, and says so under its button. Cadmium's site does the
  same, and the founder pointed there (2026-12-13). The site has no backend. Under the form is the way to book a
  call.
- **`sadi/signin/`** (`sadi_signin_page()`) is where "Sign in" leads: a sign-in form with an email, a password,
  "Forgot password?" and "No account? Start a free trial". The founder asked for the form (2026-12-13). Sadi has
  no web console yet, so **the form sends nothing and keeps nothing**: its fields have no names, and the script
  never reads the password. Pressing "Sign in" shows that signing in on the web is not open yet, with the
  terminal sign-in (`vitalops sadi login`, and the client's own prompt). **It must never say that a password was
  wrong**, and it must never send a password anywhere. "Forgot password?" opens an email to us. When a console
  exists, the form is wired to it.

What Sadi's pages may say, beyond the rules below (the hub's `DECISIONS.md`, 2026-12-12 and 2026-12-13, and
`sadi/plan.md`):

- **Carnot is named** as the compiler Sadi uses (the founder, 2026-12-13). **Still nothing of the rest that
  stands behind Sadi:** that it works in a repository, or that our tools change after a customer's session.
- **Other companies' coding agents are named and their marks shown only as "works with".** No sentence says or
  suggests that they endorse us. The mock session is drawn in plain text, with no other company's mascot.
- **Commands are shown as they will work.** They are the client's commands from the plan. Until the client is
  released they do not run, so no button leads to an install line.
- **Figures appear only inside the mock session, the track under "What you see" (the same figures) and Carnot's
  panel**, as sample data. No prices.
- **No chip is ruled out.** Carnot probes whatever machine it is given (the founder, 2026-12-13), so the pages
  name no list of supported hardware. **Nobody is asked to send us their model.**
- **No customer names or counts that are not real.** The sign-in form is the one place where the site looks
  further along than the product is, and it is the founder's decision. It tells the truth as soon as it is used.

How Sadi's pages and the home page are dressed (the founder, 2026-12-13, who called both of these marks of a
machine-made page):

- **No small label above a heading.** No line of small capitals in a code face sits over a headline, a section
  or a card. A heading stands on its own. Where a name is needed it is set as a name, in the page's ordinary type
  and in sentence case: "Carnot, in research" on the home page, the captions inside a diagram, "Works with".
  Steps are numbered 1, 2, 3 in the same type.
- **No arrow after a link's or a button's words.** "Try Sadi" on the home page's card is a button. Arrows
  stay only where they are the drawing itself: the lines of a diagram, and the order of a model's layers in
  Carnot's panel.

Sadi's page was checked against a list of what reads as machine-made web design (2026-12-13; the list is in the
hub, `context/ai-slop-web-design.md`). What that changed, and now holds for Sadi's pages:

- **The headline is one colour.** No phrase of it is picked out in the brand colour.
- **The code face is for commands and machine output only.** Captions and labels in drawings are in the text face.
- **Whole-pixel type sizes**, and nothing meant to be read is under 12 pixels except the portrait's credit, which
  the founder asked to be small.
- **Things rest.** The session is still. The caret blinks six times and stops. The optimizations desk steps
  through its four numbers once. No easing overshoots, nothing glows or pings, no status lights on made-up
  machines. The mascot, the picture of Sadi behind bars and Carnot's panel still move: the founder asked for
  those.
- **The dark panels are one flat colour.** The Carnot curve is their only ornament. The diagram's boxes sit on
  the page, not inside another box, and there is no rule between sections.
- **The steps are the client's real commands** (`commands.py` on Carnot's branch `sadi`): `login` is step 1's
  second line, `job submit` is step 3's. `install` writes a skill for Claude Code or Codex only, and step 1 says so.
- **Each claim once.** A heading says what its section is; its lede adds to it.
- **What ships carries no notes.** The build strips comments from `assets/css/pages.css` and from the scripts in
  the bare pages. Write notes as before; they stay in `src/`.
- **Sadi's pages have their own picture for link previews**, `assets/og-sadi.png`, drawn from
  `src/tools/og-sadi.html` (how is in that file). The site-wide `og.png` still describes older products.
- **Phone:** things to tap are about 44 pixels tall. At the top of Sadi's page the bar's "Start free trial" is
  quiet, since the first screen has its own; it fills once the page scrolls.

The trial page (`sadi_trial_page()`), as the founder asked for it on 2026-12-13:

- **It fits one window without scrolling**, and so does the sign-in page, from about 600 pixels of height up at
  laptop widths. The spacing of both pages is written in terms of `--sy`, a length that runs from 0 on a short
  window to 300px on a tall one (`pages.css`, beside the form's rules). The form has no line about the mail
  client under its button (the founder cut it; the panel after pressing says an email has opened). A page in one
  column (a phone) scrolls and keeps the roomy
  sizes. Anything added to the form or the left column has to be paid for: measure the page at 1280 by 600.
- **"Or talk to us first"** is a card under the left column's text, with a "Book a call" button; on a phone it
  comes after the form. Its right side is one centred column, as the founder laid it out: Abhijith's photo
  popping out of the card's top edge, then "Abhijith Neil Abraham" and "CEO, VitalOps Inc" in two lines (his
  wording for the role and the company), then the button. The card's text is one short sentence: the founder
  found the page heavy with text, so the longer paragraph was cut. On a phone the photo sits inside the card, beside the
  name (2026-12-13; the booking link is
  his): `assets/abhijith-face.webp`, cut from the portrait the founder gave a link to. A first try, cut from the
  talk photo on the old About page, he called a bad photo.
- **The coding agent** is picked from chips with each agent's mark (`SADI_AGENTS`, the same list as the "Works
  with" row), and another one can be written in the "Other" field beside them. Picking a chip clears the field,
  typing in the field clears the chips, and a second click on a chip clears it.
- **The address.** A grey line under "Work email" says a work or school address has a better chance of a trial.
  An address at a domain anyone can sign up at (`OPEN_MAIL`, whole domains only) is still accepted: the line
  turns amber, and the mascot frowns and shakes its head once.
- **The account is a VitalOps account**, not a Sadi account. The page says no more about it than the name: a
  sentence on later services was cut as too much talk (the founder, 2026-12-13).
- **The bar** says "Already have an account? Sign in".

**The app** (`app_page()`, `/app/`, styles prefixed `ap-`) is what a customer sees after signing in. It began as a
mock (2026-12-13) and was hooked up to Sadi's server the same day, when the server went up as one deployment,
prod (the hub's DECISIONS.md, 2026-12-13). The rules that hold for it:

- **Its look is minimal**, at the founder's word: "too boxy. we want it to be very minimal yet modern. like the
  claude app". No cards and no borders. Two flat tones, the side bar and the page. One centred column. A row
  shows a soft background only under the pointer. A session reads as a conversation: the agent's messages in a
  soft bubble at the right, Sadi's as plain text beside the small mascot. The only line drawn is the hairline
  over a row in Settings. A confirmation is a dialog. The side bar holds two places (Sessions, Set up), the
  recent sessions, and the account's row at its foot; it folds away, and on a phone it is a drawer.
- **The account's row opens a menu** (the founder: "instead of the sign out button right there, lets have a
  proper user menu"): the address, Settings, Contact us (an email to us) and Sign out. Settings is reached from
  the menu and is not in the side bar's list. The menu closes on a click outside it and on Escape, and the arrow
  keys move through it.
- **Sign-in is Amazon Cognito's, called from the browser with no library** (`SADI_COG_JS` in `pages.py`). The
  sign-in page sends the address and password to Cognito alone. A first sign-in with the invitation's temporary
  password asks for a password of one's own. Only Cognito's refresh token is kept, in the tab's session storage
  (`vo-rt`); the app trades it for an ID token held in memory and sends that to the server. "Sign out" revokes the
  refresh token. A person signs in only if the staff added them (`admin.py person add` on the server).
- **No secret is in the code.** The page's settings (`SADI_API`, `SADI_COGNITO` in `pages.py`) are the server's
  address and Cognito's public app client, which has no secret of its own.
- **The client's token is made on the set-up view**, at the founder's word (2026-12-13): one token lives at a
  time, and making one ends the last, after a confirmation. The server makes it (`POST /v1/token`); the page shows
  it once and drops it when the person leaves the view.
- **A key goes to the server and nowhere else.** The dialog sends the name, the provider and the key in one call;
  the server tries the key before keeping it. The box is emptied as it is sent and the page keeps no copy.
- **Sessions and deletions hold only what the server's calls can give a customer's page** (the hub's
  `sadi/plan.md`, "The wire"): sessions with when each began and was last used, a session's log, and the two
  deletions with the 30-day promise. A session's title is the first message of its log, since the server's list
  has no name for a session.
- **The API keys page** shows several keys, each from a provider (Anthropic is the only one), a subset of them
  active, tried from the top down when a call fails; and a record of what each was used for, with cost, tokens,
  calls, errors and refusals, by key, by provider and over time. The script is `src/app_keys.js`, which
  `pages.py` puts inside the app's script. Its numbers come from `GET /v1/keys` and `GET /v1/usage` (by key, by
  day at the viewer's midnight, 150 days). The cost is the server's estimate at list prices, whole, so the chart
  has no split of cost by kind.
- **`/carnot/`** (2026-12-13, the founder: "need vitalops.ai/carnot - lift copy and content from studio page + be
  creative") is `carnot_page()`: the Studio's panel of Carnot at work, the home page's three drawings, the lines
  on cimo and scramjit, the story of the name with the computed Carnot cycle, and four questions. It says Carnot is
  in research and is used today through Sadi. The home page, Sadi's page and every footer link to it.
- **The chart's rules**: one stacked bar a period, colours in a fixed order that stay with
  a key whatever its place, a legend whose entries switch a series off, a tooltip on hover and on the arrow keys,
  the same numbers as a table, and a download. The eight colours passed the colour check against a white page
  (run 2026-12-13); four of them are below 3:1 against white, which is why the legend, the table and the tooltip
  name every series. A provider's logo is not shown: its name is.
- **It is not for search engines**: `noindex`, out of the sitemap, and linked from nowhere but the sign-in.
- **The server accepts the page's calls from `https://vitalops.ai` alone** (CORS), so the app works only from the
  live site; a copy served from `localhost` is refused.
- An icon the script draws must also appear in the page's HTML, or the build leaves it out of the page's sprite.

**The mascot's eyes** (`SADI_EYES_JS`, on every page that draws the mascot in full: the home page, Sadi's page and
the two form pages). They follow the pointer, stay on it two seconds after it stops, then come back to the
visitor. On a form they rest on the end of what is being typed. **Swish the pointer about and it goes dizzy**:
spirals for eyes and a wobble for about three seconds. The measure is a leaky count of the pointer's travel, so
an ordinary sweep across the page does not set it off. **It never looks at a password field** (the eyes turn up
and away), and the script reads neither that field's text nor its length. The brows and the spirals are drawn
only in the full-size mascot (`sadi_flame(big=True)`), hidden until wanted. Nothing moves when the visitor asks
for less motion.

The Studio's page and the pages that are not built keep their older dress.

## What the copy may say

The site sells the product as it will be, in the present tense. Engine names behind the product (vLLM, SGLang),
build status, and "today / planned" splits stay in the hub (`vitalops/hq`, OFFERING.md). No invented results,
figures or customers; sample data inside a mock screen is fine. The guarantee line ("If we don't beat your baseline, you
don't pay.") is off the site since 2026-12-13: the founder took it down, since there is no longer a discovery phase
in which a baseline is agreed. Do not bring it back without his word. Write copy through the checklist in `src/tools/llm_tells_checklist.md`.
