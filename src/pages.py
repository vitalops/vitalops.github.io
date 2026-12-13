"""Every page of the site, laid out from the parts site.py and app.py make.

build.py runs the spliced module (the screens, the site and app styles, the playback and carousel
scripts) and hands its globals to build(). Shared CSS and JS are written once under assets/ with a
content hash on the link, so a change reaches browsers instead of being served from cache.
Copy lives here; the content of each mock screen lives in app.py (and SCREEN_PLAN below)."""
from urllib.parse import quote
import hashlib, html as H, json, math, os, re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = "https://calendly.com/abhijith-vitalops/30min"
MAIL = "hello@vitalops.ai"
# The trial form on sadi/trial/ opens the visitor's mail client with an email to MAIL, their answers filled in,
# as the form on Cadmium's site does (the founder pointed there, 2026-12-13). The site has no backend. If one is
# ever wanted, put its address here and the form sends its fields there as JSON instead.
TRIAL_POST = ""
G = {}

def ic(name, cls=""):
    return G["ic"](name, cls)

def lg(slug, cls=""):
    return G["lg"](slug, cls)

# ───────────────────────── catalogue ─────────────────────────
PRODUCTS = {
 "plan":     dict(name="Plan", icon="gauge", short="Capacity and hardware planning"),
 "optimize": dict(name="Optimize", icon="zap", short="Agentic inference optimisation"),
 "sim":      dict(name="Sim", icon="cpu", short="Kernel work without a GPU"),
 "serve":    dict(name="Serve", icon="server", short="Model serving and monitoring"),
 "edge":     dict(name="Edge", icon="smartphone", short="On-device models and training"),
 "fleet":    dict(name="Fleet", icon="bot", short="Agent fleets on your GPUs"),
}
SOLUTIONS = {
 "llm-apis":   dict(name="LLM products and APIs", icon="message-square", short="Chat, copilots and model APIs"),
 "agents":     dict(name="AI agents", icon="workflow", short="Long prefixes, sub-agents, tool calls"),
 "multimodal": dict(name="Vision and multimodal", icon="image", short="VLMs, documents, speech"),
 "robotics":   dict(name="Robotics and devices", icon="scan", short="Models that run in the field"),
 "gpu-clouds": dict(name="GPU clouds", icon="cloud", short="More tokens per GPU you rent out"),
 "on-prem":    dict(name="Regulated and on-prem", icon="shield-check", short="Air-gapped, in your data centre"),
}
DEMOS = {
 "planner":  ("Capacity planner", "GPUs needed, latency and cost per million tokens for a model, a GPU and a traffic level.", "gauge"),
 "batching": ("Batching simulator", "A simulated model server under static, continuous and chunked-prefill scheduling.", "layers"),
 "quant":    ("Quantisation lab", "FP8, INT8, INT4 and NVFP4 rounding error on a layer with outlier channels.", "boxes"),
 "specdec":  ("Speculative decoding", "Draft-and-verify decoding against the plain decoder, with the expected speed-up per draft length.", "zap"),
 "edgefit":  ("Edge fit", "Whether a model fits the memory of a Jetson, a phone or a Raspberry Pi, and at what speed.", "smartphone"),
 "kernel":   ("Kernel lab", "Occupancy, register pressure and achievable bandwidth, per GPU architecture.", "cpu"),
}

# ───────────────────────── shell ─────────────────────────
def asset(path):
    """Link to a file under the repo root with a content hash, so browsers refetch it when it changes."""
    h = hashlib.sha1(open(os.path.join(ROOT, path), "rb").read()).hexdigest()[:10]
    return f"{path}?v={h}"

def head(title, desc, root, url, jsonld="", og="og.png", noindex=False):
    css = "".join(f'<link rel="stylesheet" href="{root}{asset(p)}">' for p in ("assets/css/vo.css", "assets/css/pages.css"))
    return f"""<!DOCTYPE html>
<html lang="en" style="color-scheme:light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light">
<title>{title}</title>
<meta name="description" content="{H.escape(desc)}">
<link rel="canonical" href="https://vitalops.ai/{url}">
<meta name="theme-color" content="#f5f6fa">{'<meta name="robots" content="noindex">' if noindex else ""}
<link rel="icon" type="image/svg+xml" href="{root}assets/vo-mark.svg">
<link rel="icon" type="image/png" sizes="32x32" href="{root}assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="{root}assets/icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="{root}assets/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="VitalOps">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:url" content="https://vitalops.ai/{url}">
<meta property="og:image" content="https://vitalops.ai/assets/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@vitalopsai">
<meta name="twitter:image" content="https://vitalops.ai/assets/{og}">
{jsonld}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
{css}
</head>
<body>
"""

def drop(label, root, items, base, cur, foot=""):
    rows = []
    for k, it in items.items():
        on = ' class="is-current" aria-current="page"' if cur == f"{base}/{k}" else ""
        rows.append(f'<a href="{root}{base}/{k}/"{on}><span class="ni">{ic(it["icon"])}</span><b>{it["name"]}</b><span>{it["short"]}</span></a>')
    on = " is-current" if (cur or "").startswith(base + "/") else ""
    return (f'<div class="nav-drop"><button class="nav-drop-btn{on}" type="button" aria-expanded="false">{label}{ic("chevron-down", "chev")}</button>'
            f'<div class="nav-panel">{"".join(rows)}{foot}</div></div>')

def nav(root, cur):
    def link(href, text):
        return f'<a class="nav-a" href="{root}{href}">{text}</a>'
    return f"""<header class="vnav" id="top"><a class="skip" href="#main">Skip to content</a><div class="wrap vnav-in">
  <a class="logo" href="{root or './'}" aria-label="VitalOps home"><svg aria-hidden="true"><use href="#vo-logo"/></svg>VitalOps</a>
  <nav class="nav-links" id="navLinks" aria-label="Main">
    {link("studio/", "Inference Studio")}
    {link("studio/#tour", "Walkthrough")}
    {link("studio/#how", "How it works")}
    {link("studio/#stack", "The stack")}
  </nav>
  <div class="nav-act">
    <button class="nav-burger" id="navToggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="navLinks"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    <a class="btn btn-p btn-sm" href="{BOOK}" target="_blank" rel="noopener">{ic("calendar")}<span>Book a walkthrough</span></a>
  </div>
</div></header>"""

def footer(root):
    return f"""<footer class="vfoot"><div class="wrap">
  <div class="foot-grid">
    <div class="foot-brand"><a class="logo" href="{root or './'}"><svg aria-hidden="true"><use href="#vo-logo"/></svg>VitalOps</a>
      <p>Compilers for software that is fast and correct, and inference for open-weight models.</p>
      <p class="foot-soc"><a href="https://github.com/vitalops" target="_blank" rel="noopener" aria-label="GitHub">{lg("github")}</a><a href="https://x.com/vitalopsai" target="_blank" rel="noopener" aria-label="X">X</a><a href="mailto:{MAIL}">{MAIL}</a></p></div>
    <div><h4>Inference Studio</h4><a href="{root}studio/">Overview</a><a href="{root}studio/#tour">Walkthrough</a><a href="{root}studio/#stack">The stack</a></div>
    <div><h4>Open source</h4><a href="{root}oss/">vitalops CLI</a><a href="https://www.cimo.dev" target="_blank" rel="noopener">cimo</a><a href="https://www.scramjit.dev" target="_blank" rel="noopener">scramjit</a></div>
    <div><h4>Company</h4><a href="{BOOK}" target="_blank" rel="noopener">Book a review</a><a href="mailto:{MAIL}">Contact</a></div>
  </div>
  <p class="foot-legal">© <span id="yr">2026</span> VitalOps Inc · vitalops.ai</p>
</div></footer>"""

CTA_DEFAULT = ("Tell us what you need the model to do",
               "Send us the model, the hardware and your target, whether that's tokens per second, latency, memory or cost. In a 30-minute call we'll tell you whether we think it's doable and roughly what it would take.")
def cta(h2=None, lede=None):
    h2, lede = h2 or CTA_DEFAULT[0], lede or CTA_DEFAULT[1]
    return f"""<section class="cta2" id="contact"><div class="wrap cta2-in">
  <div class="cta2-copy"><span class="k">Get started</span><h2>{h2}</h2><p class="lede">{lede}</p>
    <div class="hero-cta"><a class="btn btn-p" href="{BOOK}" target="_blank" rel="noopener">{ic("calendar")}Book a walkthrough</a><a class="btn btn-s" href="mailto:{MAIL}">{ic("send")}{MAIL}</a></div></div>
  <ol class="cta2-steps">
    <li><b>{ic("calendar")}Walkthrough</b><span>A 30-minute call. We show the Studio and you tell us what you run.</span></li>
    <li><b>{ic("cpu")}Connect</b><span>One machine and one model. You see where the time goes.</span></li>
    <li><b>{ic("package")}Build</b><span>Your agent applies the first build.</span></li>
  </ol>
</div></section>"""

def jsonld(faqs=()):
    org = {"@type": "Organization", "@id": "https://vitalops.ai/#org", "name": "VitalOps", "legalName": "VitalOps Inc",
           "url": "https://vitalops.ai/", "logo": "https://vitalops.ai/assets/icon-512.png", "email": MAIL,
           "sameAs": ["https://github.com/vitalops", "https://x.com/vitalopsai"]}
    graph = [org]
    strip = lambda x: H.unescape(re.sub(r"<[^>]+>", "", x)).strip()
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"

def faq(items, title="Questions", h2="What engineering teams ask us"):
    qs = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)
    return f'<section class="faq"><div class="wrap"><span class="k">{title}</span><h2 style="margin:12px 0 20px">{h2}</h2>{qs}</div></section>'

PAGES = []
BARE = set()   # pages whose scripts ask for no icons: each carries only the icons it shows
def page(path, title, desc, cur, body, faqs=(), demos=(), cta_args=None, ctaband=True, bare=False, og="og.png", noindex=False):
    root = "../" * path.count("/") if path else ""
    if bare:   # the vision page: its own light header and footer, no site nav, no scripts
        out = head(title, desc, root, path, jsonld(faqs), og, noindex) + G["DEFS"] + "__SPRITE__" + bare_top(root, cur)
        out += '\n<main id="main" tabindex="-1">\n' + body.replace("{R}", root) + "\n</main>\n" + bare_foot(root, cur) + "\n</body>\n</html>\n"
        # CODE-18: the notes in the page's scripts are for whoever edits this file, not for the page
        out = re.sub(r"<script>.*?</script>", lambda m: re.sub(r"/\*.*?\*/\s*", "", m.group(0), flags=re.S), out, flags=re.S)
        PAGES.append((path, out)); BARE.add(path); return
    out = head(title, desc, root, path, jsonld(faqs)) + G["DEFS"] + "__SPRITE__" + nav(root, cur)
    out += '\n<main id="main" tabindex="-1">\n' + body.replace("{R}", root) + (faq(faqs) if faqs else "") + (cta(*(cta_args or ())) if ctaband else "") + "\n</main>\n" + footer(root)
    js = ["assets/js/site.js", "assets/js/play.js"] + (["assets/js/hw.js", "assets/js/lab-shell.js"] if demos else []) + [f"assets/js/lab-{d}.js" for d in demos]
    out += "".join(f'\n<script src="{root}{asset(j)}"{" defer" if "lab-" in j or "hw.js" in j else ""}></script>' for j in js) + "\n</body>\n</html>\n"
    PAGES.append((path, out))

def own_sprite(sprite, out):
    """The sprite cut down to the icons and marks this page refers to. Only for pages where no script asks for an
    icon later. It keeps another page's marks out of this page's source."""
    used = set(re.findall(r'href="#([il]-[a-z0-9-]+)"', out))
    cut = re.sub(r'<symbol id="([^"]+)".*?</symbol>', lambda m: m.group(0) if m.group(1) in used else "", sprite, flags=re.S)
    return re.sub(r"\n{2,}", "\n", cut)

def write_all():
    sprite = G["sprite"]()
    for path, out in PAGES:
        d = os.path.join(ROOT, path)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(out.replace("__SPRITE__", own_sprite(sprite, out) if path in BARE else sprite))
    print("pages", len(PAGES))

# ───────────────────────── page parts ─────────────────────────
def sec_head(k, h2, lede="", cls=""):
    return f'<div class="sh-head {cls}"><span class="k">{k}</span><h2>{h2}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>'

def phero(photo, k, h1, lede, metrics, ctas=None, pos="center", shot=""):
    ctas = ctas if ctas is not None else [("btn-w", BOOK, "Book an inference review", "calendar", True)]
    cb = "".join(f'<a class="btn {c}" href="{h}"{" target=_blank rel=noopener" if ext else ""}>{ic(i) if i else ""}{t}</a>' for c, h, t, i, ext in ctas)
    ms = "".join(f'<div class="pm"><b>{v}</b><span>{l}</span></div>' for v, l in metrics)
    grid = " has-shot" if shot else ""
    return f"""<section class="phero{grid}"><div class="phero-bg" style="background-image:url('{{R}}assets/photos/{photo}.webp');background-position:{pos}"></div>
  <div class="wrap phero-in"><div class="phero-copy"><span class="k">{k}</span><h1>{h1}</h1><p class="lede">{lede}</p><div class="hero-cta">{cb}</div></div>{f'<div class="phero-shot">{shot}</div>' if shot else ""}</div>
  {f'<div class="wrap"><div class="pms">{ms}</div></div>' if metrics else ""}
</section>"""

_row_i = [0]
def row(no, title, para, fig, bullets, link=None, flip=None):
    if flip is None:
        flip = _row_i[0] % 2 == 1; _row_i[0] += 1
    li = "".join(f"<li>{ic(i)}<span>{t}</span></li>" for i, t in bullets)
    a = f'<a class="more" href="{link[0]}">{link[1]}{ic("arrow-up-right")}</a>' if link else ""
    return f"""<article class="step{" flip" if flip else ""}"><div class="wrap bleed{" l" if flip else ""}"><div class="split">
  <div class="step-copy"><div class="step-no">{no}</div><h3>{title}</h3><p>{para}</p><ul class="chg">{li}</ul>{a}</div>
  <div class="step-shot">{fig}</div></div></div></article>"""

def lab_block(keys, k=None, h2=None, lede=None, id_=None, gpu="h100"):
    """One demo shell with a tab per key (a string or a list); the hardware carousel is the selector."""
    keys = [keys] if isinstance(keys, str) else list(keys)
    t, d, i = DEMOS[keys[0]]
    return f"""<section class="labsec" id="{id_ or 'demo-' + keys[0]}"><div class="wrap">
  <div class="labsec-head"><div><span class="k">{ic("play")}{k or "Live demo"}</span><h2>{h2 or t}</h2><p class="lede">{lede or d}</p></div></div>
  <div class="lab" data-lab-shell data-tabs="{','.join(keys)}" data-gpu="{gpu}"><noscript><p class="lab-ns">This demo needs JavaScript.</p></noscript></div>
</div></section>"""

PRODUCT_PHOTO = {"plan": "racks-art", "optimize": "racks-teal", "sim": "racks-dark", "serve": "gpu-cluster", "edge": "jetson-board", "fleet": "aisle-white"}
def cards(items, base, root="{R}", cls="pcards"):
    def pic(k):
        if base != "products":
            return ""
        return (f'<span class="pc-pic"><span class="pc-ph" style="background-image:url(\'{root}assets/photos/{PRODUCT_PHOTO[k]}.webp\')"></span>'
                f'<img src="{root}assets/screens/{k}.webp" alt="" loading="lazy" width="1132" height="708"></span>')
    return f'<div class="{cls}">' + "".join(
        f'<a class="pcard{" has-pic" if base == "products" else ""}" href="{root}{base}/{k}/">{pic(k)}<span class="pc-body"><span class="pc-i">{ic(v["icon"])}</span><b>{v["name"]}</b><span>{v.get("blurb", v["short"])}</span></span><em>{ic("arrow-up-right")}</em></a>'
        for k, v in items.items()) + "</div>"

def chips(items):
    return '<div class="chips2">' + "".join(f'<span>{lg(s) if s else ""}{t}</span>' for t, s in items) + "</div>"

LOGOS = [("NVIDIA", "nvidia"), ("AMD", "amd"), ("Apple silicon", "apple"), ("Qualcomm", "qualcomm"), ("Arm", "arm"), ("Raspberry Pi", "raspberrypi"),
         ("PyTorch", "pytorch"), ("Hugging Face", "huggingface"), ("Kubernetes", "kubernetes"), ("Llama", "meta"), ("Qwen", "qwen"), ("DeepSeek", "deepseek"), ("Mistral", "mistralai"), ("Gemma", "google")]
def logo_strip(title="Hardware and software we support"):
    items = "".join(f"<span>{lg(s)}{t}</span>" for t, s in LOGOS)
    return f'<section class="logos"><div class="wrap"><p>{title}</p><div class="logo-row"><div class="logo-track">{items}{items.replace("<span>", "<span aria-hidden=\"true\">")}</div></div></div></section>'

# ───────────────────────── lifecycle ─────────────────────────
def vig(k):
    """A small animated picture of each stage's work, drawn to match its title."""
    if k == "plan":
        bars = "".join(f'<g class="pb pb{i}"><text x="14" y="{30 + i * 26}">{n}</text><rect class="tr" x="58" y="{21 + i * 26}" width="150" height="12" rx="3"/><rect class="fl" x="58" y="{21 + i * 26}" width="{w}" height="12" rx="3"/><text class="v" x="{66 + w}" y="{31 + i * 26}">{c}</text></g>'
                       for i, (n, w, c) in enumerate((("L40S", 132, "$0.61"), ("H100", 92, "$0.31"), ("H200", 70, "$0.24"), ("B200", 84, "$0.27"))))
        return f'<svg viewBox="0 0 260 130" class="vg vg-plan" aria-hidden="true">{bars}<path class="ck" d="M232 73l5 5 9-10"/><text class="cap" x="14" y="124">$ per 1M tokens at peak traffic</text></svg>'
    if k == "optimize":
        pts = [(18, 92), (64, 92), (64, 70), (108, 70), (108, 62), (156, 62), (156, 38), (206, 38), (206, 26), (246, 26)]
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        dots = "".join(f'<circle class="od od{i}" cx="{x}" cy="{y}" r="3.5"/>' for i, (x, y) in enumerate(((64, 70), (108, 62), (156, 38), (206, 26))))
        return (f'<svg viewBox="0 0 260 130" class="vg vg-opt" aria-hidden="true"><line class="floor" x1="14" y1="106" x2="250" y2="106"/><text class="cap fl" x="250" y="102" text-anchor="end">accuracy floor</text>'
                f'<path class="ol" d="{d}"/>{dots}<g class="rej"><circle cx="132" cy="114" r="3.5"/><text x="140" y="118">int4 · below floor</text></g><text class="cap" x="14" y="16">tok/s · 1,840 → 6,120</text></svg>')
    if k == "deploy":
        return ('<svg viewBox="0 0 260 130" class="vg vg-dep" aria-hidden="true"><text class="cap" x="14" y="22">traffic · prod-a</text>'
                '<rect class="tr" x="14" y="34" width="232" height="22" rx="4"/><rect class="nw" x="14" y="34" width="232" height="22" rx="4"/>'
                '<g class="lbl"><text class="l1" x="20" y="49">canary 10%</text><text class="l2" x="20" y="49">50%</text><text class="l3" x="20" y="49">100% · promoted</text></g>'
                '<g class="ck3"><rect x="14" y="74" width="232" height="40" rx="6" class="box"/><text x="26" y="92">TTFT p99</text><text class="v" x="234" y="92" text-anchor="end">−41%</text><text x="26" y="106">error rate</text><text class="v" x="234" y="106" text-anchor="end">0.02% (=)</text></g></svg>')
    # operate
    return ('<svg viewBox="0 0 260 130" class="vg vg-run" aria-hidden="true"><text class="cap" x="14" y="16">TTFT p99 · ms</text><line class="slo" x1="14" y1="44" x2="250" y2="44"/><text class="cap fl" x="250" y="40" text-anchor="end">SLO 400</text>'
            '<g class="scroll"><path class="ln" d="M0 84 L20 80 L40 86 L60 78 L80 82 L100 76 L120 30 L140 26 L160 34 L180 80 L200 84 L220 78 L240 82 L260 80 L280 84 L300 80 L320 86 L340 78 L360 82 L380 76 L400 84 L420 80 L440 86 L460 78 L480 82 L500 80 L520 84"/></g>'
            '<g class="alert"><circle cx="140" cy="26" r="5"/><text x="150" y="22">alert · prefix hit 71% → 44%</text></g><g class="fix"><rect x="14" y="98" width="232" height="22" rx="5"/><text x="24" y="113">fix proposed · chunked prefill · canary 10%</text></g></svg>')

STAGES = [
 dict(k="plan", n="01", t="Plan", h="Choose the hardware", photo="racks-art",
      d="We simulate your traffic on each GPU type you're considering and price the result. You can compare options on latency and cost per million tokens before committing to a purchase or a cloud contract.",
      dl=["GPU type and count per SLO", "Cost per million tokens by option", "Buy-versus-rent break-even", "Headroom for next year's traffic"],
      res=[("−38%", "hardware spend against the first quote"), ("±8%", "forecast against measured throughput")], prods=["plan", "sim"]),
 dict(k="optimize", n="02", t="Optimise", h="Tune the model and server", photo="racks-teal",
      d="We try changes to the serving engine, quantisation, scheduling, speculative decoding and kernels on your target GPU. Each change is checked against your eval set, and the best configuration is saved as a bundle that can be rerun.",
      dl=["Verified configuration bundle", "Custom kernels, SASS-checked", "Eval report against your floor", "Draft model trained on your traffic"],
      res=[("3.3×", "throughput on the same GPUs"), ("0", "points below your accuracy floor")], prods=["optimize", "sim"]),
 dict(k="deploy", n="03", t="Deploy", h="Roll it out", photo="gpu-cluster",
      d="The bundle is deployed to VitalOps Cloud, your cloud or your data centre as a canary, with one-click rollback. For devices, the model is exported and signed for each target. Production runs the same configuration that was benchmarked.",
      dl=["OpenAI-compatible endpoints", "Canary rollouts and rollback", "Device exports: GGUF, MLX, ExecuTorch, TensorRT", "Signed over-the-air updates"],
      res=[("Seconds", "to roll back a release"), ("1", "endpoint for every model you run")], prods=["serve", "edge"]),
 dict(k="operate", n="04", t="Operate", h="Monitor and adjust", photo="racks-dark",
      d="Monitoring tracks time to first token, tokens per second, KV-cache hit rate, cost per million tokens and output quality. When something gets worse it suggests a fix, which goes back through tuning. Agent workloads get their own scheduling.",
      dl=["Inference-native dashboards and alerts", "Alerts with a proposed fix", "Continuous re-optimisation", "Capacity checks before a launch"],
      res=[("< 1 h", "from a regression to a proposed fix"), ("−69%", "cost per million tokens over a year")], prods=["serve", "fleet"]),
]
def lifecycle():
    rail = "".join(f'<button class="lc-card{" on" if i == 0 else ""}" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="lc-{s["k"]}" id="lct-{s["k"]}"><span class="lc-vig">{vig(s["k"])}</span><span class="lc-t"><i>{s["n"]}</i><b>{s["t"]}</b><em>{s["h"]}</em></span></button>' for i, s in enumerate(STAGES))
    panels = []
    for i, s in enumerate(STAGES):
        dl = "".join(f"<li>{x}</li>" for x in s["dl"])
        res = "".join(f"<li><b>{v}</b><span>{l}</span></li>" for v, l in s["res"])
        pr = "".join(f'<a href="{{R}}products/{p}/"><span class="pc-i">{ic(PRODUCTS[p]["icon"])}</span><b>{PRODUCTS[p]["name"]}</b><span>{PRODUCTS[p]["short"]}</span></a>' for p in s["prods"])
        panels.append(f"""<div class="lc-panel" id="lc-{s["k"]}" role="tabpanel" aria-labelledby="lct-{s["k"]}"{"" if i == 0 else " hidden"}>
  <div class="lc-a"><div class="lc-ph" style="background-image:url('{{R}}assets/photos/{s["photo"]}.webp')"></div><h3>{s["h"]}</h3><p>{s["d"]}</p></div>
  <div class="lc-b"><h4>Deliverables</h4><ul class="lc-dl">{dl}</ul></div>
</div>""")
    return f"""<section class="life" id="lifecycle"><div class="wrap">
  {sec_head("How it fits together", "From buying hardware to running in production", "Click a stage to see what it produces.")}
  <div class="lc"><div class="lc-rail" role="tablist" aria-label="Lifecycle stages">{rail}</div>{"".join(panels)}</div>
</div></section>"""

# ───────────────────────── the Plan screen ─────────────────────────
def screen_plan():
    g = G
    g["NAV"]["plan"] = [("Plan", ["Scenarios*", "Traffic", "Catalogue", "Reports"]), ("Optimize", ["Runs", "Models", "Bundles"]), ("Serve", ["Pools", "Monitoring"]), ("Fleet", ["Agents", "GPUs"])]
    g["NAV_ICON"].update({"Scenarios": "git-branch", "Traffic": "activity", "Catalogue": "database", "Reports": "file-text"})
    g["NAV_COUNT"]["Scenarios"] = "7"
    stat, st, ab, mb, bh, evt, gpu_t, model = g["stat"], g["st"], g["ab"], g["mb"], g["bh"], g["evt"], g["gpu_t"], g["model"]
    tb, CBX, CBH, RA, RAH = g["toolbar"], g["CBX"], g["CBH"], g["RA"], g["RAH"]
    fc = g["line_chart"](640, 122, (0, 24), [dict(cls="brand", pts=[(0, 120), (3, 150), (6, 190), (9, 240), (12, 300), (15, 340), (18, 380), (21, 410), (24, 420)], area=True)], (0, 500),
                         [(0, "0"), (200, "200"), (400, "400")], [(0, "now"), (6, "+6 mo"), (12, "+12"), (18, "+18"), (24, "+24")],
                         markers=[dict(x=12, y=300, label="launch in EU · +40%", step=2, dy=-8), dict(x=24, y=420, label="peak 420 req/s", step=4, cls="hi", anchor="end", dy=-8)])
    E = H.escape
    main = f"""
<div class="ph"><div><div class="crumb">Plan {ic("chevron-right")} Scenarios</div><p class="t1">support-assistant · 2027 <span class="mu">Qwen3-32B · fp8 · TTFT p99 &lt; 400 ms</span></p></div><div class="actions">{ab("Compare","columns-3")}{ab("New scenario","plus","pri")}</div></div>
<div class="ptabs"><span class="on">Options</span><span>Traffic</span><span>What-ifs <em>4</em></span><span>Assumptions</span></div>
<div class="stats">{stat("Peak forecast","420 req/s","+250% in 24 months","up")}{stat("Recommended","12× H200","3 nodes · reserved 1 yr","ok",count=False)}{stat("Cost per 1M tokens","$0.24","was $0.39 on the quote","ok")}{stat("TTFT p99 at peak","310 ms","SLO 400 ms","ok")}</div>
<div class="pane">
  <div>
    <div class="blk">
      {tb(["All options*","Meets SLO","Within budget"],"GPU, cloud, region…")}
      <table class="tbl">
        <tr><th>Option</th><th class="n">GPUs</th><th class="n">tok/s/GPU</th><th class="n">TTFT p99</th><th class="n">$/month</th><th class="n">$/1M</th><th>Verdict</th>{RAH}</tr>
        <tr><td>{gpu_t("H100 · on-demand")}</td><td class="n">16</td><td class="n count">3,060</td><td class="n">355 ms</td><td class="n">$58,400</td><td class="n">$0.39</td><td>{st("warn","Over budget")}</td>{RA}</tr>
        <tr data-step="1"><td>{gpu_t("L40S · reserved")}</td><td class="n">40</td><td class="n count">1,180</td><td class="n">520 ms</td><td class="n">$41,800</td><td class="n">$0.61</td><td>{st("bad","Misses SLO")}</td>{RA}</tr>
        <tr data-step="2"><td>{gpu_t("MI300X · reserved", "amd")}</td><td class="n">10</td><td class="n count">4,410</td><td class="n">330 ms</td><td class="n">$39,900</td><td class="n">$0.27</td><td>{st("ok","Meets SLO")}</td>{RA}</tr>
        <tr data-step="3"><td>{gpu_t("B200 · buy, 3 yr")}</td><td class="n">8</td><td class="n count">6,900</td><td class="n">240 ms</td><td class="n">$44,100</td><td class="n">$0.27</td><td>{st("ok","Meets SLO")}</td>{RA}</tr>
        <tr data-step="4" class="sel"><td>{gpu_t("H200 · reserved")}</td><td class="n">12</td><td class="n count">4,980</td><td class="n">310 ms</td><td class="n">$36,200</td><td class="n">$0.24</td><td data-before='{E(st("ok","Meets SLO"))}'>{st("brand","Recommended")}</td>{RA}</tr>
      </table>
    </div>
    <div class="blk">{bh("Peak requests per second · forecast","24 months",("maximize-2",))}{fc}</div>
  </div>
  <aside class="side">
    <div class="sh"><b>12× H200 · reserved</b><span class="ibtn">{ic("external-link")}</span></div>
    <div class="kv"><b class="dt">Parallelism</b><span class="dd">TP 2 · 6 replicas</span><b class="dt">Bundle</b><span class="dd">run-8841 · fp8 + EAGLE-3</span><b class="dt">KV cache / GPU</b><span class="dd">96 GB · 71% at peak</span><b class="dt">Power</b><span class="dd">8.4 kW per node</span><b class="dt">Headroom</b><span class="dd">+22% at peak</span></div>
    <div class="sh2">Buy versus rent</div>
    <div class="hb"><span>Reserved 1-yr</span><i><b class="grow" style="width:62%"></b></i><em>$434k</em></div>
    <div class="hb"><span>Buy B200 · 3-yr</span><i><b class="grow" style="width:76%"></b></i><em>$529k</em></div>
    <div class="hb"><span>On-demand H100</span><i><b class="grow" style="width:100%"></b></i><em>$701k</em></div>
    <div class="ai" data-step="5"><b>{ic("sparkles")}Recommendation</b>Reserve 12× H200 for a year; buying only breaks even at month 19 at this growth. Re-plan after the EU launch.</div>
    <div class="acts" data-step="5">{mb("Export plan","download","pri",act=True)}{mb("Share","share-2")}</div>
  </aside>
</div>"""
    return g["screen"]("fig-plan", "localhost:8080/plan/scenarios/support-assistant-2027", "plan", "7 scenarios · catalogue 2026-10", main,
                       done="✓ Exported", toast="plan-support-assistant-2027.pdf · 12× H200 · $0.24 per 1M tokens",
                       label="Plan: hardware options for a traffic forecast, each simulated and priced, with a recommended configuration and buy-versus-rent costs", foot_icon="database")

# ───────────────────────── products ─────────────────────────
def P(key):
    return PRODUCTS[key]

