"""Build the Momentum OS post for linzhigettingit.com/projects (replaces the embedded Google Slides deck).

Source: the "Momentum OS" Google Slides deck (published version + the PPTX export on the Desktop,
"Copy of Momentum OS.pptx", 2026-03-13 copy). Original images are unpacked to ../momentum-src/ and
web copies are in ../momentum/.

The post is three code blocks with the two existing Squarespace video blocks between them
(the videos are HLS with signed, expiring links, so they cannot live inside a code block):
  code A  ->  video 1 (User Journey)  ->  code B  ->  video 2 (live exhibit, glasses mode)  ->  code C

Visual language follows the deck: black, white, and the deck's lime #deff9a, which only appears on dark.
Surfaces are mixed so the same look never runs on for long (Linzhi 2026-12-09).

Privacy: interviewees and the named exhibit participant are anonymised (age + occupation only).
Corrections to the deck: "Spacial" -> "Spatial"; microphone input is speech-to-text, not TTS.
Run: python tools/make_momentum_post.py [--img-base URL]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = "momentum/"                     # local preview; pass --img-base for the published copy
if "--img-base" in sys.argv:
    IMG = sys.argv[sys.argv.index("--img-base") + 1]

INK = "#151716"
MUTE = "#5e6360"
DARK = "#121413"
LIME = "#deff9a"
WHITE = "#fdfdfc"
TINT = "rgba(21,23,22,.06)"
TRACK = "#e6e8e6"
EDGE = "rgba(21,23,22,.12)"
FONT = "font-family:inherit;color:" + INK


def block(inner, pad="10px 0 18px"):
    return f'<div style="{FONT};padding:{pad};line-height:1.45">{inner}</div>'


def h3(text):
    return f"<h3>{text}</h3>"


def label(text, dark=False):
    c = "rgba(255,255,255,.62)" if dark else MUTE
    return f'<div style="font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:{c};margin-bottom:6px">{text}</div>'


def surf(tone):
    return {
        "white": f"background:{WHITE};border:1px solid {EDGE};border-radius:10px;padding:14px 16px",
        "tint": f"background:{TINT};border-radius:10px;padding:14px 16px",
        "plain": f"border-top:2px solid rgba(21,23,22,.3);padding:10px 2px 4px",
        "dark": f"background:{DARK};color:#fff;border-radius:10px;padding:14px 16px",
    }[tone]


def card(lab, title, body="", tone="plain", flex="1 1 200px", big=False):
    dark = tone == "dark"
    sub = "rgba(255,255,255,.78)" if dark else MUTE
    return (f'<div style="flex:{flex};{surf(tone)}">{label(lab, dark) if lab else ""}'
            f'<div style="font-size:{"30px" if big else "18px"};line-height:1.22">{title}</div>'
            + (f'<div style="font-size:13.5px;color:{sub};margin-top:6px">{body}</div>' if body else "") + "</div>")


def row(*items, gap=10):
    return f'<div style="display:flex;flex-wrap:wrap;gap:{gap}px;margin:8px 0">{"".join(items)}</div>'


def takeaway(text):
    return f'<div style="border-left:4px solid {INK};padding:4px 0 4px 16px;font-size:17px;line-height:1.4;margin:4px 0 8px">{text}</div>'


def note(text):
    return f'<p style="font-size:13px;color:{MUTE};margin:10px 0 0;line-height:1.5">{text}</p>'


def lime(text):
    return f'<span style="color:{LIME}">{text}</span>'


def fig(src, alt, cap="", ratio=None, fit="cover", pos="center", flex="1 1 300px", bg="#000"):
    box = f"aspect-ratio:{ratio};" if ratio else ""
    img = (f'<img src="{IMG}{src}" alt="{alt}" loading="lazy" style="width:100%;{"height:100%;" if ratio else ""}'
           f'object-fit:{fit};object-position:{pos};display:block">')
    return (f'<figure style="margin:0;flex:{flex}"><div style="{box}overflow:hidden;border-radius:10px;background:{bg}">{img}</div>'
            + (f'<figcaption style="font-size:12.5px;color:{MUTE};margin-top:6px;line-height:1.4">{cap}</figcaption>' if cap else "")
            + "</figure>")


def hbars(rows, vmax, tone="white", title="", fmt="{:.2f}"):
    """rows: (name, value, highlight)"""
    dark = tone == "dark"
    sub = "rgba(255,255,255,.65)" if dark else MUTE
    track = "rgba(255,255,255,.1)" if dark else TRACK
    out = [f'<div style="font-size:13.5px;color:{sub};margin-bottom:8px">{title}</div>'] if title else []
    for name, v, hi in rows:
        col = (LIME if hi else "rgba(255,255,255,.45)") if dark else (INK if hi else "#a7aca9")
        b = "font-weight:700;" if hi else ""
        out.append(f'<div style="display:grid;grid-template-columns:minmax(110px,210px) 1fr 40px;gap:10px;align-items:center;margin:7px 0">'
                   f'<span style="font-size:13.5px;{b}">{name}</span>'
                   f'<span style="display:block;background:{track};border-radius:5px;height:14px">'
                   f'<span style="display:block;width:{v / vmax * 100:.1f}%;height:14px;border-radius:5px;background:{col}"></span></span>'
                   f'<span style="font-size:13.5px;text-align:right;{b}">{fmt.format(v)}</span></div>')
    return f'<div style="{surf(tone)};flex:2 1 320px">{"".join(out)}</div>'


def icon(src, alt="", size=56):
    """A glowing icon cut from the deck, on its own black tile."""
    return (f'<img src="{IMG}{src}" alt="{alt}" loading="lazy" style="width:{size}px;height:{size}px;object-fit:cover;'
            f'border-radius:10px;background:#000;display:block;flex:0 0 auto">')


TITLE = "Momentum OS: Smart glasses that help ADHD adults start tasks, by combining object detection with spatial anchors"
EXCERPT = ("A smart-glasses system for adults with ADHD who know what to do but can't start. It spots the task object in front of you, "
           "breaks the task into micro-steps and pins small coin rewards in the room, so the first step is right in view.")

A, B_, C = [], [], []

# ======================= code A: poster + what it is =======================
# cover: built from the title slide's own assets (particle field, the drawing), in its layout and type.
# Linzhi 2026-12-09: use the slides' assets, not a made-up poster and not the slide screenshot; never her photos.
POSTER = (
    '<link href="https://fonts.googleapis.com/css2?family=Urbanist:wght@300;400;500&display=swap" rel="stylesheet">'
    f'<div role="img" aria-label="Momentum OS. Gamifying task initiation via spatial computing, designed for smart glasses. A frictionless executive function support for ADHDers." '
    f'style="position:relative;border-radius:12px;overflow:hidden;background:#000 url({IMG}cover-particles.webp) right center/cover no-repeat;'
    'color:#fff;font-family:Urbanist,system-ui,sans-serif;padding:clamp(22px,4vw,40px)">'
    '<div style="font-size:clamp(40px,8vw,68px);font-weight:400;line-height:1;letter-spacing:-.01em">Momentum OS</div>'
    '<div style="font-size:clamp(15px,2.2vw,19px);font-weight:500;line-height:1.3;margin-top:14px">Gamifying task initiation via spatial computing<br>Designed for smart glasses</div>'
    '<div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:18px 28px;margin-top:clamp(28px,6vw,64px)">'
    '<div style="flex:0 0 auto;font-size:14px;font-weight:500;line-height:1.9">Fall / Nov 2025<br>'
    '<span style="display:inline-block;background:rgba(255,255,255,.16);border-radius:6px;padding:2px 14px;font-weight:400">Linzhi Wang</span></div>'
    f'<img src="{IMG}cover-art.webp" alt="" style="flex:0 0 auto;width:clamp(120px,22vw,170px);display:block">'
    f'<div style="flex:1 1 200px;font-size:clamp(17px,2.6vw,22px);font-weight:300;line-height:1.3">&amp;<br>A frictionless executive function support for <span style="color:{LIME}">ADHDers</span></div>'
    '</div></div>')
A.append(block(POSTER, "0"))
A.append(h3("Momentum OS turns the objects around you into the first step"))
A.append(block(
    takeaway("For many adults with ADHD the hard part is not knowing what to do. It is starting.")
    + f'<p style="margin:6px 0 10px">Momentum OS is a two-part system. On the phone you say or type what you want to start. On the glasses, the camera recognises the objects for that task, a book, a laptop, a cup, and turns each into a short run of micro-steps with a coin reward pinned in the room. The phone plans; the glasses keep you moving.</p>'
    + row(fig("phone-app.webp", "Phone mode: one field, What do you want to start?", "Phone mode: one question, “What do you want to start?”", ratio="3/4", fit="contain", bg=WHITE, flex="1 1 160px"),
          card("Project", "Spatial computing for executive function", "Fall 2025, NYU IDM. Research, interaction design and a working prototype: object detection, hand tracking, an LLM planner and voice.", tone="dark", flex="1 1 180px"))
    + note("Video: the user journey, from typing a task on the phone to the first step in glasses mode.")))

# ======================= code B: problem -> privacy -> testing setup =======================
B_.append(h3("Where it breaks: the pain of starting"))
barriers = [("1", "No clear first step", "The task tangles into too many micro-steps, and the mind stalls before choosing one."),
            ("2", "Cognitive overload", "Too much to hold at once, so nothing gets picked up."),
            ("3", "Emotional resistance", "The brain avoids the task to escape the bad feeling it brings. Starting feels far harder than it is."),
            ("4", "Weak reward signal", "The ADHD brain responds more to stimulation than to obligation.")]
journey = [("The Spark", "Wakes up motivated, opens a to-do list: “10:00 AM, write essay”.", 74, "#8fd16a"),
           ("The Wall", "Sits and stares. The task is too big and is only text.", 46, "#e7c75a"),
           ("The Drift", "Cleans, checks the phone. The list can’t see the distraction.", 24, "#e79a4f"),
           ("Shame spiral", "Two hours pass. No essay, only guilt.", 6, "#e0594f")]
pts = " ".join(f"{60 + i * 160},{100 - v}" for i, (_, _, v, _) in enumerate(journey))
dots = "".join(f'<circle cx="{60 + i * 160}" cy="{100 - v}" r="6" fill="{c}"/>' for i, (_, _, v, c) in enumerate(journey))
svg = (f'<svg viewBox="0 0 620 112" style="width:100%;height:auto;display:block" role="img" aria-label="Motivation falls from confident to guilt over two hours">'
       f'<line x1="20" y1="104" x2="610" y2="104" stroke="rgba(255,255,255,.25)"/>'
       f'<polyline points="{pts}" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="2.5"/>{dots}</svg>')
jcols = "".join(f'<div style="flex:1 1 120px"><div style="font-size:14px;color:{c}">{t}</div><div style="font-size:12.5px;color:rgba(255,255,255,.72);margin-top:3px">{b}</div></div>'
                for t, b, _, c in journey)
B_.append(block(
    takeaway("ADHD users rarely lack the plan. Effort feels high, reward feels low, and motivation collapses before the first move.")
    + row(*[f'<div style="flex:1 1 260px;{surf("tint")}">'
            f'<div><div style="font-size:13px;color:{MUTE}">{n}</div>'
            f'<div style="font-size:15px;font-weight:700;margin:2px 0 4px">{t}</div><div style="font-size:13px;color:{MUTE}">{b}</div></div></div>'
            for n, t, b in barriers])
    + f'<div style="{surf("dark")};margin-top:14px">{label("One morning with a to-do list. Alex, a student, has to finish a history essay", True)}{svg}'
      f'<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:6px">{jcols}</div>'
      f'<div style="border-top:1px solid rgba(255,255,255,.15);margin-top:14px;padding-top:10px;font-size:14px">'
      f'Tools manage time and content; the ADHD brain struggles with {lime("initiation")}. A list is linear and text-only, so it misses the room where the task happens. <b>We need a bridge to the physical world.</b></div></div>'
    + note("Context: about 15.5 million US adults (6%) have a current ADHD diagnosis (CDC data, Staley et al. 2024). Adult diagnoses grew by more than 123% from 2007 to 2016 (JAMA Network Open 2019).")))

B_.append(h3("What ADHD adults asked for"))
ranks = [("Improving attention or concentration", 5.01, True), ("Time management or task reminders", 4.45, True),
         ("Supervising focus, not getting lost in thought", 4.29, False), ("Relieving anxiety or tension", 4.20, False),
         ("Visualising distracted or anxious states", 3.99, False), ("Reducing restless behaviour", 2.46, False)]
quotes = [("Age 24, bartender", "I often switch to doing something else in the middle of a conversation. I’m not doing it on purpose, my brain just won’t stay still."),
          ("Age 21, fashion designer", "I tried a lot of mobile apps to manage my daily tasks, but I honestly don’t like it. And the phone just has too many distractions."),
          ("Age 26, DJ and visual designer", "It’s really hard for me to start things. I know how important the task is, but somehow I just can’t begin. I can literally struggle in bed for four hours.")]
B_.append(block(
    takeaway("Focus and task management ranked top. Starting is a physical block, not a lack of will. And the phone is a distraction, not a tool.")
    + row(hbars(ranks, 6, title="Survey: ranked wearable features, overall score", tone="white"),
          f'<div style="flex:1 1 220px;display:flex;flex-direction:column;gap:10px">'
          + card("Insight", "Starting fails at the level of the body", "Not understanding, not willingness.", tone="tint", flex="1 1 auto")
          + card("Insight", "The phone is the wrong place", "It is where distraction lives.", tone="tint", flex="1 1 auto") + "</div>")
    + row(*[f'<div style="flex:1 1 180px;{surf("plain")}"><div style="font-size:14.5px;line-height:1.45">“{q}”</div>'
            f'<div style="font-size:12.5px;color:{MUTE};margin-top:8px">{who}</div></div>' for who, q in quotes])
    + note("Interviewees are anonymised here.")))

B_.append(block(
    f'<div style="font-size:17px;font-weight:700;margin:6px 0">40 ADHD adults, one wall of sticky notes: why smart glasses</div>'
    + row(fig("affinity.webp", "Affinity diagram of virtual sticky notes on form and functionality", "Online workshop “My Aspirations”: notes on what a wearable could look like (form) and do (function), grouped by affinity.", ratio="2048/962", fit="contain", flex="1 1 100%", bg=WHITE))
    + f'<img src="{IMG}why-glasses.webp" alt="Smart glasses over a wall of sticky notes" loading="lazy" style="width:100%;display:block;border-radius:10px;margin:8px 0">'
    + row(card("1", "Hands-free", "Unblocks physical action.", tone="white", flex="1 1 150px"),
          card("2", "First-person view", "The AI sees what the user sees.", tone="white", flex="1 1 150px"),
          card("3", "Contextual overlay", "Information appears on the object, not on a list.", tone="white", flex="1 1 150px"))
    + row(card("The decision", "Smart glasses carried the widest range of what participants wanted: passive perception and active guidance at once.", "", tone="dark", flex="1 1 100%"))))

B_.append(h3("Two design principles"))
B_.append(block(
    f'<div style="font-size:17px;line-height:1.35;margin:4px 0 12px">How might we use spatial computing as an external executive function, bridging the gap between intent and action?</div>'
    + row(f'<div style="flex:1 1 260px;{surf("tint")}">{label("Simple, clear steps = easy start")}'
          + "".join(f'<div style="display:flex;gap:12px;align-items:center;margin:10px 0">{icon(f"steps-{i + 1}.webp")}<div><b style="font-size:14.5px">{t}</b><div style="font-size:13.5px;color:{MUTE}">{b}</div></div></div>'
                    for i, (t, b) in enumerate((("AI planning", "Calendar and daily to-dos planned with AI."),
                                 ("Break big tasks down", "Large goals split into small steps, done one at a time."),
                                 ("Real-time XR guidance", "Step-by-step directions in view, on the go."))))
          + "</div>",
          f'<div style="flex:1 1 260px;{surf("dark")}">{label("Positive rewards = motivation", True)}'
          + "".join(f'<div style="display:flex;gap:12px;align-items:center;margin:10px 0">{icon(f"reward-{i + 1}.webp")}<div><b style="font-size:14.5px;color:{LIME}">{t}</b><div style="font-size:13.5px;color:rgba(255,255,255,.75)">{b}</div></div></div>'
                    for i, (t, b) in enumerate((("Game-like mechanism", "Tasks become mini-challenges with small rewards."),
                                 ("Visual and sound feedback", "Coins and 8-bit sound effects confirm each step."),
                                 ("Progress tracking", "Steady progress keeps momentum and supports reflection."))))
          + "</div>")))

B_.append(h3("How it works"))
seq = [("Book", "start reading sequence"), ("Laptop", "start assignment sequence"), ("Cup", "medication reminder")]
B_.append(block(
    takeaway("When the camera sees a task object, it starts a short sequence for it: 3 to 5 micro-steps, each paid in coins.")
    + row(f'<div style="flex:1 1 240px;{surf("dark")}">{label("Object → sequence", True)}'
          + "".join(f'<div style="display:flex;gap:12px;align-items:center;margin:8px 0">{icon(f"obj-{i + 1}.webp", o, 44)}<b style="min-width:54px;font-size:15px">{o}</b>'
                    f'<span style="color:rgba(255,255,255,.5)">→</span><span style="font-size:14px">{s}</span></div>' for i, (o, s) in enumerate(seq)) + "</div>",
          f'<div style="flex:1 1 240px;{surf("plain")}">{label("Each sequence has")}'
          + "".join(f'<div style="font-size:14px;margin:7px 0">{t}</div>' for t in
                    ("3–5 micro-steps", "A trigger: the user’s command, a behaviour or a time", "Coin rewards", "Minimal cognitive load"))
          + "</div>")
    + row(card("Phone · control plane", "The “cold” state: planning", "A zero-friction widget holds the backlog. The phone’s input is mature, and you don’t need the glasses on to plan.", tone="tint"),
          card("Glasses · action plane", "The “hot” state: doing", "Heads-up guidance laid over reality, hands-free.", tone="white"))
    + note("Heavy LLM reasoning and data processing run on the phone, which saves the glasses’ battery and heat.")))

layers = [("Layer 1 · Perception", [("Visual", "RGB stream → YOLOv4-tiny object detection → bounding boxes"),
                                     ("Spatial", "Hand tracking (MediaPipe), dwell monitor (optical flow)"),
                                     ("Audio", "Microphone → Google Cloud speech-to-text")]),
          ("Layer 2 · Cognition", [("Context engine", "OpenAI GPT-4o"),
                                   ("Logic", "Intent + the list of detected objects → a structured plan (JSON)")]),
          ("Layer 3 · Presentation", [("Visual overlay", "OpenCV / Pillow: glass-style UI and tracking lines"),
                                      ("Audio feedback", "Google Cloud text-to-speech guidance + Pygame sound effects")])]
lay_html = []
for i, (t, items) in enumerate(layers):
    lay_html.append(f'<div style="flex:1 1 170px;{surf("dark" if i == 1 else "white")}">{label(t, i == 1)}'
                    + "".join(f'<div style="margin:9px 0"><b style="font-size:14px;{"color:" + LIME if i == 1 else ""}">{a}</b>'
                              f'<div style="font-size:12.5px;{"color:rgba(255,255,255,.75)" if i == 1 else "color:" + MUTE}">{b}</div></div>' for a, b in items)
                    + "</div>")
    if i < 2:
        lay_html.append(f'<div style="align-self:center;color:{MUTE};font-size:20px" aria-hidden="true">›</div>')
B_.append(block(
    f'<div style="font-size:17px;font-weight:700;margin:6px 0">Under the hood: a multimodal perception pipeline</div>'
    + f'<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:stretch">{"".join(lay_html)}</div>'
    + row(fig("room-splat.webp", "A Gaussian splat of a bedroom being trained in Postshot", "A room captured as a 3D Gaussian splat (Postshot, training in progress).", ratio="16/9", flex="1 1 300px"),
          f'<div style="flex:1 1 240px;{surf("tint")}">{label("Semantic + spatial = context-aware")}'
          f'<div style="font-size:14px;margin:6px 0"><b>Object detection</b> gives fast 2D labels for real objects: book, laptop, cup. In the prototype this runs as a Wizard-of-Oz 2.5D semantic overlay.</div>'
          f'<div style="font-size:14px;margin:6px 0"><b>Gaussian splatting</b> rebuilds the room in 3D, for a persistent spatial memory: where things are, even out of view. One room is captured; using it in the system is planned.</div></div>')))

iters = [("v1.0", "Visual grounding (passive)", "YOLOv4 object detection", "The system could see but not help.", "Visual noise: information overload with no interaction."),
         ("v2.0", "Gaze interaction (eye-based)", "Visual dwell algorithm", "Interaction triggered by staring.", "The “Midas touch” problem: accidental triggers and eye strain."),
         ("v3.0", "Multimodal agency (current)", "MediaPipe hand tracking + a calibration protocol", "Natural gestures, tuned to each user.", "Zero friction: control moved from tiring eyes to natural hands.")]
B_.append(block(
    f'<div style="font-size:17px;font-weight:700;margin:18px 0 6px">Three iterations: from passive sight to active agency</div>'
    + row(*[f'<div style="flex:1 1 180px;{surf("dark" if v == "v3.0" else "plain")}">'
            f'<img src="{IMG}iter-{v[1]}.webp" alt="" loading="lazy" style="width:100%;aspect-ratio:266/160;object-fit:cover;border-radius:8px;background:#000;display:block;margin-bottom:10px">'
            f'<div style="font-size:13px;{"color:" + LIME if v == "v3.0" else "color:" + MUTE}">{v}</div>'
            f'<div style="font-size:16px;font-weight:700;margin:2px 0 8px">{t}</div>'
            f'<div style="font-size:13px;margin:4px 0"><b>Tech</b> {tech}</div>'
            f'<div style="font-size:13px;margin:4px 0"><b>Status</b> {st}</div>'
            f'<div style="font-size:13px;margin:4px 0;{"color:rgba(255,255,255,.8)" if v == "v3.0" else "color:" + MUTE}"><b>{"Result" if v == "v3.0" else "Pain point"}</b> {pain}</div></div>'
            for v, t, tech, st, pain in iters])))

B_.append(h3("Privacy by design: a semantic safety lock"))
B_.append(block(
    takeaway("A camera on your face needs to know when to look away.")
    + f'<img src="{IMG}privacy-lock.webp" alt="A padlock wired into a circuit board" loading="lazy" style="width:100%;height:260px;object-fit:contain;display:block;border-radius:10px;margin:8px 0;background:#33373a">'
    + row(*[f'<div style="flex:1 1 180px;{surf(t)}">{icon(f"privacy-{n}.webp", "", 64)}<div style="margin-top:10px">{label(f"{n} · {a}", t == "dark")}</div>'
            f'<div style="font-size:18px;line-height:1.22">{h}</div><div style="font-size:13.5px;color:{"rgba(255,255,255,.78)" if t == "dark" else MUTE};margin-top:6px">{b}</div></div>'
            for n, a, h, b, t in (("1", "Edge detection", "No cloud", "A small local model watches for sensitive places, restrooms and locker rooms. This runs fully on the device, so private images never reach the cloud.", "white"),
                                  ("2", "Automatic kill-switch", "Privacy mode", "When it detects a sensitive label, such as “toilet”, the camera feed stops and AI analysis is suspended.", "dark"),
                                  ("3", "Manual handshake", "You turn it back on", "A physical tap or voice confirmation is needed to restart, so the user has consciously left the private zone.", "white"))])))

B_.append(h3("Testing in a live exhibit"))
B_.append(block(
    takeaway("Exhibit visitors are tired and won’t fill in long forms. So feedback became part of the experience.")
    + row(fig("exhibit.webp", "The Momentum OS booth at the exhibit, with the glasses-mode demo on a screen", "The booth: glasses mode on the big screen, survey on an iPad or by QR code.", ratio="4/3", flex="2 1 300px"),
          f'<div style="flex:1 1 220px;display:flex;flex-direction:column;gap:10px">'
          + card("Instead of a post-use survey", "“MBTI-style” archetypes + zero-typing sliders", "Right after trying the prototype, visitors calibrated sliders instead of typing answers.", tone="tint", flex="1 1 auto")
          + card("The hook", "A personal “neural radar chart”", "Each submission returned a chart and an archetype, such as “Flow Weaver”. Giving feedback felt like calibrating your own profile.", tone="plain", flex="1 1 auto") + "</div>")
    + row(fig("survey-form.webp", "The slider survey", "The slider survey", ratio="4/5", fit="contain", flex="0 1 200px"),
          fig("survey-result.webp", "Result screen with the radar chart and archetype", "What you get back: radar chart and archetype", ratio="4/5", fit="contain", flex="0 1 200px"),
          card("Zero typing", "Slide, don’t write", "Each slider maps to one trait: task paralysis, preferred guidance style, how the overlay felt.", tone="plain", flex="1 1 180px"))
    + note("Video: glasses mode at the exhibit. Visitors give a task by voice, and the mission log and coins appear over the camera view.")))

# ======================= code C: results -> limitations -> next -> references =======================
# chart points read from the exhibit chart (Pain–relief correlation). x: baseline task paralysis, y: perceived system friction
general = [(22, 74), (26, 82), (40, 85), (35, 60), (56, 75), (22, 31), (28, 36), (28, 16), (50, 0)]
target = [(62, 73), (64, 78), (66, 32), (81, 0)]
X = lambda x: 40 + (x - 20) / 65 * 520
Y = lambda y: 190 - y / 90 * 170
grid = "".join(f'<line x1="{X(v)}" y1="20" x2="{X(v)}" y2="190" stroke="rgba(255,255,255,.08)"/><text x="{X(v)}" y="206" fill="rgba(255,255,255,.55)" font-size="11" text-anchor="middle">{v}</text>' for v in (20, 30, 40, 50, 60, 70, 80))
grid += "".join(f'<line x1="40" y1="{Y(v)}" x2="560" y2="{Y(v)}" stroke="rgba(255,255,255,.08)"/><text x="32" y="{Y(v) + 4}" fill="rgba(255,255,255,.55)" font-size="11" text-anchor="end">{v}</text>' for v in (0, 20, 40, 60, 80))
gpts = "".join(f'<g stroke="rgba(255,255,255,.55)" stroke-width="2"><line x1="{X(x) - 4}" y1="{Y(y) - 4}" x2="{X(x) + 4}" y2="{Y(y) + 4}"/><line x1="{X(x) - 4}" y1="{Y(y) + 4}" x2="{X(x) + 4}" y2="{Y(y) - 4}"/></g>' for x, y in general)
tpts = "".join(f'<circle cx="{X(x)}" cy="{Y(y)}" r="6" fill="{LIME}"/>' for x, y in target)
scatter = (f'<svg viewBox="0 0 580 228" style="width:100%;height:auto;display:block" role="img" aria-label="Scatter: users with higher baseline task paralysis report lower friction">'
           f'{grid}<line x1="{X(60)}" y1="20" x2="{X(60)}" y2="190" stroke="rgba(255,255,255,.35)" stroke-dasharray="4 4"/>'
           f'<text x="{X(61)}" y="32" fill="rgba(255,255,255,.6)" font-size="11">target-user threshold</text>{gpts}{tpts}'
           f'<text x="300" y="224" fill="rgba(255,255,255,.6)" font-size="11" text-anchor="middle">Baseline task paralysis (higher = more pain)</text></svg>')
legend = (f'<div style="font-size:12.5px;color:rgba(255,255,255,.7);margin-bottom:6px">'
          f'<span style="color:{LIME}">●</span> target users (high need) &nbsp; <span>✕</span> general users &nbsp; · &nbsp;y: perceived system friction (lower = better)</div>')
pref = "".join(f'<circle cx="{30 + v / 100 * 540}" cy="{58 + (k % 2) * 14}" r="8" fill="{LIME}"/>' for k, v in enumerate((7, 20, 21, 28)))
prefsvg = (f'<svg viewBox="0 0 600 120" style="width:100%;height:auto;display:block" role="img" aria-label="All target users sit on the helpful-partner side">'
           f'<rect x="30" y="34" width="270" height="56" rx="4" fill="rgba(222,255,154,.10)"/><line x1="300" y1="26" x2="300" y2="98" stroke="rgba(255,255,255,.45)" stroke-dasharray="4 4"/>'
           f'<line x1="30" y1="98" x2="570" y2="98" stroke="rgba(255,255,255,.25)"/>{pref}'
           f'<text x="165" y="22" fill="{LIME}" font-size="14" text-anchor="middle">Helpful partner zone</text><text x="435" y="22" fill="rgba(255,255,255,.55)" font-size="14" text-anchor="middle">Strict boss zone</text>'
           f'<text x="30" y="116" fill="rgba(255,255,255,.6)" font-size="12">0 · passive partner</text><text x="570" y="116" fill="rgba(255,255,255,.6)" font-size="12" text-anchor="end">active boss · 100</text></svg>')

C.append(h3("What the exhibit showed"))
C.append(block(
    takeaway("The people who struggle most to start found the system easiest to use, and liked the overlay most.")
    + row(card("Engagement", "19 → 13", "19 visitors tried the prototype; 13 submitted the survey.", big=True, tone="white", flex="1 1 160px"),
          card("Conversion", "68%", "In a noisy, chaotic exhibit.", big=True, tone="tint", flex="1 1 140px"),
          card("Signal", "“I need this!” “Superpower.”", "Strong emotional responses from target users.", tone="plain", flex="1 1 180px"))
    + f'<div style="{surf("dark")};margin-top:12px">{label("Do users with higher needs find the system easier?", True)}{legend}{scatter}'
      f'<div style="font-size:13.5px;margin-top:8px;color:rgba(255,255,255,.85)">All four target users sit right of the threshold; the one with the most paralysis reported zero friction.</div></div>'
    + row(hbars([("General users", 55.2, False), ("Target users (high need)", 68.2, True)], 100, tone="white", fmt="{:.1f}",
                title="Average AR acceptance score (higher = “superpower”)"))
    + f'<div style="{surf("dark")};margin-top:8px">{label("Which style do hard-to-start users prefer? Agency protocol score", True)}{prefsvg}</div>'
    + row(card("Validated need", "Highest need, lowest friction", "The system works best for those who need it most.", tone="plain", flex="1 1 170px"),
          card("Style fit", "A helpful partner, not a strict boss", "Every target user chose the supportive style.", tone="plain", flex="1 1 170px"),
          card("Visual value", "Overlay rated 24% higher", "Target users saw it as a superpower, not noise.", tone="plain", flex="1 1 170px"))
    + note("Charts redrawn from the exhibit data. Points in the scatter are read from the original chart.")))

C.append(h3("Limitations"))
C.append(block(row(
    card("Sample", "Very small", "13 submissions, of which 4 are target users. The results point a direction; they prove nothing yet.", tone="white"),
    card("Prototype", "Wizard of Oz", "Some parts of the experience were staged rather than fully automatic, to test the interaction before building it.", tone="white"),
    card("Hardware", "Not on glasses yet", "Glasses mode runs on a webcam and a computer. Real glasses bring weight, field of view, battery and heat limits.", tone="white"),
    card("Spatial memory", "Captured, not integrated", "A room has been reconstructed with Gaussian splatting, but the system does not use it yet.", tone="white"))))

C.append(h3("What comes next"))
nexts = [("The momentum economy", "Inner loop: grow a digital pet or garden. Outer loop: trade credits for rewards on Steam, Amazon or Snapchat, or for discounts in Fitcast, my wardrobe and virtual try-on project."),
         ("Toward invisible computing", "From the webcam MVP to native XR glasses, with eye tracking for millisecond-latency dwell interaction."),
         ("Understanding action", "Beyond bounding boxes: MediaPipe pose and Gemini video understanding to tell “staring at a book” from “reading”."),
         ("Spatial memory with 3DGS", "Remember where things are outside the view (“your meds are behind you on the shelf”), and trigger tasks by room: the bedroom after 10 pm loads a sleep routine.")]
C.append(block(row(*[f'<div style="flex:1 1 280px;{surf("dark" if i == 3 else "tint")}">'
                     f'<img src="{IMG}next-{i + 1}.webp" alt="" loading="lazy" style="width:100%;aspect-ratio:273/218;object-fit:cover;border-radius:8px;display:block;margin-bottom:10px">'
                     f'<div style="font-size:13px;{"color:" + LIME if i == 3 else "color:" + MUTE}">{i + 1}</div>'
                     f'<div style="font-size:16px;font-weight:700;margin:2px 0 6px">{t}</div>'
                     f'<div style="font-size:13.5px;{"color:rgba(255,255,255,.8)" if i == 3 else "color:" + MUTE}">{b}</div></div>'
                     for i, (t, b) in enumerate(nexts)])))

C.append(block(
    f'<details style="border-top:2px solid rgba(21,23,22,.3);padding:12px 2px">'
    f'<summary style="cursor:pointer;font-weight:700">References</summary>'
    f'<div style="font-size:13.5px;line-height:1.55;margin-top:10px">'
    "<p><b>ADHD.</b> Kofler et al. 2024, executive function deficits in ADHD and autism, a meta-analysis (Frontiers in Psychology 15). Barkley 2015, <i>Attention-Deficit Hyperactivity Disorder: A Handbook for Diagnosis and Treatment</i>. Langberg 2011, organisational skills interventions for ADHD. Luman, Oosterlaan &amp; Sergeant 2005, the impact of reinforcement on ADHD (Clinical Psychology Review). Staley et al. 2024, adult ADHD prevalence (NCHS Rapid Surveys System).</p>"
    "<p><b>Object detection.</b> Redmon et al. 2016, YOLO (CVPR). Bochkovskiy, Wang &amp; Liao 2020, YOLOv4 (arXiv:2004.10934). Jocher 2023, YOLOv5/v8 (Ultralytics).</p>"
    "<p><b>Gaussian splatting and spatial AI.</b> Kerbl et al. 2023, 3D Gaussian Splatting (SIGGRAPH). Davison 2018, FutureMapping (IEEE RA-L). Newcombe et al. 2011, KinectFusion (ISMAR). Google ARCore Geospatial and Depth API; Apple ARKit 6 scene reconstruction. Schütz 2021, Potree.</p>"
    "<p><b>XR interaction.</b> Bowman et al. 2004, <i>3D User Interfaces</i>. Billinghurst, Clark &amp; Lee 2015, a survey of augmented reality. Dahlbäck, Jönsson &amp; Ahrenberg 1993, Wizard of Oz studies.</p>"
    "<p><b>Images.</b> Illustrations and icons are from my presentation deck. Cover particle field: studio Kloroform.</p>"
    "</div></details>"))


# ---------- write ----------
parts = [("code", "".join(A)), ("video", "User Journey video (existing block)"), ("code", "".join(B_)),
         ("video", "Live exhibit video (existing block)"), ("code", "".join(C))]
body = "".join(
    f'\n<!-- {k.upper()} -->\n' + (f'<section>{h}</section>' if k == "code" else
                                   f'<div style="aspect-ratio:16/9;background:#000;color:#fff;display:flex;align-items:center;justify-content:center;border-radius:6px;margin:10px 0 18px;font-size:14px">▶ {h}</div>')
    for k, h in parts)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} (preview)</title>
<!-- PREVIEW ONLY: imitates linzhigettingit.com post styles. -->
<link href="https://fonts.googleapis.com/css2?family=Shrikhand&family=ADLaM+Display&display=swap" rel="stylesheet">
<style>
 body{{margin:0;background:#f3f1ec;font-family:"ADLaM Display",system-ui,sans-serif;font-size:16px;line-height:1.6;color:#000}}
 main{{max-width:695px;margin:0 auto;padding:48px 20px 120px}}
 h1{{font-family:Shrikhand,serif;font-weight:400;font-size:clamp(30px,5.5vw,44px);line-height:1.15;margin:12px 0 28px}}
 h3{{font-family:Shrikhand,serif;font-weight:400;font-size:clamp(24px,4.5vw,31px);line-height:1.2;margin:48px 0 12px}}
 a{{color:inherit}} .meta{{font-size:14px}} .excerpt{{font-size:14px;color:rgba(0,0,0,.6);border-left:3px solid #000;padding-left:12px;margin:0 0 28px}}
</style></head><body><main>
<p class="meta">Written by linzhi wang</p>
<h1>{TITLE}</h1>
<p class="excerpt">Excerpt on the Projects list: {EXCERPT}</p>
{body}
</main></body></html>
"""
(ROOT / "momentum-post.html").write_text(page, encoding="utf-8")
codes = [h for k, h in parts if k == "code"]
for i, h in enumerate(codes, 1):
    (ROOT / f"momentum-post-{'ABC'[i - 1]}.html").write_text(h, encoding="utf-8")
(ROOT / "momentum-post.json").write_text(json.dumps({"title": TITLE, "excerpt": EXCERPT}, ensure_ascii=False), encoding="utf-8")
print("preview + 3 code blocks:", [len(h) for h in codes])
