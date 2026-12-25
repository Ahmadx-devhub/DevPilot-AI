"""Presentation only; no application or AI logic belongs here."""

CSS = """
<style>
:root { --panel:#101a2c; --stroke:#26354f; --muted:#8da0ba; --primary:#a5a1ff; }
[data-testid=stAppViewContainer] {
  background:radial-gradient(ellipse at 76% 0%, rgba(80,69,171,.15), transparent 44%), #0b1120;
}
[data-testid=stHeader] { background:rgba(11,17,32,.82); }
#MainMenu,footer {visibility:hidden}
[data-testid=stSidebar] {background:#0e1829;border-right:1px solid #233149}
[data-testid=stSidebar] [data-testid=stMarkdownContainer] p {font-size:.9rem}
.block-container {max-width:1536px;padding:1.75rem 2.6rem 4rem}
.dp-brand {display:flex;align-items:center;gap:12px;padding:4px 0 16px}
.dp-mark {font-size:20px;color:white;font-weight:800;display:grid;place-items:center;width:45px;height:45px;border-radius:13px;background:linear-gradient(145deg,#925df1,#5557e9);box-shadow:0 10px 30px #282354}
.dp-brand strong {font-size:20px;letter-spacing:-.6px;color:#f1f5ff}
.dp-brand small {color:#8295ae;font-size:11px;letter-spacing:1.3px;display:block;text-transform:uppercase}
.hero {padding:24px 30px 23px;border:1px solid #334167;border-radius:19px;background:linear-gradient(116deg,#141f3b,#1b2945 64%,#29244d);position:relative;overflow:hidden;margin-bottom:12px}
.hero:after {content:"";position:absolute;right:-75px;top:-125px;width:330px;height:330px;border:1px solid rgba(179,166,255,.18);border-radius:50%;box-shadow:0 0 0 25px #a69bff10,0 0 0 55px #a69bff0a;pointer-events:none}
.hero h1 {font-size:34px;line-height:1.12;letter-spacing:-1.7px;color:#f5f7ff;margin:8px 0 10px;padding:0;font-weight:750}
.hero p {color:#b4c2d9;max-width:680px;font-size:15px;margin:0;line-height:1.5}
.eyebrow {color:#a8a5ff;text-transform:uppercase;letter-spacing:2px;font-size:10px;font-weight:800}
.dp-heading {display:flex;align-items:baseline;justify-content:space-between;margin:1px 0 7px}
.dp-heading b {font-size:21px;letter-spacing:-.45px;color:#edf2fc}
.dp-heading span {font-size:12px;color:#8496b4}
.dp-panel {padding:19px 20px;border:1px solid #283953;border-radius:14px;background:#101a2c;color:#c8d6eb}
.dp-panel h3 {margin:0;color:#f0f4ff;font-size:17px}
.dp-panel p {font-size:13px;color:#9eb0cb;margin:8px 0 0}
.dp-step {display:flex;align-items:center;gap:11px;border-bottom:1px solid #27364c;padding:12px 0}
.dp-step:last-child {border-bottom:0}
.dp-step .num {border-radius:8px;display:grid;place-items:center;width:28px;height:28px;background:#223052;color:#b9b5ff;font-size:11px;font-weight:700;flex:none}
.dp-step b {display:block;font-size:13px;color:#e1e9f9}
.dp-step small {display:block;color:#91a3bf;font-size:12px}
.dp-status {display:inline-block;font-weight:700;color:#b6bbfa;background:#242d50;border:1px solid #414b77;padding:5px 10px;border-radius:8px;font-size:11px}
.dp-note {font-size:12px;color:#9aadc9;border:1px solid #293b56;border-radius:10px;padding:11px 13px;margin:6px 0}
div[data-testid=stTextArea] textarea {font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:13px;line-height:1.6;tab-size:4;background:#0c1525;border-radius:9px}
[data-testid=stVerticalBlockBorderWrapper], [data-testid=stForm], details {border-color:#283953!important;border-radius:14px!important}
[data-testid=stTabs] button {font-size:13px}
[data-testid=stMetric] {background:#131e32;border:1px solid #293852;border-radius:12px;padding:13px 16px}
[data-testid=stMetricLabel] {color:#a1b0c6}
.stButton>button[kind=primary] {background:#7776ef;border:1px solid #9b97ff;color:#0b1120;font-weight:800;border-radius:9px;min-height:43px}
.stButton>button[kind=primary]:hover {background:#a5a1ff;color:#0b1120}
[data-testid=stCodeBlock] {border:1px solid #414d70;border-radius:11px;background:#0b1423}
[data-testid=stCodeBlock] pre {font-size:13px}
[data-testid=stMetricValue] {font-size:1.35rem}
[data-testid=stVerticalBlockBorderWrapper] {background:linear-gradient(180deg,#131e32,#101a2c)}
[data-testid=stExpander] summary {font-weight:600;color:#dce7f9}
[data-testid=stTabs] [role=tablist] {gap:8px}
[data-testid=stTabs] button[aria-selected=true] {font-weight:700;color:#b9b5ff}
[data-testid=stDownloadButton] button {border-color:#49587d;border-radius:9px}
.stButton>button:not([kind=primary]) {border-color:#49587d;border-radius:9px}

@media (max-width:850px) {.block-container{padding:2.5rem 1rem}.hero{padding:21px}.hero h1{font-size:30px}.hero:after{opacity:.4}}
</style>
"""

BRAND = '<div class="dp-brand"><div class="dp-mark">&lt;/&gt;</div><div><strong>DevPilot AI</strong><small>Developer workspace</small></div></div>'

HERO = """
<div class="hero"><div class="eyebrow">Python debugging • LangGraph</div>
<h1>Debug with clarity.</h1>
<p>Inspect the issue, get a direct code recommendation, and refine it with reviewer feedback—without overwriting your files.</p></div>
"""

STEPS = [
    ("Planner", "Break the problem into steps"),
    ("Analyzer", "Inspect source and static checks"),
    ("Fixer", "Propose a minimal repair"),
    ("Tester", "Generate assertions and optionally run Docker"),
    ("Reviewer", "Review results, risks and next actions"),
]