def product_pages():
    g = G
    SP = screen_plan()
    data = {
     "plan": dict(photo="racks-art", k="Plan · capacity and hardware planning",
        h1="Compare GPU options against your own traffic",
        lede="Plan models how your workload would run on each GPU and cloud instance you're considering, using your model, your latency target and the settings Optimize would use. You get throughput, latency and cost for each option, so the hardware decision is based on numbers.",
        metrics=[("−38%", "hardware spend compared with the first quote"), ("±8%", "forecast error against measured throughput"), ("40+", "GPUs and cloud instance types"), ("Minutes", "to run a scenario")],
        rows=[("01 · Scenarios", "Compare options side by side", "You describe the workload once: the model, prompt and output lengths, arrival rate, expected growth and latency target. Plan simulates the serving engine on each GPU and cloud instance and shows throughput, tail latency, power and cost in one table.", SP,
               [("check", "Options that miss the latency target are flagged."), ("check", "Costs are shown per million tokens as well as per GPU-hour."), ("check", "Buying, reserving and renting are compared, including when buying pays off.")])],
        demo=("planner", "A simplified Plan", "The same first-order model Plan starts from: decode limited by memory bandwidth, prefill by compute, tensor-parallel traffic over the real link. Plan itself runs a full simulation of the traffic."),
        feats=[("database", "Detailed hardware catalogue", "Covers H100 to B200, MI300X, L40S, consumer cards and edge modules, including the details that affect results, such as NVLink, memory size, FP8 and FP4 support and interconnect bandwidth."),
               ("trending-up", "Traffic growth", "Add seasonality, launches and growth, and Plan shows when you would run out of capacity."),
               ("badge-check", "Checked against real runs", "Forecasts are compared with Optimize runs on real hardware, and the error is included in the report.")],
        works="NVIDIA H100, H200, B200, GB200, L40S, L4 · AMD MI300X, MI325X · AWS, Google Cloud, Azure, CoreWeave, Lambda and on-prem price books · vLLM, SGLang and TensorRT-LLM performance models.",
        faq=[("Is Plan a spreadsheet?", "No. It simulates the serving engine, scheduler and KV cache against your traffic, using performance models calibrated on measured runs. You can export the results to a spreadsheet."),
             ("Does it account for optimisation?", "Yes. Each option is simulated with the settings Optimize would use on that hardware, so you aren't sizing for an untuned setup."),
             ("Can it plan for edge devices?", "Yes. Edge uses the same performance models, with memory, bandwidth and power per device, to find the largest model that meets your accuracy threshold.")]),
     "optimize": dict(photo="racks-teal", k="Optimize · agentic inference optimisation",
        h1="Get more throughput from the same model and GPUs",
        lede="You give Optimize a model, a target GPU, a latency target and an eval set. It tries changes to the serving engine, quantisation, parallelism, scheduling, speculative decoding and kernels, and only keeps the ones that stay above your accuracy threshold.",
        metrics=[("3.3×", "throughput in a sample run, same GPUs"), ("−55%", "lower p99 time to first token"), ("84.1", "accuracy, above an 83.5 threshold"), ("2 h 14 m", "search time on two H100s")],
        rows=[("01 · Runs", "All runs in one list", "The runs list shows each model and GPU with its best verified result, the speed-up over the baseline and whether it stayed above the accuracy threshold. You can send a result to Serve from here.", g["SCREEN_HERO"],
               [("check", "One run and a report instead of weeks of manual tuning."), ("check", "Each speed-up is reported with its accuracy score."), ("check", "Results are saved as bundles anyone on the team can rerun.")]),
              ("02 · Search", "See what was tried", "Each candidate is a specific change, such as fp8 weights and KV cache, chunked prefill, an EAGLE-3 draft model trained on your traffic, or a fused kernel. Each one is benchmarked on the target GPU and evaluated over several seeds. Anything below the accuracy threshold is rejected.", g["SCREEN_OPT"],
               [("check", "In this run, INT4 was tried and rejected by the eval."), ("check", "Custom kernels are checked numerically and at the SASS level."), ("check", "The best configuration is exported as a bundle.")])],
        demo=("quant", "Quantisation, up close", "This applies real FP8, INT8, INT4 and NVFP4 rounding to a synthetic layer with outlier channels. Optimize does the same with your weights and then checks the result on your eval set."),
        demo2=("specdec", "Speculative decoding", "A small draft model proposes several tokens and the main model checks them in one pass. Optimize trains the draft model on your traffic, which raises the acceptance rate."),
        feats=[("sliders-horizontal", "Covers the whole stack", "Engine choice and settings, weight and KV-cache quantisation, tensor and pipeline parallelism, batching and prefill settings, speculative decoding, CUDA graphs, torch.compile and custom kernels."),
               ("flask-conical", "Your evals decide", "Use lm-eval tasks or your own test set and set a minimum score. Accuracy is reported next to every throughput number, and nothing below the minimum ships."),
               ("package", "Reproducible results", "The winning settings, kernels and draft model are packaged with the exact engine version, so Serve runs what was benchmarked.")],
        works="vLLM, SGLang, TensorRT-LLM, llama.cpp, Hugging Face Transformers · lm-eval or your own evals · targets: tokens/s, TTFT, TPOT, p99, memory, cost per million tokens.",
        faq=[("Which models can it speed up?", "Open-weight models and your own fine-tunes, including Llama, Qwen, DeepSeek, Mistral, Gemma, GLM, Whisper, vision-language models, and embedding and reranker models."),
             ("How do you know the faster model is still correct?", "You set a minimum score on your eval set. Every candidate is tested against it over several seeds and rejected if it falls short. Custom kernels are compared numerically with the reference and inspected at the SASS level."),
             ("Do our weights leave our environment?", "No. Optimize runs in your cloud account or data centre, and evals run where your data already is.")]),
     "sim": dict(photo="racks-dark", k="Sim · a GPU simulator for kernel work",
        h1="Benchmark CUDA kernels without a GPU",
        lede="Sim replaces libcuda.so, so your binary runs unchanged. It loads the compiled kernel into a SASS interpreter, runs it on CPU threads with a timing model, and reports the estimated time on each GPU and where each instruction stalls. It runs on a laptop or in CI.",
        metrics=[("0", "GPUs needed to compare candidates"), ("3", "levels of detail, from milliseconds to hours"), ("0.9+", "rank correlation with real hardware"), ("6", "NVIDIA architectures supported")],
        rows=[("01 · Kernels", "Kernel analysis", "The kernel page shows the SASS produced for each candidate, with the stall percentage for each instruction, register use, occupancy and the estimated time on each target GPU.", g["SCREEN_SIM"],
               [("check", "Kernel work doesn't have to wait for a free GPU."), ("check", "Agents can compare thousands of variants on ordinary CPUs."), ("check", "A slower kernel can fail CI before it reaches real hardware.")]),
              ("02 · Kernel IDE", "Kernel editor with an agent", "The agent edits the CUDA or Triton source, recompiles, reads the new SASS and simulates it. The best version is tested on a real GPU before a pull request is opened.", g["SCREEN_IDE"],
               [("check", "Source, SASS and terminal in one window."), ("check", "Accepted changes are always tested on real hardware."), ("check", "Pull requests include the benchmark numbers.")])],
        flow=True,
        demo=("kernel", "Register pressure, per architecture", "Occupancy from the CUDA occupancy-calculator rules for the chosen architecture, achievable bandwidth from Little's law, and the bound from a roofline. Sim goes further by interpreting the SASS; this shows the mechanics."),
        feats=[("gauge", "Three levels of detail", "Static analysis takes milliseconds, sampled simulation takes seconds and cycle-level simulation takes hours. Use the fast ones to narrow the candidates down and the slow one to choose between the last few."),
               ("badge-check", "Reports its own error", "Each run reports how closely its ranking matches real hardware, and the top candidates are tested on a real GPU before anything ships."),
               ("git-branch", "Works in CI", "Runs on GitHub Actions or any CPU runner, so a build can fail when a kernel gets slower on a GPU you don't own.")],
        works="CUDA C++, Triton, CUTLASS, PyTorch through a driver shim · KernelBench and TritonBench · GitHub Actions · targets: H100, H200, B200, L40S, RTX 4090 and 5090, Jetson Orin and Thor.",
        faq=[("What do you mean by working at the SASS level?", "We look at what the compiler actually produced: register use, spills, occupancy, shared-memory bank conflicts and stall reasons in the SASS. We don't write SASS by hand; ptxas does. We influence it with PTX intrinsics, launch bounds and compiler flags, then check the output."),
             ("How accurate is a CPU simulation?", "Accurate enough to rank candidates, which is what it's for. Each run reports its rank correlation with real hardware, and nothing ships without a test on a real GPU."),
             ("Does it model AMD GPUs?", "Not yet. Sim only models NVIDIA architectures for now, so we tune AMD kernels on real hardware.")]),
     "serve": dict(photo="gpu-cluster", k="Serve · model serving and monitoring",
        h1="Serve tuned models and monitor them in production",
        lede="Serve is an OpenAI-compatible model server that runs Optimize bundles. It supports several models per pool, continuous batching, prefix caching, chunked prefill, speculative decoding and structured output, along with canary rollouts and monitoring. It runs in your cloud account or data centre.",
        metrics=[("Seconds", "to roll back a release"), ("71%", "prefix-cache hit rate on agent traffic"), ("1", "endpoint for all your models"), ("Air-gapped", "installs supported")],
        rows=[("01 · Pools", "Canary rollouts", "Deploy a bundle to a pool, send it 10% of traffic, and compare latency, cost and errors with the current release. Then promote it or roll it back.", g["SCREEN_SERVE"],
               [("check", "Production runs the configuration that was benchmarked."), ("check", "A rollback takes seconds."), ("check", "All models are served from one endpoint.")]),
              ("02 · Monitoring", "Monitoring", "Serve tracks time to first token, time per output token, tokens per second, KV-cache hit rate, queue depth, cost per million tokens and output quality. You can break these down by model, pool, tenant and prompt template. When a metric gets worse, Serve suggests a fix and can pass it to Optimize.", g["SCREEN_MON"],
               [("check", "See what a prompt change costs within an hour."), ("check", "Sampled evals flag drops in output quality."), ("check", "Also works with existing vLLM, SGLang and TensorRT-LLM deployments.")])],
        demo=("batching", "How batching affects latency", "A simulated model server under static batching, continuous batching, chunked prefill and prefix caching, with time to first token and inter-token latency measured on the same requests."),
        feats=[("network", "OpenAI-compatible API", "Supports /v1/chat/completions, /v1/embeddings, tool calls, and JSON-schema and grammar-constrained output. Existing SDKs only need a new base URL."),
               ("git-branch", "Rollouts", "Canaries, traffic splits, shadow traffic and rollback, with a side-by-side comparison against the previous release."),
               ("chart-line", "Inference metrics", "Exports to Prometheus and OpenTelemetry, comes with Grafana dashboards, and sends alerts to PagerDuty and Slack.")],
        works="OpenAI SDKs, LangChain and LlamaIndex · Kubernetes and Slurm · NVIDIA and AMD GPUs · Prometheus, OpenTelemetry, Grafana, PagerDuty and Slack.",
        faq=[("Do we have to use Serve to use Optimize?", "No. Bundles can be exported to standard vLLM, SGLang and TensorRT-LLM. Serve adds rollouts, monitoring and the link back to Optimize."),
             ("Can it monitor our existing deployment?", "Yes. It connects to existing vLLM, SGLang and TensorRT-LLM servers through their metrics endpoints and a small sidecar."),
             ("Where does it run?", "In your cloud account or data centre, including air-gapped environments. We don't see your prompts or outputs.")]),
     "edge": dict(photo="jetson-board", k="Edge · on-device models and training", pos="center 40%",
        h1="Run larger models on phones, Jetsons and Raspberry Pis",
        lede="Edge finds the largest model that stays above your accuracy threshold within each device's memory and latency limits. If data can't leave the device, it can fine-tune there and push the resulting adapter to every device running the same base model.",
        metrics=[("3B", "vision-language model on an 8 GB Jetson"), ("18 MB", "adapter update sent over the air"), ("+2.3 pts", "eval improvement from on-device QLoRA"), ("0 bytes", "of training data sent off the device")],
        rows=[("01 · Devices", "Device fleet", "Edge lists every device with the model it runs, its tokens per second and its free memory, and can run fine-tuning jobs on the devices that hold the data.", g["SCREEN_EDGE"],
               [("check", "Models that didn't fit before can run on a phone, a Pi or a Jetson."), ("check", "Accuracy is checked after each compression step."), ("check", "Updates are signed and rolled out in stages.")])],
        demo=("edgefit", "Whether a model fits", "Weights, KV cache, vision encoder and runtime overhead against the memory the device actually has free, and the decode speed its bandwidth allows."),
        feats=[("boxes", "Compression with accuracy checks", "Quantise the weights, KV cache and vision encoder, prune layers if needed, and check accuracy after each step. Edge stops before the model drops below your threshold."),
               ("brain", "On-device training", "QLoRA fine-tuning within the device's memory using gradient checkpointing, with a live loss curve and an estimate of the improvement before you start."),
               ("upload", "Export formats", "GGUF, MLX, ExecuTorch, Core ML, QNN and TensorRT, signed and versioned, with staged rollouts.")],
        works="NVIDIA Jetson Orin and Thor · iPhone and Apple silicon · Pixel and Android NPUs · Qualcomm Snapdragon and Dragonwing · Raspberry Pi 5 with Hailo · x86 and Arm CPUs.",
        faq=[("Can you really train on the edge device?", "On many devices, yes. QLoRA fine-tunes of 1–8B models fit in the memory of a Jetson Orin, an Apple M-series machine or a workstation GPU. Edge plans the job to fit the device and estimates the time and the improvement before it starts."),
             ("What about devices with an NPU?", "Edge exports to Qualcomm QNN, to Apple's Neural Engine through Core ML, and to Hailo on the Raspberry Pi, and checks accuracy again after conversion.")]),
     "fleet": dict(photo="racks-art", k="Fleet · agent fleets on your GPUs",
        h1="Run more AI agents on your own GPUs",
        lede="Agent workloads behave differently from chat. Agents share long prompts, start sub-agents in bursts and sit idle while tools run. Fleet schedules agents across your GPUs, sends requests to GPUs that already have their prompt cached, and frees an agent's slot while it waits on a tool.",
        metrics=[("12×", "more agents per GPU than a default setup"), ("8 → 96", "agents, scaled with one command"), ("64%", "of prompt tokens served from shared prefixes"), ("Air-gapped", "by default")],
        rows=[("01 · Agents", "GPU and agent overview", "See each GPU with its agents, utilisation and KV-cache use, the scheduler's decisions as they happen, and a capacity check that estimates when you would miss the latency target.", g["SCREEN_FLEET"],
               [("check", "More agents per GPU, because cached prompts are reused."), ("check", "Scaling is a single setting."), ("check", "A clear estimate of how many agents your cluster can handle.")])],
        demo=("batching", "Prefix caching with agent traffic", "With the Agents traffic preset and prefix caching on, shared system prompts and tool definitions are no longer recomputed on every call; the queue and time to first token show the difference."),
        feats=[("network", "Prefix-aware routing", "Requests go to the GPU that already has their prompt prefix cached, so a burst of sub-agents doesn't recompute the same 20k tokens sixteen times."),
               ("pause", "Pausing during tool calls", "While an agent waits on a tool, its slot is given to another agent and its KV cache is kept in memory or offloaded."),
               ("gauge-circle", "Budgets and policies", "Set GPU budgets, priorities and quotas per team. The scheduler enforces them.")],
        works="Claude Agent SDK, OpenAI Agents, LangGraph, or your own loop · Kubernetes and Slurm · air-gapped by default.",
        faq=[("Does Fleet replace our agent framework?", "No. Your agents keep using their framework and call an OpenAI-compatible endpoint. Fleet schedules the inference behind it."),
             ("Which models can the agents use?", "Any open-weight model Serve runs, including several at once with per-model pools.")]),
    }
    related = {"plan": ["optimize", "serve", "sim"], "optimize": ["sim", "serve", "plan"], "sim": ["optimize", "plan", "serve"], "serve": ["optimize", "fleet", "edge"], "edge": ["optimize", "plan", "serve"], "fleet": ["serve", "optimize", "plan"]}
    for key, d in data.items():
        _row_i[0] = 0
        p = P(key)
        body = phero(d["photo"], d["k"], d["h1"], d["lede"], d["metrics"],
                     [("btn-w", BOOK, "Book an inference review", "calendar", True)] + ([("btn-g", "#demo-" + d["demo"][0], "Try the live demo", "play", False)] if d.get("demo") else []), d.get("pos", "center"))
        body += '<section class="prows">' + "".join(row(*r) for r in d["rows"]) + "</section>"
        if d.get("flow"):
            body += f'<section class="flowband"><div class="wrap"><div class="flow-head"><span class="k">How Sim works</span><h2>From Python to SASS, then simulated on a CPU</h2><p class="lede">The kernel is compiled exactly as it would be for the GPU. Sim then runs the SASS on CPU threads and shows how long that took next to the estimated GPU time.</p></div>{g["FLOW"]}</div></section>'
        if d.get("demo"):
            body += lab_block([d["demo"][0]] + ([d["demo2"][0]] if d.get("demo2") else []), h2=d["demo"][1], lede=d["demo"][2])
        feats = "".join(f'<div class="feat"><span class="pc-i">{ic(i)}</span><h3>{t}</h3><p>{x}</p></div>' for i, t, x in d["feats"])
        body += f'<section class="feats"><div class="wrap">{sec_head("Features", "What's included")}<div class="feat-grid">{feats}</div><div class="works"><h4>Works with</h4><p>{d["works"]}</p></div></div></section>'
        rel = {k: PRODUCTS[k] for k in related[key]}
        body += f'<section class="related"><div class="wrap">{sec_head("Related", "Other products")}{cards(rel, "products")}</div></section>'
        demos = [x[0] for x in (d.get("demo"), d.get("demo2")) if x]
        page(f"products/{key}/", f"{p['name']} · {p['short']} | VitalOps", d["lede"], f"products/{key}", body, faqs=d["faq"], demos=demos)

# ───────────────────────── solutions ─────────────────────────
def solution_pages():
    g = G
    data = {
     "llm-apis": dict(photo="gpu-cluster", k="Solutions · LLM products and APIs",
        h1="Serve more users on the GPUs you have",
        lede="For chat assistants, copilots and model APIs, latency and cost per token decide your margins. We take the model you've already validated and make it faster and cheaper to run.",
        metrics=[("3.3×", "tokens per second on the same GPUs"), ("−69%", "lower cost per million tokens"), ("< 400 ms", "p99 time to first token at peak")],
        pains=[("Latency spikes at peak", "Long prompts hold up short ones, and time to first token goes over the target when traffic is highest."),
               ("Costs grow with usage", "Each new customer means another GPU, because the serving setup still uses its default settings."),
               ("Nobody wants to touch the model", "Teams avoid quantising a model that has passed evaluation, so it stays in bf16.")],
        how=[("plan", "Size the cluster for next year's peak and compare the cost of each option."), ("optimize", "Test quantisation, scheduling, speculative decoding and kernels against your accuracy threshold."), ("serve", "Roll out the result as a canary and track latency and cost per tenant.")],
        fig=g["SCREEN_OPT"], fig_t="Each candidate is benchmarked and evaluated", demo="batching"),
     "agents": dict(photo="racks-teal", k="Solutions · AI agents",
        h1="Run more agents on the same hardware",
        lede="Agent traffic has long shared prompts, bursts of parallel sub-agents and gaps while tools run. Servers built for chat discard the KV cache between calls. We schedule around how agents actually behave.",
        metrics=[("12×", "more agents per GPU"), ("64%", "of prompt tokens from shared prefixes"), ("8 → 96", "agents with one command")],
        pains=[("The same prompt, processed again", "System prompts and tool definitions are processed again on every step of every agent."),
               ("Sub-agent bursts", "When a planner starts sixteen workers at once, everyone else's requests queue up."),
               ("Unknown capacity", "It's unclear how many agents the cluster can run before latency suffers.")],
        how=[("fleet", "Schedule agents across GPUs, routing requests to where their prompt is already cached."), ("serve", "Serve the models your agents use from one endpoint, with prefix caching."), ("plan", "Check capacity before a launch.")],
        fig=g["SCREEN_FLEET"], fig_t="Agents per GPU, live", demo="batching"),
     "multimodal": dict(photo="racks-dark", k="Solutions · vision and multimodal",
        h1="Faster vision-language and speech models",
        lede="Document understanding, visual inspection and speech pipelines include image and audio encoders that most serving setups don't optimise. We tune the encoder, prefill and decode together.",
        metrics=[("2.4×", "throughput on a 7B VLM on one L40S"), ("−60%", "image-encoder latency"), ("3.1×", "Whisper requests per second")],
        pains=[("Encoders add latency", "Each image adds thousands of prefill tokens and an encoder pass before the first output token."),
               ("Memory runs out", "High-resolution images inflate the KV cache, so batch sizes drop."),
               ("Components tuned separately", "OCR, layout, VLM and speech models are each tuned on their own rather than as one pipeline.")],
        how=[("optimize", "Quantise the vision encoder and the language model separately, each checked against the eval."), ("serve", "Batch encoders and decoders separately and cache image tokens."), ("edge", "Run the same VLM on cameras and inspection devices.")],
        fig=g["SCREEN_HERO"], fig_t="VLM and speech model runs in Optimize", demo="quant"),
     "robotics": dict(photo="robot-plant", k="Solutions · robotics and devices", pos="center 60%",
        h1="Run models on the robot instead of in the cloud",
        lede="Inspection robots, drones, cameras and handheld devices often can't wait for a round trip to the cloud or send data off the device. We fit the largest model that meets your accuracy threshold onto the hardware you ship, and it can keep training there.",
        metrics=[("3B", "VLM on an 8 GB Jetson Orin Nano"), ("< 120 ms", "per decision on device"), ("0 bytes", "of field data leaving the device")],
        pains=[("The model is too big", "The model that passed evaluation needs 16 GB and the module has 8."),
               ("No network", "Some sites have no connection, and latency budgets are measured in milliseconds."),
               ("Data can't be moved", "Field data is sensitive or too large to upload for training.")],
        how=[("edge", "Compress with accuracy checks and export for Jetson, Snapdragon, Apple or Hailo."), ("optimize", "Tune kernels for the module's GPU and memory bandwidth."), ("plan", "Find the cheapest device that can run the model you need.")],
        fig=g["SCREEN_EDGE"], fig_t="Devices and the models running on them", demo="edgefit"),
     "gpu-clouds": dict(photo="aisle-white", k="Solutions · GPU clouds and data centres",
        h1="Get more tokens out of every GPU you rent out",
        lede="GPU clouds, inference providers and enterprise data centres sell throughput. We increase tokens per second per GPU, help plan future purchases, and give your customers serving that is already tuned.",
        metrics=[("+2.6×", "median tokens per second per GPU"), ("−38%", "capex against the first quote"), ("40+", "accelerators modelled")],
        pains=[("Low utilisation", "GPUs sit at around 30% because the serving stack can't keep them busy."),
               ("Buying without data", "Hardware orders are based on vendor benchmarks rather than your customers' traffic."),
               ("Customers leave over latency", "Tenants move to whichever provider serves their model fastest.")],
        how=[("plan", "Model next year's fleet against real tenant traffic for each GPU type."), ("optimize", "Provide tuned bundles for the models your customers use most."), ("serve", "Run multi-tenant pools with monitoring and cost per tenant.")],
        fig=SCREEN_PLAN_CACHE, fig_t="Hardware options, simulated and priced", demo="planner"),
     "on-prem": dict(photo="technician", k="Solutions · regulated and on-prem",
        h1="Run models in your own data centre",
        lede="Banks, hospitals, government agencies and manufacturers often need to run open-weight models where their data is. All our software installs inside your environment, including air-gapped networks, and our engineers work there too.",
        metrics=[("0", "prompts or weights leaving your network"), ("Air-gapped", "installs and updates"), ("SSO", "and audit logs on every action")],
        pains=[("Cloud APIs aren't allowed", "Policy rules out hosted models, so the team has to run the whole serving stack itself."),
               ("The hardware is fixed", "The GPUs were bought for three years, but the models keep changing."),
               ("Audit requirements", "Every model change has to be traceable to an evaluation and an approval.")],
        how=[("serve", "Install in your cluster with SSO, role-based access and audit logs."), ("optimize", "Get more out of the GPUs you own, with every change evaluated."), ("fleet", "Run internal agents on-premises with per-team budgets.")],
        fig=g["SCREEN_SERVE"], fig_t="A pool in your own data centre", demo="planner"),
    }
    for key, d in data.items():
        s = SOLUTIONS[key]
        body = phero(d["photo"], d["k"], d["h1"], d["lede"], d["metrics"], None, d.get("pos", "center"))
        pains = "".join(f'<div class="pain"><span class="pn">{i + 1:02d}</span><h3>{t}</h3><p>{x}</p></div>' for i, (t, x) in enumerate(d["pains"]))
        body += f'<section class="pains"><div class="wrap">{sec_head("Common problems", "What usually goes wrong")}<div class="pain-grid">{pains}</div></div></section>'
        how = "".join(f'<a class="hw" href="{{R}}products/{p}/"><span class="pc-i">{ic(PRODUCTS[p]["icon"])}</span><div><b>{PRODUCTS[p]["name"]}</b><p>{t}</p></div>{ic("arrow-up-right")}</a>' for p, t in d["how"])
        body += f'<section class="howsec"><div class="wrap bleed"><div class="split"><div class="step-copy">{sec_head("How we help", "Products involved")}<div class="hws">{how}</div></div><div class="step-shot">{d["fig"]}<p class="fig-cap">{d["fig_t"]}</p></div></div></div></section>'
        body += lab_block(d["demo"], h2=DEMOS[d["demo"]][0])
        others = {k: v for k, v in SOLUTIONS.items() if k != key}
        body += f'<section class="related"><div class="wrap">{sec_head("More solutions", "Other use cases")}{cards(others, "solutions")}</div></section>'
        page(f"solutions/{key}/", f"{s['name']} | VitalOps", d["lede"], f"solutions/{key}", body, demos=[d["demo"]])

SCREEN_PLAN_CACHE = ""

# ───────────────────────── open source ─────────────────────────
OSS = """<section class="oss2" id="open-source"><div class="wrap"><div class="oss2-grid">
  <div><span class="k">Open source</span><h2>The vitalops command line</h2><p class="lede">Pure Python, no dependencies, MIT. <code>vitalops plan</code> reads any model's shapes from the Hugging Face Hub, applies the same first-order physics as the planner demo, and prints the layout, the speed and the cost. <code>vitalops bench</code> measures a running OpenAI-compatible server at the concurrency you care about and prints the plan's estimate next to each measurement.</p>
    <p class="oss2-links"><a class="btn btn-p" href="https://github.com/vitalops/vitalops" target="_blank" rel="noopener">GitHub</a><a class="btn btn-s" href="{R}oss/">Docs and live planner</a></p></div>
  <pre class="oss2-term"><code>$ pip install vitalops
$ vitalops plan meta-llama/Llama-3.3-70B-Instruct --gpu h100 --users 64
  layout     TP2 × 1 replica = 2 GPUs · batch 64 per replica (max 218)
  decode     20.4 tok/s per stream · 1,304 tok/s aggregate · 4.35 requests/s
  TTFT       155 ms = prefill 135 ms + one step 20.3 ms · target met
  step       20.3 ms = weights 14.0 ms + KV 4.59 ms + all-reduces 1.65 ms (8%)
  cost       $1.07 per 1M output tokens · $3,648 / month at $2.50 per GPU-hour</code></pre>
</div></div></section>"""

# ───────────────────────── home ─────────────────────────
FAQ_HOME = [
 ("Do we have to send you our weights or data?", "Only if you choose VitalOps Cloud. In your own cloud account or data centre everything runs there, and evals run on your data where it is."),
 ("Which models can you speed up?", "Open-weight models and your own fine-tunes, including Llama, Qwen, DeepSeek, Mistral, Gemma, GLM, Whisper, vision-language models, and embedding and reranker models. We can't speed up closed API models, but we can help with routing, caching and batching around them."),
 ("How do you make sure the faster model is still correct?", "You set a minimum score on your eval set. Every candidate configuration is tested against it over several seeds and rejected if it falls short, however fast it is."),
 ("How is it priced?", "Each deployment is scoped with you, so there is no price list. If we don't beat your baseline, you don't pay."),
 ("Do you support AMD or non-NVIDIA hardware?", "We support AMD MI300-class GPUs through ROCm. On devices we support Apple, Qualcomm, Arm and Hailo."),
]

# The inference page: sheets, in the manner of a sales deck (a labelled header with the sheet number, one large
# heading, then a dense grid). It says what hq/OFFERING.md says and nothing more: no product names, no figure
# without a source, nothing that is not built described as built.
# Drawn figures for the inference page. None carries a value: they show the shape of a thing, not a result.
FIG_TRADE = """<figure class="dk-fig"><svg class="dk-f" viewBox="0 0 420 190" role="img" aria-label="As weights are stored in fewer bits, accuracy holds and then falls. Your floor marks how far the bits can be reduced.">
  <path class="ax" d="M44 16V150H404"/>
  <text x="44" y="168">more bits</text><text x="404" y="168" text-anchor="end">fewer bits, less memory moved</text>
  <text x="38" y="22" text-anchor="end" transform="rotate(-90 38 22)">accuracy</text>
  <rect class="spend" x="44" y="16" width="226" height="134"/>
  <path class="cv" d="M44 40C150 41 215 46 270 78S350 132 404 142"/>
  <path class="fl" d="M44 78H404"/><text class="bl" x="400" y="72" text-anchor="end">your floor</text>
  <circle class="pt" cx="270" cy="78" r="5"/>
  <text class="hd" x="150" y="128" text-anchor="middle">what you can spend</text>
  <text class="hd" x="262" y="98" text-anchor="end">where we stop</text>
</svg><figcaption>Where the curve bends is different for every model and every application.</figcaption></figure>"""
FIG_REPORT = """<figure class="dk-fig"><svg class="dk-f" viewBox="0 0 420 168" role="img" aria-label="The layout of a report: the goal before and after, and quality before and after against the floor.">
  <text class="hd" x="14" y="22">Your goal</text>
  <text x="14" y="46">baseline</text><rect class="b0" x="92" y="36" width="300" height="13" rx="2"/>
  <text x="14" y="70">tuned</text><rect class="b1" x="92" y="60" width="176" height="13" rx="2"/>
  <path class="sep" d="M14 90H406"/>
  <text class="hd" x="14" y="112">Your quality check</text>
  <path class="trk" d="M92 136H392"/><path class="fl" d="M210 122V150"/><text class="bl" x="210" y="164" text-anchor="middle">floor</text>
  <circle class="p0" cx="318" cy="136" r="5"/><text x="318" y="124" text-anchor="middle">baseline</text>
  <circle class="pt" cx="262" cy="136" r="5"/><text x="262" y="124" text-anchor="middle">tuned</text>
</svg><figcaption>What the report shows for each change.</figcaption></figure>"""
FIG_COST = """<svg class="dk-f dk-ic" viewBox="0 0 120 44" aria-hidden="true"><rect class="b0" x="6" y="6" width="22" height="34" rx="2"/><rect class="b0" x="34" y="14" width="22" height="26" rx="2"/><rect class="b1" x="62" y="22" width="22" height="18" rx="2"/><rect class="b1" x="90" y="28" width="22" height="12" rx="2"/></svg>"""
FIG_SPEED = """<svg class="dk-f dk-ic" viewBox="0 0 120 44" aria-hidden="true"><path class="trk" d="M6 22H114"/><path class="fl2" d="M30 10V34"/><rect class="b1" x="36" y="17" width="9" height="10" rx="1"/><rect class="b1" x="48" y="17" width="9" height="10" rx="1"/><rect class="b1" x="60" y="17" width="9" height="10" rx="1"/><rect class="b1" x="72" y="17" width="9" height="10" rx="1"/><rect class="b1" x="84" y="17" width="9" height="10" rx="1"/><rect class="b1" x="96" y="17" width="9" height="10" rx="1"/><circle class="p0" cx="8" cy="22" r="3"/></svg>"""
FIG_CAP = """<svg class="dk-f dk-ic" viewBox="0 0 120 44" aria-hidden="true"><rect class="bx" x="6" y="6" width="108" height="32" rx="4"/>""" + "".join(f'<circle class="{"pt" if (i + j) % 3 else "p0"}" cx="{18 + 12 * i}" cy="{16 + 12 * j}" r="3.2"/>' for i in range(8) for j in range(2)) + """</svg>"""

def dk_photo(name, alt=""):
    return f'<img class="dk-ph" src="{{R}}assets/photos/{name}.webp" alt="{alt}" loading="lazy">'

INFER_SHEETS = [
("dark cover", "Inference", """
  <h1>Your model, tuned to your application.</h1>
  <p class="dk-lede">Bring an open-weight model or your own fine-tune. Tell us what matters and how good the answers must stay. We tune the model to that and serve it from GPUs reserved for you.</p>
  <p class="dk-cta"><a class="btn btn-p" href="__BOOK__" target="_blank" rel="noopener">Book 30 minutes</a><a class="dk-u" href="mailto:__MAIL__">__MAIL__</a></p>
  <div class="dk-stats">
    <div class="dk-stat"><b>Your goal</b><span>You pick one of cost, speed or capacity.</span></div>
    <div class="dk-stat"><b>Your quality floor</b><span>Checked before and after every change, on your own traffic.</span></div>
    <div class="dk-stat"><b>Paid on results</b><span>If we don't beat your baseline, you don't pay.</span></div>
  </div>
  <ul class="dk-models">__MODELS__</ul>"""),

("", "Where the money goes", """
  <h2>An open-weight model is free to download and expensive to run well.</h2>
  <p class="dk-lede">You pay for GPU time, and how much of it each answer takes depends on choices most teams never get to make.</p>
  <div class="dk-grid dk-g4">
    <div class="dk-item"><span class="dk-label">A shared API</span><p>Everyone gets the same model at the same settings. It cannot be adjusted to what your application needs, and the price per token is the provider's.</p></div>
    <div class="dk-item"><span class="dk-label">Your own server</span><p>An open engine with its default settings works on the first day. Those defaults are chosen to be safe for any model and any traffic, so they are not tuned to yours.</p></div>
    <div class="dk-item"><span class="dk-label">Tuning by hand</span><p>Number formats, batching, caching and draft models interact. Finding the combination that suits one workload takes weeks from people who are hard to hire.</p></div>
    <div class="dk-item"><span class="dk-label">No quality check</span><p>Each of those changes can make answers worse. Without a check that runs every time, nobody finds out until a user does.</p></div>
  </div>"""),

("alt", "What you get", """
  <div class="dk-split">
    <div class="dk-stack">
      <h2>A dedicated endpoint for your model.</h2>
      <p class="dk-lede">Your application calls it the way it calls any model API. Behind it is your model, on GPUs no one else shares, set up for the one thing you asked us to improve.</p>
      <p class="dk-note">Each deployment is scoped with you. There is no signup form and no price list, because no two are the same.</p>
    </div>
    <div class="dk-panel dk-dark">
      <span class="dk-label">The endpoint</span>
      <ul class="dk-ticks">
        <li>An OpenAI-compatible API: change the address, keep your code</li>
        <li>Your open-weight model or your own fine-tune</li>
        <li>GPUs reserved for you</li>
        <li>Tuned to the goal you named, inside the limits you set</li>
        <li>Quality checked against your floor before anything goes live</li>
        <li>A report of every change: what it did to the goal and to quality</li>
      </ul>
      <div class="dk-chips"><figure><img src="{R}assets/photos/hw/h100.webp" alt="NVIDIA H100" loading="lazy"><figcaption>NVIDIA H100</figcaption></figure><figure><img src="{R}assets/photos/hw/l40s.webp" alt="NVIDIA L40S" loading="lazy"><figcaption>NVIDIA L40S</figcaption></figure></div>
    </div>
  </div>"""),

("", "One goal", """
  <h2>You say what to improve. The rest become limits.</h2>
  <p class="dk-lede">A voice agent, a nightly batch job and a product in the middle of a growth spurt want different things from the same model.</p>
  <div class="dk-grid dk-g3">
    <div class="dk-card">__FIG_COST__<span class="dk-n">Cost</span><h3>The same answers for less</h3><p>Measured as cost per million tokens, against what you pay your provider or spend on your own setup today.</p><span class="dk-label">Suits</span><p>Batch pipelines and document processing, where the bill grows with volume.</p></div>
    <div class="dk-card">__FIG_SPEED__<span class="dk-n">Speed</span><h3>Faster replies</h3><p>Measured as time to the first token and tokens per second, at the request sizes your users send.</p><span class="dk-label">Suits</span><p>Voice, chat, coding assistants, agents that wait on each step.</p></div>
    <div class="dk-card">__FIG_CAP__<span class="dk-n">Capacity</span><h3>More users on the same GPUs</h3><p>Measured as requests served per GPU while replies stay inside your latency limit.</p><span class="dk-label">Suits</span><p>Products whose traffic is growing faster than their budget.</p></div>
  </div>"""),

("alt", "The quality floor", """
  <div class="dk-bgph" style="background-image:url('{R}assets/stock/pair-review.jpg')"></div>
  <h2>We work with the check you have, and build what is missing.</h2>
  <p class="dk-lede">You decide what good enough means. Before anything changes we agree on how it is checked and where the floor is. A change that falls below the floor is thrown away.</p>
  <div class="dk-grid dk-g3">
    <div class="dk-card"><span class="dk-n">If you have an evaluation set</span><h3>We run it</h3><p>On your current setup first, to fix the floor. Then again after every change, so each one has a before and an after.</p></div>
    <div class="dk-card"><span class="dk-n">If you have logged traffic</span><h3>We build the check from it</h3><p>Real requests are replayed through the tuned model and compared with what your current model answered. You set how close the answers must be.</p></div>
    <div class="dk-card"><span class="dk-n">If you have neither</span><h3>We write one with you</h3><p>Your team picks examples and says which answers are acceptable. That becomes the check, and it stays yours afterwards.</p></div>
  </div>"""),

("", "What we tune", """
  <h2>Every lever is measured against your goal and against your floor.</h2>
  <table class="dk-lt">
    <thead><tr><th>Lever</th><th>What it changes</th><th>What it can cost</th></tr></thead>
    <tbody>
      <tr><td>Number formats</td><td>Weights and cached state stored in fewer bits, so less memory moves for each token.</td><td>Accuracy. How much depends on the model and on where the bits are taken.</td></tr>
      <tr><td>Batching and scheduling</td><td>How requests share a GPU, and how long prompts are read without holding up short replies.</td><td>Latency for one request, traded against throughput for all.</td></tr>
      <tr><td>Draft-model decoding</td><td>A small model proposes several tokens and the main model checks them in one pass.</td><td>Nothing in the answers. The gain depends on how often the draft is right for your traffic.</td></tr>
      <tr><td>Prefix caching</td><td>A system prompt or shared context is read once and reused across requests.</td><td>GPU memory held for the cache.</td></tr>
      <tr><td>Compiled kernels</td><td>GPU code generated for your model on your GPU, in place of general-purpose library code.</td><td>Nothing in the answers.</td></tr>
      <tr><td>Hardware choice</td><td>Which GPU, and how many, for your model size and request mix.</td><td>Nothing in the answers. It sets the bill.</td></tr>
    </tbody>
  </table>
  <p class="dk-note">We find the combination of these that suits your workload, and run your quality check on every one we try.</p>"""),

("alt", "Why per application", """
  <div class="dk-split">
    <div class="dk-stack">
      <h2>Only your application can say how much accuracy to trade for speed.</h2>
      <p class="dk-lede">In the decode steps we have measured, most of the time goes to moving the model's weights through memory. Storing the weights in fewer bits cuts that time, and fewer bits cost accuracy.</p>
      <p class="dk-lede">How much accuracy can be spent, and where, depends on what your application does with the answer. A provider serving one model to everyone has to assume the strictest customer.</p>
    </div>
    <div class="dk-stack">__FIG_TRADE__<div class="dk-rows">
      <div class="dk-row"><span class="dk-label">A classifier or router</span><p>Only the chosen label matters. Small shifts in the model's confidence change nothing the user sees.</p></div>
      <div class="dk-row"><span class="dk-label">A support assistant</span><p>Wording can vary, but facts taken from your documents must stay exact.</p></div>
      <div class="dk-row"><span class="dk-label">A code reviewer</span><p>One wrong token breaks the output. There is little to spend, so the gain comes from scheduling and caching.</p></div>
    </div></div>
  </div>"""),

("", "The guarantee", """
  <div class="dk-split">
    <div class="dk-stack">
      <h2>If we don't beat your baseline, you don't pay.</h2>
      <p class="dk-lede">The baseline, the measure and the floor are agreed before any work starts, so the result is not a matter of opinion.</p>
      __FIG_REPORT__
    </div>
    <div class="dk-steps">
      <div class="dk-step"><span class="dk-n">01</span><b>Baseline</b><span>We measure your current setup together, on your traffic, for the goal you named.</span></div>
      <div class="dk-step"><span class="dk-n">02</span><b>Terms</b><span>The measure, the limits and the quality floor are written down, with the fee.</span></div>
      <div class="dk-step"><span class="dk-n">03</span><b>Tuning</b><span>We tune. Every candidate is checked against the floor.</span></div>
      <div class="dk-step"><span class="dk-n">04</span><b>The same test</b><span>The baseline measurement is run again on the tuned endpoint.</span></div>
      <div class="dk-step"><span class="dk-n">05</span><b>Result</b><span>If it beats the baseline with quality at or above the floor, it goes live. If not, there is no fee.</span></div>
    </div>
  </div>"""),

("alt", "Deployment and security", """
  <div class="dk-bgph dk-hd" style="background-image:url('{R}assets/photos/aisle-white.webp')"></div>
  <h2>VitalOps Cloud, or your own infra.</h2>
  <div class="dk-grid dk-g3">
    <div class="dk-card"><div class="dk-chead"><div><span class="dk-n">Managed</span><h3>VitalOps Cloud</h3></div><div class="dk-by">__IC_CLOUD__<b>Managed by us</b></div></div>
      <p>We host it. Your application calls one address.</p>
      <ul class="dk-ticks"><li>Nothing for your team to install or keep up to date</li><li>GPUs reserved for your endpoint</li><li>Capacity that follows your traffic</li><li>Encrypted in transit</li></ul></div>
    <div class="dk-card"><div class="dk-chead"><div><span class="dk-n">BYOC</span><h3>Your cloud</h3></div><div class="dk-by">__LG_CLOUDS__</div></div>
      <p>The same endpoint, running in your own cloud account.</p>
      <ul class="dk-ticks"><li>Runs in your AWS, Azure or Google Cloud account</li><li>Prompts and outputs stay inside your tenancy</li><li>Under your own network and access rules</li><li>Paid from your existing cloud commitment</li></ul></div>
    <div class="dk-card"><div class="dk-chead"><div><span class="dk-n">On-prem</span><h3>Your data centre</h3></div><div class="dk-by">__IC_SERVER__<b>Your servers</b></div></div>
      <p>The same endpoint, installed on GPU servers inside your network.</p>
      <ul class="dk-ticks"><li>Runs with no internet connection</li><li>Prompts, outputs and weights never leave your network</li><li>Tuned to the GPUs you own</li><li>New versions arrive as releases your team applies</li></ul></div>
  </div>
  <div class="dk-panel dk-dark dk-trust">
    <div>__IC_LOCK__<div><b>Your weights stay yours</b><span>a fine-tune you bring is used only to serve your endpoint</span></div></div>
    <div>__IC_SHIELD__<div><b>Never used for training</b><span>your prompts and outputs are used only to check your endpoint's quality</span></div></div>
    <div>__IC_SERVER__<div><b>Not shared</b><span>no other customer's requests run on your GPUs</span></div></div>
  </div>"""),

("dark", "Next steps", """
  <div class="dk-split">
    <div class="dk-stack">
      <h2>Start with 30 minutes.</h2>
      <p class="dk-lede">Tell us the model, the traffic and what you need from it. We will tell you whether we think there is a gain worth having.</p>
      <p class="dk-cta"><a class="btn btn-p" href="__BOOK__" target="_blank" rel="noopener">Book 30 minutes</a></p>
      <dl class="dk-contact"><div><dt>Email</dt><dd><a href="mailto:__MAIL__">__MAIL__</a></dd></div><div><dt>Web</dt><dd>vitalops.ai</dd></div></dl>
    </div>
    <div class="dk-steps">
      <div class="dk-step"><span class="dk-n">01</span><b>A call</b><span>Your model, your traffic, your goal, and how you check quality today.</span></div>
      <div class="dk-step"><span class="dk-n">02</span><b>A baseline</b><span>Measured together on your current setup.</span></div>
      <div class="dk-step"><span class="dk-n">03</span><b>A proposal</b><span>Scope, measure, floor and fee, in writing.</span></div>
      <div class="dk-step"><span class="dk-n">04</span><b>Tuning</b><span>With your quality check run on every change.</span></div>
      <div class="dk-step"><span class="dk-n">05</span><b>Your endpoint</b><span>Live, with the report.</span></div>
    </div>
  </div>"""),
]

TOUR_FOLD = [  # product names in the walkthrough become what we do
 ('<i>01</i>Optimize</a>', '<i>01</i>Tune</a>'), ('<i>03</i>Serve</a>', '<i>03</i>Roll out</a>'), ('<i>04</i>Monitoring</a>', '<i>04</i>Monitor</a>'),
 ('<i>05</i>Edge</a>', '<i>05</i>Devices</a>'), ('<i>06</i>Fleet</a>', '<i>06</i>Agents</a>'),
 ("01 · Optimize", "01 · Tune"), ("02 · Optimize · Kernels", "02 · Kernels"), ("03 · Serve", "03 · Roll out"), ("04 · Serve · Monitoring", "04 · Monitor"), ("05 · Edge", "05 · Devices"), ("06 · Fleet", "06 · Agents"),
 ("You give Optimize a model, a target GPU, a latency target and an eval set. It tries different", "You give us a model, a target GPU, a latency target and an eval set. We try different"),
 ("ranks the candidates in a simulator, then benchmarks the best ones", "rank the candidates in a simulator, then benchmark the best ones"),
 ("Optimize benchmarks kernel candidates on real GPUs when they're available. When they aren't, it can use Sim, our GPU simulator.", "We benchmark kernel candidates on real GPUs when they're available. When they aren't, we use our GPU simulator."),
 ("Serve is an OpenAI-compatible server that runs the bundles Optimize produces.", "Your endpoint is an OpenAI-compatible server that runs the tuned bundle."),
 ("It runs in your cloud account or data centre, including air-gapped setups.", "It runs on VitalOps Cloud, in your cloud account or in your data centre, including air-gapped setups."),
 ("Serve tracks time to first token", "We track time to first token"),
 ("it can pass a suggested fix to Optimize", "a suggested fix goes back through tuning"),
 ("Edge picks the largest model", "For devices, we pick the largest model"),
 ("Fleet schedules agents across your GPUs, sends requests to GPUs that already have their prompt cached, and frees an agent's slot", "We schedule agents across your GPUs, send requests to GPUs that already have their prompt cached, and free an agent's slot"),
]

# ───────────────────────── Inference Studio: the mock screens ─────────────────────────
# Drawn with app.py's parts. Step times on the screens are Carnot's measured ones (Qwen2.5-0.5B, H100, batch 64:
# hq/context/carnot.md); everything else is a sample workspace.
def studio_screens():
    g = G
    ic_, lg_, stat, st, ab, mb, bh, evt, screen = g["ic"], g["lg"], g["stat"], g["st"], g["ab"], g["mb"], g["bh"], g["evt"], g["screen"]
    g["NAV_ICON"].update({"Machines": "cpu", "Workloads": "sliders-horizontal", "Pipeline": "workflow", "Simulations": "chart-line", "Builds": "package", "Repositories": "git-branch"})
    g["NAV_COUNT"].update({"Machines": "3", "Workloads": "3", "Builds": "2"})
    for k, on in (("s-mach", "Machines"), ("s-work", "Workloads"), ("s-pipe", "Pipeline"), ("s-sim", "Simulations"), ("s-build", "Builds")):
        g["NAV"][k] = [("chat-prod", [x + ("*" if x == on else "") for x in ("Machines", "Workloads", "Pipeline", "Simulations", "Builds")]), ("Account", ["Repositories", "API keys"])]
    old_bar = screen.__globals__["appbar"]
    screen.__globals__["appbar"] = lambda ws="acme-ml", env="prod": old_bar(ws, env).replace("<b>VitalOps</b>", "<b>Inference Studio</b>").replace("Search runs, models, kernels…", "Search")
    cr = lambda *xs: f' {ic_("chevron-right")} '.join(xs)
    row = lambda k, v, step=None: f'<b class="dt">{k}</b><span class="dd"{f" data-step={step}" if step else ""}>{v}</span>'
    done = st("ok", "done")

    mach = f"""
<div class="ph"><div><div class="crumb">{cr("chat-prod", "Machines", "h100-prod-01")}</div><p class="t1">{lg_("nvidia")}h100-prod-01 <span class="mu">4× H100 SXM · NVLink</span></p></div><div class="actions">{ab("Add machine", "plus")}{ab("Probe again", "play", "go")}</div></div>
<div class="pane">
  <div>
    <div class="blk">{bh("Connect a machine", "run on the machine with the GPU", ("copy",))}<pre class="is-term"><b>$</b> pip install vitalops
<b>$</b> vitalops login --key vo_live_••••7f2c
<b>$</b> vitalops probe
<i>  memory      </i><em data-step="1">done</em>
<i>  compute     </i><em data-step="2">done</em>
<i>  launches    </i><em data-step="3">done</em>
<i>  caches      </i><em data-step="4">done</em>
<span data-step="5">  sent to Inference Studio · project chat-prod</span></pre></div>
    <div class="blk">{bh("Machines", "4 in this project")}
      <table class="tbl"><tr><th>Name</th><th>GPU</th><th>Signed in by</th><th>Status</th></tr>
        <tr class="sel"><td>h100-prod-01</td><td>{lg_("nvidia")} 4× H100 SXM</td><td>Claude Code</td><td data-step="5">{st("ok", "probed")}</td></tr>
        <tr><td>h100-prod-02</td><td>{lg_("nvidia")} 4× H100 SXM</td><td>Claude Code</td><td>{st("ok", "probed")}</td></tr>
        <tr><td>l40s-batch-01</td><td>{lg_("nvidia")} 2× L40S</td><td>Claude Code</td><td>{st("ok", "probed")}</td></tr>
        <tr><td>a6000-dev</td><td>{lg_("nvidia")} 1× RTX 6000 Ada</td><td>Priya Nair</td><td>{st("ok", "probed")}</td></tr>
      </table></div>
  </div>
  <aside class="side">
    <div class="sh"><b>Probes</b><span class="mu">h100-prod-01</span></div>
    <div class="kv">{row("Memory", done, 1)}{row("Compute", done, 2)}{row("Launches", done, 3)}{row("Caches", done, 4)}</div>
    <div class="sh2">Client</div>
    <div class="kv">{row("Version", "vitalops 0.3")}{row("Key", "vo_live_••••7f2c")}{row("Run by", "Claude Code")}</div>
    <div class="ai" data-step="5"><b>{ic_("sparkles")}Ready</b>This machine can be used by every workload in chat-prod.</div>
    <div class="acts" data-step="5">{mb("Describe a workload", "sliders-horizontal", "go", act=True)}</div>
  </aside>
</div>"""

    work = f"""
<div class="ph"><div><div class="crumb">{cr("chat-prod", "Workloads", "daytime-chat")}</div><p class="t1">{lg_("qwen")}daytime-chat <span class="mu">Qwen2.5-0.5B on h100-prod-01</span></p></div><div class="actions">{ab("Duplicate", "copy")}{ab("Save", "check", "go")}</div></div>
<div class="ptabs"><span class="on">daytime-chat</span><span>nightly-batch</span><span>launch-week</span><span>{ic_("plus")} New</span></div>
<div class="pane">
  <div>
    <div class="blk">{bh("Model and traffic")}<div class="kv is-form">{row("Model", lg_("qwen") + " Qwen2.5-0.5B-Instruct")}{row("Repository", lg_("github") + " acme-ml/chat-server")}{row("Machine", "h100-prod-01 · H100 SXM")}{row("Concurrent users", "64", 1)}{row("Batch size", "64", 2)}{row("Prompt length", "1,200 tokens, typical", 3)}{row("Reply length", "300 tokens, typical", 3)}</div></div>
    <div class="blk">{bh("Goal")}<div class="is-goal"><span>Cost</span><span class="on" data-step="4">Speed</span><span>Capacity</span></div>
      <div class="kv is-form">{row("Limit", "cost no higher than today", 4)}{row("Answers", "the same tokens as today", 5)}</div></div>
  </div>
  <aside class="side">
    <div class="sh"><b>Workloads in chat-prod</b></div>
    <table class="tbl"><tr><th>Name</th><th>Machine</th><th class="n">Batch</th></tr>
      <tr class="sel"><td>daytime-chat</td><td>H100</td><td class="n">64</td></tr><tr><td>nightly-batch</td><td>L40S</td><td class="n">256</td></tr><tr><td>launch-week</td><td>H100</td><td class="n">256</td></tr></table>
    <div class="ai" data-step="5"><b>{ic_("sparkles")}One build per workload</b>Each workload gets code built for its model, its machine and its traffic.</div>
    <div class="acts" data-step="5">{mb("See the pipeline", "workflow", "go", act=True)}</div>
  </aside>
</div>"""

    stages = [("Embed", 20, 14), ("Attention", 96, 58), ("MLP", 118, 66), ("Norm", 26, 14), ("Logits", 44, 26), ("Sample", 18, 12)]
    x = 14; boxes = []
    for n, (name, a, b) in enumerate(stages):
        boxes.append(f'<g transform="translate({x} 0)"><rect class="bx" x="0" y="26" width="92" height="96" rx="6"/><text class="nm" x="46" y="44" text-anchor="middle">{name}</text>'
                     f'<rect class="t0" x="20" y="{112 - a // 2}" width="20" height="{a // 2}" rx="2"/><rect class="t1b" data-step="{n + 1}" x="52" y="{112 - b // 2}" width="20" height="{b // 2}" rx="2"/></g>'
                     + (f'<path class="ar" d="M{x + 94} 74h10"/>' if n < len(stages) - 1 else ""))
        x += 106
    pipe_svg = f'<svg class="is-pipe" viewBox="0 0 652 140"><text class="lgd" x="14" y="14">one decode step</text><rect class="t0" x="478" y="6" width="10" height="10" rx="2"/><text class="lgd" x="493" y="15">today</text><rect class="t1b" x="540" y="6" width="10" height="10" rx="2"/><text class="lgd" x="555" y="15">with the build</text>{"".join(boxes)}<text class="lgd" x="228" y="136" text-anchor="middle">repeated for each of 24 layers</text><path class="br" d="M122 126h212"/></svg>'
    pipe = f"""
<div class="ph"><div><div class="crumb">{cr("chat-prod", "Pipeline", "daytime-chat")}</div><p class="t1">{lg_("qwen")}Qwen2.5-0.5B on H100 <span class="mu">batch 64</span></p></div><div class="actions">{ab("Compare workloads", "columns-3")}{ab("Request build", "package", "go")}</div></div>
<div class="stats">{stat("Step time today", "2.69 ms", "vLLM, measured", "mu", count=False)}{stat("With the build", "1.54 ms", "predicted", "down", count=False)}{stat("Limited by", "Memory", "on this GPU", "mu", count=False)}{stat("Answers", "Same tokens", "checked on your GPU", "ok", count=False)}</div>
<div class="pane">
  <div>
    <div class="blk">{bh("Where the time goes", "h100-prod-01 · daytime-chat", ("maximize-2",))}{pipe_svg}</div>
    <div class="blk">{bh("Stages")}
      <table class="tbl"><tr><th>Stage</th><th>Runs</th><th>What changes</th></tr>
        <tr data-step="2"><td>Attention</td><td>24 per step</td><td>built for this batch and this GPU</td></tr>
        <tr data-step="3"><td>MLP</td><td>24 per step</td><td>built for this batch and this GPU</td></tr>
        <tr data-step="5"><td>Logits and sample</td><td>once per step</td><td>joined into one launch</td></tr>
      </table></div>
  </div>
  <aside class="side">
    <div class="sh"><b>This workload</b><span class="mu">daytime-chat</span></div>
    <div class="kv">{row("Model", "Qwen2.5-0.5B")}{row("Machine", "H100 SXM")}{row("Batch", "64")}{row("Goal", "Speed")}</div>
    <div class="ai" data-step="6"><b>{ic_("sparkles")}What there is to win</b>A build for this workload cuts the step from 2.69 ms to 1.54 ms with the same tokens.</div>
    <div class="acts" data-step="6">{mb("Request build", "package", "go", act=True)}{mb("Simulate first", "chart-line")}</div>
  </aside>
</div>"""

    pts = lambda ys, x0=58, dx=70: " ".join(f"{x0 + i * dx},{y}" for i, y in enumerate(ys))
    h100, l40s = [118, 112, 104, 92, 74, 46], [112, 104, 92, 72, 44, 12]
    sim_svg = (f'<svg class="is-chart" viewBox="0 0 470 170"><path class="ax" d="M40 8V140H452"/><text class="lgd" x="246" y="164" text-anchor="middle">batch size</text><text class="lgd" x="12" y="78" transform="rotate(-90 12 78)" text-anchor="middle">step time</text>'
               + "".join(f'<text class="lgd" x="{58 + i * 70}" y="152" text-anchor="middle">{b}</text>' for i, b in enumerate((8, 16, 32, 64, 128, 256)))
               + f'<path class="lim" d="M40 40H452"/><text class="lgd lm" x="448" y="34" text-anchor="end">latency limit</text>'
               + f'<polyline class="l1" points="{pts(h100)}"/><polyline class="l2" data-step="2" points="{pts(l40s)}"/>'
               + "".join(f'<circle class="ms" data-step="3" cx="{58 + i * 70}" cy="{h100[i]}" r="4"/>' for i in (1, 3))
               + f'<text class="lgd" x="330" y="64">H100</text><text class="lgd" x="330" y="30" data-step="2">L40S</text><circle class="ms" cx="60" cy="16" r="4"/><text class="lgd" x="70" y="20">measured</text><path class="l1" d="M130 16h18"/><text class="lgd" x="154" y="20">predicted</text></svg>')
    sim = f"""
<div class="ph"><div><div class="crumb">{cr("chat-prod", "Simulations")}</div><p class="t1">{ic_("chart-line")}Batch size on two machines <span class="mu">Qwen2.5-0.5B</span></p></div><div class="actions">{ab("Export", "download")}{ab("Run simulation", "play", "go")}</div></div>
<div class="pane">
  <div>
    <div class="blk">{bh("Predicted step time", "no GPU time used", ("maximize-2",))}{sim_svg}</div>
    <div class="blk">{bh("Scenarios", "3 workloads")}
      <table class="tbl"><tr><th>Workload</th><th>Machine</th><th class="n">Batch</th><th>Result</th></tr>
        <tr><td>daytime-chat</td><td>H100</td><td class="n">64</td><td data-step="3">{st("ok", "measured, matches the prediction")}</td></tr>
        <tr data-step="2"><td>nightly-batch</td><td>L40S</td><td class="n">256</td><td>{st("mu", "predicted")}</td></tr>
        <tr data-step="4" class="sel"><td>launch-week</td><td>L40S</td><td class="n">256</td><td>{st("bad", "over the latency limit")}</td></tr>
      </table></div>
  </div>
  <aside class="side">
    <div class="sh"><b>Change one thing</b></div>
    <div class="kv is-form">{row("Users", "64 → 256", 1)}{row("Machine", "H100 → L40S", 2)}{row("Batch size", "8 to 256")}{row("Number format", "as today")}</div>
    <div class="ai" data-step="4"><b>{ic_("sparkles")}launch-week</b>At batch 256 the L40S goes over your latency limit. The H100 stays inside it.</div>
    <div class="acts" data-step="4">{mb("Move launch-week to H100", "cpu", "go", act=True)}</div>
  </aside>
</div>"""

    build = f"""
<div class="ph"><div><div class="crumb">{cr("chat-prod", "Builds", "b-0142")}</div><p class="t1">{lg_("github")}acme-ml/chat-server <span class="mu">branch vitalops/daytime-chat</span></p></div><div class="actions">{ab("View diff", "git-branch")}{ab("Open pull request", "upload", "go")}</div></div>
<div class="stats">{stat("Step time before", "2.69 ms", "measured", "mu", count=False)}{stat("Predicted", "1.54 ms", "by the Studio", "mu", count=False)}{stat("Measured", "1.54 ms", "on h100-prod-01", "down", count=False)}{stat("Answers", "Same tokens", "reference check", "ok", count=False)}</div>
<div class="pane">
  <div>
    <div class="blk">{bh("Your agent", "Claude Code · over MCP")}
      {evt("10:02", "package", "Received build b-0142 for daytime-chat on H100", "brand")}
      {evt("10:02", "git-branch", "Cut branch <code>vitalops/daytime-chat</code> from <code>main</code>", "", 1)}
      {evt("10:04", "file-code", "Fitted the build into <code>serving/engine.py</code> and wrote <code>vitalops.lock</code>", "", 2)}
      {evt("10:06", "check", "Reference check on h100-prod-01: same tokens as before", "ok", 3)}
      {evt("10:09", "list-checks", "Repository checks from <code>AGENTS.md</code>: pytest, ruff · passed", "ok", 4)}
      {evt("10:09", "check", "Committed. Ready for review", "ok", 5)}</div>
    <div class="blk">{bh("vitalops.lock", "in the branch", ("copy",))}<pre class="is-term is-lock"><i>project   </i>chat-prod
<i>workloads </i>daytime-chat
<i>machine   </i>h100-prod-01 · H100 SXM
<i>build     </i>b-0142</pre></div>
  </div>
  <aside class="side">
    <div class="sh"><b>Built for</b><span class="mu">b-0142</span></div>
    <div class="kv">{row("Model", "Qwen2.5-0.5B")}{row("Machine", "H100 SXM")}{row("Workload", "daytime-chat")}{row("Batch", "64")}</div>
    <div class="sh2">Checks</div>
    <div class="kv">{row("Same tokens", st("ok", "yes"), 3)}{row("Repository checks", st("ok", "passed"), 4)}{row("Predicted against measured", st("ok", "matches"), 5)}</div>
    <div class="acts" data-step="5">{mb("Open pull request", "upload", "go", act=True)}</div>
  </aside>
</div>"""
    # ── the Studio's own shell, after Cadmium Studio: menu bar, toolbar, explorer, a centre, properties, status bar
    def tree(sel):
        def grp(name, n, kids, open_=True):
            ks = "".join(f'<a class="{"on" if k == sel else ""}">{ic_(i)}<span>{k}</span>{f"<em>{m}</em>" if m else ""}<i class="dot {d}"></i></a>' for k, i, m, d in kids)
            return f'<div class="grp">{ic_("chevron-down" if open_ else "chevron-right")}{ic_("folder")}<b>{name}</b><em>{n}</em></div>' + (f'<div class="kids">{ks}</div>' if open_ else "")
        return ('<aside class="ist-ex"><div class="hd">EXPLORER<span>' + ic_("plus") + ic_("refresh-cw") + ic_("list-filter") + '</span></div><div class="q">' + ic_("search") + 'Filter</div>'
                + '<div class="proj">' + ic_("chevron-down") + '<b>chat-prod</b></div>'
                + grp("Workloads", 4, [("nightly-batch", "sliders-horizontal", "", "warn"), ("rag-answers", "sliders-horizontal", "", "ok"), ("daytime-chat", "sliders-horizontal", "", "ok"), ("embed-docs", "sliders-horizontal", "", "warn")])
                + grp("Machines", 4, [("h100-prod-01", "cpu", "4 GPU", "ok"), ("h100-prod-02", "cpu", "4 GPU", "ok"), ("l40s-batch-01", "cpu", "2 GPU", "ok"), ("a6000-dev", "cpu", "1 GPU", "ok")])
                + grp("Builds", 2, [("b-0142", "package", "", "ok"), ("b-0139", "package", "", "mu")])
                + grp("Models", 2, [("Qwen2.5-7B", "box", "", "ok"), ("bge-m3", "box", "", "warn")])
                + grp("Scenarios", 2, [], False) + '</aside>')
    def shell(id_, tab, centre, props="", bottom="", status="Ready", label="", done=None, toast=None, sel="daytime-chat"):
        d = (f' data-done="{H.escape(done)}"' if done else "") + (f' data-toast="{H.escape(toast)}"' if toast else "")
        tabs = "".join(f'<span class="{"on" if x == tab else ""}">{ic_(i)}{x}</span>' for x, i in (("Overview", "columns-3"), ("Path", "workflow"), ("Scenarios", "copy"), ("Changes", "list-checks"), ("Machines", "cpu")))
        menu = "".join(f"<span>{m}</span>" for m in ("File", "Edit", "View", "Project", "Workload", "Help"))
        return (f'<div class="frame" data-title="{H.escape(label)}"><figure class="mock dark ist" id="{id_}" role="img" aria-label="{H.escape(label)}"{d}><div class="app" aria-hidden="true">'
                f'<div class="ist-menu"><span class="lgo">IS</span>{menu}<span class="crumbs">chat-prod {ic_("chevron-right")} <b>{tab}</b></span><span class="srch">{ic_("search")}Search<kbd>Ctrl K</kbd></span><span class="who"><i>PN</i>Priya Nair</span></div>'
                f'<div class="ist-tool"><span class="ib">{ic_("folder")}</span><span class="ib">{ic_("download")}</span><i class="sep"></i><span class="ib">{ic_("rotate-ccw")}</span><span class="ib">{ic_("rotate-cw")}</span><i class="sep"></i><span class="ib on">{ic_("mouse-pointer-2") if os.path.exists(os.path.join(HERE, "icons/lucide/mouse-pointer-2.svg")) else ic_("maximize-2")}</span><span class="ib">{ic_("search")}</span><i class="sep"></i>'
                f'<span class="run">{ic_("play")}Simulate</span><span class="run b">{ic_("package")}Request build</span><span class="grow"></span><span class="key">{ic_("key")}Your model key · Claude</span></div>'
                f'<div class="ist-body{"" if props else " noprops"}">{tree(sel)}<div class="ist-mid"><div class="ist-tabs">{tabs}</div>{centre}{bottom}</div>{props}</div>'
                f'<div class="ist-status"><i class="dot ok"></i>{status}<span class="grow"></span><span>4 machines · 11 GPUs probed</span><span>Carnot 0.4</span></div></div></figure></div>')

    # ── the one mark: today on the left, the fastest possible on the right; the bar's length is how much there is
    #    to win, the filled part is what a build has won (measured), the hollow tick is what was predicted
    def mark(head, won=0, pred=None, step=None):
        pr = f'<u style="left:{pred}%"></u>' if pred is not None else ""
        return f'<span class="mk" style="width:{head}%"><i{f" data-step={step}" if step else ""} style="width:{won}%"></i>{pr}</span>'
    tag = lambda text, kind="": f'<i class="tag {kind}">{text}</i>'
    kvp = lambda *rows: '<div class="pkv">' + "".join(f'<b>{k}</b><span>{v}</span>' for k, v in rows) + '</div>'
    legend = '<span class="mk-lg"><i class="t"></i>today<i class="p"></i>predicted<i class="w"></i>measured<i class="f"></i>fastest possible</span>'
    def cell(m="", t_="", sub="", cls="", step=None):
        return f'<td class="{cls}"{f" data-step={step}" if step else ""}>{m}<span class="cs">{t_}<em>{sub}</em></span></td>' if (m or t_) else '<td class="no">not placed</td>'
    def wl(name, model, goal, dot="ok"):
        return f'<td class="wl"><b><i class="dot {dot}"></i>{name}</b><span>{model}</span><em>{goal}</em></td>'

    # 1. the table: workloads by kind of machine, most to win first
    rows = "".join((
        f'<tr class="sel">{wl("nightly-batch", "Qwen2.5-7B", "done by 06:00", "warn")}{cell(mark(62, 0, 58), tag("Proposed", "pr"), "finishes in time", "prop", 2)}{cell(mark(92, 18, 20), tag("In production", "warn"), "b-0139 · late")}{cell()}</tr>',
        f'<tr>{wl("rag-answers", "Qwen2.5-7B", "first token within 3 s")}{cell(mark(70, 0, 64), tag("No build"), "request one")}{cell()}{cell()}</tr>',
        f'<tr>{wl("daytime-chat", "Qwen2.5-7B", "first token within 2 s")}{cell(mark(46, 66, 64), tag("In production", "ok"), "b-0142")}{cell(mark(54, 0, 50), tag("Predicted"), "not placed")}{cell(mark(40, 60, 62), tag("Build ready"), "b-0140 · dev")}</tr>',
        f'<tr>{wl("embed-docs", "bge-m3", "cost", "warn")}{cell()}{cell(mark(38, 40, 44), tag("Out of date", "warn"), "the model changed")}{cell()}</tr>'))
    overview = (f'<div class="ist-info"><span>4 workloads</span><span>3 kinds of machine · 11 GPUs</span><span class="rev">Sorted by</span><span class="chip">most to win {ic_("chevron-down")}</span><span class="grow"></span>{legend}</div>'
                f'<div class="ist-tbl"><table><tr><th>Workload</th><th>{lg_("nvidia")}H100 SXM<em>8 GPUs · 2 machines</em></th><th>{lg_("nvidia")}L40S<em>2 GPUs · 1 machine</em></th><th>{lg_("nvidia")}RTX 6000 Ada<em>1 GPU · dev</em></th></tr>{rows}</table>'
                f'<div class="ist-prop" data-step="2">{ic_("sparkles")}<span><b>Proposed by the Studio.</b> Run nightly-batch on the H100 machines between 22:00 and 06:00, when chat is quiet. Predicted to finish before the deadline with no new hardware.</span><span class="run">{ic_("copy")}Open as a scenario</span></div></div>')
    def chg(icon, cls, title, detail, right, step=None):
        return f'<div class="cg"{f" data-step={step}" if step else ""}><span class="ci {cls}">{ic_(icon)}</span><span class="ct"><b>{title}</b><em>{detail}</em></span>{right}</div>'
    cmd = lambda c: f'<code class="cmd">{c}</code>'
    attention = (chg("triangle-alert", "warn", "nightly-batch finished after 06:00 on 3 nights this week", "seen in production on l40s-batch-01", tag("Proposal ready", "pr"))
                 + chg("rotate-cw", "warn", "bge-m3 changed in acme-ml/search", "1 build is out of date", cmd("vitalops build embed-docs"), 3)
                 + chg("cpu", "", "Driver updated on l40s-batch-01", "its probes are out of date", cmd("vitalops probe"), 4))
    bottom_o = f'<div class="ist-bot att"><div class="bt"><span class="on">{ic_("list-checks")}Needs attention <em>3</em></span><span>History</span><span class="grow"></span><span class="mu">each has one command your agent can run</span></div><div class="cgs">{attention}</div></div>'
    props_o = ('<aside class="ist-pr"><div class="hd">PROPERTIES<span>nightly-batch · H100</span></div>'
               + '<h5>' + ic_("chevron-down") + 'THIS CELL</h5>' + kvp(("Workload", "nightly-batch"), ("Model", "Qwen2.5-7B"), ("Machines", "H100 SXM · 8 GPUs"), ("State", tag("Proposed", "pr")), ("Goal", "done by 06:00"))
               + '<h5>' + ic_("chevron-down") + 'THE MARK</h5><div class="mk-big">' + mark(100, 0, 58) + '<div><span>today</span><span>fastest possible</span></div></div>'
               + kvp(("Today", "on the L40S machine"), ("Predicted", "here, with a build"), ("Measured", "not run yet"), ("Fastest possible", "on H100 SXM"))
               + '<h5>' + ic_("chevron-down") + 'PLACEMENT</h5>' + kvp(("Now", "l40s-batch-01 · 2 GPUs"), ("Proposed", "both H100 machines"), ("When", "22:00 to 06:00"), ("Shares with", "daytime-chat, rag-answers"))
               + '<h5>' + ic_("chevron-down") + 'PRODUCTION</h5>' + kvp(("Watched by", "the client"), ("This week", tag("Late on 3 nights", "warn")), ("Prediction", tag("Trusted here", "ok")))
               + '</aside>')

    # 2. the path: one workload's route as lanes the Studio lays out, then down the ladder to a stage
    def lane(title, slack, body, tight=False):
        return f'<div class="ln{" tight" if tight else ""}"><div class="lh"><b>{title}</b>{tag("least slack", "warn") if tight else ""}<span class="sl"><i style="width:{slack}%"></i></span></div>{body}</div>'
    card = lambda title, *lines, cls="": f'<div class="cd {cls}"><b>{title}</b>' + "".join(f"<span>{x}</span>" for x in lines) + '</div>'
    def gcard(name, sel=-1):
        g_ = "".join(f'<i class="{"sel" if k == sel else ""}"><s>GPU {k}</s>{mark(100, 66 if name.endswith("01") else 64, 64)}</i>' for k in range(4))
        return f'<div class="cd mc"><b>{name}</b><span>4× H100 SXM · NVLink · 2 copies of the model</span><div class="gl">{g_}</div></div>'
    stg = "".join(f'<div class="sg2{" sel" if n == "Attention" else ""}"><b>{n}</b>{mark(h, w, w - 2, k + 1)}</div>' for k, (n, h, w) in enumerate((("Embed", 30, 50), ("Attention", 96, 70), ("MLP", 100, 68), ("Norm", 26, 40), ("Logits", 52, 62), ("Sample", 34, 80))))
    # the whole project as one flow, laid out by the Studio in fixed columns: a band's width is its share of the
    # traffic, the selected workload's route is lit, and every machine carries the mark for each of its GPUs
    def fnode(x, y, w, h, title, *lines, cls="", extra=""):
        return (f'<div class="fn {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><b>{title}</b>'
                + "".join(f"<span>{s}</span>" for s in lines) + extra + '</div>')
    def band(x1, y1, x2, y2, w, cls):
        m = (x1 + x2) / 2
        return f'<path class="{cls}" stroke-width="{w}" d="M{x1} {y1} C{m} {y1} {m} {y2} {x2} {y2}"/>'
    def gmarks(n, won, pred, sel=-1):
        return '<div class="gr">' + "".join(f'<i class="{"sel" if k == sel else ""}">{mark(100, won, pred)}</i>' for k in range(n)) + '</div>'
    cols = "".join(f'<span class="fh" style="left:{x}px">{t_}</span>' for x, t_ in ((0, "Inputs"), (164, "Router"), (272, "Queue and batch"), (394, "Machines and GPUs"), (602, "Outputs")))
    bands = (band(132, 59, 164, 59, 14, "a") + band(132, 143, 164, 143, 6, "b") + band(132, 227, 164, 227, 10, "c")
             + band(240, 59, 272, 76, 14, "a") + band(240, 143, 272, 124, 6, "b") + band(240, 227, 272, 227, 10, "c")
             + band(362, 80, 394, 59, 10, "a") + band(362, 120, 394, 143, 10, "a") + band(362, 227, 394, 227, 10, "c")
             + band(570, 59, 602, 80, 10, "a") + band(570, 143, 602, 120, 10, "a") + band(570, 227, 602, 227, 10, "c"))
    flow = (f'<div class="flow">{cols}<svg viewBox="0 0 698 270" aria-hidden="true">{bands}</svg>'
            + fnode(0, 22, 132, 74, "Chat", "64 users at once", "1,200 in · 300 out", cls="sel")
            + fnode(0, 106, 132, 74, "RAG answers", "16 users at once", "6,000 in · 400 out")
            + fnode(0, 190, 132, 74, "Nightly batch", "40,000 documents", "2,000 in · 150 out")
            + fnode(164, 22, 76, 242, "Router", "by kind", "of input")
            + fnode(272, 22, 90, 158, "Batch", "64 requests", "a step", "waits for a", "full batch", cls="warnc", extra=tag("least slack", "warn"))
            + fnode(272, 190, 90, 74, "Queue", "overnight", "22:00 start")
            + fnode(394, 22, 176, 74, "h100-prod-01", "4× H100 SXM · 2 copies", cls="sel", extra=gmarks(4, 66, 64, 0))
            + fnode(394, 106, 176, 74, "h100-prod-02", "4× H100 SXM · 2 copies", extra=gmarks(4, 64, 64))
            + fnode(394, 190, 176, 74, "l40s-batch-01", "2× L40S · 1 copy each", cls="warnc", extra=gmarks(2, 18, 20))
            + fnode(602, 22, 96, 158, "Replies", "streamed", "first token", "within 2 s", cls="okc", extra=tag("within limit", "ok"))
            + fnode(602, 190, 96, 74, "Summaries", "files", "done by 06:00", cls="warnc")
            + '</div>')
    path = (f'<div class="ist-info"><span class="chip">{ic_("sliders-horizontal")}daytime-chat {ic_("chevron-down")}</span><span>64 users at once</span><span>first token within 2 s</span><span class="grow"></span>{legend}</div>'
            '<div class="ist-path">' + flow
            + '<div class="req"><h6>One request, start to finish</h6><div class="rb"><i class="w" style="flex:30">waits for a batch</i><i style="flex:22">reads the prompt</i><i class="d" style="flex:40">writes the reply, one decode step a token</i><i style="flex:8">sent</i></div><p>The wait is the part with the least slack. A build acts on the reply: each decode step below.</p></div>'
            + f'<div class="ladder"><span>Fleet</span>{ic_("chevron-right")}<span>h100-prod-01</span>{ic_("chevron-right")}<span>GPU 0</span>{ic_("chevron-right")}<b>One decode step</b>{ic_("chevron-right")}<span>Attention</span><span class="grow"></span><em>build b-0142</em></div>'
            f'<div class="stgs">{stg}</div></div>')
    props_p = ('<aside class="ist-pr"><div class="hd">PROPERTIES<span>Batch</span></div>'
               + '<h5>' + ic_("chevron-down") + 'LEAST SLACK</h5>' + kvp(("Where", "Queue and batch"), ("Why", "requests wait for a full batch"), ("Costs", "time to first token"))
               + '<h5>' + ic_("chevron-down") + 'PROPOSED</h5><p class="pp">' + ic_("sparkles") + 'Send a batch when it is full or after a short wait, whichever comes first. Predicted to bring the first token well inside the limit.</p>'
               + '<h5>' + ic_("chevron-down") + 'STAGE · ATTENTION</h5><div class="mk-big">' + mark(100, 70, 68) + '<div><span>today</span><span>fastest possible</span></div></div>'
               + kvp(("Runs", "28 times a step"), ("Limited by", "memory"), ("Build", "b-0142"), ("Answers", tag("Same tokens", "ok")), ("Predicted", tag("Matches measured", "ok")))
               + '</aside>')

    # 3. a scenario: a short list of edits, the table before and after
    def mini(title, cells, cls=""):
        r = "".join(f'<tr><td class="wl"><b>{n}</b></td><td class="{c1}">{m1}</td><td class="{c2}">{m2}</td><td class="lim {lc}">{lim}</td></tr>' for n, m1, c1, m2, c2, lim, lc in cells)
        return f'<div class="mini {cls}"><h6>{title}</h6><table><tr><th></th><th>H100 SXM</th><th>L40S</th><th>Limit</th></tr>{r}</table></div>'
    before = mini("Today", [("nightly-batch", "", "no", mark(92, 18, 20), "", "late", "bad"), ("rag-answers", mark(70, 0, 64), "", "", "no", "met", "ok"), ("daytime-chat", mark(46, 66, 64), "", "", "no", "met", "ok")])
    after = mini("With this scenario", [("nightly-batch", mark(62, 0, 58), "chg", "", "no", "met", "ok"), ("rag-answers", mark(70, 0, 64), "", "", "no", "met", "ok"), ("daytime-chat", mark(46, 66, 64), "", "", "no", "met at twice the users", "ok")], "aft")
    ask = (f'<div class="ist-bot qa"><div class="bt"><span class="on">{ic_("sparkles")}Ask</span><span class="grow"></span><span class="mu">uses your model key</span></div>'
           f'<div class="say"><p class="me">what if chat doubles while the batch runs overnight on the H100s?</p><p class="it" data-step="2">{ic_("check")}Added edit 2. Every limit is still met. The path with the least slack is batching for daytime-chat.</p></div></div>')
    holds = ('<div class="holds"><h6>What holds, and what it rests on</h6>'
             + chg("check", "ok", "nightly-batch done by 06:00", "predicted on H100 SXM · the build is not made yet", tag("Predicted", "pr"))
             + chg("check", "ok", "daytime-chat first token within 2 s at 128 users", "build b-0142 · predictions on this machine have matched", tag("Trusted here", "ok"))
             + chg("check", "ok", "rag-answers first token within 3 s", "unchanged by this scenario", tag("Unchanged"))
             + chg("triangle-alert", "warn", "Least slack: batching for daytime-chat", "requests wait for a full batch", tag("Open the path")) + '</div>')
    scen = (f'<div class="ist-info"><span class="chip">{ic_("copy")}batch-overnight {ic_("chevron-down")}</span><span>2 edits</span><span>{tag("Proposed by the Studio", "pr")}</span><span class="grow"></span><span class="run">{ic_("upload")}Share</span><span class="run b">{ic_("check")}Apply</span></div>'
            f'<div class="ist-scn"><div class="eds"><h6>Edits to the plan</h6>'
            f'<div class="sed"><i>1</i><span><b>Move nightly-batch</b> from l40s-batch-01 to the H100 machines, 22:00 to 06:00</span></div>'
            f'<div class="sed" data-step="2"><i>2</i><span><b>Chat users</b> 64 → 128</span></div>'
            f'<div class="sed add">{ic_("plus")}<span>Add an edit</span></div>'
            f'<h6>What it takes</h6><div class="sed nt">{ic_("package")}<span>1 build: nightly-batch on H100 SXM</span></div><div class="sed nt">{ic_("cpu")}<span>No new hardware. l40s-batch-01 is freed.</span></div>'
            f'<h6>To apply</h6><code class="cmd">vitalops apply batch-overnight</code></div>'
            f'<div class="cmp">{before}<div class="arr">{ic_("chevron-right")}</div>{after}{holds}</div></div>')

    # 4. changes: what needs attention, and what happened, with the evidence
    hist = (chg("package", "ok", "Build b-0142 applied to acme-ml/chat-server", "branch vitalops/daytime-chat · pull request #418 · by Claude Code", tag("Merged", "ok"))
            + chg("check", "ok", "b-0142 checked on h100-prod-01", "same tokens · repository checks passed · predicted matches measured", tag("Evidence", ""), 1)
            + chg("sparkles", "", "Your agent found 1 change beyond b-0142", "tokenizer ran on the GPU thread between steps · sent to VitalOps", tag("In Carnot 0.5", "ok"), 2)
            + chg("git-branch", "", "Plan written to acme-ml/chat-server", "vitalops.lock · by the client", tag("Committed", "")))
    changes = (f'<div class="ist-info"><span>Needs attention <b>3</b></span><span>History</span><span class="grow"></span><span class="chip">{ic_("list-filter")}Everyone and every agent</span></div>'
               f'<div class="ist-chg"><h6>Needs attention</h6>{attention}<h6>Earlier</h6>{hist}</div>')
    props_c = ('<aside class="ist-pr"><div class="hd">EVIDENCE<span>b-0142</span></div>'
               + '<h5>' + ic_("chevron-down") + 'BUILT FOR</h5>' + kvp(("Workload", "daytime-chat"), ("Model", "Qwen2.5-7B"), ("Machines", "H100 SXM"), ("Carnot", "0.4"))
               + '<h5>' + ic_("chevron-down") + 'CHECKS</h5>' + kvp(("Answers", tag("Same tokens", "ok")), ("Repository", tag("Checks passed", "ok")), ("Predicted", tag("Matches measured", "ok")))
               + '<h5>' + ic_("chevron-down") + 'THE MARK</h5><div class="mk-big">' + mark(100, 66, 64) + '<div><span>today</span><span>fastest possible</span></div></div>'
               + '<h5>' + ic_("chevron-down") + 'IN THE REPOSITORY</h5>' + kvp(("Branch", "vitalops/daytime-chat"), ("Pull request", "#418"), ("By", "Claude Code"), ("Lock file", "vitalops.lock"))
               + '<h5>' + ic_("chevron-down") + 'FOUND BY YOUR AGENT</h5>' + kvp(("Changes", "1"), ("Reported", tag("Sent to VitalOps")), ("Fixed in", tag("Carnot 0.5", "ok")))
               + '</aside>')
    mid = lambda html: f'<div class="ist-page amain">{html}</div>'
    S = dict(
        mach=shell("st-mach", "Machines", mid(mach), status="h100-prod-01 probed", label="Inference Studio: machines connected with the client and probed", done="✓ Added", toast="h100-prod-01 is ready for chat-prod", sel="h100-prod-01"),
        over=shell("st-over", "Overview", overview, props_o, bottom_o, status="3 need attention", label="Inference Studio: every workload on every kind of machine, most to win first", sel="nightly-batch"),
        path=shell("st-path", "Path", path, props_p, status="daytime-chat · within its limit", label="Inference Studio: one workload's path from input to answer, down to a stage of one decode step"),
        scen=shell("st-scen", "Scenarios", scen, "", ask, status="batch-overnight · every limit met", label="Inference Studio: a scenario as edits to the plan, with the table before and after", sel="nightly-batch"),
        chg=shell("st-chg", "Changes", changes, props_c, status="3 need attention", label="Inference Studio: what needs attention and what happened, with the evidence for a build", sel="b-0142"))
    # the banner: one screen that plays like a recording; a cursor clicks through the four places (pages.js)
    def app_of(key, html):
        m = re.search(r'<div class="app" aria-hidden="true">(.*)</figure></div>$', html, re.S)
        return f'<div class="app{" on" if key == "over" else ""}" data-scr="{key}" aria-hidden="true">' + re.sub(r' data-step="?\d+"?', "", m.group(1))
    S["rec"] = ('<div class="rec"><div class="frame"><figure class="mock dark ist rec" data-rec id="st-rec" role="img" aria-label="Inference Studio: a session that opens a proposal as a scenario, follows the path of a workload and reads the evidence for a build">'
                + "".join(app_of(k, S[k]) for k in ("over", "scen", "path", "chg"))
                + '</figure></div><div class="car-bar"><span class="car-title">Overview · every workload on every kind of machine</span></div></div>')
    screen.__globals__["appbar"] = old_bar
    return S

FAQ_STUDIO = [
 ("How is this different from running Claude ourselves?", "An agent on its own improves code by trial: change something, time it, try again. Inference Studio runs on Carnot, our proprietary compiler built on the physics of the chip. Carnot probes your GPU, builds a model of how it behaves, and works out the machine code for your model in one pass, with no trial runs on your hardware. It also tells you the fastest your model can run on that GPU, so you know how close you are. Your agent then applies the code and checks it."),
 ("What leaves my machine?", "The results of the probes the client runs on your GPU, and a description of the computation your model performs. Your weights and your prompts stay where they are."),
 ("Which coding agents does it work with?", "Any agent that can run a command or use MCP, Claude Code included. The agent installs the client, describes your model to the Studio, and applies the build to your repository."),
 ("How do I know the faster code gives the same answers?", "Every build is checked on your own GPU against the code it replaces before your agent commits it. The Studio shows the predicted time beside the measured one."),
 ("Which chips does it work on?", "Any chip. Carnot has no list of supported hardware. It probes the machine you have and builds its model of that chip from what it measures. That holds for GPUs and CPUs from any maker."),
]

def carnot_stage(cap):
    """Carnot at work, as one panel that plays four stages: probe results float as named numbers, morph into the
    blocks of a chip, a solver runs over it, and machine code comes out. A script sets the class st-0 to st-3
    (pages.js on the Studio's page, a few lines of its own on Sadi's). Values are sample figures for a GPU of the
    H100's class. Shared by the Studio's page and Sadi's."""
    toks = [("hbm.read", "3.2 TB/s", 4, 6, 4, 12, 13, 34), ("hbm.size", "80 GB", 6, 62, 4, 54, 13, 34),
            ("nvlink", "450 GB/s", 68, 8, 83, 12, 13, 34), ("launch", "2.4 µs", 38, 79, 83, 54, 13, 34),
            ("l2.read", "9.6 TB/s", 36, 41, 20, 45, 29.5, 10), ("l2.size", "50 MB", 3, 44, 50.5, 45, 29.5, 10),
            ("sm.count", "132", 39, 22, 20, 11, 14, 31), ("fma", "2 /cy", 7, 25, 35, 11, 14, 31), ("tensor", "1,024 /cy", 66, 46, 50, 11, 14, 31), ("clock", "1.98 GHz", 67, 27, 65, 11, 14, 31),
            ("smem", "228 KB", 4, 81, 20, 58, 14, 31), ("smem.lat", "29 cy", 37, 60, 35, 58, 14, 31), ("regs", "64 K", 37, 4, 50, 58, 14, 31), ("warps", "64 /SM", 69, 65, 65, 58, 14, 31)]
    tk = "".join(f'<i class="tk" style="--x:{x};--y:{y};--gx:{gx};--gy:{gy};--gw:{gw};--gh:{gh};--d:{k * .17:.2f}s"><u>{n}</u><b>{v}</b></i>' for k, (n, v, x, y, gx, gy, gw, gh) in enumerate(toks))
    flow = ('<svg class="cs-sv" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
            '<rect class="die" x="18" y="7" width="64" height="86" rx="2"/>'
            + "".join(f'<path class="fl" d="{d}"/>' for d in ("M17 29 C19 29 19 50 21 50", "M17 71 C19 71 19 50 21 50", "M35 45 V42", "M65 45 V42", "M35 55 V58", "M65 55 V58", "M83 29 C81 29 81 50 79 50"))
            + '</svg>')
    conv = '<svg class="cs-cv" viewBox="0 0 120 44" aria-hidden="true"><path d="M4 6 C20 8 26 30 44 34 S80 38 116 39"/><text x="4" y="42">residual</text></svg>'
    ptx = "".join(f'<p style="--d:{k * .3:.2f}s">{l}</p>' for k, l in enumerate((
        '<em>// decode_mlp · sm_90a · 128 threads</em>',
        '<u>/*0040*/</u> <i>LDGSTS.E.BYPASS.128</i> [R9], desc[UR6][R6.64] ;',
        '<u>/*0050*/</u> <i>LDG.E.128.CONSTANT</i> R4, desc[UR6][R2.64] ;',
        '<u>/*0060*/</u> <i>DEPBAR.LE</i> SB0, 0x1 ;',
        '<u>/*0070*/</u> <i>HMMA.16816.F32.BF16</i> R12, R16, R20, R12 ;',
        '<u>/*0080*/</u> <i>FFMA</i> R3, R1, R2, R3 ;',
        '<u>/*0090*/</u> <i>BAR.SYNC.DEFER_BLOCKING</i> 0x0 ;',
        '<u>/*00a0*/</u> <i>STG.E.128</i> desc[UR6][R8.64], R12 ;',
        '<u>/*00b0*/</u> <i>EXIT</i> ;')))
    return ('<div class="cs-stg st-0"><div class="cs-tabs"><span>probe results</span><span>model of the chip</span><span>solve</span><span>compile</span></div>'
            f'<div class="cs-cvs">{flow}{tk}{conv}<div class="cs-pg"><u>your model</u>matmul → norm → attention → mlp</div><div class="cs-cc"><b>compiler</b><small>model + program in, machine code out</small></div><div class="cs-ptx">{ptx}</div></div>'
            f'<p class="cs-cap">{cap}</p></div>')

def inference_page():
    g = G
    S = studio_screens()
    hero = phero("racks-teal", "Inference Studio",
                 "Your model, as fast as <em>your GPU allows</em>",
                 "Inference Studio probes your GPU, works out how fast your model can run on it, and sends your coding agent the code that gets there. You review a pull request.",
                 [],
                 [("btn-w", BOOK, "Book a walkthrough", "calendar", True), ("btn-g", "#tour", "See how it works", "play", False)],
                 shot=S["rec"])
    step = g["tour_step"]
    steps = [
     step("01 · Connect", "w-connect", "Probe the machine you run on",
          "Install the client on each machine with GPUs and sign in with a key from the Studio. It runs short probes on the GPU: memory, compute, launches, caches. From the results the Studio builds a model of how that machine behaves. The Studio opens in any browser, so the machine can be a server you only reach over SSH.",
          S["mach"], "NVIDIA H100, L40S and RTX-class GPUs. <code>pip install vitalops</code>. Claude Code and other coding agents, over MCP or the command line.",
          [("key", "One key from the Studio signs the client in."), ("monitor", "Open the Studio from any machine, including one with no GPU."), ("bot", "Your coding agent can install and run the client for you.")], label="What you do"),
     step("02 · Overview", "w-overview", "See where there is most to win",
          "One table holds every workload on every kind of machine you have. Each cell carries the same bar: where you are today, what a build is predicted to give, what it gave when measured, and the fastest this machine can go. The longest bars are where the effort pays. The Studio also proposes where each workload should run.",
          S["over"], "Several models, several kinds of input, several machines, several GPUs in a machine.",
          [("columns-3", "Every workload and every machine in one view."), ("sparkles", "Placements proposed from the Studio's model of your machines."), ("list-checks", "What is out of date, with the one command that fixes it.")], label="What it shows"),
     step("03 · Path", "w-path", "Follow one workload from input to answer",
          "Open a cell to see that workload's path: the input, how requests are routed and batched, each machine and each GPU, and the output. The Studio lays it out and marks the part with the least slack. From a GPU you can go down to one decode step and to each stage of it.",
          S["path"], "Any workload in the project. Production is watched by the client that is already there.",
          [("workflow", "The whole path, laid out for you."), ("triangle-alert", "The bottleneck is marked, wherever it is."), ("cpu", "Down to one stage of one step on one GPU.")], label="What it shows"),
     step("04 · Scenarios", "w-scenarios", "Try a change before you make it",
          "A scenario is a short list of edits to the plan: move a workload, add users, change a batch size. Type it in plain words or change a number. The Studio shows the table before and after and which limits hold, without using your GPUs.",
          S["scen"], "Your own model key for the plain-words part: Claude and other models.",
          [("copy", "A what-if is a few edits you can read."), ("play", "A prediction takes no GPU time."), ("check", "Applying it is one command for your agent.")], label="Why it helps"),
     step("05 · Changes", "w-changes", "Your agent applies it. You see the evidence.",
          "The Studio sends code built for one workload on one kind of machine. Your coding agent fits it into your repository on a branch, checks on your GPU that the answers are unchanged, runs your repository's checks and opens a pull request. Anything your agent improves beyond the build is reported to us, and the next release does it for everyone.",
          S["chg"], "GitHub and GitLab. Claude Code and other coding agents. The checks your repository already defines.",
          [("git-branch", "A branch and a pull request, reviewed like any other."), ("badge-check", "Answers checked on your GPU before the commit."), ("chart-line", "Predicted and measured, side by side.")], label="What you get"),
    ]
    tabs = "".join(f'<a href="#{i}"{" class=on" if n == 0 else ""}><i>{n + 1:02d}</i>{t}</a>' for n, (i, t) in enumerate((("w-connect", "Connect"), ("w-overview", "Overview"), ("w-path", "Path"), ("w-scenarios", "Scenarios"), ("w-changes", "Changes"))))
    tour = (f'<section class="tour" id="tour" aria-labelledby="h-tour"><div class="wrap"><h2 class="sr-only" id="h-tour">Walkthrough</h2><span class="k tour-k" aria-hidden="true">Walkthrough</span></div>'
            f'<div class="tour-bar"><nav class="wrap" aria-label="Walkthrough steps">{tabs}</nav></div>{"".join(steps)}</section>')
    def slab(cls, role, name, line, para, motif, link=""):
        a = f'<a class="stk-u" href="https://www.{link}" target="_blank" rel="noopener">{link} <i aria-hidden="true">↗</i></a>' if link else ""
        return (f'<div class="stk-l {cls}"><div class="stk-t"><span class="stk-r">{role}</span><h3>{name}</h3><b>{line}</b><p>{para}</p>{a}</div>'
                f'<div class="stk-m" aria-hidden="true">{motif}</div></div>')
    pill = lambda t, c="": f'<span class="stk-p {c}">{t}</span>'
    arr = '<i class="stk-a">→</i>'
    m_studio = ('<div class="stk-bars">' + "".join(f'<span><em>{n}</em><i class="stk-bar"><b style="width:{w}%"></b><u style="left:{u}%"></u></i></span>' for n, w, u in (("chat", 62, 66), ("search", 0, 58), ("batch", 30, 74)))
                + '<small><span>today</span><span>fastest possible</span></small></div>')
    m_carnot = f'<div class="stk-row">{pill("probe")}{arr}{pill("model")}{arr}{pill("solve")}{arr}{pill("machine code", "hot")}</div><small>one pass, no trial runs</small>'
    m_scram = (f'<pre class="stk-code"><i>for</i> row <i>in</i> rows:\n    total += score(row)</pre>'
               f'<div class="stk-row">{arr}{pill("native speed", "hot")}{pill("proved correct", "hot")}</div>')
    m_cimo = f'<div class="stk-row stk-cm"><span class="stk-in">{pill("C")}{arr}{pill("cimo", "hot")}</span>{arr}<span class="stk-fork stk-tg">' + "".join(pill(x, "hot") for x in ("x86-64", "Arm64", "RISC-V", "PTX", "AMDGPU", "SPIR-V")) + '</span></div>'
    stack = ('<section class="stk" id="stack"><div class="wrap"><span class="stk-k">The stack</span>'
             '<h2>We own every layer between your model and the chip.</h2>'
             '<p class="stk-lede">A layer we do not own is a layer we cannot make faster. So each one is ours, and the two that everything rests on are open source.</p>'
             '<div class="stk-top"><span>your model · your traffic</span></div><div class="stk-stack">'
             + slab("s1", "What you use", "Inference Studio", "See it, try it, decide.", "Every workload on every machine, and what a change would do before you make it.", m_studio)
             + slab("s2", "What makes it fast", "Carnot", "Our compiler for anything, against everything.", "Probes your GPU, models how it behaves, and works out the machine code in one pass.", m_carnot)
             + slab("s3", "Open source", "scramjit", "Ordinary Python, compiled and proved.", "Your Python, plain loops included, at native speed and checked against formal proofs.", m_scram, "scramjit.dev")
             + slab("s4", "Open source", "cimo", "One compiler for CPUs and GPUs.", "Ours from source to machine code, so Carnot never has to optimize around a black box.", m_cimo, "cimo.dev")
             + '</div><div class="stk-chip"><span>your CPUs and GPUs</span></div></div></section>')
    # how the work is split: the client and the customer's agent on their machine, Carnot on our server.
    # The server panel plays four stages (pages.js): named numbers float, morph into the blocks of a chip, a solver
    # runs over it, and code comes out. Values are sample figures for a GPU of the H100's class.
    wire = lambda n, text, d: f'<div class="cs-w {d}"><span class="cs-lb"><span class="cs-no">{n}</span>{text}</span><i class="cs-line"><s></s></i></div>'
    gpus = '<img class="cs-gpu" src="{R}assets/photos/hw/l40s.webp" alt="" width="1200" height="800">'
    term = ('<div class="cs-term"><span class="cs-py">' + lg("python") + '</span>'
            '<p class="t1"><b>$</b> vitalops probe</p><p class="t2">memory <i style="--w:92%"></i></p><p class="t3">compute <i style="--w:78%"></i></p><p class="t4">sent · 4 GPUs</p></div>')
    agents = '<div class="cs-ag">' + "".join(f'<span class="a{k}" style="--d:{k * 2}s">{G["lg"](s, mono=True)}<em>{n}</em></span>' for k, (s, n) in enumerate((("claude", "Claude Code"), ("openai", "Codex"), ("googlegemini", "Gemini CLI")))) + '</div>'
    repo = ('<svg class="cs-git" viewBox="0 0 220 84" aria-hidden="true"><path class="m" d="M10 58 H210"/><path class="b" d="M70 58 C95 58 95 26 120 26 H170"/>'
            '<circle cx="30" cy="58" r="5"/><circle cx="70" cy="58" r="5"/><circle cx="110" cy="58" r="5"/><circle cx="160" cy="58" r="5"/>'
            '<circle class="n1" cx="132" cy="26" r="5"/><circle class="n2" cx="170" cy="26" r="5"/>'
            '<text x="120" y="13">vitalops/daytime-chat</text><text class="pr" x="168" y="80">pull request</text></svg>')
    def strip(mark, title, line, cls=""):
        return f'<div class="cs-s {cls}"><span class="cs-m">{mark}</span><span><b>{title}</b><em>{line}</em></span></div>'
    def card(icon, title, line, vis, cls=""):
        return f'<div class="cs-c {cls}"><div class="cs-v">{vis}</div><div class="cs-ct"><b>{ic(icon)}{title}</b><em>{line}</em></div></div>'
    how = ('<section class="cs" id="how"><div class="wrap"><span class="k">How it works</span>'
           '<h2>Carnot runs on our server. Your code and data stay with you.</h2>'
           '<p class="cs-lede">The VitalOps client sends probe results and a description of what your model computes. Carnot sends back machine code, and your coding agent applies it as a pull request.</p>'
           '<div class="cs-d"><div class="cs-side you"><div class="cs-h"><span>Your machines</span><em>weights, prompts and code stay here</em></div><div class="cs-g">'
           + strip(lg("nvidia"), "Your GPUs", "H100, L40S, RTX and more")
           + strip(lg("python"), "VitalOps client", "<code>pip install vitalops</code> · probes each GPU")
           + strip(G["lg"]("claude", mono=True), "Your coding agent", "Claude Code, Codex, Gemini CLI or another", "cs-agent")
           + strip(ic("git-branch"), "Your repository", "a branch and a pull request")
           + '</div></div><div class="cs-mid">'
           + wire("1", "probe results", "up") + wire("2", "what your model computes", "up") + wire("3", "machine code", "down")
           + '<p class="cs-4"><span class="cs-no">4</span>your agent applies it, checks the answers on your GPU and opens a pull request</p>'
           + '</div><div class="cs-side us"><div class="cs-h"><span>VitalOps server</span><em>Carnot stays here</em></div>'
           + carnot_stage("<b>Carnot</b> writes the machine code in one pass, with no trial runs on your GPU. It also tells you how fast your model could possibly run there.") + '</div></div>'
           '</div></section>')
    body = hero + logo_strip() + tour + how + stack
    body = re.sub(r'((?:href|src)=")(?!https?:|mailto:|#|\{R\}|/|\.\./)', r'\1{R}', body)
    body = re.sub(r"url\((['\"]?)assets/", r"url(\1{R}assets/", body)
    page("studio/", "Inference Studio | VitalOps",
         "Inference Studio probes your GPU, works out how fast your model can run on it, and sends your coding agent the code that gets there.",
         "studio", body, faqs=FAQ_STUDIO,
         cta_args=("See it on a model like yours", "In a 30-minute call we walk through the Studio with your model and your GPU in mind, and take your questions."))

# ───────────────────────── vision (the home page) ─────────────────────────
# Few words on purpose: the bet, Carnot by name only, and one line on what can be bought today.
# cimo and scramjit are footer links, not sections; details of Carnot stay off this page.
CIMO, SCRAMJIT = "https://www.cimo.dev", "https://www.scramjit.dev"

SD_PAGES = ("sadi", "trial", "signin", "carnot")

# Steps the Carnot panel (carnot_stage) through its four stages while it is on screen; with reduced motion it rests
# on the model of the chip.
STAGE_JS = """<script>(function(){
  var s=document.querySelector('.cs-stg');if(!s||!('IntersectionObserver' in window))return;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){s.className='cs-stg st-1';return;}
  var k=0,t=null,dur=[3200,3000,3800,7000];
  function set(n){s.className='cs-stg st-'+n;}
  function next(){k=(k+1)%4;set(k);t=setTimeout(next,dur[k]);}
  function go(){if(t)return;k=0;set(0);t=setTimeout(next,dur[0]);}
  function stop(){clearTimeout(t);t=null;set(0);}
  new IntersectionObserver(function(es){es.forEach(function(e){e.isIntersecting?go():stop();});},{threshold:.25}).observe(s);
})();</script>"""

# The sections of Sadi's page, as its top bar lists them. The bar stays at the top of the window and marks the
# section in view (the founder, 2026-12-13: with the small labels over the headings gone and nothing in their
# place, "the site reads like a flat text file"). The names are the plain ones a product page's bar carries. The
# first set repeated the old labels ("What it tunes", "Behind Sadi", "On your machines"); he found them cringey.
SADI_NAV = [("how", "How it works"), ("tunes", "Optimizations"), ("carnot", "Carnot"), ("numbers", "Headroom"), ("yours", "Security"), ("questions", "FAQ")]

def bare_top(root, cur=""):
    if cur == "app":   # the app has its own frame: a side rail, no site bar and no footer
        return ""
    # Sadi's pages are wider than the home page and carry their actions in the top bar
    w = " sd-w" if cur in SD_PAGES else ""
    nav = ""
    if cur == "sadi":
        w += " sd-stick"
        nav = '<nav class="sd-nav" aria-label="On this page">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in SADI_NAV) + "</nav>"
    signin = f'<a class="sd-btn t sm" href="{root}sadi/signin/">Sign in</a>'
    trial = f'<a class="sd-btn p sm" href="{root}sadi/trial/">Start free trial</a>'
    have = '<span class="sd-have">Already have an account?</span>'
    act = {"sadi": signin + trial, "trial": have + signin, "signin": trial,
           "carnot": f'<a class="sd-btn p sm" href="{root}sadi/">Try Sadi</a>'}.get(cur, "")
    if cur in ("trial", "signin"):   # the form pages fit one screen: a thinner bar and footer
        w += " sd-slim"
    act = f'<span class="sd-acts">{act}</span>' if act else ""
    return f"""<header class="vz-top{w}"><a class="skip" href="#main">Skip to content</a><div class="wrap vz-top-in">
  <a class="logo" href="{root or './'}" aria-label="VitalOps home"><svg aria-hidden="true"><use href="#vo-logo"/></svg>VitalOps</a>{nav}{act}
</div></header>"""

def bare_foot(root, cur=""):
    if cur == "app":
        return ""
    w = (" sd-w" if cur in SD_PAGES else "") + (" sd-slim" if cur in ("trial", "signin") else "")
    return f"""<footer class="vz-foot{w}"><div class="wrap vz-foot-in">
  <nav aria-label="Links"><a href="{root}sadi/">Sadi</a><a href="{root}carnot/">Carnot</a><a href="{CIMO}" target="_blank" rel="noopener">cimo</a><a href="{SCRAMJIT}" target="_blank" rel="noopener">scramjit</a><a href="https://github.com/vitalops" target="_blank" rel="noopener">GitHub</a><a href="https://x.com/vitalopsai" target="_blank" rel="noopener">X</a><a href="mailto:{MAIL}">{MAIL}</a></nav>
  <p>© 2026 VitalOps Inc</p>
</div></footer>"""

def die_svg(hit, l3="", mem=""):
    """The CPU die both drawings show: four cores (execution unit, L1, L2), a shared L3 and the memory
    controller. hit(core, unit) and l3/mem give each part's animation delay, or "" for none."""
    out = '<rect class="chip" x="10" y="30" width="130" height="138" rx="6"/>'
    for i, (x, y) in enumerate([(16, 36), (76, 36), (16, 82), (76, 82)]):
        out += (f'<rect class="core" x="{x}" y="{y}" width="58" height="44" rx="4"/>'
                f'<rect class="unit hit" x="{x + 4}" y="{y + 4}" width="22" height="16" rx="2"{hit(i, "ex")}/>'
                f'<rect class="unit hit" x="{x + 30}" y="{y + 4}" width="24" height="16" rx="2"{hit(i, "l1")}/>'
                f'<rect class="unit hit" x="{x + 4}" y="{y + 24}" width="50" height="16" rx="2"{hit(i, "l2")}/>')
    return out + (f'<rect class="unit hit" x="16" y="130" width="118" height="14" rx="2"{l3}/><rect class="unit hit" x="16" y="148" width="118" height="14" rx="2"{mem}/>'
                  '<text class="sm" x="31" y="50.5" text-anchor="middle">EX</text><text class="sm" x="58" y="50.5" text-anchor="middle">L1</text>'
                  '<text class="sm" x="45" y="70.5" text-anchor="middle">L2</text><text class="sm" x="75" y="139.5" text-anchor="middle">L3</text>'
                  '<text class="sm" x="75" y="157.5" text-anchor="middle">DRAM ctrl</text>')

def vision_figs():
    """Carnot in three drawings: probe the machine, solve, emit native code. Each replays in its own third of a 15 s loop while the others hold
    their finished state; with reduced motion all three simply show that finished state."""
    # negative delays: on load every drawing is already in its finished state, then replays in its own slot
    d = lambda t: f' style="animation-delay:{t - 15:.2f}s"'
    # 01 · a real CPU die on the left; timed probes run out from one core and back, taking longer the further
    # they go. Each probe that returns adds what it found to the abstract machine on the right.
    pct = lambda t: f"{t / 15 * 100:.2f}"
    die = die_svg(lambda core, unit: (d(3.7) if unit == "ex" and core else d(0.47) if (core, unit) == (0, "l1") else d(1.05) if (core, unit) == (0, "l2") else ""),
                  d(1.85), d(2.9))
    # probes: (start, round trip in s, target centre); the origin is core 0's execution unit at (31, 48)
    probes = [(0.3, 0.35, (58, 48)), (0.8, 0.5, (45, 68)), (1.5, 0.7, (75, 137)), (2.4, 1.0, (75, 155)),
              (3.5, 0.4, (91, 48)), (3.5, 0.4, (31, 94)), (3.5, 0.4, (91, 94))]
    css, dots = [], []
    for i, (st, rt, (tx, ty)) in enumerate(probes):
        dx, dy = tx - 31, ty - 48
        a0, a1, a2, a3 = pct(st), pct(st + 0.02), pct(st + rt / 2), pct(st + rt)
        css.append(f"@keyframes vz-pr{i}{{0%,{a0}%{{transform:translate(0,0);opacity:0}}{a1}%{{opacity:1}}{a2}%{{transform:translate({dx}px,{dy}px)}}{a3}%{{transform:translate(0,0);opacity:1}}{pct(st + rt + 0.1)}%,100%{{transform:translate(0,0);opacity:0}}}}"
                   f".vz-f .pr{i}{{animation:vz-pr{i} 15s linear infinite}}")
        dots.append(f'<circle class="probe pr{i}" cx="31" cy="48" r="2.6"/>')
    style = "<style>@media (prefers-reduced-motion:no-preference){" + "".join(css) + "}</style>"
    # the abstract machine, built from what came back
    ab = f'<g class="fd"{d(0.25)}><rect class="nd" x="162" y="36" width="27" height="14" rx="3"/><text class="sm" x="175.5" y="45.5" text-anchor="middle">C</text></g>'
    ab += f'<rect class="nd2 fd" x="162" y="56" width="27" height="9" rx="2"{d(0.65)}/><rect class="nd2 fd" x="162" y="71" width="27" height="9" rx="2"{d(1.3)}/>'
    for i in range(1, 4):
        x = 162 + 35 * i
        ab += (f'<g class="fd"{d(3.9)}><rect class="nd" x="{x}" y="36" width="27" height="14" rx="3"/><text class="sm" x="{x + 13.5}" y="45.5" text-anchor="middle">C</text>'
               f'<rect class="nd2" x="{x}" y="56" width="27" height="9" rx="2"/><rect class="nd2" x="{x}" y="71" width="27" height="9" rx="2"/></g>')
    ab += f'<g class="fd"{d(2.2)}><rect class="nd" x="162" y="88" width="132" height="14" rx="3"/><text class="sm" x="228" y="97.5" text-anchor="middle">L3 · shared</text></g>'
    ab += f'<g class="fd"{d(3.4)}><line class="link" x1="228" y1="102" x2="228" y2="116"/><rect class="nd" x="162" y="116" width="132" height="14" rx="3"/><text class="sm" x="228" y="125.5" text-anchor="middle">DRAM</text></g>'
    ab += (f'<text class="fd nt" x="228" y="152" text-anchor="middle"{d(4.2)}>4 cores · 64 B lines</text>'
           f'<text class="fd nt" x="228" y="165" text-anchor="middle"{d(4.4)}>shared L3</text>')
    probe = f"""<svg class="vz-f" viewBox="0 0 300 190" role="img" aria-label="Timed probes run from one core of a CPU to its caches, memory and other cores, and the abstract machine on the right is rebuilt from what they find">
  {style}<text class="hd" x="12" y="22">real machine</text><text class="hd" x="162" y="22">abstract machine</text>
  {die}{"".join(dots)}
  <line class="flow" x1="144" y1="99" x2="157" y2="99"/>{ab}
</svg>"""
    # 02 · a labelled compute graph and the abstract machine go into the solver; out comes a plan: the ops fused,
    # the work tiled over the four cores, loads of the next tile overlapping the compute on this one
    gnodes = [("load A", 12, 30), ("load B", 66, 30), ("matmul", 39, 52), ("+ bias", 39, 70), ("relu", 39, 88)]
    gn = "".join(f'<rect class="unit hit gn" x="{x}" y="{y}" width="48" height="13" rx="3"{d(5.1 + 0.15 * i)}/><text class="sm" x="{x + 24}" y="{y + 9}" text-anchor="middle">{n}</text>' for i, (n, x, y) in enumerate(gnodes))
    ge = '<g class="ln"><line x1="36" y1="43" x2="58" y2="52"/><line x1="90" y1="43" x2="68" y2="52"/><line x1="63" y1="65" x2="63" y2="70"/><line x1="63" y1="83" x2="63" y2="88"/></g>'
    fuse = f'<g class="fd"{d(7.1)}><rect class="fuse" x="35" y="48.5" width="56" height="56" rx="5"/><text class="sm bl" x="32" y="80" text-anchor="end">fused</text></g>'
    mm = "".join(f'<rect class="unit hit gn" x="{12 + 26 * i}" y="124" width="22" height="10" rx="2"{d(5.7)}/><rect class="nd2" x="{12 + 26 * i}" y="137" width="22" height="5" rx="1"/>' for i in range(4))
    mm += (f'<rect class="unit hit gn" x="12" y="146" width="100" height="10" rx="2"{d(5.85)}/><text class="sm" x="62" y="153.5" text-anchor="middle">L3</text>'
           f'<rect class="unit hit gn" x="12" y="160" width="100" height="10" rx="2"{d(6.0)}/><text class="sm" x="62" y="167.5" text-anchor="middle">DRAM</text>')
    cons = "".join(f'<text class="eq fd" x="140" y="{54 + 12 * i}"{d(6.2 + 0.35 * i)}>{t}</text>' for i, t in enumerate(("t ≥ bytes ÷ bandwidth", "t ≥ flops ÷ peak rate", "tile ≤ L2 capacity")))
    lanes, blocks, k = "", "", 0
    for l in range(4):
        y = 92 + 14 * l
        lanes += f'<text class="sm" x="140" y="{y + 8}">C{l}</text><rect class="lane" x="152" y="{y}" width="134" height="11" rx="2"/>'
        o = 152 + 4 * l
        for dx, w, c in ((0, 10, "blk2"), (11, 24, "blk"), (36, 10, "blk2"), (47, 24, "blk"), (72, 10, "blk2"), (83, 24, "blk"), (108, 8, "blk3")):
            blocks += f'<rect class="{c} gx" x="{o + dx}" y="{y + 1.5}" width="{w}" height="8" rx="1.5"{d(7.4 + (dx / 116) * 1.4 + 0.06 * l)}/>'
    legend = (f'<g class="fd"{d(9.0)}><rect class="blk2" x="152" y="155" width="7" height="7" rx="1"/><text class="sm" x="162" y="161">load</text>'
              f'<rect class="blk" x="186" y="155" width="7" height="7" rx="1"/><text class="sm" x="196" y="161">fused op</text>'
              f'<rect class="blk3" x="236" y="155" width="7" height="7" rx="1"/><text class="sm" x="246" y="161">store</text></g>')
    solve = f"""<svg class="vz-f" viewBox="0 0 300 190" role="img" aria-label="A compute graph and the abstract machine go into a solver; it fuses the ops and lays tiles of work over four cores, loading the next tile while computing this one">
  <text class="hd" x="12" y="22">compute graph</text>{ge}{gn}{fuse}
  <text class="hd" x="12" y="118">abstract machine</text>{mm}
  <line class="flow" x1="112" y1="66" x2="128" y2="78"/><line class="flow" x1="116" y1="150" x2="128" y2="134"/>
  <rect class="box" x="130" y="24" width="162" height="150" rx="9"/><text class="hd" x="140" y="40">solver</text>
  {cons}{lanes}{blocks}{legend}
</svg>"""
    # 03 · out comes flat native code for that machine, and the same die runs it
    asm = [("vbroadcastss", "ymm0, [rdi]"), ("vmovaps", "ymm1, [rsi+rax]"), ("vfmadd231ps", "ymm2, ymm0, ymm1"),
           ("prefetcht0", "[rsi+rax+512]"), ("vmovaps", "[rdx+rax], ymm2"), ("add", "rax, 32"), ("cmp", "rax, rcx"), ("jb", ".loop")]
    ls = "".join(f'<text class="asm fd" x="22" y="{60 + 13 * i}"{d(10.2 + 0.24 * i)}><tspan class="op">{o}</tspan><tspan x="82">{a}</tspan></text>' for i, (o, a) in enumerate(asm))
    run = die_svg(lambda core, unit: d(12.3 + 0.18 * core + {"ex": 0, "l1": 0.3, "l2": 0.55}[unit]), d(13.1), d(13.4))
    emit = f"""<svg class="vz-f" viewBox="0 0 300 190" role="img" aria-label="Carnot emits flat native instructions for the machine it profiled, and the same machine runs them">
  <rect class="pane" x="10" y="28" width="162" height="144" rx="9"/><text class="dk" x="22" y="44">native code · x86-64</text>{ls}
  <line class="flow" x1="176" y1="100" x2="186" y2="100"/>
  <g transform="translate(190 46) scale(.78) translate(-10 -30)">{run}</g>
  <text class="hd fd" x="241" y="170" text-anchor="middle"{d(13.4)}>the same machine</text>
</svg>"""
    return probe, solve, emit

def vision_page():
    steps = [("Probe the machine", "Microbenchmarks measure a real machine: its caches, bandwidths and instruction latencies. From them, Carnot rebuilds the machine's structure and the laws that govern it."),
             ("Solve", "A physics-based solver takes the machine definition and your compute graph, and works out how the work maps onto that machine: what runs where, when, and in what form."),
             ("Emit native code", "Carnot writes out an implementation made for that machine. Give it a different machine and it derives a different implementation from the same logic.")]
    lis = "".join(f'<li><figure class="vz-fig">{f}</figure><h3><i>{i + 1}</i>{t}</h3><p>{p}</p></li>' for i, ((t, p), f) in enumerate(zip(steps, vision_figs())))
    body = SADI_DEFS + f"""<section class="vz"><div class="wrap">
  {kc_plot()}
  <h1 class="vz-h1" aria-label="Fast and correct."><span aria-hidden="true"><span class="w1">Fast</span> <span class="w2">and</span> <span class="w3">correct.</span></span></h1>
  <script>(function(){{
    /* the headline plays once per load: Fast slides in, "and" appears, "correct" is typed with a typo that fixes itself */
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var h = document.querySelector('.vz-h1'), w = h.querySelector('.w3'), c = document.createElement('span');
    h.classList.add('play'); c.className = 'caret'; w.textContent = '';
    var q = [], t = 820;
    function at(ms, f) {{ t += ms; q.push([t, f]); }}
    function type(s, ms) {{ s.split('').forEach(function(ch) {{ at(ms, function() {{ w.textContent += ch; }}); }}); }}
    function back(n, ms) {{ for (var i = 0; i < n; i++) at(ms, function() {{ w.textContent = w.textContent.slice(0, -1); }}); }}
    at(0, function() {{ w.after(c); }});
    type('corrcet', 72);
    at(120, function() {{ w.classList.add('typo'); }});
    at(620, function() {{ w.classList.remove('typo'); }});
    back(3, 60);
    type('ect.', 72);
    at(700, function() {{ c.classList.add('done'); }});
    at(400, function() {{ c.remove(); }});
    q.forEach(function(e) {{ setTimeout(e[1], e[0]); }});
  }})();</script>
  <p class="vz-say">In five years, people will only care about two things in software: that it is fast, and that it is correct. We are building the compiler for both.</p>
  <div class="vz-carnot">
    <h2 class="vz-name">Carnot <span>in research</span></h2>
    <p class="vz-big">A compiler for anything, against everything.</p>
    <p class="vz-sub">Carnot probes a machine, models its physics, and solves for the implementation of your logic that fits it.</p>
    <ol class="vz-steps3">{lis}</ol>
    <p class="vz-note">Carnot's first target is AI inference, on GPUs and CPUs. If you run your own, <a class="vz-u" href="mailto:{MAIL}">write to us</a>. <a class="vz-u" href="{{R}}carnot/">More about Carnot</a>.</p>
  </div>
  <a class="vz-card" href="{{R}}sadi/">
    <span class="vz-card-t"><small>Don't want to wait 5 years?</small><b>Sadi makes your model as fast as your GPU allows, today.</b><span class="vz-card-d">An inference expert that your coding agent talks to.</span><em>Try Sadi</em></span>
    <span class="vz-card-s">{sadi_term(card=True)}{sadi_flame(big=True, deco=True)}</span>
  </a>
</div></section>"""
    page("", "VitalOps · Fast and correct",
         "VitalOps builds compilers for software that is fast and correct. Sadi, our inference expert, makes your model as fast as your GPU allows, today.",
         "home", body + SADI_EYES_JS, ctaband=False, bare=True)

# ───────────────────────── Sadi (the product's page) ─────────────────────────
# The expert agent that the customer's coding agent talks to. The page says what the product will be, in the
# present tense. Since 2026-12-13 it names Carnot as the compiler Sadi works from (the founder). It still never
# says that Sadi works in a repository, or that our tools change after a customer's session.
# The first screen is a mock Claude Code session with Sadi's mascot beside it: we ship no agent or app of our own,
# and Sadi talks to whichever coding agent the customer uses. Claude Code is named in plain text; no other
# company's logo or mascot is drawn. Figures appear only inside the mock session
# and the Carnot panel, as sample data.

# The mascot: a small blue flame with a face. Sadi Carnot's one book was on the motive power of fire.
SADI_GRAD = ('<linearGradient id="sd-fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ea3ff"/>'
             '<stop offset=".42" stop-color="#3f5cf6"/><stop offset="1" stop-color="#2737bd"/></linearGradient>')
SADI_FLAME = ('<path class="sd-fl" fill="url(#sd-fg)" d="M68 3C67 20 84 30 94 50C104 69 107 84 100 99C94 112 80 118 60 118C40 118 26 112 20 99C14 86 17 72 25 59C27 54 28 48 27 42C34 46 39 51 42 58C46 44 62 30 64 16C65 10 66 6 68 3Z"/>'
              '<path fill="#e9eeff" d="M62 46C64 57 78 64 85 78C91 91 87 104 76 109C69 112 51 112 44 109C33 104 29 91 35 78C42 65 59 58 62 46Z"/>'
              '<g class="sd-eyes"><ellipse cx="48" cy="88" rx="4.8" ry="6.4" fill="#0f172a"/><ellipse cx="68" cy="88" rx="4.8" ry="6.4" fill="#0f172a"/>'
              '<circle cx="46.6" cy="85.4" r="1.7" fill="#fff"/><circle cx="66.6" cy="85.4" r="1.7" fill="#fff"/></g>')
SADI_BOX = "0 0 120 124"
# Only on the mascot drawn in full, and hidden until wanted. Two brows: shown when it disagrees with what was typed
# on the trial form. Two spirals in place of its eyes: shown when the pointer has been swished about too much.
def _sadi_spiral(cx, cy, flip=1, r=6.5, turns=1.85, n=26):
    pts = [(r * i / n * math.cos(turns * 2 * math.pi * i / n) * flip, r * i / n * math.sin(turns * 2 * math.pi * i / n)) for i in range(n + 1)]
    return f'<g transform="translate({cx} {cy})"><path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + '"/></g>'
SADI_DIZZY = ('<g class="sd-dz" fill="none" stroke="#0f172a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              + _sadi_spiral(48, 88) + _sadi_spiral(68, 88, flip=-1) + '</g>')
SADI_BROWS = '<g class="sd-brows" fill="none" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"><path d="M41 74L53 78.5"/><path d="M75 74L63 78.5"/></g>'
# once per page that shows the mascot: the gradient, and the flame as a symbol for the small avatars
SADI_DEFS = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{SADI_GRAD}<symbol id="sd-flame" viewBox="{SADI_BOX}">{SADI_FLAME}</symbol></defs></svg>'

def sadi_flame(big=False, deco=False):
    """The mascot. Small: a reference to the symbol, for an avatar. Big: drawn in full, so its flame can sway and
    its eyes blink. deco: decoration only, hidden from a screen reader (inside the home page's card)."""
    if big:
        a11y = 'aria-hidden="true"' if deco else 'role="img" aria-label="Sadi, a small blue flame with a face"'
        return f'<svg class="sd-m big" viewBox="{SADI_BOX}" {a11y}>{SADI_FLAME}{SADI_BROWS}{SADI_DIZZY}</svg>'
    return f'<svg class="sd-m" viewBox="{SADI_BOX}" aria-hidden="true"><use href="#sd-flame"/></svg>'

# The marks in the boxes under "How it works", each in its company's own colour (the founder, 2026-12-13).
# Colours are the ones Simple Icons lists; Azure's and OpenAI's, which that set no longer carries, are the
# companies' published ones.
SADI_MARK_HEX = {"claude": "#D97757", "openai": "#000000", "cursor": "#000000", "opencode": "#000000", "antigravity": "#000000",
                 "microsoftazure": "#0078D4", "googlecloud": "#4285F4", "modal": "#7FEE64"}

def sadi_mark(slug):
    if slug == "amazonwebservices":   # two colours: the letters, and the smile under them
        d = re.search(r'<path d="([^"]+)"', open(os.path.join(HERE, "icons", "brands", slug + ".svg")).read()).group(1)
        k = d.index("M", 1)           # the smile is the part of the outline that starts with the second "M"
        return f'<svg class="lg" viewBox="0 0 24 24"><path fill="#232F3E" d="{d[:k]}"/><path fill="#FF9900" d="{d[k:]}"/></svg>'
    return G["lg"](slug, "", True).replace('<svg class="lg"', f'<svg class="lg" style="color:{SADI_MARK_HEX[slug]}"')

def sadi_why():
    """The first screen's mascot, and the card it shows when it is pointed at, focused or tapped: why the product is
    called Sadi. The story is the founder's (2026-12-13): the compiler was named Carnot because it closes the gap
    to the ideal case of a GPU kernel, and the product people talk to got Sadi Carnot's first name. The portrait is
    Boilly's of 1813, in the public domain, from Wikimedia Commons; it is listed on the credits page. The card
    opens with CSS alone; the script adds a tap to pin it and Escape to close it. The portrait floats at the right
    and the story wraps around it. While the card is open the mascot reads it: its eyes go up and cross from left to
    right three times, then come back to the visitor (sd-read in pages.css)."""
    return ('<button type="button" class="sd-who" aria-expanded="false" aria-controls="sd-why" aria-label="Sadi, a small blue flame with a face. Why this name?">'
            + sadi_flame(big=True, deco=True) + '</button>'
            '<div class="sd-pop" id="sd-why" role="note">'
            '<figure><img src="{R}assets/photos/sadi-carnot.webp" width="84" height="105" alt="Sadi Carnot as a young man, in a dark uniform with red piping" loading="lazy">'
            '<figcaption>Sadi Carnot, 1796–1832. Painted by Louis-Léopold Boilly, 1813.</figcaption></figure>'
            '<p class="sd-pop-t">Why this name?</p>'
            '<p>In 1824 Sadi Carnot worked out the most work any heat engine can give. No engine beats that limit. '
            'Our compiler closes the gap between a GPU kernel and the best that kernel could be, so we called it Carnot. '
            'When the product you talk to needed a name, we used his first name.</p></div>'
            "<script>(function(){var b=document.querySelector('.sd-who'),p=document.getElementById('sd-why');if(!b||!p)return;"
            "function set(on){p.classList.toggle('on',on);b.setAttribute('aria-expanded',on?'true':'false');}"
            "b.addEventListener('click',function(){set(!p.classList.contains('on'));});"
            "document.addEventListener('click',function(e){if(!b.contains(e.target)&&!p.contains(e.target))set(false);});"
            "document.addEventListener('keydown',function(e){if(e.key==='Escape'){set(false);b.blur();}});})();</script>")

def sadi_locked_out():
    """The picture for "Sadi has no way in". One dark room: the customer's side. Sadi is outside it, at a barred
    window in the wall. Inside are the customer's machines and the customer's agent, drawn as a small prompt.
    Sadi passes a job through the bars, the agent carries it to the machines and brings the results back to the
    window, and then Sadi leans on the bars and they hold. The agent is an actor here, never a line between Sadi
    and the machines (the founder, 2026-12-13). The motion is in pages.css; with reduced motion the picture rests
    with the job in the agent's hands. The machine names are the mock session's."""
    bars = "".join(f'<path d="M{x} 38V186"/>' for x in range(30, 151, 20))
    rows = "".join(
        f'<rect x="292" y="{y}" width="130" height="26" rx="6" fill="#131a33" stroke="#232b45"/>'
        f'<text x="302" y="{y + 17}" fill="#cbd5e1">h100-prod-0{k + 1}</text>'
        for k, y in enumerate((44, 80, 116)))
    job, done = ("#3f5cf6", "M-4 -4h8M-4 0h8M-4 4h5"), ("#16a34a", "M-4 0l3 3 5 -6")
    paper = lambda cls, kind: (f'<g class="sd-doc {cls}"><rect x="-8" y="-10" width="16" height="20" rx="3" fill="#fff" stroke="{kind[0]}" stroke-width="1.5"/>'
                               f'<path d="{kind[1]}" fill="none" stroke="{kind[0]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return ('<svg class="sd-out" viewBox="0 0 440 214" role="img" aria-label="Sadi, the small blue flame, looks in through a barred window. '
            'Inside the room, your agent takes a job from Sadi through the bars, carries it to your machines and brings the results back. Sadi stays outside.">'
            # the light that falls into the room from the window: it fades out before the edges of its own box
            '<defs><radialGradient id="sd-glow" gradientUnits="userSpaceOnUse" cx="150" cy="112" r="104"><stop offset="0" stop-color="#637fff" stop-opacity=".4"/><stop offset="1" stop-color="#637fff" stop-opacity="0"/></radialGradient></defs>'
            '<rect width="440" height="214" rx="18" fill="#0b1020"/>'
            '<rect x="150" y="6" width="110" height="202" fill="url(#sd-glow)"/>'
            '<text class="sd-out-k" x="24" y="27" fill="#9fbcff">Sadi</text>'
            '<text class="sd-out-k" x="292" y="27" fill="#aab3c7">Your machines</text>'
            # the window, Sadi outside it, and the two papers that pass between the bars
            '<rect x="22" y="38" width="132" height="148" rx="10" fill="#eff4ff"/>'
            f'<g class="sd-jail-m"><g transform="translate(148 64) scale(-1 1)">{SADI_FLAME}</g></g>'
            + paper("out", job) + paper("in", done) +
            f'<g class="sd-bars" fill="none" stroke="#0b1020" stroke-width="5" stroke-linecap="round">{bars}</g>'
            '<rect x="22" y="38" width="132" height="148" rx="10" fill="none" stroke="#2a3350" stroke-width="2.5"/>'
            '<g class="sd-lock"><path d="M163 62v-6a8 8 0 0 1 16 0v6" fill="none" stroke="#e9eeff" stroke-width="4" stroke-linecap="round"/>'
            '<rect x="158" y="61" width="26" height="21" rx="5" fill="#e9eeff"/><circle cx="171" cy="70" r="2.6" fill="#0b1020"/><path d="M171 71v5" stroke="#0b1020" stroke-width="2.2" stroke-linecap="round"/></g>'
            + rows +
            # the customer's agent, which does the carrying
            '<g class="sd-ag"><rect width="34" height="26" rx="7" fill="#fff"/><text class="sd-ag-t" x="17" y="17.5" text-anchor="middle" fill="#3f5cf6">&gt;_</text>'
            '<text class="sd-out-k" x="17" y="43" text-anchor="middle" fill="#98a2b9">your agent</text>' + paper("cgo", job) + paper("cback", done) + '</g></svg>')

# One session in the customer's own coding agent. u: what the person typed; a: the agent's own words;
# t: a command the agent ran, the first line of what it printed (Sadi's reply), and how many more lines Claude Code
# folded away. <s> keeps a flag and its value on one line. The commands are the client's own: `ask` prints Sadi's
# reply, and `job submit` sends a job's results file back and prints the reply to it.
SADI_SESSION = [
 ("u", "Can decode go faster? It takes 2.69 ms a step."),
 ("t", 'vitalops sadi ask "One decode step takes 2.69 ms on our H100s. How fast can it go?" <s>--attach serve.py</s>',
       "I need one measurement from the GPU machine first. Job <s>j-0142</s> takes about 2 minutes.", 4),
 ("a", "I ran job <s>j-0142</s> on <s>h100-prod-01</s> and copied its results back."),
 ("t", "vitalops sadi job submit <s>j-0142-results.zip</s>",
       "A step cannot go below 1.38 ms on that machine. Two changes should bring you to 1.54 ms.", 12),
 ("a", "Both changes are applied. A step now takes <strong>1.54 ms</strong>, with the same tokens."),
]

# The coding agents shown under the first screen: the mark's file in icons/brands, and the product's name.
# The founder asked for them by name (2026-12-13). The marks are drawn in the page's own ink, as a row of
# "works with", which claims no partnership.
# Antigravity is Google's (the founder, 2026-12-13); its mark is from LobeHub's set, which Simple Icons lacks
SADI_AGENTS = [("claude", "Claude Code"), ("openai", "Codex"), ("cursor", "Cursor"), ("antigravity", "Antigravity"), ("opencode", "opencode")]

def sadi_term(card=False):
    """The mock session: Claude Code in a terminal with a light theme, drawn with only what Claude Code draws (the
    founder, 2026-12-13). That is: the person's message on a grey row, a bullet before each thing the agent says
    or runs, a tool call as Bash(...), its output under a corner mark with the rest folded away, bold where the
    agent's own words use it, and the prompt between two rules with its hint. A command's output is plain text
    there: no colour, no picture, and so no mascot inside the window. Phrasing elements only, so the home page's
    card (a link) can hold it. The card shows a shorter cut and is decorative."""
    turns = [SADI_SESSION[0], ("t", 'vitalops sadi ask "..." <s>--attach serve.py</s>', SADI_SESSION[3][2], 0), SADI_SESSION[4]] if card else SADI_SESSION
    rows = []
    for i, t in enumerate(turns):
        if t[0] == "u":
            rows.append(f'<span class="sd-l u" style="--i:{i}"><b>&gt;</b><span>{t[1]}</span></span>')
        elif t[0] == "a":
            rows.append(f'<span class="sd-l a" style="--i:{i}"><b>●</b><span>{t[1]}</span></span>')
        else:
            more = f'<small>… +{t[3]} lines (ctrl+o to expand)</small>' if t[3] else ""
            rows.append(f'<span class="sd-l t" style="--i:{i}"><b>●</b><span><i>Bash</i>({t[1]})</span></span>'
                        f'<span class="sd-l r" style="--i:{i}"><b>⎿</b><span>{t[2]}{more}</span></span>')
    inner = (f'<span class="sd-term-bar"><i></i><i></i><i></i><em>chat-prod — claude</em></span>'
             f'<span class="sd-term-b">{"".join(rows)}</span><span class="sd-in"><b>&gt;</b><i class="sd-caret"></i></span>'
             '<span class="sd-hint">? for shortcuts</span>')
    if card:
        return f'<span class="sd-term" aria-hidden="true">{inner}</span>'
    label = ("A Claude Code session. The developer asks whether decode can go faster than 2.69 milliseconds a step. Claude Code asks Sadi, "
             "runs one measurement job on the GPU machine at Sadi's request, and applies the two changes Sadi names. "
             "A step then takes 1.54 milliseconds. Sadi puts the limit for that machine at 1.38.")
    # the whole first screen, mascot included, has to fit a laptop: keep this session to about thirteen lines
    return f'<figure class="sd-term play" role="img" aria-label="{label}">{inner}</figure>'

FAQ_SADI = [
 ("How is this different from letting our coding agent tune the model on its own?", "An agent on its own improves code by trial: change something, time it, try again. It cannot tell how much faster the model could still go. Sadi uses Carnot, our compiler built on the physics of the chip. Carnot takes probes of your GPU and builds a model of how it behaves. From that, Carnot works out the fastest your model can run there, with no trial runs on your hardware. So Sadi can tell your agent what to change, and what each change should give before any GPU time goes into it."),
 ("Do we have to learn a new tool?", "No. Sadi has no app and no chat window of its own. Your team keeps working in the coding agent it already uses, and that agent talks to Sadi."),
 ("Which coding agents does it work with?", "Claude Code, Codex, Cursor, Antigravity, opencode, and any other agent that can run a shell command. For an agent whose shell has no network access, the client also runs as a local MCP server: <code>vitalops sadi mcp</code>."),
 ("What does our agent send to Sadi?", "Its messages, the files it chooses to attach, and the results file of each job. The skill tells your agent never to send a password, a key or a token."),
 ("Does Sadi log in to our GPU machine?", "No. Sadi cannot reach it. Every measurement there is a job that your own agent chose to run."),
 ("How do we know a faster version gives the same answers?", "Each change is checked on your own GPU against the code it replaces, before your agent commits it. Sadi tells the agent how to run the check."),
 ("Can we use it on more than one project?", "Yes. Each project folder has its own session with Sadi, and sessions run side by side."),
 ("Which chips does it work on?", "Any chip. Carnot has no list of supported hardware. It probes the machine you have and builds its model of that chip from what it measures. That holds for GPUs and CPUs from any maker."),
]

# ───────────────────────── the Carnot curve ─────────────────────────
# The graph of a Carnot cycle, pressure against volume, for an ideal gas: two isotherms (p·V constant) joined by two
# adiabats (p·V^γ constant; γ = 5/3, a gas of single atoms). The founder asked for it "here and there as abstract
# art", kept subtle, and as the border of some panels "instead plain rectangles with round corners" (2026-12-13).
# Every curve below is computed from those two equations, none is drawn by hand. Stretching the graph along either
# axis leaves each curve in its family, so a scaled copy is still a Carnot graph.
#   kc_corner: a panel's top right corner swept by an isotherm whose asymptotes are the panel's top and right
#     edges (the graph turned half round, its origin at the corner). Fainter isotherms and adiabats lie inside it,
#     and one cell of that mesh, which is one Carnot cycle, is drawn a little stronger.
#   kc_plot: the graph the usual way up, on its own, for a quiet corner of a page.
KC_G = 5 / 3

def _kc_run(a, b, n=36):
    """n + 1 values from a to b, each the same ratio from the last."""
    return [a * (b / a) ** (i / n) for i in range(n + 1)]

def _kc_d(pts, shut=False):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if shut else "")

def _kc_cell(c_lo, c_hi, k_lo, k_hi, n=14):
    """One Carnot cycle as (volume, pressure) points: out along the hot isotherm, down an adiabat, back along the
    cold isotherm, up the other adiabat."""
    e = 1 / (KC_G - 1)
    v1, v2, v3, v4 = (k_lo / c_hi) ** e, (k_hi / c_hi) ** e, (k_hi / c_lo) ** e, (k_lo / c_lo) ** e
    return ([(v, c_hi / v) for v in _kc_run(v1, v2, n)] + [(v, k_hi / v ** KC_G) for v in _kc_run(v2, v3, n)][1:]
            + [(v, c_lo / v) for v in _kc_run(v3, v4, n)][1:] + [(v, k_lo / v ** KC_G) for v in _kc_run(v4, v1, n)][1:-1])

KC_CORNERS = {}   # name -> (the sampled edge, as distances in from the right and down from the top; the drawing's width)

def kc_corner(name, tw, th, c0, art, iso=5, adi=4, cell=(1, 1), r=1.6, s=1.7, u0=None):
    """The drawing for a panel's top right corner. The edge leaves the top edge tw from the corner and meets the
    right edge th below it; c0 sets how tight the turn is (its nearest point is about sqrt(c0) from each edge)."""
    dx = dy = 0.0
    for _ in range(60):          # the asymptotes sit a little outside the panel, so the curve meets both edges
        dy = c0 / (tw + dx); dx = c0 / (th + dy)
    aw, ah = art
    X, Y = (lambda u: aw + dx - u), (lambda v: v - dy)
    edge = [(u, c0 / u) for u in _kc_run(tw + dx, dx, 48)]
    KC_CORNERS[name] = ([(u - dx, v - dy) for u, v in edge], aw)
    # the stroke lies half a pixel inside the edge, where the panel's own border is
    inner = []
    for u, v in edge:
        g = (u * u + v * v) ** .5
        inner.append((X(u + .5 * v / g), Y(v + .5 * u / g)))
    cs = [c0 * r ** i for i in range(1, iso + 1)]
    lines = []
    for c in cs:
        a, b = min(aw + dx, c / (dy + 2)), max(c / (ah + dy), dx + 2)
        if a > b: lines.append(f'<path class="i" d="{_kc_d([(X(u), Y(c / u)) for u in _kc_run(a, b)])}"/>')
    e = 1 / (KC_G - 1)
    u0 = u0 or cs[len(cs) // 2] ** .5 * .55
    ks = [cs[len(cs) // 2] * (u0 * s ** j) ** (KC_G - 1) for j in range(adi)]
    for k in ks:
        a, b = max((k / cs[-1]) ** e, dx + 2), min((k / c0) ** e, aw + dx)
        pts = [(X(u), Y(k / u ** KC_G)) for u in _kc_run(a, b) if 0 <= Y(k / u ** KC_G) <= ah]
        if len(pts) > 2: lines.append(f'<path class="a" d="{_kc_d(pts)}"/>')
    cyc = ""
    if adi > 1 and iso > 1:
        i, j = cell
        cyc = f'<path class="c" d="{_kc_d([(X(u), Y(v)) for u, v in _kc_cell(cs[i], cs[i + 1], ks[j], ks[j + 1])], True)}"/>'
    return (f'<svg class="kc-a kc-{name}" aria-hidden="true" width="{aw}" height="{ah}" viewBox="0 0 {aw} {ah}">'
            f'<defs><radialGradient id="kc-f-{name}" gradientUnits="userSpaceOnUse" cx="{aw}" cy="0" r="{aw}" gradientTransform="scale(1 {ah / aw:.3f})"><stop offset=".3" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="kc-m-{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="{aw}" height="{ah}">'
            f'<rect width="{aw}" height="{ah}" fill="url(#kc-f-{name})"/></mask></defs>'
            f'<g mask="url(#kc-m-{name})">{"".join(lines)}{cyc}</g><path class="e" d="{_kc_d(inner)}"/></svg>')

def kc_clip(name, f=1.0):
    """The CSS polygon that cuts a panel to its swept corner, at f times the drawn size."""
    edge, _ = KC_CORNERS[name]
    return ("polygon(0 0," + ",".join(f"calc(100% - {a * f:.1f}px) {b * f:.1f}px" for a, b in edge) + ",100% 100%,0 100%)")

def kc_plot(w=560, h=380, c=40000.0, r=1.35, v1=120.0, v2=230.0, iso=(-4, 4), adi=(-3, 4)):
    """The graph the usual way up: volume to the right, pressure upward, the origin at the bottom left. A mesh of
    isotherms and adiabats, and the cycle between the isotherms c and c / r and the adiabats through v1 and v2."""
    q = (v2 / v1) ** (KC_G - 1)                  # the ratio from one adiabat to the next
    k0 = c * v1 ** (KC_G - 1)
    P = lambda v, p: (v, h - p)
    lines = []
    for i in range(iso[0], iso[1] + 1):
        ci = c * r ** i
        lines.append(f'<path class="i" d="{_kc_d([P(v, ci / v) for v in _kc_run(max(ci / h, 1), w)])}"/>')
    for j in range(adi[0], adi[1] + 1):
        kj = k0 * q ** j
        lines.append(f'<path class="a" d="{_kc_d([P(v, kj / v ** KC_G) for v in _kc_run(max((kj / h) ** (1 / KC_G), 1), w)])}"/>')
    cyc = _kc_cell(c / r, c, k0, k0 * q)
    cx, cy = sum(v for v, _ in cyc) / len(cyc), h - sum(p for _, p in cyc) / len(cyc)
    return (f'<svg class="kc-pv" aria-hidden="true" viewBox="0 0 {w} {h}">'
            f'<defs><radialGradient id="kc-pf" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{cy:.0f}" r="{w * .56:.0f}"><stop offset=".2" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="kc-pm" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="url(#kc-pf)"/></mask></defs>'
            f'<g mask="url(#kc-pm)">{"".join(lines)}<path class="c" d="{_kc_d([P(v, p) for v, p in cyc], True)}"/></g></svg>')

# The three panels on Sadi's page that take the corner. Each drawing is made once, here, so the stylesheet's cut and
# the page's drawing come from the same numbers.
KC_DESK = kc_corner("desk", 300, 170, 1600, (400, 240), iso=3, adi=0)
KC_GAP = kc_corner("gap", 250, 110, 1150, (340, 170), iso=3, adi=0)
KC_END = kc_corner("end", 430, 250, 3800, (700, 420), iso=6, adi=5, cell=(2, 1), r=1.5, s=1.43, u0=56)

def kc_css():
    """The cuts, written after pages.css. Narrow windows get the same curve smaller: scaling it keeps it an isotherm."""
    out = []
    for name, sel, own, sizes in (("desk", ".sd-desk", False, ((None, 1), (720, .6), (520, .42))),
                                  ("gap", ".sd-gap", True, ((None, 1), (720, .7), (520, .5))),
                                  ("end", ".sd-end", False, ((None, 1), (900, .62), (520, .4)))):
        aw = KC_CORNERS[name][1]
        for below, f in sizes:
            rule = f'{sel}{"" if own else "::before"}{{clip-path:{kc_clip(name, f)}}}' + (f'.kc-{name}{{width:{aw * f:.0f}px;height:auto}}' if below else "")
            out.append(f"@media (max-width:{below}px){{{rule}}}" if below else rule)
    return "\n/* the Carnot corners: written by kc_css() in pages.py */\n" + "\n".join(out) + "\n"

# "What it tunes": a desk. On top, a few requests drawn as lanes: each reads its prompt (prefill) and then streams
# tokens. Picking a number changes the picture the way that number improves: the prompt is read sooner, the tokens
# come closer together, more of them fall inside a minute, more requests fit. Under the picture is a row of dials,
# one for each thing Sadi has the customer's agent change; the ones that move the picked number turn up. One line
# of words shows at a time. (The first try was three columns of boxes with a sentence in each; the founder:
# "big table of walls of text. do better.") He named most of the entries (2026-12-13): tokens per minute, time to
# first token, occupancy, HBM, prefill, the KV cache, kernels. Which dial goes with which number was drafted from
# what is generally known about serving a model on a GPU, not from a Carnot document. The picture has no scale
# and no figures.
SADI_METRICS = [   # id, abbreviation, name, the one line shown when it is picked
 ("tpm", "TPM", "Tokens per minute", "More tokens out of the same machine every minute."),
 ("ttft", "TTFT", "Time to first token", "The reply starts sooner."),
 ("tpt", "", "Time per token", "Once it has started, the reply streams faster."),
 ("users", "", "Users per GPU", "More requests fit on one GPU, inside your latency limit."),
]
SADI_KNOBS = [     # name, the one line shown when it is pointed at, the numbers it moves
 ("Kernels", "The GPU code for each operation, written by Carnot for your chip.", "tpm tpt"),
 ("Fusion", "Operations merged into fewer kernels, so the data is read once.", "tpt"),
 ("Occupancy", "How many threads each core of the GPU keeps running at once.", "tpm tpt"),
 ("HBM traffic", "What each step reads from the GPU's memory, and in what order.", "tpm tpt"),
 ("Batching", "How many requests share a step, and when a new one joins.", "tpm ttft users"),
 ("Prefill", "How the prompt is read, and how it shares the GPU with replies in progress.", "ttft"),
 ("KV cache", "Its layout, and what requests with the same opening can share.", "ttft users"),
]

def sadi_tunes():
    m0 = SADI_METRICS[0][0]
    turns = lambda m: ", ".join(t for t, _, f in SADI_KNOBS if m in f.split())
    tabs = "".join(
        f'<button type="button" class="sd-tab" data-m="{m}" data-say="{say}" aria-pressed="{"true" if m == m0 else "false"}" '
        f'aria-label="{name}. {say} Sadi turns: {turns(m)}.">{name}{f"<abbr>{ab}</abbr>" if ab else ""}</button>' for m, ab, name, say in SADI_METRICS)
    dial = ('<svg viewBox="0 0 56 56" aria-hidden="true"><circle class="tr" cx="28" cy="28" r="23"/><circle class="va" cx="28" cy="28" r="23"/>'
            '<g class="cp"><circle cx="28" cy="28" r="15.5"/><path d="M28 24V15.5"/></g></svg>')
    knobs = "".join(
        f'<li><button type="button" class="sd-kn{" on" if m0 in f.split() else ""}" data-for="{f}" data-say="{t}. {line}" aria-label="{t}. {line}">{dial}<span>{t}</span></button></li>'
        for t, line, f in SADI_KNOBS)
    # seven places on the GPU. Four hold a request today; the others are drawn empty, and fill when the picked
    # number is one that puts more requests on the machine
    lanes = ('<i class="ln l1"><b><u>prefill</u></b><s></s><span class="dm"></span><span class="gh"></span><span class="one"></span>'
             '<em class="mk ttft">time to first token</em><em class="mk tpt">time per token</em></i>'
             + "".join(f'<i class="ln l{n}"><b></b><s></s></i>' for n in range(2, 8))
             + '<span class="win"><em class="mk">one minute</em></span><span class="usr"><em class="mk">requests on one GPU</em></span>')
    return f"""<section class="sd-sec" id="tunes"><div class="wrap">
  <h2>What Sadi tunes</h2>
  <p class="sd-lede">Pick a number to see what changes for your requests. Sadi works out the settings for your chip, and your agent applies them.</p>
  <div class="sd-desk" id="sd-desk" data-m="{m0}">
    {KC_DESK}
    <div class="sd-tabs">{tabs}</div>
    <div class="sd-rq" aria-hidden="true"><div class="sd-lanes">{lanes}</div><span class="ax">time</span></div>
    <ul class="sd-kns">{knobs}</ul>
    <p class="sd-say2">{SADI_METRICS[0][3]}</p>
  </div>
</div></section>
<script>(function(){{var t=document.getElementById('sd-desk');if(!t)return;
var tabs=[].slice.call(t.querySelectorAll('.sd-tab')),kn=[].slice.call(t.querySelectorAll('.sd-kn')),cap=t.querySelector('.sd-say2'),
    still=matchMedia('(prefers-reduced-motion: reduce)').matches,i=0,auto=null,mine=false,tm=0;
function show(k){{var m=tabs[k].getAttribute('data-m');t.setAttribute('data-m',m);
  kn.forEach(function(b){{b.classList.toggle('on',(' '+b.getAttribute('data-for')+' ').indexOf(' '+m+' ')>=0);}});
  cap.textContent=tabs[k].getAttribute('data-say');}}
/* the picture goes back to how things are today for a moment, then the change plays */
function pick(k){{i=k;tabs.forEach(function(b,j){{b.setAttribute('aria-pressed',j===k?'true':'false');}});clearTimeout(tm);
  if(still)return show(k);
  t.setAttribute('data-m','');kn.forEach(function(b){{b.classList.remove('on');}});cap.textContent=tabs[k].getAttribute('data-say');
  tm=setTimeout(function(){{show(k);}},460);}}
function stop(){{if(auto){{clearInterval(auto);auto=null;}}}}
tabs.forEach(function(b,k){{b.addEventListener('click',function(){{mine=true;stop();pick(k);}});}});
kn.forEach(function(b){{
  function say(){{mine=true;stop();cap.textContent=b.getAttribute('data-say');}}
  function back(){{cap.textContent=tabs[i].getAttribute('data-say');}}
  b.addEventListener('mouseenter',say);b.addEventListener('focus',say);b.addEventListener('click',say);
  b.addEventListener('mouseleave',back);b.addEventListener('blur',back);}});
/* until someone touches it, it steps through the numbers while it is in view */
if(still||!('IntersectionObserver' in window))return;
new IntersectionObserver(function(es){{es.forEach(function(e){{
  if(e.isIntersecting&&!auto&&!mine)auto=setInterval(function(){{pick((i+1)%tabs.length);if(i===0){{mine=true;stop();}}}},4200);else if(!e.isIntersecting)stop();}});}},{{threshold:.35}}).observe(t);
}})();</script>"""

# The top bar's script on Sadi's page: a line under the bar once the page has moved, and a mark on the link of the
# section that has reached the upper part of the window. No link is marked above the first section or in the
# closing card. Without the script the links still work.
SADI_NAV_JS = """<script>(function(){var h=document.querySelector('.sd-stick');if(!h)return;
var n=h.querySelector('.sd-nav'),ls=[].slice.call(n.querySelectorAll('a')),cur=null,t=0;
function tick(){t=0;h.classList.toggle('on',window.scrollY>8);
  var y=window.innerHeight*.4,id='';
  ls.forEach(function(a){var s=document.getElementById(a.getAttribute('href').slice(1));if(s&&s.getBoundingClientRect().top<=y)id=s.id;});
  var e=document.querySelector('.sd-end');if(e&&e.getBoundingClientRect().top<=y)id='';
  if(id===cur)return;cur=id;
  ls.forEach(function(a){if(a.getAttribute('href')==='#'+id){a.setAttribute('aria-current','location');
    if(n.scrollWidth>n.clientWidth)n.scrollLeft=a.offsetLeft-(n.clientWidth-a.offsetWidth)/2;}else a.removeAttribute('aria-current');});}
window.addEventListener('scroll',function(){if(!t)t=requestAnimationFrame(tick);},{passive:true});
window.addEventListener('resize',tick);tick();})();</script>"""

def sadi_page():
    cmd = lambda *lines: '<code class="sd-cmd">' + "\n".join(f"<b>$</b> {l}" for l in lines) + "</code>"
    hero = f"""<section class="sd-hero"><div class="wrap sd-hero-in">
  <div class="sd-hero-t">
    <h1>Your model, as fast as your GPU allows</h1>
    <p class="sd-say"><b>Sadi</b> is an inference expert that your coding agent talks to. You keep working in Claude Code, or whichever agent you use. Your agent asks Sadi how fast your model can run on your GPU, and what to change to get there.</p>
    <div class="sd-cta"><a class="sd-btn p" href="{{R}}sadi/trial/">Start free trial</a><a class="sd-btn s" href="#how">How it works</a></div>
  </div>
  <div class="sd-stage">{sadi_term()}{sadi_why()}</div>
</div>
<div class="wrap"><div class="sd-with"><span class="sd-with-k">Works with</span><ul>{"".join(f'<li>{G["lg"](m, "", True)}{n}</li>' for m, n in SADI_AGENTS).replace('<svg ', '<svg aria-hidden="true" ')}</ul><span class="sd-with-n">and any agent that can run a shell command</span></div></div>
</section>"""
    link = lambda cls, a, b: (f'<div class="sd-link {cls}"><span class="sd-ln to"><em>{a}</em><i></i></span>'
                              f'<span class="sd-ln fro"><i></i><em>{b}</em></span></div>')
    marks = lambda *slugs: '<div class="sd-ics">' + "".join(sadi_mark(m) for m in slugs) + "</div>"
    box = lambda cls, name, extra, *lines: f'<div class="sd-box {cls}"><b>{name}</b>' + "".join(f"<span>{l}</span>" for l in lines) + extra + "</div>"
    # three computers: the laptop talks to Sadi, the agent carries jobs to the GPU machine, and no line joins Sadi to that machine.
    # The laptop and the GPU machine are joined by one arrow with two heads: jobs and results both travel over SSH (the founder, 2026-12-13)
    sdmap = ('<div class="sd-map" role="img" aria-label="Your laptop, with your coding agent (Claude Code, Codex, Cursor, Antigravity, opencode or another) and the vitalops client, exchanges messages with Sadi at VitalOps. '
             'Your agent carries each job from the laptop to your GPU machine and brings the results back, both over SSH. The GPU machine can be in AWS, Azure, Google Cloud, Modal or your own racks. Sadi has no connection to it.">'
             '<span class="sd-cap you">Your side</span><span class="sd-cap us">VitalOps</span>'
             + box("lap", "Your laptop", marks(*(m for m, _ in SADI_AGENTS)), "your coding agent", "the vitalops client")
             + link("h", "questions, files, job results", "answers, jobs")
             + box("sadi dark", "Sadi", sadi_flame(), "answers your agent", "uses Carnot")
             + '<div class="sd-link v"><span class="sd-ln both"><i></i><em>SSH</em></span></div>'
             + box("gpu", "Your GPU machine", marks("amazonwebservices", "microsoftazure", "googlecloud", "modal"), "your model and its server", "jobs run here, in any cloud or your own racks")
             + '<p class="sd-none">Sadi has no line to this machine. Your agent carries each job there and brings the results back.</p>'
             '</div>')
    steps = [
     ("Install", cmd("pip install vitalops", "vitalops sadi login", "vitalops sadi install"),
      "The client needs Python 3.9 or later and nothing else. <code>login</code> stores your token. <code>install</code> writes a skill file for Claude Code, or for Codex with <code>--agent codex</code>. From then on the agent knows when to ask Sadi, and how."),
     ("Ask", cmd('vitalops sadi ask "..." --attach serve.py'),
      "Your agent describes the model, how it is served, the hardware and what it has measured so far. Sadi answers in plain sentences, with the exact command or edit when there is one."),
     ("Measure", cmd("vitalops sadi job run j-0142.zip", "vitalops sadi job submit j-0142-results.zip"),
      "A job is one file: a short script, with a note on what it measures and how long it takes. Sadi sends one whenever it needs a number from your GPU. Your agent runs it there and sends the results file back."),
     ("Change", cmd('vitalops sadi ask "applied, measured 1.54 ms"'),
      "Sadi names the change and says what it expects it to give. After editing your repository, your agent runs the check Sadi describes on your GPU and reports what it saw."),
    ]
    lis = "".join(f'<li><h3><i>{i + 1}</i>{t}</h3>{c}<p>{p}</p></li>' for i, (t, c, p) in enumerate(steps))
    how = f"""<section class="sd-sec" id="how"><div class="wrap">
  <h2>Your coding agent runs every command Sadi asks for</h2>
  <p class="sd-lede">Sadi runs on our server. Your agent talks to it through the <code>vitalops</code> client, from your laptop, and runs each measurement on your GPU machine.</p>
  {sdmap}
  <ol class="sd-steps">{lis}</ol>
</div></section>"""
    # the four numbers, drawn once on one track and named under it. The figures are the ones in the session at the
    # top of the page, and the track is to scale: today at its left end, the limit as a wall at its right end, and
    # the mascot, which is the measured mark, inside the predicted ring where the change landed
    f_now, f_got, f_lim = "2.69", "1.54", "1.38"
    assert all(f"{v} ms" in str(SADI_SESSION) for v in (f_now, f_got, f_lim)), "the track's figures are the session's"
    at = round((float(f_now) - float(f_got)) / (float(f_now) - float(f_lim)) * 100, 1)
    nums = [
     ("now", "Today", f_now, "Your agent's own measurement, before any change."),
     ("pre", "Predicted", f_got, "Sadi's estimate for a change, given before your agent makes it."),
     ("mea", "Measured", f_got, "The same step after the change, on your GPU. If it differs from the prediction, Sadi says so."),
     ("lim", "Fastest possible", f_lim, "The limit for your model on that GPU. Carnot works it out from probes of your machine."),
    ]
    # the measured mark is the mascot, on the track and in the list under it (the founder, 2026-12-13)
    nl = "".join(f'<li class="{k}"><h3><i class="sd-k {k}">{sadi_flame() if k == "mea" else ""}</i>{t}</h3><b class="sd-v">{v}<small> ms</small></b><p>{p}</p></li>' for k, t, v, p in nums)
    gap = (f'<div class="sd-gap" id="sd-gap" style="--p:{at}%">{KC_GAP}<div class="sd-gap-t"><p class="sd-gap-h">Time for one decode step</p>'
           f'<div class="sd-gt" role="img" aria-label="One decode step takes {f_now} milliseconds today. Sadi predicted {f_got} after the change, and {f_got} was measured. '
           f'The fastest possible on this GPU is {f_lim}.">'
           '<s></s><b></b><i class="now"></i><i class="lim"></i><i class="pre"></i><i class="mea">' + sadi_flame() + '</i><em class="g1">gained</em><em class="g2">left</em></div></div>'
           f'<ol class="sd-nums">{nl}</ol></div>'
           # the track plays when it comes into view: the measured dot travels from today to the predicted ring.
           # Without the script, and with reduced motion, the track simply shows where things ended
           "<script>(function(){var g=document.getElementById('sd-gap');"
           "if(!g||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;"
           "g.classList.add('sd-wait');new IntersectionObserver(function(es){es.forEach(function(e){"
           "if(e.intersectionRatio>=.5)g.classList.remove('sd-wait');else if(!e.isIntersecting)g.classList.add('sd-wait');});},"
           "{threshold:[0,.5]}).observe(g.querySelector('.sd-gt'));})();</script>")
    numbers = f"""<section class="sd-sec" id="numbers"><div class="wrap">
  <h2>How close you are to the fastest possible</h2>
  <p class="sd-lede">Without a limit, a good result and the best one look the same. Sadi gives your agent four numbers to work between. These four come from the example session at the top.</p>
  {gap}
</div></section>"""
    keeps = [
     "Every command on your laptop and your GPU machine is run by your own coding agent, with the permissions you gave it.",
     "<code>vitalops sadi job show</code> prints what a job measures and the script itself before anything runs, and your agent can turn a job down.",
     "A results file holds the outputs the job names, what its script printed, and a short report of the machine: Python version, processor, memory, GPU and driver.",
     "<code>vitalops sadi log</code> prints the whole conversation for whoever is watching, jobs and results included, with times.",
    ]
    kl = "".join(f"<li>{t}</li>" for t in keeps)
    trust = f"""<section class="sd-sec" id="yours"><div class="wrap sd-two">
  <div>
  <h2>Sadi has no way in</h2>
  <p class="sd-lede">Your weights and your users' prompts stay where they are. Sadi sees what your agent sends it, and you can read all of it.</p>
  {sadi_locked_out()}</div>
  <ul class="sd-keeps">{kl}</ul>
</div></section>"""
    end = f"""<section class="sd-sec sd-last"><div class="wrap">
  <div class="sd-end">
    {KC_END}
    <h2>Try Sadi on your own model and GPUs</h2>
    <p>Start a free trial with the coding agent you already use. Or book 30 minutes first. Describe your setup and your target, and we'll say whether we think it's doable and roughly what it would take.</p>
    <div class="sd-cta"><a class="sd-btn w" href="{{R}}sadi/trial/">Start free trial</a><a class="sd-btn g" href="{BOOK}" target="_blank" rel="noopener">{ic("calendar")}Book a call</a></div>
  </div>
</div></section>"""
    # Carnot, named, with the panel from the Studio's page. A few lines of script step it through its four stages
    # while it is on screen; with reduced motion it rests on the model of the chip.
    carnot = f"""<section class="sd-sec" id="carnot"><div class="wrap sd-two sd-cn">
  <div>
  <h2>Carnot, our compiler for anything, against everything</h2>
  <p class="sd-lede">An agent on its own tunes by trial. Sadi uses Carnot. Carnot takes probes of a GPU, builds a model of how that chip behaves, and solves for the code that fits it, with no trial runs on your hardware.</p>
  <p class="sd-lede">The same model of the chip gives the fastest your model could run there. It is why Sadi can say what a change should give before your agent spends GPU time on it.</p>
  <div class="sd-cta"><a class="sd-btn s" href="{{R}}carnot/">More about Carnot</a></div></div>
  <div class="cs-side us"><div class="cs-h"><span>Carnot</span><em>runs on our server</em></div>{carnot_stage("<b>Carnot</b> writes the code for a chip in one pass.")}</div>
</div></section>
{STAGE_JS}"""
    body = SADI_DEFS + '<div class="sd">' + hero + how + sadi_tunes() + carnot + numbers + trust + faq(FAQ_SADI).replace('<span class="k">Questions</span>', "", 1).replace('<section class="faq">', '<section class="faq" id="questions">', 1) + end + "</div>" + SADI_NAV_JS
    page("sadi/", "Sadi | VitalOps",
         "Sadi is an expert in fast inference that your coding agent talks to. You keep working in the agent you already use, and it asks Sadi how fast your model can run on your GPU and what to change to get there.",
         "sadi", body + SADI_EYES_JS, faqs=FAQ_SADI, ctaband=False, bare=True, og="og-sadi.png")

# ───────────────────────── Carnot ─────────────────────────
# Carnot's own page (the founder, 2026-12-13: "need vitalops.ai/carnot - lift copy and content from studio page + be
# creative"). Built from parts already on the site: the Studio's panel of Carnot at work, the home page's three
# drawings, the stack's lines on cimo and scramjit, the story of the name, and the Carnot cycle computed in kc_plot.
# Carnot is in research: the page says so, and says that today it is used through Sadi.
FAQ_CARNOT = [
 ("Can I use Carnot today?", "Through Sadi, our inference expert. Your coding agent asks Sadi, and Sadi works from Carnot. Carnot on its own is in research. If you run your own inference and want to try it early, write to us."),
 ("Which chips does it work on?", "Carnot has no list of supported hardware. It probes the machine you have and builds its model of that chip from what it measures. The method is the same for GPUs and CPUs from any maker."),
 ("How is it different from an autotuner?", "An autotuner writes many candidates and times each one on the machine. Carnot measures the machine with small probes, works out the implementation from its model, and gives the limit with it."),
 ("Is Carnot open source?", "No. Carnot runs on our server. The client that runs the probes on your machine is open source, in the <code>vitalops</code> package, and so are cimo and scramjit."),
]

def carnot_page():
    hero = f"""<section class="sd-hero"><div class="wrap sd-hero-in">
  <div class="sd-hero-t">
    <h1>A compiler for anything, against everything</h1>
    <p class="sd-say"><b>Carnot</b> is our compiler. It probes a machine, models its physics, and solves for the implementation of your logic that fits that machine.</p>
    <p class="cn-now">Carnot is in research. Its first target is AI inference, on GPUs and CPUs, and today you use it through Sadi.</p>
    <div class="sd-cta"><a class="sd-btn p" href="{{R}}sadi/">Try Sadi</a><a class="sd-btn s" href="mailto:{MAIL}">Write to us</a></div>
  </div>
  <div class="cs-side us cn-stage"><div class="cs-h"><span>Carnot</span><em>runs on our server</em></div>{carnot_stage("<b>Carnot</b> writes the code for a chip in one pass.")}</div>
</div></section>"""
    steps = [("Probe the machine", "Microbenchmarks measure a real machine: its caches, bandwidths and instruction latencies. From them, Carnot rebuilds the machine's structure and the laws that govern it."),
             ("Solve", "A physics-based solver takes the machine definition and your compute graph, and works out how the work maps onto that machine: what runs where, when, and in what form."),
             ("Emit native code", "Carnot writes out an implementation made for that machine. Give it a different machine and it derives a different implementation from the same logic.")]
    lis = "".join(f'<li><figure class="vz-fig">{f}</figure><h3><i>{i + 1}</i>{t}</h3><p>{p}</p></li>' for i, ((t, p), f) in enumerate(zip(steps, vision_figs())))
    how = f"""<section class="sd-sec" id="how"><div class="wrap">
  <h2>How Carnot works</h2>
  <ol class="vz-steps3">{lis}</ol>
</div></section>"""
    limit = """<section class="sd-sec"><div class="wrap sd-two">
  <div><h2>It also gives the fastest the code can run</h2>
  <p class="sd-lede">An agent tuning code on its own works by trial: change something, time it, try again. It cannot tell how much faster the code could still go.</p>
  <p class="sd-lede">Carnot's model of the machine bounds every implementation of the work. So beside the code it writes, it gives the shortest time that work can take on that machine, and you can see how far there is to go before spending GPU time on it.</p></div>
  <div class="cn-pair">
    <div><h3>Any chip</h3><p>Carnot has no list of supported hardware. It probes the machine you have and builds its model of that chip from what it measures. The method is the same for GPUs and CPUs from any maker.</p></div>
    <div><h3>Your code stays with you</h3><p>The probes run on your machine and send back numbers about the chip. Your weights, your prompts and your repository stay where they are.</p></div>
  </div>
</div></section>"""
    card = f"""<section class="sd-sec"><div class="wrap"><a class="vz-card" href="{{R}}sadi/">
    <span class="vz-card-t"><b>Sadi puts Carnot to work on your model today.</b><span class="vz-card-d">An inference expert that your coding agent talks to.</span><em>Try Sadi</em></span>
    <span class="vz-card-s">{sadi_term(card=True)}{sadi_flame(big=True, deco=True)}</span>
  </a></div></section>"""
    under = f"""<section class="sd-sec" id="under"><div class="wrap">
  <h2>Our open-source compilers</h2>
  <p class="sd-lede">Carnot is meant to run on two compilers we build ourselves. Both are open source.</p>
  <div class="cn-libs">
    <a href="{CIMO}" target="_blank" rel="noopener"><b>cimo</b><span>One compiler for CPUs and GPUs, ours from source to machine code, so Carnot never has to optimize around a black box.</span><em>cimo.dev</em></a>
    <a href="{SCRAMJIT}" target="_blank" rel="noopener"><b>scramjit</b><span>Ordinary Python, plain loops included, compiled to native speed and checked against formal proofs.</span><em>scramjit.dev</em></a>
  </div>
</div></section>"""
    name = f"""<section class="sd-sec" id="name"><div class="wrap sd-two">
  <div><h2>Why Carnot</h2>
  <figure class="cn-who"><img src="{{R}}assets/photos/sadi-carnot.webp" width="84" height="105" alt="Sadi Carnot as a young man, in a dark uniform with red piping" loading="lazy"><figcaption>Sadi Carnot, 1796–1832. Painted by Louis-Léopold Boilly, 1813.</figcaption></figure>
  <p class="sd-lede">In 1824 Sadi Carnot worked out the most work any heat engine can give. No engine beats that limit, and the closer an engine comes, the better it is.</p>
  <p class="sd-lede">Our compiler closes the gap between a program and the best that program could be on a given machine, so we called it Carnot. Sadi, the expert you talk to, has his first name.</p></div>
  <figure class="cn-pv">{kc_plot()}<figcaption>His cycle, pressure against volume: two isotherms and two adiabats, computed from their equations. The darker loop is one cycle.</figcaption></figure>
</div></section>"""
    body = (SADI_DEFS + '<div class="sd cn">' + hero + how + limit + card + under + name
            + faq(FAQ_CARNOT, h2="Questions").replace('<span class="k">Questions</span>', "", 1).replace('<section class="faq">', '<section class="faq" id="questions">', 1)
            + "</div>" + STAGE_JS)
    page("carnot/", "Carnot | VitalOps",
         "Carnot is VitalOps's compiler. It probes a machine, models its physics, and solves for the implementation of your logic that fits that machine.",
         "carnot", body + SADI_EYES_JS, faqs=FAQ_CARNOT, ctaband=False, bare=True)

# ───────────────────────── other pages ─────────────────────────
def lab_page():
    order = ["planner", "batching", "kernel", "quant", "specdec", "edgefit"]
    sub = ""
    intro = {"planner": "Estimates how many GPUs you need and the cost per million tokens. It assumes decode is limited by memory bandwidth and prefill by compute, which is where Plan starts before running a full simulation.",
             "batching": "Simulates a model server using static batching, continuous batching, chunked prefill and prefix caching on chat, RAG and agent traffic.",
             "quant": "Applies real FP8, INT8, INT4 and NVFP4 rounding to a synthetic layer with outlier channels, similar to real LLM weights, and shows the effect of group size and outlier protection.",
             "specdec": "A draft model proposes several tokens and the main model checks them in one pass. The measured speed-up is shown against the closed-form expectation for each draft length.",
             "kernel": "Occupancy from the CUDA occupancy-calculator rules for each architecture, the register file and shared memory drawn to scale, spills under a register cap, achievable bandwidth from Little's law and a roofline for the chosen kernel.",
             "edgefit": "Adds up the weights, KV cache, vision encoder and runtime overhead and compares them with the free memory on a Jetson, a phone or a Raspberry Pi, with an optional on-device fine-tune."}
    body = f"""<section class="lhero"><div class="wrap"><span class="k">Live demos</span><h1>Interactive inference demos</h1><p class="lede">Estimators for the questions that come up before a model is measured: how many GPUs, what the scheduler does to latency, what quantisation costs, where a kernel is bound, what fits on a device. All of them are first-order models from public specifications; the products measure the real numbers.</p></div></section>"""
    items = "".join(f'<li><a href="#{k}">{ic(DEMOS[k][2])}<b>{DEMOS[k][0]}</b></a><p>{intro[k]}</p></li>' for k in order)
    body += f'<section class="labsec" id="demos"><div class="wrap"><div class="lab" data-lab-shell data-tabs="{",".join(order)}" data-gpu="h100"><noscript><p class="lab-ns">These demos need JavaScript.</p></noscript></div><p class="lab-cli">The capacity planner is also a command-line tool and a Python library, <a href="{{R}}oss/">vitalops</a>: <code>pip install vitalops</code>, then <code>vitalops plan meta-llama/Llama-3.3-70B-Instruct --gpu h100 --users 64</code>. It reads any model\'s shapes from the Hugging Face Hub and applies the same physics, and <code>vitalops bench</code> measures a running server against it.</p><ul class="lab-list">{items}</ul></div></section>'

    page("lab/", "Live demos | VitalOps", "Interactive inference estimators: a GPU capacity planner, a batching simulator, a kernel occupancy lab, a quantisation lab, a speculative decoding race and an edge memory fit.", "lab", body, demos=order,
         cta_args=("For measured numbers", "These demos are first-order estimates. A review call covers your model and your hardware specifically."))

def platform_page():
    g = G
    html = g["HTML"]
    i = html.index('<section class="stack"'); j = html.index("</section>", i) + 10
    stack = html[i:j].replace('<span class="k">Stack</span>', '<span class="k">Supported stack</span>')
    layers = [("Your traffic, models and evals", "Prompts, weights and eval sets stay where they are, and VitalOps reads them there.", "database"),
              ("Plan", "Sizes the hardware for your traffic and latency target.", "gauge"),
              ("Optimize and Sim", "Find and test the best configuration, and compare kernels on CPU.", "zap"),
              ("The bundle", "Engine version, flags, quantised weights, kernels and draft model, measured together.", "package"),
              ("Serve, Edge and Fleet", "Run the bundle on GPUs, devices or agent swarms.", "server"),
              ("Monitoring", "Watches production and sends regressions back to Optimize.", "chart-line")]
    ls = "".join(f'<li><span class="pc-i">{ic(i)}</span><div><b>{t}</b><p>{d}</p></div></li>' for t, d, i in layers)
    deploy = [("Your cloud account", "AWS, Google Cloud, Azure, CoreWeave, Lambda or any Kubernetes cluster. Installed with Helm or Terraform. We don't hold your keys.", "cloud"),
              ("Your data centre", "Bare metal or Kubernetes, Slurm for batch work. NVIDIA and AMD GPUs, InfiniBand or Ethernet.", "server"),
              ("Air-gapped", "Offline installs and signed updates. Nothing connects back to us, and licence checks work offline.", "lock"),
              ("Devices", "Jetson, Apple, Android, Qualcomm, Raspberry Pi and x86. Signed exports and staged over-the-air updates.", "smartphone")]
    ds = "".join(f'<div class="feat"><span class="pc-i">{ic(i)}</span><h3>{t}</h3><p>{d}</p></div>' for t, d, i in deploy)
    body = phero("aisle-white", "Platform", "How the products work together",
                 "All VitalOps products use the same unit, called a bundle. It records the engine version, settings, quantised weights, kernels and draft model that were tested together. The configuration Plan sizes for and Optimize tests is the one Serve, Edge and Fleet run.",
                 [("1", "deployment format across all products"), ("0", "weights or prompts sent outside your environment"), ("4", "deployment options: cloud, data centre, air-gapped, devices")], None)
    body += f'<section class="arch"><div class="wrap"><div class="arch-grid"><div>{sec_head("Architecture", "Architecture", "Each part can be used on its own. Used together, problems found in production can start new Optimize runs, and those results feed back into Plan.")}</div><ol class="arch-l">{ls}</ol></div></div></section>'
    body += f'<section class="feats"><div class="wrap">{sec_head("Deployment", "Where it runs")}<div class="feat-grid four">{ds}</div></div></section>'
    body += stack.replace('class="stack"', 'class="stack" id="stack"', 1)
    body += f'<section class="related"><div class="wrap">{sec_head("Products", "Products")}{cards(PRODUCTS, "products")}</div></section>'
    page("platform/", "Platform | VitalOps", "How VitalOps products fit together, where they deploy and the stack they support.", "platform", body)

def services_page():
    g = G
    html = g["HTML"]
    def cut(start):
        i = html.index(start); j = html.index("</section>", i) + 10
        return html[i:j]
    svc = cut('<section class="svc"')
    eng = cut('<section class="engage"')
    clients = cut('<section class="clients"').replace('src="assets/', 'src="{R}assets/')
    body = phero("technician", "Services", "Fixed-scope engineering work",
                 "We did this work by hand before we built the products, and we still do: two-week tuning sprints, custom kernels, speculative decoding, quantisation, edge deployment and capacity planning, all inside your environment.",
                 [("2 weeks", "for a typical tuning sprint"), ("Fixed fee", "agreed before we start"), ("No fee", "if we can't beat your current setup")], None)
    body += svc + eng + clients
    page("services/", "Services | VitalOps", "Inference optimisation sprints, custom kernels, speculative decoding, quantisation, edge deployment and capacity planning, delivered fixed-scope.", "services", body, faqs=FAQ_HOME[:3])

def security_page():
    items = [("lock", "Data stays in your environment", "The software installs in your cloud account, data centre or air-gapped network. Prompts, outputs, weights and eval sets stay there, and nothing is sent back to us."),
             ("users", "Access control", "Single sign-on with SAML or OIDC, SCIM provisioning, and role-based access for pools, models and runs."),
             ("history", "Audit trail", "Each bundle records the run, the eval and who approved it. Audit logs can be exported to your SIEM."),
             ("shield-check", "Signed artefacts", "Bundles, kernels and device exports are signed and checked before they load. Over-the-air updates roll out in stages."),
             ("key", "Secrets", "Credentials for model registries, clouds and APIs stay in your secrets manager. We read them at runtime and don't store them."),
             ("user", "Our engineers", "During sprints our engineers work in your environment under your access policies, and we keep no copies of your data.")]
    feats = "".join(f'<div class="feat"><span class="pc-i">{ic(i)}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, d in items)
    body = phero("racks-dark", "Security", "Runs inside your environment",
                 "VitalOps is software you install and run yourself, rather than a hosted service. It can run fully air-gapped, and every model change is linked to an evaluation and an approval.",
                 [("0", "prompts or weights leaving your network"), ("Air-gapped", "installs and signed updates"), ("SSO", "SAML and OIDC, with SCIM")], None)
    body += f'<section class="feats"><div class="wrap">{sec_head("Controls", "Security controls")}<div class="feat-grid">{feats}</div></div></section>'
    page("security/", "Security | VitalOps", "VitalOps installs in your environment: no data leaves it, SSO and role-based access, audit logs, signed artefacts and air-gapped installs.", "security", body,
         faqs=[("Do you ever see our prompts or weights?", "No. The products run in your environment and don't send any data about your usage to us. During sprints our engineers work inside your environment under your access controls."),
               ("Can it run with no internet access?", "Yes. Air-gapped installs use offline bundles and signed updates, and licence checks work offline."),
               ("How do you handle a security report?", f"Email {MAIL} with the details. We acknowledge within one working day.")])

def company_page():
    vals = [("badge-check", "We measure", "Any number we give a customer is measured on their model and hardware, with the eval result next to it."),
            ("flask-conical", "Accuracy comes first", "A faster model that gives worse answers isn't an improvement. You set the accuracy threshold and the software enforces it."),
            ("lock", "We don't take your data", "Our software runs in your environment, so your data doesn't need to come to us."),
            ("code", "We go low-level when needed", "If the bottleneck is in a kernel or in the compiler output, that's where we work.")]
    vs = "".join(f'<div class="feat"><span class="pc-i">{ic(i)}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, d in vals)
    body = phero("racks-art", "Company", "About VitalOps",
                 "VitalOps works on inference: making open-weight models run faster and cheaper. We spent several years doing this for clients one project at a time, and built the products from what we learned.",
                 [], None)
    body += f'<section class="feats"><div class="wrap">{sec_head("How we work", "How we work")}<div class="feat-grid four">{vs}</div></div></section>'
    body += f'<section class="feats alt"><div class="wrap"><div class="split2"><div>{sec_head("Contact", "Get in touch", "Book a 30-minute call or email us. We usually reply within a working day.")}<div class="hero-cta" style="margin-top:20px"><a class="btn btn-p" href="{BOOK}" target="_blank" rel="noopener">{ic("calendar")}Book a review</a><a class="btn btn-s" href="mailto:{MAIL}">{ic("send")}{MAIL}</a></div></div><div class="co-ph" style="background-image:url(\'{{R}}assets/stock/pair-review.jpg\')"></div></div></div></section>'
    page("company/", "Company | VitalOps", "VitalOps makes open-weight models run faster and cheaper, with software and engineering services.", "company", body, ctaband=False)

def credits_page():
    cr = json.load(open(os.path.join(HERE, "photo_credits.json")))
    rows = "".join(f'<li><img src="{{R}}assets/photos/{c["file"]}" alt="" loading="lazy"><div><b>{H.escape(c["title"])}</b><span>{H.escape(c["author"])} · {c["license"]} · <a href="{c["page"]}" target="_blank" rel="noopener">source</a></span></div></li>' for c in cr)
    body = f'<section class="lhero"><div class="wrap"><span class="k">Credits</span><h1>Photo credits</h1><p class="lede">Photographs from Wikimedia Commons, used under the licences listed, cropped and resized for the web. The office photographs are from Pexels under the Pexels licence. Product screens are illustrations; numbers on them are examples. The hardware photographs in the live demos are listed here too; where no licensed photo of a part exists, the demo shows a labelled outline instead.</p><ul class="credits">{rows}</ul></div></section>'
    page("credits/", "Photo credits | VitalOps", "Photo credits for vitalops.ai.", "credits", body, ctaband=False, bare=True)

# ───────────────────────── assets ─────────────────────────
def write_assets():
    g = G
    os.makedirs(os.path.join(ROOT, "assets/css"), exist_ok=True)
    css = g["CSS"].replace('url("assets/', 'url("../')
    open(os.path.join(ROOT, "assets/css/vo.css"), "w").write(css)
    open(os.path.join(ROOT, "assets/css/pages.css"), "w").write(re.sub(r"/\*.*?\*/\n?", "", open(os.path.join(HERE, "pages.css")).read() + kc_css(), flags=re.S))
    open(os.path.join(ROOT, "assets/css/peel.css"), "w").write(open(os.path.join(HERE, "peel.css")).read())
    open(os.path.join(ROOT, "assets/sadi.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{SADI_BOX}" role="img" aria-label="Sadi"><defs>{SADI_GRAD}</defs>{SADI_FLAME}</svg>\n')
    open(os.path.join(ROOT, "assets/js/peel.js"), "w").write(open(os.path.join(HERE, "peel.js")).read())
    html = g["HTML"]
    i = html.index("</footer>") + len("</footer>"); j = html.index("</body>")
    scripts = re.findall(r"<script>(.*?)</script>", html[i:j], re.S)
    site_js, play_js = scripts[0], scripts[1]
    open(os.path.join(ROOT, "assets/js/site.js"), "w").write("/* generated by src/pages.py from site.py */\n" + site_js.strip() + "\n" + open(os.path.join(HERE, "pages.js")).read())
    open(os.path.join(ROOT, "assets/js/play.js"), "w").write("/* generated by src/pages.py from site.py */\n" + play_js.strip() + "\n")
    k = html.index('<svg width="0" height="0"'); G["DEFS"] = html[k:html.index("</svg>", k) + 6] + "\n"

# On the form pages the mascot watches (the founder, 2026-12-13). While someone types, its eyes rest on the end of
# what they have typed. Otherwise they follow the pointer, stay on it for two seconds after it stops, then come back
# to the visitor. A password field is never looked at: the eyes turn up and away, and the script reads neither the
# field's text nor its length (the sign-in page's rule is that its script never reads the password). The eyes move
# with the translate property, so the blink (a transform) keeps running. Nothing moves with reduced motion.
# What the mascot's eyes do, on every page that draws it in full (the founder, 2026-12-13). They follow the pointer,
# stay on it two seconds after it stops, then come back to the visitor. On a form they rest on the end of what is
# being typed. Swish the pointer about for a couple of seconds and it goes dizzy: spirals for eyes and a wobble,
# then it recovers. A password field is never looked at: the eyes turn up and away, and neither that field's text
# nor its length is read. Nothing runs when the visitor asks for less motion.
SADI_EYES_JS = """<script>(function(){
if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var all=[],typed=0,dizzy=false,heat=0,px=null,py=0,pt=0,cv=document.createElement('canvas').getContext('2d');
[].forEach.call(document.querySelectorAll('.sd-m.big'),function(m){
  var eyes=m.querySelector('.sd-eyes'),brows=m.querySelector('.sd-brows'),t=null,o={m:m};if(!eyes)return;
  o.turn=function(x,y,slow){var d=slow?'.4s':'.12s',p=x.toFixed(2)+'px '+y.toFixed(2)+'px';eyes.style.transitionDuration=d;eyes.style.translate=p;
    if(brows){brows.style.transitionDuration=d;brows.style.translate=p;}};
  o.look=function(x,y){if(dizzy)return;var r=m.getBoundingClientRect(),k=r.width/120,dx=x-(r.left+58*k),dy=y-(r.top+88*k),d=Math.sqrt(dx*dx+dy*dy)||1,s=Math.min(1,d/130);
    o.turn(dx/d*4.6*s,dy/d*(dy<0?5.2:3.4)*s);};
  o.back=function(ms){clearTimeout(t);t=setTimeout(function(){o.turn(0,0,true);},ms);};
  all.push(o);});
if(!all.length)return;
function end(el){var r=el.getBoundingClientRect(),cs=getComputedStyle(el),pl=parseFloat(cs.paddingLeft)||0,pt=parseFloat(cs.paddingTop)||0,
    lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.4,inner=Math.max(r.width-pl*2,1),n=null;
  try{n=el.selectionStart;}catch(e){}
  var lines=el.value.slice(0,n==null?el.value.length:n).split('\\n'),w;
  cv.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;w=cv.measureText(lines[lines.length-1]).width;
  if(el.tagName==='TEXTAREA')return[r.left+pl+w%inner,Math.min(r.bottom-8,r.top+pt+lh*(lines.length-1+Math.floor(w/inner)+.5))];
  return[r.left+pl+Math.min(w,inner),r.top+r.height/2];}
var f=document.querySelector('.sd-form-w form'),me=null;
all.forEach(function(o){if(o.m.closest('.sd-form-w'))me=o;});
function field(e){var el=e.target;if(!el.matches||!el.matches('input,textarea'))return;if(e.type==='change'&&el.type!=='radio')return;typed=Date.now();
  if(el.type==='password')me.turn(4.2,-4.8);
  else if(el.type==='radio'){var b=(el.closest('label')||el).getBoundingClientRect();me.look(b.left+b.width/2,b.top+b.height/2);}
  else{var p=end(el);me.look(p[0],p[1]);}
  me.back(2000);}
if(f&&me)['input','focusin','keyup','change'].forEach(function(k){f.addEventListener(k,field);});
function spin(){dizzy=true;heat=0;all.forEach(function(o){o.turn(0,0,true);o.m.classList.add('dizzy');});
  setTimeout(function(){dizzy=false;heat=0;all.forEach(function(o){o.m.classList.remove('dizzy');});},2900);}
document.addEventListener('mousemove',function(e){var now=Date.now();
  if(px!==null)heat=Math.max(0,heat-Math.min(now-pt,500)*1.4)+Math.sqrt((e.clientX-px)*(e.clientX-px)+(e.clientY-py)*(e.clientY-py));
  px=e.clientX;py=e.clientY;pt=now;
  if(dizzy)return;
  if(heat>4200){spin();return;}
  if(now-typed<1200)return;
  all.forEach(function(o){o.look(e.clientX,e.clientY);o.back(2000);});},{passive:true});
})();</script>"""

TRIAL_HINT = "A work or school address has a better chance of getting a trial."
TRIAL_WARN = "Personal address. A work or school one has a better chance."
# Mail domains anyone can sign up at. An address at one is still accepted: the hint turns amber, and the mascot frowns
# and shakes its head once. Only whole domains are listed, so a company's own "mail." or "me." host never matches.
OPEN_MAIL = ("gmail.com googlemail.com ymail.com rocketmail.com myyahoo.com msn.com icloud.com me.com mac.com aol.com proton.me "
             "protonmail.com pm.me mail.com email.com ya.ru mail.ru bk.ru inbox.ru list.ru rambler.ru zoho.com zohomail.com zohomail.in "
             "fastmail.com fastmail.fm hey.com tutanota.com tuta.io tuta.com tutamail.com duck.com qq.com 163.com 126.com sina.com "
             "foxmail.com rediffmail.com web.de t-online.de freenet.de naver.com hanmail.net daum.net seznam.cz libero.it virgilio.it "
             "orange.fr wanadoo.fr free.fr laposte.net sfr.fr comcast.net verizon.net att.net sbcglobal.net bellsouth.net cox.net "
             "charter.net earthlink.net btinternet.com sky.com talktalk.net shaw.ca rogers.com bigpond.com uol.com.br bol.com.br "
             "terra.com.br mailfence.com posteo.de mailbox.org disroot.org hushmail.com pobox.com runbox.com onmail.com "
             "yopmail.com mailinator.com guerrillamail.com")
SADI_TRIAL_JS = """<script>(function(){
var f=document.getElementById('trial');if(!f)return;
var em=f.querySelector('#t-email'),box=em.parentNode,say=box.querySelector('.sd-tip span'),m=document.querySelector('.sd-form-w .sd-m.big'),
    open=' __OPEN__ ',fam=/^(yahoo|hotmail|outlook|live|gmx|yandex)\\.(com?\\.)?[a-z]{2,3}$/,warned=false;
function check(){var v=em.value.trim().toLowerCase(),i=v.lastIndexOf('@'),d=i<0?'':v.slice(i+1),w=!!d&&(open.indexOf(' '+d+' ')>=0||fam.test(d));
  if(w===warned)return;warned=w;box.classList.toggle('warn',w);say.textContent=w?'__WARN__':'__HINT__';
  if(!m)return;m.classList.toggle('no',w);m.classList.remove('shake');
  if(w){void m.getBoundingClientRect();m.classList.add('shake');}}
em.addEventListener('input',check);em.addEventListener('change',check);check();
var pk=f.querySelector('.sd-pk'),other=pk.querySelector('.sd-other'),last=null;
pk.addEventListener('click',function(e){var r=e.target;if(r.type!=='radio')return;
  if(r===last){r.checked=false;last=null;}else{last=r;other.value='';}});
other.addEventListener('input',function(){if(!other.value)return;last=null;
  [].forEach.call(pk.querySelectorAll('input[type=radio]'),function(r){r.checked=false;});});
})();</script>""".replace("__OPEN__", OPEN_MAIL).replace("__WARN__", TRIAL_WARN).replace("__HINT__", TRIAL_HINT)

def sadi_trial_page():
    """The form behind "Start free trial". A trial starts by onboarding: a person here sets the account up and
    writes back. The form opens the visitor's mail client with their answers (see TRIAL_POST)."""
    def field(name, label, kind="text", ac="", req=True, ph="", area=False):
        opt = "" if req else "<em>optional</em>"
        attrs = f'name="{name}" id="t-{name}"' + (f' autocomplete="{ac}"' if ac else "") + (" required" if req else "") + (f' placeholder="{ph}"' if ph else "")
        box = f'<textarea {attrs} rows="2"></textarea>' if area else f'<input type="{kind}" {attrs}>'
        return f'<label class="sd-f" for="t-{name}"><span>{label}{opt}</span>{box}</label>'
    # the coding agent: the ones the page names, each with its mark, and a line to write another in (the founder,
    # 2026-12-13: "a drop down, with popular ones, and their icons", or the icons laid out, with free text for the rest)
    agents = ('<fieldset class="sd-f sd-pick"><legend>Your coding agent<em>optional</em></legend><div class="sd-pk">'
              + "".join(f'<label><input type="radio" name="agent" value="{n}"><span>{sadi_mark(m).replace("<svg ", "<svg aria-hidden=\"true\" ")}{n}</span></label>' for m, n in SADI_AGENTS)
              + '<input class="sd-other" type="text" name="agent_other" id="t-agent_other" placeholder="Other" aria-label="Another coding agent"></div></fieldset>')
    # the address: a work or school one has a better chance (the founder, 2026-12-13). An open domain is still taken;
    # the line under the field turns amber and the mascot frowns and shakes its head
    email = ('<div class="sd-f"><label for="t-email">Work email</label>'
             '<input type="email" name="email" id="t-email" autocomplete="email" required aria-describedby="t-email-h">'
             f'<p class="sd-tip" id="t-email-h" aria-live="polite">{ic("triangle-alert")}<span>{TRIAL_HINT}</span></p></div>')
    form = (f'<form class="sd-form" id="trial" method="post" action="{TRIAL_POST or "mailto:" + MAIL}"{"" if TRIAL_POST else " enctype=text/plain"}>'
            + '<div class="sd-f2">' + field("name", "Name", ac="name") + field("company", "Company", ac="organization") + '</div>'
            + email
            + field("setup", "What you run", req=False, area=True, ph="The model, how you serve it, and which GPUs")
            + agents
            + '<label class="sd-hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>'
            # no line under the button about the mail client (the founder cut it, 2026-12-13): the panel that
            # follows says an email has opened, and what to do if none did
            + '<button class="sd-btn p" type="submit">Start free trial</button>'
            + '<p class="sd-form-msg" role="status" aria-live="polite"></p></form>'
            + ('<div class="sd-done" hidden tabindex="-1"><h2>Your request is in</h2><p>We write back to <b></b>, usually within a working day.</p></div>' if TRIAL_POST else
               f'<div class="sd-done" hidden tabindex="-1"><h2>One step left</h2><p>An email to {MAIL} with your answers has opened in your mail client. Send it, and we write back to <b></b>, usually within a working day.</p>'
               f'<p>If no email opened, write to <a href="mailto:{MAIL}">{MAIL}</a>.</p></div>'))
    body = SADI_DEFS + f"""<div class="sd"><section class="sd-try"><div class="wrap sd-try-in">
  <div class="sd-try-t">
    <h1>Start your free trial</h1>
    <p class="sd-say">Tell us what you run. We set up your VitalOps account and write back, usually within a working day.</p>
    <ul class="sd-keeps">
      <li>The trial has every capability, up to a usage limit.</li>
      <li>Sadi's agent runs on your own Anthropic API key. Anthropic bills you for what it uses.</li>
      <li>You keep working in the coding agent you already use.</li>
    </ul>
  </div>
  <div class="sd-form-w">{sadi_flame(big=True)}{form}</div>
  <div class="sd-call">
    <div class="sd-call-t"><b>Or talk to us first</b>
    <p>30 minutes. Tell us your setup and target, and we'll say if it's doable.</p></div>
    <div class="sd-call-w"><img src="{{R}}assets/abhijith-face.webp" width="68" height="68" alt="" decoding="async">
    <span class="sd-call-n"><b>Abhijith Neil Abraham</b>CEO, VitalOps Inc</span>
    <a class="sd-btn s" href="{BOOK}" target="_blank" rel="noopener">{ic("calendar")}Book a call</a></div>
  </div>
</div></section></div>
<script>(function(){{
  var f=document.getElementById('trial');if(!f||!window.fetch)return;
  var msg=f.querySelector('.sd-form-msg'),btn=f.querySelector('button'),done=document.querySelector('.sd-done');
  function ok(email){{done.querySelector('b').textContent=email;f.hidden=true;done.hidden=false;done.focus();}}
  f.addEventListener('submit',function(e){{
    e.preventDefault();
    var d={{}};new FormData(f).forEach(function(v,k){{d[k]=String(v).trim();}});
    if(d.website){{ok(d.email);return;}}
    delete d.website;d.page='sadi/trial';
    d.agent=d.agent_other||d.agent||'';delete d.agent_other;
    if(f.action.indexOf('mailto:')===0){{
      var b='Name: '+d.name+'\nCompany: '+d.company+'\nWork email: '+d.email+'\nWhat we run: '+d.setup+'\nOur coding agent: '+d.agent+'\n';
      location.href=f.action+'?subject='+encodeURIComponent('Sadi trial: '+d.company)+'&body='+encodeURIComponent(b);
      ok(d.email);return;
    }}
    btn.disabled=true;msg.className='sd-form-msg';msg.textContent='Sending';
    fetch(f.action,{{method:'POST',headers:{{'Content-Type':'application/json','Accept':'application/json'}},body:JSON.stringify(d)}})
      .then(function(r){{if(!r.ok)throw 0;ok(d.email);}})
      .catch(function(){{btn.disabled=false;msg.className='sd-form-msg err';msg.innerHTML='That did not go through. Write to <a href="mailto:{MAIL}">{MAIL}</a> and we will set you up.';}});
  }});
}})();</script>"""
    page("sadi/trial/", "Start a free trial of Sadi | VitalOps",
         "Start a free trial of Sadi, the inference expert your coding agent talks to. Tell us what you run and we set your VitalOps account up.",
         "trial", body + SADI_TRIAL_JS + SADI_EYES_JS, ctaband=False, bare=True, og="og-sadi.png")

# Sadi's server and the page's sign-in (DECISIONS.md in the hub, 2026-12-13: one deployment, prod; Cognito). None of
# these is a secret: the app client is a public one, made for a page, with no secret of its own.
SADI_API = "https://lark.13.203.120.82.sslip.io"
SADI_COGNITO = {"region": "ap-south-1", "client": "jel9g446bvttnb65q700gmau3"}
SADI_CFG_JS = ("<script>window.VO_SADI=" + json.dumps({"api": SADI_API, **SADI_COGNITO}) + ";</script>")
# Cognito's own API, from the browser: no library. Shared by the sign-in page and the app.
SADI_COG_JS = """function cog(op,b){var C=window.VO_SADI;return fetch('https://cognito-idp.'+C.region+'.amazonaws.com/',{method:'POST',
  headers:{'Content-Type':'application/x-amz-json-1.1','X-Amz-Target':'AWSCognitoIdentityProviderService.'+op},body:JSON.stringify(b)})
  .then(function(r){return r.json().catch(function(){return {};}).then(function(j){if(!r.ok){var e=new Error(j.message||'');e.code=(j.__type||'').split('#').pop();throw e;}return j;});});}
"""

def sadi_signin_page():
    """Where "Sign in" leads: the page's real sign-in, through Amazon Cognito (the hub's DECISIONS.md, 2026-12-13).
    Email and password go to Cognito alone, never to us. A first sign-in with the temporary password from the
    invitation asks for a password of one's own. Only Cognito's refresh token is kept, in this tab's session
    storage; the app page trades it for a short-lived ID token, held in memory."""
    reset = f"mailto:{MAIL}?subject=" + quote("Sadi: reset my password")
    form = ('<form class="sd-form" id="signin">'
            '<h1>Sign in to Sadi</h1>'
            '<label class="sd-f" for="s-email"><span>Email</span><input type="email" id="s-email" autocomplete="username" required></label>'
            f'<div class="sd-f" id="s-pass-f"><span><label for="s-pass">Password</label><a class="sd-forgot" href="{reset}">Forgot password?</a></span>'
            '<input type="password" id="s-pass" autocomplete="current-password" required></div>'
            '<div class="sd-f" id="s-new-f" hidden><span><label for="s-new">Choose your password</label></span>'
            '<input type="password" id="s-new" autocomplete="new-password" minlength="12">'
            '<span class="sd-form-note">At least 12 characters. This replaces the password in your invitation.</span></div>'
            '<button class="sd-btn p" type="submit">Sign in</button>'
            '<p class="sd-form-msg" id="s-msg" role="status" aria-live="polite"></p>'
            '<p class="sd-form-note">No account? <a href="{R}sadi/trial/">Start a free trial</a></p></form>')
    body = SADI_DEFS + f"""<div class="sd"><section class="sd-try"><div class="wrap sd-sign">
  <div class="sd-form-w">{sadi_flame(big=True)}{form}</div>
</div></section></div>
<script>(function(){{
  {SADI_COG_JS}
  var f=document.getElementById('signin');if(!f)return;
  var C=window.VO_SADI,msg=document.getElementById('s-msg'),btn=f.querySelector('button'),challenge=null;
  function say(t){{msg.className='sd-form-msg'+(t?' err':'');msg.textContent=t||'';}}
  function done(r){{try{{sessionStorage.setItem('vo-rt',r.AuthenticationResult.RefreshToken);}}catch(x){{}}location.href='{{R}}app/';}}
  var WORDS={{NotAuthorizedException:'That email and password do not match.',
    PasswordResetRequiredException:'Your password has to be reset. Use "Forgot password?" above.',
    InvalidPasswordException:'Choose a password of at least 12 characters.',
    TooManyRequestsException:'Too many tries. Wait a minute and try again.',
    LimitExceededException:'Too many tries. Wait a minute and try again.'}};
  f.addEventListener('submit',function(e){{
    e.preventDefault();say('');btn.disabled=true;
    var m=document.getElementById('s-email').value.trim().toLowerCase(),p;
    if(challenge){{p=document.getElementById('s-new').value;
      p=cog('RespondToAuthChallenge',{{ChallengeName:'NEW_PASSWORD_REQUIRED',ClientId:C.client,Session:challenge,
        ChallengeResponses:{{USERNAME:m,NEW_PASSWORD:p}}}});}}
    else p=cog('InitiateAuth',{{AuthFlow:'USER_PASSWORD_AUTH',ClientId:C.client,
        AuthParameters:{{USERNAME:m,PASSWORD:document.getElementById('s-pass').value}}}});
    p.then(function(r){{
      if(r.AuthenticationResult)return done(r);
      if(r.ChallengeName==='NEW_PASSWORD_REQUIRED'){{challenge=r.Session;btn.disabled=false;
        document.getElementById('s-pass-f').hidden=true;var n=document.getElementById('s-new-f');n.hidden=false;
        n.querySelector('input').required=true;n.querySelector('input').focus();btn.textContent='Set password and sign in';return;}}
      throw new Error('');
    }}).catch(function(x){{btn.disabled=false;say(WORDS[x.code]||'Signing in did not work. Try again, or write to {MAIL}.');}});
  }});
}})();</script>"""
    page("sadi/signin/", "Sign in to Sadi | VitalOps",
         "Sign in to Sadi.",
         "signin", SADI_CFG_JS + body + SADI_EYES_JS, ctaband=False, bare=True, og="og-sadi.png")

# ───────────────────────── the app: what a customer sees after signing in ─────────────────────────
# Hooked up to Sadi's server (the hub's DECISIONS.md, 2026-12-13: one deployment, prod; sign-in through Cognito).
# The screens hold what the server's calls give a customer's page (sadi/plan.md in the hub, "The wire"): the
# sessions with when each began and was last used, a session's log, the token, the keys and their use, and the
# two deletions.
APP_JS = SADI_CFG_JS + """<script>(function(){
""" + SADI_COG_JS + """
/* The sign-in (phase 13): Cognito's refresh token, from the sign-in page, in this tab's session storage; the ID
   token it buys, in memory only, sent to Sadi's server on each call. A call the server refuses sends the person back
   to sign in. */
var C=window.VO_SADI,rt=null,idt=null,idUntil=0,who=null;try{rt=sessionStorage.getItem('vo-rt');}catch(e){}
if(!rt){location.replace('../sadi/signin/');return;}
function claims(t){var b=t.split('.')[1].replace(/-/g,'+').replace(/_/g,'/');return JSON.parse(decodeURIComponent(escape(atob(b))));}
function idToken(){if(idt&&Date.now()<idUntil)return Promise.resolve(idt);
  return cog('InitiateAuth',{AuthFlow:'REFRESH_TOKEN_AUTH',ClientId:C.client,AuthParameters:{REFRESH_TOKEN:rt}}).then(function(r){
    idt=r.AuthenticationResult.IdToken;idUntil=Date.now()+(r.AuthenticationResult.ExpiresIn-120)*1000;return idt;},
    function(e){gone_();throw e;});}
function gone_(){try{sessionStorage.removeItem('vo-rt');}catch(e){}location.replace('../sadi/signin/');}
function api(m,path,body){return idToken().then(function(t){var h={'Authorization':'Bearer '+t};if(body!==undefined)h['Content-Type']='application/json';
  return fetch(C.api+path,{method:m,headers:h,body:body===undefined?undefined:JSON.stringify(body)});}).then(function(r){
  return r.json().catch(function(){return {};}).then(function(j){
    if(r.status===401){gone_();throw new Error('signed out');}
    if(!r.ok){var e=new Error(typeof j.error==='string'&&j.error.indexOf(' ')>0?j.error:'');e.status=r.status;e.code=j.error;throw e;}return j;});});}
function oops(e){note(e&&e.message?e.message:'That did not go through. Try again in a moment.');}
function note(t){var n=document.getElementById('ap-note');if(!n)return;n.textContent=t;n.hidden=!t;clearTimeout(note.t);note.t=setTimeout(function(){n.hidden=true;},8000);}
function $(s,r){return (r||document).querySelector(s);}
function $$(s,r){return [].slice.call((r||document).querySelectorAll(s));}
function el(t,c,x){var n=document.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;return n;}
var ap=$('#ap'),small=function(){return window.innerWidth<=760;};
function me(){$('#ap-mail').textContent=who;$('#ap-mail2').textContent=who;$('#ap-av').textContent=who.charAt(0);$('#ap-name').textContent=who.split('@')[0];
  if(small())ap.classList.add('shut');ap.hidden=false;}
function out(){var t=rt;cog('RevokeToken',{Token:t,ClientId:C.client}).catch(function(){}).then(gone_);}
$('#ap-out').addEventListener('click',out);$('#ap-out2').addEventListener('click',out);
var openM=null;
function closeMenu(back){var m=openM;if(!m)return;openM=null;m.menu.hidden=true;m.btn.setAttribute('aria-expanded','false');if(back)m.btn.focus();}
function mitems(menu){return $$('[role=menuitem]',menu).filter(function(x){return !x.disabled;});}
function showMenu(btn,menu,at){closeMenu();openM={btn:btn,menu:menu};menu.hidden=false;btn.setAttribute('aria-expanded','true');
  if(at){var it=mitems(menu);if(it.length)it[at<0?it.length-1:0].focus();}}
function bindMenu(btn,menu){
  btn.addEventListener('click',function(e){if(openM&&openM.menu===menu)closeMenu();else showMenu(btn,menu,e.detail===0?1:0);});
  btn.addEventListener('keydown',function(e){if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();showMenu(btn,menu,e.key==='ArrowUp'?-1:1);}});
  menu.addEventListener('keydown',function(e){var it=mitems(menu),i=it.indexOf(document.activeElement),k=e.key;
    if(k==='Escape'){e.stopPropagation();closeMenu(true);}else if(k==='Tab'){closeMenu();}
    else if(k==='ArrowDown'||k==='ArrowUp'||k==='Home'||k==='End'){e.preventDefault();
      it[k==='Home'?0:k==='End'?it.length-1:(i+(k==='ArrowDown'?1:-1)+it.length)%it.length].focus();}});
  menu.addEventListener('click',function(e){if(e.target.closest('[role=menuitem]'))closeMenu();});}
bindMenu($('#ap-me'),$('#ap-menu'));
function shut(){closeMenu();ap.classList.add('shut');relayout();}
$('#ap-fold').addEventListener('click',shut);
$('#ap-open').addEventListener('click',function(e){e.stopPropagation();ap.classList.remove('shut');relayout();});
document.addEventListener('click',function(e){if(openM&&!e.target.closest('.ap-pop'))closeMenu();
  if(small()&&!ap.classList.contains('shut')&&!e.target.closest('#ap-side'))shut();});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&openM)closeMenu(true);});
var now=Date.now(),M=6e4,H=36e5,D=864e5;
/* The sessions, from GET /v1/sessions; each one's log, from GET /v1/sessions/<id>/log, gives its title (the first
   message) and whether Sadi is working on it. Times come in seconds. */
var sessions=[],LOGS=40;
function logOf(s){return api('GET','/v1/sessions/'+s.id+'/log').then(function(r){
  s.log=r.log.map(function(e){return {t:e.time*1000,who:e.who==='you'?'you':'Sadi',files:e.files||[],text:e.text||'',working:!!e.working};});
  s.busy=s.log.some(function(e){return e.working;});s.log=s.log.filter(function(e){return !e.working;});return s;});}
function loadSessions(){now=Date.now();return api('GET','/v1/sessions').then(function(r){
  var list=r.sessions.map(function(x){return {id:x.id,created:x.created*1000,last:(x.last_used||x.created)*1000,busy:false,log:[]};});
  list.sort(function(a,b){return b.last-a.last;});
  return Promise.all(list.slice(0,LOGS).map(function(s){return logOf(s).catch(function(){return s;});})).then(function(){sessions=list;});});}
var cur=null;
function p2(n){return (n<10?'0':'')+n;}
function stamp(t){var d=new Date(t);return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())+' '+p2(d.getHours())+':'+p2(d.getMinutes());}
function ago(t){var m=Math.round((Date.now()-t)/M);if(m<1)return 'just now';if(m<60)return m+' min ago';var h=Math.round(m/60);if(h<24)return h+(h===1?' hour ago':' hours ago');var d=Math.round(h/24);return d+(d===1?' day ago':' days ago');}
function title(s){return s.log.length?s.log[0].text:'No messages yet';}
function face(){return $('#ap-face').content.firstElementChild.cloneNode(true);}
function files(e){if(!e.files.length)return null;var f=el('div','ap-files');
  e.files.forEach(function(n){var c=el('span');c.innerHTML='<svg class="ic"><use href="#i-file-text"/></svg>';c.appendChild(document.createTextNode(n));f.appendChild(c);});return f;}
var dlg=$('#ap-dlg'),asked=null;
function ask(h,t,yes,then,calm){$('h2',dlg).textContent=h;$('p',dlg).textContent=t;$('#ap-yes').textContent=yes;$('#ap-yes').className='ap-b '+(calm?'solid':'red');
  if(!dlg.showModal){if(window.confirm(h+' '+t))then();return;}
  asked=then;dlg.showModal();}
$('#ap-yes').addEventListener('click',function(){var f=asked;asked=null;dlg.close();if(f)f();});
$('#ap-no').addEventListener('click',function(){asked=null;dlg.close();});
function side(){var r=$('#ap-rec');r.textContent='';
  sessions.forEach(function(s){var a=el('a');a.href='#'+s.id;a.appendChild(el('span','',title(s)));if(s.busy){var i=el('i');i.title='Sadi is working';a.appendChild(i);}
    if(cur===s)a.setAttribute('aria-current','page');r.appendChild(a);});
  $('#ap-cap').hidden=!sessions.length;}
function list(){var box=$('#ap-list');box.textContent='';
  if(!sessions.length){var n=el('p','ap-none');n.innerHTML='No sessions yet. Your agent starts one the first time it asks Sadi something. <a href="#setup">Set up the client</a>';box.appendChild(n);return;}
  sessions.forEach(function(s){var a=el('a','ap-item');a.href='#'+s.id;a.appendChild(el('b','',title(s)));
    var m=el('span','','Last used '+ago(s.last));m.title=stamp(s.last);if(s.busy){m.appendChild(document.createTextNode(' \\u00b7 '));m.appendChild(el('em','','Sadi is working'));}
    a.appendChild(m);box.appendChild(a);});}
function detail(s){$('#ap-st').textContent=title(s);$('#ap-sid').textContent=s.id;
  $('#ap-smeta').textContent='Begun '+ago(s.created)+', last used '+ago(s.last);
  var log=$('#ap-log');log.textContent='';
  s.log.forEach(function(e){var li,f=files(e),tm=el('time','',stamp(e.t));
    if(e.who==='you'){li=el('li','ap-m you');var b=el('div','ap-bub');b.appendChild(el('p','',e.text));if(f)b.appendChild(f);li.appendChild(b);tm.textContent='Your agent, '+stamp(e.t);li.appendChild(tm);}
    else{li=el('li','ap-m sadi');var fc=el('span','ap-face');fc.appendChild(face());li.appendChild(fc);var w=el('div');w.appendChild(el('p','',e.text));if(f)w.appendChild(f);li.appendChild(w);li.appendChild(tm);}
    log.appendChild(li);});
  if(s.busy){var li=el('li','ap-m sadi'),fc=el('span','ap-face'),d=el('p','ap-dots');fc.appendChild(face());d.setAttribute('aria-label','Sadi is working on this message');
    d.appendChild(el('i'));d.appendChild(el('i'));d.appendChild(el('i'));li.appendChild(fc);li.appendChild(d);log.appendChild(li);}
  var del=$('#ap-del');del.disabled=s.busy;del.title=s.busy?'Sadi is still working on the last message. Delete the session when its reply is in.':'Delete this session';}
function show(v){$$('.ap-v').forEach(function(x){x.hidden=x.id!=='v-'+v;});
  $$('.ap-nav a').forEach(function(b){if(b.getAttribute('data-v')===v)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
  window.scrollTo(0,0);if(small())shut();}
function route(){var h=location.hash.slice(1),v;cur=null;if(h!=='setup')hideTok();
  sessions.forEach(function(x){if(x.id===h)cur=x;});
  if(cur){detail(cur);show('session');logOf(cur).then(function(s){if(cur===s){detail(s);side();}},function(){});}
  else{v=h==='setup'||h==='settings'||h==='keys'?h:'sessions';list();show(v);if(v==='keys')keysView();if(v==='setup')tokMeta();}
  side();}
function go(h){if(location.hash!=='#'+h)location.hash=h;else route();}
$('#ap-del').addEventListener('click',function(){var s=cur;if(!s||s.busy)return;
  ask('Delete this session?','Its files, jobs and results go with it. It is gone from Sadi at once, and from older copies and backups within 30 days.','Delete',
    function(){api('DELETE','/v1/sessions/'+s.id).then(function(){sessions=sessions.filter(function(x){return x!==s;});go('sessions');},oops);});});
$('#ap-wipe').addEventListener('click',function(){
  ask('Delete everything?','Every session, with its files, jobs and results, your API keys, and the record of their use. It is gone from Sadi at once, and from older copies and backups within 30 days. Your account stays.','Delete everything',
    function(){api('DELETE','/v1/data').then(function(){sessions=[];keys=[];gone=[];use={};route();},oops);});});
/* The client's token, made here by POST /v1/token. One lives at a time: making one ends the last (the founder,
   2026-12-13). It is shown once, until the person leaves this view; the page keeps no copy. */
var canMint=true,tok={};
function loadTok(){return api('GET','/v1/token').then(function(r){canMint=r.may_make;tok.at=r.made?new Date(r.made*1000):null;
  tok.usedAt=r.used?new Date(r.used*1000):null;});}
function tokMeta(){var m=$('#ap-tmeta'),b=$('#ap-tnew'),a;
  m.textContent='';b.hidden=!canMint;
  if(!canMint){m.appendChild(document.createTextNode('Making tokens is turned off for this account. '));
    a=el('a','','Write to us');a.href='mailto:hello@vitalops.ai';m.appendChild(a);m.appendChild(document.createTextNode('.'));return;}
  b.textContent=tok.at?'Generate new token':'Generate token';
  if(!tok.at)m.textContent='No token yet.';
  else if(!$('#ap-tshow').hidden)m.textContent='Made just now.'+(tok.old?' The old one no longer works.':'');
  else m.textContent='Your token was made on '+dl(tok.at)+'. '+(tok.usedAt?'Last used '+ago(tok.usedAt.getTime())+'.':'Not used yet.');}
function makeTok(){api('POST','/v1/token',{}).then(function(r){tok.old=!!tok.at;tok.at=new Date(r.made*1000);tok.usedAt=null;
  $('#ap-tval').textContent=r.token;$('#ap-tshow').hidden=false;tokMeta();$('#ap-tshow .ap-copy').focus();},oops);}
function hideTok(){$('#ap-tval').textContent='';$('#ap-tshow').hidden=true;}
$('#ap-tnew').addEventListener('click',function(){if(!canMint)return;
  if(tok.at)ask('Generate a new token?','Your current token stops working at once. Sign in again with the new one wherever you use Sadi.','Generate',makeTok,true);
  else makeTok();});
$$('.ap-copy').forEach(function(b){b.addEventListener('click',function(){var t=b.parentNode.querySelector('code').textContent;
  function ok(){b.classList.add('ok');setTimeout(function(){b.classList.remove('ok');},1300);}
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,function(){});});});
""" + open(os.path.join(HERE, "app_keys.js")).read() + """window.addEventListener('hashchange',route);
idToken().then(function(t){who=claims(t).email;me();
  return Promise.all([loadSessions(),loadTok(),loadKeys()]);}).then(route,function(e){if(who){route();oops(e);}});
})();</script>"""

def app_page():
    """The app, mocked. Its look follows the founder's word (2026-12-13): "too boxy. we want it to be very minimal
    yet modern. like the claude app". So: no cards and no borders, a quiet side bar with the recent sessions, a
    centred column, lists as plain rows, a session as a conversation, and confirmations in a dialog. The account's
    row at the foot of the side bar opens a menu (the founder, the same day: "instead of the sign out button right
    there, lets have a proper user menu"); Settings is reached from it."""
    def step(text, command):
        return (f'<li><p>{text}</p><div class="ap-code"><code>{command}</code>'
                f'<button type="button" class="ap-ib ap-copy" aria-label="Copy the command">{ic("copy")}{ic("check")}</button></div></li>')
    body = SADI_DEFS + f"""<div class="ap" id="ap" hidden>
<aside class="ap-side" id="ap-side">
  <div class="ap-top"><a class="ap-brand" href="#sessions">{sadi_flame()}<b>Sadi</b></a>
    <button type="button" class="ap-ib" id="ap-fold" aria-label="Close the side bar">{ic("panel-left")}</button></div>
  <nav class="ap-nav" aria-label="Sadi">
    <a href="#sessions" data-v="sessions">{ic("message-square")}Sessions</a>
    <a href="#keys" data-v="keys">{ic("key")}API keys</a>
    <a href="#setup" data-v="setup">{ic("terminal")}Set up</a>
  </nav>
  <p class="ap-cap" id="ap-cap">Recents</p>
  <div class="ap-rec" id="ap-rec"></div>
  <div class="ap-who ap-pop" id="ap-who">
    <div class="ap-menu" id="ap-menu" role="menu" aria-label="Account" hidden>
      <p id="ap-mail"></p>
      <a role="menuitem" href="#settings">{ic("settings")}Settings</a>
      <a role="menuitem" href="mailto:{MAIL}">{ic("mail")}Contact us</a>
      <hr>
      <button type="button" role="menuitem" id="ap-out">{ic("log-out")}Sign out</button>
    </div>
    <button type="button" class="ap-me" id="ap-me" aria-haspopup="menu" aria-expanded="false" aria-controls="ap-menu"><i id="ap-av" aria-hidden="true"></i><span id="ap-name"></span>{ic("chevrons-up-down")}</button>
  </div>
</aside>
<div class="ap-main">
  <button type="button" class="ap-ib ap-open" id="ap-open" aria-label="Open the side bar">{ic("panel-left")}</button>
  <div class="ap-col">
  <section class="ap-v" id="v-sessions">
    <header class="ap-hi">{sadi_flame(big=True, deco=True)}<h1>Sessions</h1></header>
    <div class="ap-list" id="ap-list"></div>
  </section>
  <section class="ap-v" id="v-session" hidden>
    <header class="ap-sh"><div><h1 id="ap-st"></h1><p class="ap-meta"><span id="ap-smeta"></span><code id="ap-sid"></code></p></div>
      <button type="button" class="ap-ib" id="ap-del" aria-label="Delete this session">{ic("trash-2")}</button></header>
    <ol class="ap-log" id="ap-log"></ol>
  </section>
  <section class="ap-v" id="v-keys" hidden>
    <header class="ap-hd"><h1>API keys</h1><button type="button" class="ap-b solid" id="ap-kadd">{ic("plus")}Add key</button></header>
    <p class="ap-lede" id="ap-klede">Sadi uses the first active key. When a call with it fails, it tries the next one down.</p>
    <p class="ap-kwarn" id="ap-kwarn" hidden>{ic("triangle-alert")}No key is active. Sadi cannot work on a message until one is.</p>
    <p class="ap-none" id="ap-knone" hidden>No keys yet. Sadi works on your messages with your own key, and the provider bills you for what it uses.</p>
    <ol class="ap-keys" id="ap-keys"></ol>
    <div class="ap-use" id="ap-use">
      <h2>Usage</h2>
      <div class="ap-ubar">
        <select id="ap-urange" aria-label="Period"><option value="7">Last 7 days</option><option value="30" selected>Last 30 days</option><option value="90">Last 90 days</option><option value="month">This month</option><option value="last">Last month</option><option value="custom">Custom</option></select>
        <span class="ap-udates" id="ap-udates" hidden><input type="date" id="ap-ufrom" aria-label="From"><input type="date" id="ap-uto" aria-label="To"></span>
        <select id="ap-usplit" aria-label="Split"><option value="key" selected>By key</option><option value="prov">By provider</option><option value="type">By kind</option><option value="none">Total</option></select>
        <select id="ap-ustep" aria-label="Interval"><option value="auto" selected>Auto</option><option value="day">Daily</option><option value="week">Weekly</option><option value="month">Monthly</option></select>
        <span class="ap-uend"><button type="button" class="ap-ib" id="ap-uchart" aria-label="Chart" title="Chart" aria-pressed="true">{ic("bar-chart-3")}</button><button type="button" class="ap-ib" id="ap-utable" aria-label="Table" title="Table" aria-pressed="false">{ic("table")}</button><button type="button" class="ap-ib" id="ap-ucsv" aria-label="Download as CSV" title="Download as CSV">{ic("download")}</button></span>
      </div>
      <div class="ap-tiles" id="ap-tiles" role="group" aria-label="What the chart shows">
        <button type="button" data-m="cost"><span>Cost</span><b></b><small></small></button>
        <button type="button" data-m="tokens"><span>Tokens</span><b></b><small></small></button>
        <button type="button" data-m="calls"><span>Calls</span><b></b><small></small></button>
        <button type="button" data-m="errors"><span>Errors</span><b></b><small></small></button>
        <button type="button" data-m="refusals"><span>Refusals</span><b></b><small></small></button>
      </div>
      <p class="ap-ucap" id="ap-ucap"></p>
      <div class="ap-plot" id="ap-plot"></div>
      <div class="ap-leg" id="ap-leg"></div>
      <div class="ap-tw"><table class="ap-t" id="ap-ubreak"></table></div>
      <p class="ap-note">Cost is our estimate at the provider's list prices. The provider's invoice is the bill.</p>
    </div>
  </section>
  <section class="ap-v" id="v-setup" hidden>
    <h1>Set up</h1>
    <p class="ap-lede">On the laptop where your coding agent runs. The client needs Python 3.9 or later and nothing else.</p>
    <ol class="ap-steps">
      {step("Install the client.", "pip install vitalops")}
      <li><p>Make a token, then sign in with it.</p>
        <div class="ap-tok"><span id="ap-tmeta"></span><button type="button" class="ap-b" id="ap-tnew">Generate token</button></div>
        <div id="ap-tshow" hidden><div class="ap-code"><code id="ap-tval"></code><button type="button" class="ap-ib ap-copy" aria-label="Copy the token">{ic("copy")}{ic("check")}</button></div>
          <small class="ap-tnote">Copy it now. It is not shown again.</small></div>
        <div class="ap-code"><code>vitalops sadi login</code><button type="button" class="ap-ib ap-copy" aria-label="Copy the command">{ic("copy")}{ic("check")}</button></div></li>
      {step("Tell your agent about Sadi. This writes a skill file for Claude Code; add <code>--agent codex</code> for Codex.", "vitalops sadi install")}
    </ol>
  </section>
  <section class="ap-v" id="v-settings" hidden>
    <h1>Settings</h1>
    <div class="ap-set"><h2>Your data</h2>
      <div class="ap-rowx"><div><b>Delete everything</b><p>Every session, with its files, jobs and results, your API keys, and the record of their use. One session is deleted on its own page.</p></div>
        <div class="ap-btns"><button type="button" class="ap-b redt" id="ap-wipe">Delete</button></div></div></div>
    <div class="ap-set"><h2>Account</h2>
      <div class="ap-rowx"><div><b id="ap-mail2"></b><p>VitalOps account</p></div>
        <div class="ap-btns"><button type="button" class="ap-b" id="ap-out2">Sign out</button></div></div></div>
  </section>
  </div>
</div>
<p class="ap-toast" id="ap-note" role="status" hidden></p>
<dialog class="ap-dlg" id="ap-dlg"><h2></h2><p></p>
  <div><button type="button" class="ap-b" id="ap-no">Cancel</button><button type="button" class="ap-b red" id="ap-yes">Delete</button></div></dialog>
<dialog class="ap-dlg" id="ap-kdlg"><form id="ap-kform" autocomplete="off"><h2></h2>
  <label class="ap-fl" id="ap-kprov-l">Provider<select id="ap-kprov"><option value="anthropic">Anthropic</option></select></label>
  <label class="ap-fl">Name<input type="text" id="ap-kname" maxlength="40" placeholder="Production" required></label>
  <label class="ap-fl" id="ap-kkey-l">API key<input type="password" id="ap-kkey" autocomplete="off"></label>
  <p id="ap-knote">Sadi tries the key with one call that spends no tokens, and adds it only if the provider accepts it.</p>
  <div><button type="submit" class="ap-b solid" id="ap-kok">Add key</button></div>
  <button type="button" class="ap-ib ap-x" id="ap-kclose" aria-label="Close">{ic("x")}</button></form></dialog>
<template id="ap-krow"><li class="ap-k">
  <button type="button" class="ap-grip" tabindex="-1" aria-hidden="true" title="Drag to change the order">{ic("grip-vertical")}</button>
  <span class="ap-rank"></span>
  <div class="ap-kn"><b></b><p><span class="ap-kp"></span><span class="ap-kh">{ic("triangle-alert")}{ic("circle-x")}<span></span></span></p></div>
  <span class="ap-kst"></span>
  <label class="ap-sw"><input type="checkbox" role="switch"><i></i></label>
  <div class="ap-pop"><button type="button" class="ap-ib" aria-haspopup="menu" aria-expanded="false">{ic("ellipsis")}</button>
    <div class="ap-menu" role="menu" hidden>
      <button type="button" role="menuitem" data-a="rename">{ic("pencil")}Rename</button>
      <button type="button" role="menuitem" data-a="up">{ic("arrow-up")}Move up</button>
      <button type="button" role="menuitem" data-a="down">{ic("arrow-down")}Move down</button>
      <hr>
      <button type="button" role="menuitem" data-a="remove">{ic("trash-2")}Remove</button>
    </div></div>
</li></template>
<template id="ap-face">{sadi_flame()}</template>
</div>
<noscript><p style="padding:24px">The app needs JavaScript.</p></noscript>"""
    page("app/", "Sadi | VitalOps", "Your VitalOps account.", "app", body + APP_JS + SADI_EYES_JS, ctaband=False, bare=True, og="og-sadi.png", noindex=True)


def build(g):
    global SCREEN_PLAN_CACHE
    G.update(g)
    write_assets()
    SCREEN_PLAN_CACHE = screen_plan().replace('id="fig-plan"', 'id="fig-plan-s"')
    # The site is the home page, Sadi's page and the Studio's page (kept, and no longer linked from the home page: 2026-12-13). The product, solution, platform, services, security, company, demo and credits pages
    # were withdrawn on 2026-12-06 (credits is kept, bare: the photographs need attribution); their functions are kept above, unbuilt, until the founder says to delete them.
    vision_page(); sadi_page(); carnot_page(); sadi_trial_page(); sadi_signin_page(); app_page(); inference_page(); credits_page()
    write_all()
    urls = [p for p, _ in PAGES if p != "app/"]   # the app is a mock behind the sign-in: not for search engines
    sm = "".join(f"<url><loc>https://vitalops.ai/{u}</loc></url>" for u in urls)
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
