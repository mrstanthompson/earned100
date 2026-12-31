"""HTML for the public pages: home, assessment, results, privacy and calculators.

Plain Python with no dependencies, so the pages can be tested on their own.
All dynamic text is escaped.
"""

import json
from html import escape

from app.scoring import CATEGORIES, LEVELS

DEFAULT_DESCRIPTION = (
    "Take the free 2-minute Earned100 assessment, get your financial health score "
    "out of 100, and see the next steps worth the most points."
)

CONTACT_EMAIL = "hello@earned100.com"

DISCLAIMER = (
    "Earned100 provides financial education and guidance, not personalized investment, tax or legal advice. "
    "For advice about your situation, talk with a qualified professional."
)

STYLE = """
/* Earned100 brand: Evergreen, Deep Pine, Honey, Mint and Cream, with
   Fraunces for headings and Inter for text (Google Fonts). */
:root {
  --navy: #17261F; --blue: #1F4D3A; --green: #1F4D3A; --gold: #E3A83B; --honey-dark: #A86A12;
  --ink: #17261F; --body: #2E3B34; --muted: #4D5A53; --line: #CFE6D6; --mint: #CFE6D6;
  --bg: #FAF6EE; --card: #FFFFFF; --soft: #E6F1E9; --sand: #F1ECE0;
  --shadow: 0 20px 50px rgba(31, 77, 58, .08);
  --serif: Fraunces, Georgia, "Times New Roman", serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
body { margin: 0; font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  font-size: 17px; color: var(--ink); background: var(--bg); line-height: 1.6; overflow-x: clip; }
h1, h2, h3, legend, .brand, .big { font-family: var(--serif); font-weight: 600; letter-spacing: -.01em; }
h1 { font-weight: 700; }
:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; border-radius: 4px; }
a { color: var(--blue); text-underline-offset: 3px; }
a:hover { color: var(--ink); }
.wrap { max-width: 1180px; margin: 0 auto; padding: 0 24px; }
header.site { background: var(--bg); }
header.site .wrap { display: flex; align-items: center; justify-content: space-between; padding-top: 18px; padding-bottom: 18px; flex-wrap: wrap; gap: 14px; }
.brand { display: flex; align-items: center; gap: 10px; font-size: 26px; font-weight: 700; color: var(--ink); text-decoration: none; }
.brand span { font-family: Inter, sans-serif; color: var(--honey-dark); }
nav { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 22px; }
nav a { text-decoration: none; color: var(--green); font-weight: 500; font-size: 16px; }
nav a.pill { background: var(--green); color: #fff; padding: 11px 20px; border-radius: 999px; font-weight: 600; }
nav a.pill:hover { background: var(--ink); color: #fff; }
nav a:hover { color: var(--ink); }
.hero { padding: 48px 0 56px; }
.hero h1 { font-size: clamp(40px, 6vw, 68px); line-height: 1.04; margin: 0 0 20px; color: var(--ink); letter-spacing: -.02em; }
.hero p.lead { font-size: 20px; color: var(--body); max-width: 560px; margin: 0 0 28px; line-height: 1.55; }
.lead { color: var(--body); }
.btn { display: inline-block; background: var(--green); color: #fff; padding: 15px 26px; border-radius: 999px;
  font-weight: 600; text-decoration: none; border: 0; font-size: 17px; cursor: pointer; font-family: inherit;
  transition: background .15s ease; }
.btn:hover { background: var(--ink); color: #fff; }
.btn.secondary { background: var(--card); color: var(--green); border: 1.5px solid var(--mint); }
.btn.secondary:hover { background: var(--soft); color: var(--green); }
.note { color: var(--muted); font-size: 15px; }
.chip { display: inline-block; background: var(--soft); color: var(--green); font-weight: 600; font-size: 14px; padding: 8px 14px; border-radius: 999px; }
.grid { display: grid; gap: 22px; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }
.card { background: var(--card); border: 1px solid #ECE6D8; border-radius: 20px; padding: 26px; }
.card h3 { margin: 0 0 6px; color: var(--ink); font-size: 22px; }
section { padding: 30px 0; }
section h2 { color: var(--ink); font-size: clamp(28px, 4vw, 40px); margin: 0 0 16px; }
.promise { background: var(--soft); border-radius: 24px; padding: 32px 30px; margin: 20px 0; }
.promise h3 { color: var(--green); }
.step-num { display: inline-block; width: 44px; height: 44px; border-radius: 50%; background: var(--green);
  color: #fff; text-align: center; line-height: 44px; font-weight: 700; font-size: 18px; margin-bottom: 10px; }
.step-num.honey { background: var(--gold); color: var(--ink); }
.band { background: var(--card); margin: 0 calc(50% - 50vw); }
.band > section { max-width: 1180px; margin: 0 auto; }
.levels .lvl { border-radius: 18px; padding: 24px; }
.levels .lvl b { display: block; font-family: var(--serif); font-size: 26px; }
.levels .lvl .range { font-size: 15px; font-weight: 600; color: var(--muted); }
.hero-row { display: flex; flex-wrap: wrap; align-items: center; gap: 48px; }
.hero-row > div { flex: 1 1 420px; }
.score-card { background: #fff; border-radius: 28px; padding: 32px; max-width: 420px; margin: 0 auto; box-shadow: var(--shadow); }
.score-card .next { background: var(--bg); border-radius: 16px; padding: 16px 18px; margin: 18px 0; line-height: 1.5; }
.score-card .ticks { display: flex; gap: 6px; }
.score-card .ticks div { flex: 1; height: 8px; border-radius: 4px; }
fieldset { border: 1px solid var(--line); border-radius: 18px; background: var(--card); padding: 18px 22px; margin: 0 0 18px; }
legend { font-weight: 700; color: var(--navy); padding: 0 6px; }
.q { margin: 4px 0 12px; }
.opt { display: block; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: var(--card); margin: 8px 0; cursor: pointer; }
.opt:hover { border-color: var(--green); background: var(--soft); }
.opt input { margin-right: 10px; }
.progress-note { color: var(--muted); }
.score-ring { --pct: 0; width: 200px; height: 200px; border-radius: 50%; margin: 0 auto 12px;
  background: conic-gradient(var(--green) calc(var(--pct) * 1%), var(--line) 0);
  display: grid; place-items: center; }
.score-ring div { width: 160px; height: 160px; border-radius: 50%; background: var(--card);
  display: grid; place-items: center; }
.score-ring strong { font-size: 56px; color: var(--navy); line-height: 1; }
.score-ring small { display: block; color: var(--muted); }
.level { display: inline-block; background: var(--soft); color: var(--green); font-weight: 700; padding: 6px 14px; border-radius: 999px; }
.center { text-align: center; }
.bar { height: 10px; background: var(--line); border-radius: 999px; overflow: hidden; margin: 6px 0 2px; }
.bar span { display: block; height: 100%; background: var(--green); }
.cat-row { margin-bottom: 14px; }
.cat-row .top { display: flex; justify-content: space-between; font-weight: 600; }
.move { display: flex; gap: 14px; align-items: flex-start; }
.move .pts { flex: none; background: var(--gold); color: var(--ink); font-weight: 800; border-radius: 10px; padding: 8px 10px; min-width: 64px; text-align: center; }
.error { background: #fbefe6; border: 1px solid #ecc6ad; color: #6d3418; padding: 12px 16px; border-radius: 10px; }
.field { margin: 0 0 14px; }
.field label { display:block; font-weight:600; margin-bottom:4px; }
.field input, .field select, table.debts input { width:100%; max-width:320px; padding:10px; border:1px solid var(--line); border-radius:10px; font-size:16px; background:#fff; }
table.debts { width:100%; border-collapse:collapse; }
table.debts th, table.debts td { text-align:left; padding:6px; }
table.debts input { max-width:none; }
.big { font-size:40px; font-weight:700; color:var(--ink); margin:0; }
.compare { width:100%; border-collapse:collapse; }
.compare th, .compare td { text-align:left; padding:10px; border-bottom:1px solid var(--line); }
footer.site { margin-top: 56px; padding: 40px 0; background: var(--ink); color: var(--mint); font-size: 15px; }
footer.site a { color: #FAF6EE; }
footer.site .wordmark { font-family: var(--serif); font-size: 22px; font-weight: 700; color: #FAF6EE; }
footer.site .wordmark span { font-family: Inter, sans-serif; color: var(--gold); }
"""


def layout(title, body, description=DEFAULT_DESCRIPTION, head=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{STYLE}</style>
{head}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="/"><svg width="80" height="40" viewBox="6 26 108 54" aria-hidden="true"><circle cx="30" cy="50" r="15" fill="none" stroke="#1F4D3A" stroke-width="8"></circle><circle cx="54" cy="50" r="15" fill="none" stroke="#1F4D3A" stroke-width="8"></circle><path d="M69 50 H108" stroke="#1F4D3A" stroke-width="9" stroke-linecap="round"></path><rect x="78" y="54" width="6" height="6" rx="2" fill="#B9D8C3"></rect><rect x="86" y="54" width="6" height="11" rx="2" fill="#7FB394"></rect><rect x="94" y="54" width="6" height="16" rx="2" fill="#1F4D3A"></rect><rect x="102" y="54" width="6" height="21" rx="2" fill="#E3A83B"></rect></svg><span style="font-family:var(--serif);color:var(--ink)">Earned<span>100</span></span></a>
  <nav aria-label="Main"><a href="/learn">Learn</a><a href="/plan">My plan</a><a href="/calculators">Calculators</a><a href="/wins">Wins</a><a href="/account">Account</a><a class="pill" href="/assessment">Get your score</a></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
  <p class="wordmark">Earned<span>100</span></p>
  <p>{escape(DISCLAIMER)}</p>
  <p>&copy; 2026 Thompson2 &middot; <a href="/privacy">Privacy</a> &middot; <a href="/community-rules">Community rules</a> &middot; <a href="/first-aid">Money first aid</a> &middot; <a href="/protect">Protection checkup</a> &middot; Contact: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
</div></footer>
</body>
</html>"""


def home_page():
    pillars = "".join(
        f'<div class="card"><h3>{escape(c.name)}</h3><p class="note">{escape(c.question)}</p>'
        f"<p><strong>Up to {c.max_points} points</strong></p></div>"
        for c in CATEGORIES
    )
    shades = [("#F1ECE0", "var(--muted)", ""), ("#E6F1E9", "var(--muted)", ""),
              ("#CFE6D6", "var(--body)", ""), ("#1F4D3A", "#CFE6D6", "color:#FAF6EE;")]
    ordered = sorted(LEVELS)
    levels = "".join(
        f'<div class="lvl" style="background:{bg};{fg}"><span class="range" style="color:{rc}">'
        f'{lo}&ndash;{(ordered[i + 1][0] - 1) if i + 1 < len(ordered) else 100}</span>'
        f'<b>{escape(name)}</b><span>{escape(meaning)}</span></div>'
        for i, ((lo, name, meaning), (bg, rc, fg)) in enumerate(zip(ordered, shades))
    )
    body = f"""
<section class="hero hero-row">
  <div>
    <p><span class="chip">Financial wellness for every walk of life</span></p>
    <h1>Know where you stand. Grow from there.</h1>
    <p class="lead">Earned100 gives you a simple score from 0 to 100 for your financial health, then guides you,
    gently and one small step at a time, toward real security. No judgment, no jargon.</p>
    <p><a class="btn" href="/assessment">Get your free score</a>
    <a class="btn secondary" href="#how">See how it works</a></p>
    <p class="note">About 2 minutes. Free, no sign-up, no bank logins, and your answers aren't saved.</p>
  </div>
  <div>
    <div class="score-card">
      <div style="display:flex;align-items:center;gap:20px">
        <svg width="120" height="120" viewBox="0 0 120 120" role="img" aria-label="Example score of 62"><path d="M31.72 88.28 A40 40 0 1 1 88.28 88.28" fill="none" stroke="#CFE6D6" stroke-width="12" stroke-linecap="round"></path><path d="M31.72 88.28 A40 40 0 0 1 81.2 26.1" fill="none" stroke="#1F4D3A" stroke-width="12" stroke-linecap="round"></path><text x="60" y="68" text-anchor="middle" font-family="Inter, sans-serif" font-size="26" font-weight="700" fill="#17261F">62</text></svg>
        <div><span class="note">Example level</span><br><b style="font-family:var(--serif);font-size:30px">Building</b></div>
      </div>
      <div class="next"><b>Your next small step</b><br>Set aside a little each payday toward a starter emergency fund.</div>
      <div class="ticks" aria-hidden="true"><div style="background:#1F4D3A"></div><div style="background:#1F4D3A"></div><div style="background:#E3A83B"></div><div style="background:#CFE6D6"></div></div>
    </div>
  </div>
</section>

<div class="band" id="how"><section style="padding:72px 24px">
  <h2>How it works</h2>
  <div class="grid">
    <div class="card" style="background:var(--bg);border:0"><div class="step-num">1</div><h3>Take a quick check-in</h3><p>Answer six plain-language questions about saving, spending, debt and the cushion you have for surprises.</p></div>
    <div class="card" style="background:var(--bg);border:0"><div class="step-num">2</div><h3>See your score and level</h3><p>Get a score from 0 to 100 and a level that shows where you are today, without shame about where you started.</p></div>
    <div class="card" style="background:var(--bg);border:0"><div class="step-num honey">3</div><h3>Take the next small step</h3><p>Start with the steps worth the most points, check in each week, and watch your score rise as you earn your next level.</p></div>
  </div>
</section></div>

<section id="levels" style="padding:72px 0">
  <h2>Every level, earned</h2>
  <p class="lead" style="max-width:640px">Levels describe momentum, not worth. Wherever you land, there's a clear and gentle way forward.</p>
  <div class="grid levels" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px">{levels}</div>
</section>

<div class="band"><section style="padding:72px 24px">
  <h2>Free money calculators</h2>
  <div class="grid">
    <div class="card"><h3>Emergency fund calculator</h3><p>How much to save for 3 or 6 months of essentials, and when you'll get there.</p><p><a href="/calculators/emergency-fund">Open the calculator</a></p></div>
    <div class="card"><h3>Debt payoff planner</h3><p>Compare avalanche and snowball, and see your debt-free date.</p><p><a href="/calculators/debt-payoff">Open the planner</a></p></div>
    <div class="card"><h3>Budget builder</h3><p>Split your pay into needs, wants and savings, and see how you compare.</p><p><a href="/calculators/budget">Build my budget</a></p></div>
  </div>
  <p class="note" style="margin-top:22px">Going through a hard money moment right now? <a href="/first-aid">Start with money first aid</a>. Want to protect what you've built? <a href="/protect">Take the protection checkup</a>.</p>
</section></div>

<section style="padding:72px 0 0">
  <h2>Learn the steps, in plain words</h2>
  <p class="lead" style="max-width:640px">Short guides to saving, budgeting, paying down debt and protecting what you've built.</p>
  <div class="grid">
    <div class="card"><h3>How to build a $500 starter emergency fund</h3><p><a href="/learn/starter-emergency-fund">Read the guide</a></p></div>
    <div class="card"><h3>Debt snowball vs. avalanche</h3><p><a href="/learn/snowball-vs-avalanche">Read the guide</a></p></div>
    <div class="card"><h3>How to spot a money scam</h3><p><a href="/learn/spot-money-scams">Read the guide</a></p></div>
  </div>
  <p><a href="/learn">See all guides</a></p>
</section>

<section style="padding:72px 0">
  <h2>What your score measures</h2>
  <div class="grid">{pillars}</div>
</section>

<section class="promise">
  <h2>Our promise to you</h2>
  <div class="grid">
    <div><h3>Honest</h3><p>Everyone answers the same six questions and earns points the same way, with nothing hidden.</p></div>
    <div><h3>Private</h3><p>We never ask for bank logins or account numbers, and your assessment answers aren't stored.</p></div>
    <div><h3>No judgment</h3><p>Every score is a starting point. We'll show you the next step, then cheer you on as you take it.</p></div>
  </div>
</section>

<section class="center" style="padding:72px 0">
  <h2>Start where you are.</h2>
  <p class="lead">Small, steady steps add up. We'll be here for each one.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>
"""
    return layout("Earned100: Know where you stand. Grow from there.", body,
                  "Earned100 gives you a simple 0 to 100 score for your financial health and gentle, step-by-step guidance toward real security.")


def assessment_page(error=None, previous=None):
    previous = previous or {}
    blocks = []
    for i, cat in enumerate(CATEGORIES, start=1):
        options = "".join(
            f'<label class="opt"><input type="radio" name="{cat.field}" value="{escape(ch.key)}" required'
            f'{" checked" if previous.get(cat.field) == ch.key else ""}>{escape(ch.label)}</label>'
            for ch in cat.choices
        )
        blocks.append(
            f'<fieldset><legend>{i}. {escape(cat.name)}</legend>'
            f'<p class="q">{escape(cat.question)}</p>{options}</fieldset>'
        )
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    body = f"""
<section>
  <h1>Your Earned100 Assessment</h1>
  <p class="progress-note">Six questions, about 2 minutes. Pick the answer that fits you best today.
  Your answers are used only to calculate your score and aren't stored on our servers.</p>
  {err}
  <form action="/results" method="post">
    {''.join(blocks)}
    <button class="btn" type="submit">Calculate my score</button>
  </form>
</section>
"""
    return layout("Earned100 Assessment", body)


def _fmt(points):
    return f"{points:g}"


def _save_score_box(save, answers):
    """save is "member" (show the Save button), "guest" (show sign-in) or None."""
    if save == "member" and answers:
        hidden = "".join(f'<input type="hidden" name="{escape(k)}" value="{escape(v)}">'
                         for k, v in answers.items())
        return f"""
<section class="promise">
  <h2>Save this score to your account</h2>
  <p>See your progress on any device. We save only your score, your level and the points for each area, never your answers.</p>
  <form action="/scores/save" method="post">{hidden}<button class="btn" type="submit">Save this score</button></form>
</section>
"""
    if save == "guest":
        return """
<section class="promise">
  <h2>Keep your progress on every device</h2>
  <p>Create a free account to save your scores and see how far you've come over time.</p>
  <p><a class="btn" href="/signin">Sign in or create an account</a></p>
</section>
"""
    return ""


def results_page(result, signup=False, save=None, answers=None):
    score = result["score"]
    rows = "".join(
        f'<div class="cat-row"><div class="top"><span>{escape(c["name"])}</span>'
        f'<span>{_fmt(c["points"])} / {c["max_points"]}</span></div>'
        f'<div class="bar"><span style="width:{round(100 * c["points"] / c["max_points"])}%"></span></div>'
        f'<div class="note">{escape(c["answer"])}</div></div>'
        for c in result["categories"]
    )
    if result["next_moves"]:
        moves = "".join(
            f'<div class="card move"><div class="pts">+{_fmt(m["points_available"])}</div>'
            f'<div><h3>{escape(m["category"])}</h3><p>{escape(m["action"])}</p></div></div>'
            for m in result["next_moves"]
        )
        moves_html = f'<h2>Your next steps</h2><p class="note">These three steps would raise your score the most right now. Pick one and start there.</p><div class="grid">{moves}</div>'
    else:
        moves_html = "<h2>You've earned all 100</h2><p>Every area is at the top. That took real, steady work. Check in each month to keep it there.</p>"

    body = f"""
<section class="center">
  <h1>Your Earned100 Score</h1>
  <div class="score-ring" style="--pct:{score}"><div><span><strong>{score}</strong><small>out of 100</small></span></div></div>
  <p><span class="level">{escape(result["level"])}</span></p>
  <p>{escape(result["level_meaning"])}</p>
  <p id="change" class="note"></p>
  <p><a class="btn secondary" href="/card?score={score}">Share my score card</a></p>
  <p class="note">Your card shows only your score and level, never your answers.</p>
</section>

<section>{moves_html}<p class="note">Going through a hard money moment right now? <a href="/first-aid">Start with money first aid</a>.</p></section>

{_plan_box(answers)}

<section>
  <h2>Your score by area</h2>
  <div class="card">{rows}</div>
</section>

<section class="card">
  <h2>Track your progress</h2>
  <p>Your score is saved only in this browser, on this device, so you can see how it changes. Come back in about a month and see how far you've come.</p>
  <div id="history" class="note"></div>
  <p><a class="btn" href="/assessment">Retake the assessment</a>
  <button class="btn secondary" type="button" id="clear">Clear my saved scores</button></p>
</section>

{_save_score_box(save, answers)}

{reminder_form() if signup else ''}

<script>
(function () {{
  var KEY = "earned100.history.v1";
  var score = {int(score)};
  var list = [];
  try {{ list = JSON.parse(localStorage.getItem(KEY) || "[]"); }} catch (e) {{ list = []; }}
  var last = list.length ? list[list.length - 1] : null;
  if (last) {{
    var diff = score - last.score;
    document.getElementById("change").textContent =
      diff === 0 ? "Same as last time." :
      (diff > 0 ? "Up " + diff + " points since last time. Well done." : "Down " + (-diff) + " points since last time. Every month is a fresh start.");
  }}
  list.push({{ date: new Date().toISOString().slice(0, 10), score: score }});
  list = list.slice(-24);
  try {{ localStorage.setItem(KEY, JSON.stringify(list)); }} catch (e) {{}}
  var box = document.getElementById("history");
  if (list.length > 1) {{
    box.textContent = "Your scores: " + list.map(function (h) {{ return h.date + ": " + h.score; }}).join("  \\u2022  ");
  }}
  document.getElementById("clear").addEventListener("click", function () {{
    try {{ localStorage.removeItem(KEY); }} catch (e) {{}}
    box.textContent = "Your saved scores were cleared from this browser.";
    document.getElementById("change").textContent = "";
  }});
}})();
</script>
"""
    return layout(f"Your Earned100 Score: {score}", body)


def privacy_page():
    body = f"""
<section>
  <h1>Privacy</h1>
  <p>Your financial information is personal, and Earned100 is built to need as little of it as possible.</p>
  <h2>The free assessment</h2>
  <ul>
    <li>Your answers are sent to our server only to calculate your score, and they aren't saved there. If you choose to save your score to an account, we keep only the score and points, as explained below.</li>
    <li>We never ask for bank logins, account numbers or your Social Security number.</li>
    <li>Your score history is kept only in your own browser. You can clear it any time from the results page.</li>
    <li>Your 30-day plan and the steps you tick are kept only in your own browser. You can clear them any time from the plan page.</li>
    <li>Your protection checkup ticks are kept only in your own browser. You can clear them any time from the checkup page.</li>
    <li>Any information saved on our servers can be read only by Earned100's owner, never by other visitors.</li>
  </ul>
  <h2>Monthly reminders</h2>
  <ul>
    <li>If you ask for a monthly reminder, we save your email address and the date you signed up. Nothing else, not your score or your answers.</li>
    <li>We use your email only to remind you to retake the assessment. We never sell it, and we share it only with Resend, the service that delivers the reminder emails.</li>
    <li>Every reminder has a link to stop them, and that removes you from the list.</li>
  </ul>
  <h2>Accounts</h2>
  <ul>
    <li>If you create an account, we save your email address. You sign in with a one-time email link, so there's no password for anyone to steal.</li>
    <li>Sign-in links work once and expire after 15 minutes. We keep only a scrambled fingerprint of each link and of your sign-in cookie, never the link itself.</li>
    <li>Your sign-in cookie lasts 30 days, or until you sign out. Its only job is keeping you signed in.</li>
    <li>Sign-in emails are delivered by Resend. To delete your account, write to us at the address below.</li>
  </ul>
  <h2>Wins wall</h2>
  <ul>
    <li>Posts you share go to the public wins wall after we review them. They show the name you choose, your level if you pick one, and the date. Never your email address.</li>
    <li>You don't need to share dollar amounts, and the form won't accept account numbers, email addresses or links.</li>
    <li>You can delete your posts any time from your account page, and your replies from the post they're on.</li>
    <li>Replies show the name you choose and are reviewed before they show. Cheers show only as a count, never who cheered.</li>
  </ul>
  <h2>Saved scores</h2>
  <ul>
    <li>If you're signed in and press Save on your results, we save your score, your level, the points for each area and the date. We never save your answers.</li>
    <li>Saved scores are private to you. You can delete one or all of them any time from your progress page.</li>
  </ul>
  <h2>Site counts</h2>
  <ul>
    <li>We count how many people visit, how many pages are visited, how many of those visits came from another website, how many assessments are finished, how many 30-day plans are made and how many shared score cards are opened each day. Each count is a single number for the day, with no answers and nothing about who did it.</li>
    <li>To count each visitor once a day, the site sets a small cookie that holds only today's date. It has no ID in it, so it can't be used to recognize you or follow you around the web.</li>
    <li>If you share a score card, its link holds only your score number. Your answers, email and name are never part of it.</li>
  </ul>
  <h2>Savings goals</h2>
  <ul>
    <li>If you set a savings goal, we save its name, kind, target amount, target date and the amounts you add.</li>
    <li>Goals are private to you and never appear on the wins wall. You can delete a goal any time, and its amounts go with it.</li>
  </ul>
  <h2>Bills</h2>
  <ul>
    <li>If you add a bill, we save its name, amount, due day, whether it's on autopay and the month you last marked it paid. We never ask for account numbers.</li>
    <li>Bills are private to you. You can delete a bill any time.</li>
    <li>If you have Earned100 Plus and turn on bill reminders, we email you a few days before each unpaid bill is due, and save which due dates we've reminded you about so you never get the same reminder twice. You can turn reminders off any time on your bills page.</li>
  </ul>
  <h2>Monthly report (Earned100 Plus)</h2>
  <ul>
    <li>Your monthly report is built from what you already saved: scores, check-ins, goals and bills. Nothing new is collected.</li>
    <li>If you turn on report emails, we email a short summary on the 1st of each month and save which month we last sent. You can turn them off any time on your report page.</li>
  </ul>
  <h2>Weekly check-ins</h2>
  <ul>
    <li>If you do a weekly check-in, we save your answers, the step you picked and any note you write, along with the week. Nothing else.</li>
    <li>Check-ins are private to you. They never appear on the wins wall, and no other member can see them.</li>
    <li>You can delete all your check-ins any time from the check-in page.</li>
  </ul>
  <h2>Members 13 and older</h2>
  <ul>
    <li>Accounts are for people 13 and older. We don't knowingly collect anything from children under 13. If you think a child under 13 has an account, write to us and we'll delete it.</li>
    <li>Earned100 has no private messages and no profiles, and posts can't include contact details, usernames, links or where someone lives or goes to school.</li>
    <li>If you're under 18, please talk with a parent or guardian before you post. A parent can ask us to delete their teen's account or posts.</li>
  </ul>
  <h2>Fonts</h2>
  <p>Our pages load the Fraunces and Inter fonts from Google Fonts, so your browser connects to Google to get them. Google receives your device's IP address and browser details, as with any website, but never your answers, score or account details.</p>
  <h2>Not advice</h2>
  <p>Earned100 is an educational tool. Your score and suggested steps are general guidance, not personalized investment, tax or legal advice.</p>
  <h2>Questions</h2>
  <p>If you have a question about privacy, or want us to remove your email from the reminder list, write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
</section>
"""
    return layout("Earned100 Privacy", body)


def reminder_form(error=None, email=""):
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    return f"""
<section class="card" id="reminders">
  <h2>Get a monthly reminder</h2>
  <p>Small steps add up when you check in. We'll send one email a month reminding you to retake the assessment.</p>
  {err}
  <form action="/reminders" method="post">
    <p><label>Email address<br><input type="email" name="email" required maxlength="254" value="{escape(email)}"
      style="width:100%;max-width:420px;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"></label></p>
    <p><label><input type="checkbox" name="consent" value="yes" required>
      Yes, email me a monthly reminder. I can stop them any time.</label></p>
    <button class="btn" type="submit">Remind me monthly</button>
  </form>
  <p class="note">We save only your email address, never your score or answers. <a href="/privacy">Privacy</a></p>
</section>
"""


def reminder_signup_page(error=None, email=""):
    body = f"<section><h1>Monthly reminders</h1></section>{reminder_form(error, email)}"
    return layout("Earned100 monthly reminders", body)


def reminder_done_page():
    body = """
<section class="center">
  <h1>You're on the list</h1>
  <p>We'll email you once a month to retake your assessment. Every email has a link to stop them.</p>
  <p><a class="btn" href="/">Back to Earned100</a></p>
</section>
"""
    return layout("Earned100 monthly reminders", body)


def unsubscribed_page(found):
    if found:
        msg = "You won't get any more reminders, and your email has been removed from the list."
    else:
        msg = "That link isn't valid anymore. If you're still getting reminders, reply to one and we'll remove you."
    body = f"""
<section class="center">
  <h1>Reminders stopped</h1>
  <p>{escape(msg)}</p>
  <p><a class="btn" href="/">Back to Earned100</a></p>
</section>
"""
    return layout("Earned100 monthly reminders", body)


def stop_confirm_page(token):
    body = f"""
<section class="center">
  <h1>Stop monthly reminders?</h1>
  <p>This removes your email address from the Earned100 reminder list.</p>
  <form action="/reminders/stop" method="post">
    <input type="hidden" name="token" value="{escape(token)}">
    <button class="btn" type="submit">Stop my reminders</button>
  </form>
</section>
"""
    return layout("Earned100 monthly reminders", body)


def reminder_error_page():
    body = """
<section class="center">
  <h1>Something went wrong on our side</h1>
  <p>We couldn't save that just now. Please try again in a few minutes.</p>
  <p><a class="btn" href="/">Back to Earned100</a></p>
</section>
"""
    return layout("Earned100 monthly reminders", body)


# ---- Free calculators ----------------------------------------------------

CALC_CTA = """
<section class="card center">
  <h2>See the bigger picture</h2>
  <p>This calculator covers one part of your finances. The free Earned100 assessment scores all six, out of 100, and shows the next steps worth the most points.</p>
  <p><a class="btn" href="/assessment">Get my free Earned100 Score</a></p>
</section>
"""


def _money(value):
    return f"${value:,.0f}" if value >= 100 else f"${value:,.2f}"


def _months_text(months):
    if months is None:
        return "not at this pace"
    if months == 0:
        return "already there"
    years, rest = divmod(months, 12)
    parts = []
    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if rest:
        parts.append(f"{rest} month{'s' if rest != 1 else ''}")
    return " ".join(parts)


def calculators_page():
    body = """
<section class="hero">
  <h1>Free money calculators</h1>
  <p class="lead">Quick, private tools for the most common money goals. Nothing you type is saved.</p>
</section>
<section>
  <div class="grid">
    <div class="card"><h3>Emergency fund calculator</h3>
      <p>How much you need for 3 or 6 months of essential bills, and how long it takes to get there.</p>
      <p><a class="btn" href="/calculators/emergency-fund">Open</a></p></div>
    <div class="card"><h3>Debt payoff planner</h3>
      <p>Compare the avalanche and snowball methods and see your debt-free date and total interest.</p>
      <p><a class="btn" href="/calculators/debt-payoff">Open</a></p></div>
    <div class="card"><h3>Budget builder</h3>
      <p>Split your take-home pay into needs, wants and savings, and see how your spending compares.</p>
      <p><a class="btn" href="/calculators/budget">Open</a></p></div>
  </div>
</section>
""" + CALC_CTA
    return layout("Free money calculators | Earned100", body,
                  "Free emergency fund, debt payoff and budget calculators from Earned100. Private, quick and no sign-up.")


def emergency_fund_page(values=None, result=None, error=None):
    v = values or {}
    def val(k, d=""):
        return escape(str(v.get(k, d)))
    sel = v.get("target_months", "6")
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    form = f"""
<section>
  <h1>Emergency fund calculator</h1>
  <p class="note">Essential bills are the ones you can't skip: housing, utilities, food, insurance, transportation and minimum debt payments. Nothing you enter is saved.</p>
  {err}
  <form method="post" action="/calculators/emergency-fund" class="card">
    <div class="field"><label for="ess">Monthly essential bills ($)</label><input id="ess" name="monthly_essentials" inputmode="decimal" value="{val('monthly_essentials')}" required></div>
    <div class="field"><label for="cur">Emergency savings you have now ($)</label><input id="cur" name="current_savings" inputmode="decimal" value="{val('current_savings', '0')}" required></div>
    <div class="field"><label for="mon">Amount you can save each month ($)</label><input id="mon" name="monthly_saving" inputmode="decimal" value="{val('monthly_saving', '0')}" required></div>
    <div class="field"><label for="tm">Goal</label><select id="tm" name="target_months">
      <option value="3"{' selected' if sel == '3' else ''}>3 months of essentials</option>
      <option value="6"{' selected' if sel != '3' else ''}>6 months of essentials</option></select></div>
    <button class="btn" type="submit">Calculate</button>
  </form>
</section>"""
    out = ""
    if result:
        rows = "".join(
            f"<tr><td>{m['months_covered']} month{'s' if m['months_covered'] > 1 else ''} of essentials</td>"
            f"<td>{_money(m['amount'])}</td><td>{escape(_months_text(m['months_away']))}</td></tr>"
            for m in result["milestones"]
        )
        when = _months_text(result["months_to_goal"])
        out = f"""
<section class="card">
  <h2>Your emergency fund goal</h2>
  <p class="big">{_money(result['target'])}</p>
  <div class="bar"><span style="width:{result['progress_percent']}%"></span></div>
  <p>You have about <strong>{result['months_covered_now']} months</strong> of essentials saved, {result['progress_percent']}% of your goal.
  {'You still need <strong>' + _money(result['gap']) + '</strong>, and at your current pace you will get there in <strong>' + escape(when) + '</strong>.' if result['gap'] > 0 else '<strong>You have reached this goal.</strong>'}</p>
  <table class="compare"><tr><th>Milestone</th><th>Amount</th><th>Time to reach</th></tr>{rows}</table>
  <p class="note">Tip: keep this money in a separate savings account, and set up an automatic transfer on payday so it grows without effort.</p>
</section>"""
    return layout("Emergency fund calculator | Earned100", form + out + CALC_CTA,
                  "How much should your emergency fund be? Calculate 3 or 6 months of essential bills and how long it takes to save it. Free and private.")


DEBT_ROWS = 5


def debt_payoff_page(values=None, result=None, error=None):
    v = values or {}
    def val(k):
        return escape(str(v.get(k, "")))
    rows = "".join(
        f"<tr><td><input name='name{i}' aria-label='Debt {i} name' placeholder='e.g. Visa card' value='{val('name'+str(i))}'></td>"
        f"<td><input name='balance{i}' aria-label='Debt {i} balance' inputmode='decimal' value='{val('balance'+str(i))}'></td>"
        f"<td><input name='apr{i}' aria-label='Debt {i} interest rate' inputmode='decimal' value='{val('apr'+str(i))}'></td>"
        f"<td><input name='minimum{i}' aria-label='Debt {i} minimum payment' inputmode='decimal' value='{val('minimum'+str(i))}'></td></tr>"
        for i in range(1, DEBT_ROWS + 1)
    )
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    form = f"""
<section>
  <h1>Debt payoff planner</h1>
  <p class="note">List up to {DEBT_ROWS} debts, not counting a mortgage. Leave unused rows blank. Nothing you enter is saved.</p>
  {err}
  <form method="post" action="/calculators/debt-payoff" class="card">
    <table class="debts"><tr><th>Debt</th><th>Balance ($)</th><th>Interest rate (%)</th><th>Minimum payment ($/mo)</th></tr>{rows}</table>
    <div class="field" style="margin-top:14px"><label for="extra">Extra you can pay each month on top of the minimums ($)</label>
      <input id="extra" name="extra" inputmode="decimal" value="{val('extra') or '0'}"></div>
    <button class="btn" type="submit">Compare plans</button>
  </form>
</section>"""
    out = ""
    if result:
        a, s_, m = result["avalanche"], result["snowball"], result["minimums_only"]
        def cell_months(p):
            return escape(_months_text(p["months"])) if p and p["months"] is not None else "not paid off at this pace"
        def cell_interest(p):
            return _money(p["total_interest"]) if p and p["total_interest"] is not None else "keeps growing"
        compare = (
            f"<tr><td><strong>Avalanche</strong><br><span class='note'>highest interest rate first</span></td><td>{cell_months(a)}</td><td>{cell_interest(a)}</td></tr>"
            f"<tr><td><strong>Snowball</strong><br><span class='note'>smallest balance first</span></td><td>{cell_months(s_)}</td><td>{cell_interest(s_)}</td></tr>"
        )
        if m:
            compare += f"<tr><td><strong>Minimums only</strong></td><td>{cell_months(m)}</td><td>{cell_interest(m)}</td></tr>"
        note = ""
        if a["total_interest"] is not None and s_["total_interest"] is not None:
            diff = round(s_["total_interest"] - a["total_interest"], 2)
            if diff >= 1:
                note = f"<p>Avalanche saves about <strong>{_money(diff)}</strong> in interest. Snowball clears your first debt sooner, which some people find keeps them going.</p>"
            else:
                note = "<p>Both methods cost about the same here, so pick the one you'll stick with. Snowball gives quicker early wins.</p>"
        if m and m["total_interest"] is not None and a["total_interest"] is not None:
            saved = round(m["total_interest"] - a["total_interest"], 2)
            if saved >= 1:
                note += f"<p>Your extra payment saves about <strong>{_money(saved)}</strong> in interest compared with paying only the minimums.</p>"
        if a["months"] is None:
            note = "<p class='error'>At these payments the debt doesn't get paid off, because the interest is larger than what's paid each month. Try a larger extra payment.</p>"
        order = " then ".join(escape(n) for n in a["order"])
        out = f"""
<section class="card">
  <h2>Your payoff plans</h2>
  <table class="compare"><tr><th>Plan</th><th>Debt-free in</th><th>Total interest</th></tr>{compare}</table>
  {note}
  <p class="note">Avalanche order: {order}. Estimates assume fixed rates and no new charges.</p>
</section>"""
    return layout("Debt payoff planner: avalanche vs snowball | Earned100", form + out + CALC_CTA,
                  "Compare the debt avalanche and snowball methods. See your debt-free date and total interest. Free and private.")


# ---- Member accounts (email sign-in, no passwords) -------------------------

def _email_box(email=""):
    return (f'<input type="email" name="email" required maxlength="254" value="{escape(email)}" '
            'style="width:100%;max-width:420px;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px">')


def signin_page(error=None, email=""):
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    body = f"""
<section class="card" style="max-width:560px;margin:40px auto">
  <h1>Sign in to Earned100</h1>
  <p>Enter your email and we'll send you a sign-in link. No password to remember.</p>
  {err}
  <form action="/signin" method="post">
    <p><label>Email address<br>{_email_box(email)}</label></p>
    <p><label><input type="checkbox" name="age_ok" value="yes" required> I'm 13 or older.</label></p>
    <button class="btn" type="submit">Email me a sign-in link</button>
  </form>
  <p class="note">New here? The same link creates your free account. Accounts are for people 13 and older.
  We save only your email address. <a href="/privacy">Privacy</a> · <a href="/community-rules">Community rules</a></p>
</section>
"""
    return layout("Sign in to Earned100", body)


def signin_sent_page():
    body = """
<section class="center">
  <h1>Check your email</h1>
  <p>If that address can sign in, a link is on its way. It works once and expires in 15 minutes.</p>
  <p class="note">Nothing there after a few minutes? Check your spam folder, or ask for a new link.</p>
  <p><a class="btn secondary" href="/signin">Ask for a new link</a></p>
</section>
"""
    return layout("Check your email", body)


def signin_confirm_page(token):
    body = f"""
<section class="center">
  <h1>Finish signing in</h1>
  <p>Press the button to sign in to Earned100 on this device.</p>
  <form action="/signin/verify" method="post">
    <input type="hidden" name="token" value="{escape(token)}">
    <button class="btn" type="submit">Sign me in</button>
  </form>
</section>
"""
    return layout("Finish signing in", body)


def signin_expired_page():
    body = """
<section class="center">
  <h1>That link has expired</h1>
  <p>Sign-in links work once and only for 15 minutes. Ask for a new one and use it right away.</p>
  <p><a class="btn" href="/signin">Get a new link</a></p>
</section>
"""
    return layout("Sign-in link expired", body)


def signin_unavailable_page():
    body = """
<section class="center">
  <h1>Accounts are coming soon</h1>
  <p>Sign-in isn't switched on yet. Meanwhile the free assessment and calculators work without an account.</p>
  <p><a class="btn" href="/assessment">Get my free Earned100 Score</a></p>
</section>
"""
    return layout("Earned100 accounts", body)


def account_page(email, my_posts=None, owner=False, checkin=None, scores=None, goals=None, bills=None, plus=False):
    review = '<p><a class="btn secondary" href="/wins/review">Review waiting posts</a></p>' if owner else ""
    body = f"""
<section>
  <h1>Your account</h1>
  <p>You're signed in as <strong>{escape(email)}</strong>.</p>
  {_owner_stats_link(owner)}
</section>
{_checkin_card(checkin)}
<section class="grid">
  {_score_tile(scores)}
  {_goals_tile(goals)}
  {_bills_tile(bills)}
  {_report_tile() if plus else ""}
  <div class="card"><h3>Calculators</h3><p>Plan an emergency fund or compare ways to pay off debt.</p>
    <p><a class="btn secondary" href="/calculators">Open calculators</a></p></div>
  <div class="card"><h3>Wins wall</h3><p>Share your progress and see how others are moving up.</p>
    <p><a class="btn" href="/wins/new">Share a win</a></p></div>
</section>
<section>
  <h2>Your posts</h2>
  {_my_posts(my_posts or [])}
  {review}
</section>
<section>
  <form action="/signout" method="post"><button class="btn secondary" type="submit">Sign out</button></form>
  <p class="note">To delete your account, write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
</section>
"""
    return layout("Your Earned100 account", body)


def signed_out_page():
    body = """
<section class="center">
  <h1>You're signed out</h1>
  <p><a class="btn" href="/">Back to Earned100</a></p>
</section>
"""
    return layout("Signed out", body)


# ---- Owner stats ---------------------------------------------------------------

from app import stats as _stats


def _owner_stats_link(owner):
    return ('<p><a class="btn" href="/owner/stats">Site stats</a> '
            '<span class="note">Only you see this button.</span></p>') if owner else ""


def owner_stats_page(daily, week, month, ever, people):
    names = list(_stats.COUNTED)
    head = "".join(f"<th style=\"text-align:right;padding:6px 10px\">{escape(_stats.COUNTED[n])}</th>" for n in names)
    rows = "".join(
        f"<tr><td style=\"padding:6px 10px\">{escape(day)}</td>"
        + "".join(f"<td style=\"text-align:right;padding:6px 10px\">{c[n]}</td>" for n in names) + "</tr>"
        for day, c in daily)
    tiles = "".join(
        f'<div class="card"><h3>{escape(_stats.COUNTED[n])}</h3>'
        f'<p><b class="big">{week[n]}</b> in the last 7 days</p>'
        f'<p class="note">{month[n]} in the last 30 days · {ever[n]} since counting began</p></div>'
        for n in names)
    totals = "".join(f"<tr><td style=\"padding:6px 10px\">{escape(k)}</td>"
                     f"<td style=\"text-align:right;padding:6px 10px\">{v}</td></tr>" for k, v in people.items())
    body = f"""
<section>
  <h1>Site stats</h1>
  <p class="lead">Only you can see this page. Counts are plain numbers, with no answers and nothing about who did what.</p>
</section>
<section class="grid">{tiles}</section>
<section class="card">
  <h2>By day (Pacific time)</h2>
  <table style="border-collapse:collapse;width:100%"><tr><th style="text-align:left;padding:6px 10px">Day</th>{head}</tr>{rows}</table>
  <p class="note">Each count started when it was added to the site, so earlier days show 0. Visitors are counted once a day per browser. Page visits leave out search engine robots, and visits from other sites include searches and shared links.</p>
</section>
<section class="card">
  <h2>Members and saved data</h2>
  <table style="border-collapse:collapse;width:100%">{totals}</table>
</section>"""
    return layout("Site stats", body)


# ---- Wins wall ---------------------------------------------------------------

from datetime import datetime, timezone

from app import wins as _wins


def _date(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%b %d, %Y").replace(" 0", " ")


def _win_card(post, actions=""):
    kind = _wins.POST_TYPES.get(post["post_type"], ("Win", ""))[0]
    level = f' · {escape(post["level"])}' if post.get("level") else ""
    body = "<br>".join(escape(line) for line in post["body"].split("\n"))
    return f"""
<article class="card" style="margin-bottom:16px">
  <p class="note" style="margin:0 0 6px">{escape(kind)} · {escape(post["display_name"])}{level} · {_date(post["created_at"])}</p>
  <h3>{escape(post["title"])}</h3>
  <p>{body}</p>
  {actions}
</article>
"""


def _cheer_bar(post, signed_in, cheered=False, link=True):
    pid = int(post["id"])
    cheers = int(post.get("cheers", 0))
    replies = int(post.get("replies", 0))
    count = f"{cheers} cheer{'s' if cheers != 1 else ''}"
    if signed_in:
        label = "Cheered" if cheered else "Cheer them on"
        button = (f'<form action="/wins/{pid}/cheer" method="post" style="display:inline">'
                  f'<button class="btn{" secondary" if cheered else ""}" type="submit" '
                  f'style="padding:8px 16px;font-size:15px">{label}</button></form>')
    else:
        button = '<a href="/signin">Sign in to cheer</a>'
    talk = (f' · <a href="/wins/{pid}">{replies} repl{"ies" if replies != 1 else "y"}, add yours</a>'
            if link else "")
    return f'<p style="margin:10px 0 0">{button} <span class="note">{count}</span>{talk}</p>'


def _report_button(action):
    return (f'<form action="{action}" method="post" style="display:inline;margin-left:10px">'
            '<button type="submit" style="background:none;border:0;color:var(--muted);text-decoration:underline;'
            'cursor:pointer;font-size:14px;padding:0">Report</button></form>')


def report_thanks_page(back):
    body = f"""
<section class="center">
  <h1>Thank you for looking out for others</h1>
  <p>We've hidden it while we take a look.</p>
  <p><a class="btn" href="{escape(back)}">Go back</a></p>
</section>
"""
    return layout("Thanks for reporting", body)


def community_rules_page():
    body = f"""
<section style="max-width:720px">
  <h1>Community rules</h1>
  <p>The wins wall is a place to cheer each other on. Members are 13 and older, so a few rules keep it safe and kind for everyone.</p>
  <h2>Be kind</h2>
  <ul>
    <li>Celebrate every step, big or small. Everyone starts somewhere.</li>
    <li>Share what helped you. Don't judge or give orders.</li>
    <li>Your story is not financial advice, and neither is anyone else's.</li>
  </ul>
  <h2>Keep personal details private</h2>
  <ul>
    <li>Use a first name or nickname only.</li>
    <li>Don't share phone numbers, email addresses, usernames, social media or links.</li>
    <li>Don't share where you live, where you go to school, your age or your birthday.</li>
    <li>Don't ask anyone else for theirs, and don't try to meet or talk outside Earned100.</li>
  </ul>
  <h2>How we keep it safe</h2>
  <ul>
    <li>Earned100 has no private messages and no profiles. Everything happens in the open.</li>
    <li>Every post and reply is reviewed before it shows.</li>
    <li>If something doesn't feel right, press Report. We hide it right away while we take a look.</li>
    <li>If you're under 18, please talk with a parent or guardian before you post.</li>
  </ul>
  <p>Questions or worries? Write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
</section>
"""
    return layout("Earned100 community rules", body)


# ---- Money first aid -------------------------------------------------------
# A public page with calm steps for hard moments and free help from official
# and nonprofit sources. It has no form and saves nothing.

FIRST_AID_HELP = [
    ("211", "https://211.org/",
     "Dial 211 to reach a local, confidential helpline that connects you with help for rent, food, utilities and more."),
    ("Nonprofit credit counseling", "https://nfcc.org/free-counseling",
     "NFCC-certified counselors review your budget with you and help you make a plan, whatever your income."),
    ("USA.gov financial hardship help", "https://www.usa.gov/financial-hardship",
     "The government's guide to unemployment benefits, food help, rent and housing help, and help with utility bills."),
    ("Consumer Financial Protection Bureau", "https://www.consumerfinance.gov/complaint/",
     "If a lender, debt collector or bank won't fix a problem, you can submit a complaint to this federal agency."),
    ("ReportFraud.ftc.gov", "https://reportfraud.ftc.gov/",
     "Report a scam or fraud to the Federal Trade Commission."),
    ("988 Suicide &amp; Crisis Lifeline", "https://988lifeline.org/get-help/",
     "If money stress feels like too much, call or text 988 to talk with someone. It's free."),
]

FIRST_AID_SITUATIONS = [
    ("job", "I lost my job or my income dropped", [
        "Apply for unemployment benefits right away, in the state where you worked. "
        '<a href="https://www.usa.gov/unemployment-benefits">USA.gov shows how to find your state\'s office</a>.',
        "List your essentials: housing, utilities, food, getting to work, insurance and the minimum on each debt. Pause everything else for now.",
        "Look into health coverage early if your job provided it.",
        "Call your landlord and lenders before a payment is due, and ask about hardship plans or lower payments.",
        'See how long your savings will last with the <a href="/calculators/emergency-fund">emergency fund calculator</a>.',
    ]),
    ("bill", "A surprise bill just hit", [
        "Take a breath. Most bills don't need to be paid the day they arrive.",
        "Check it carefully. Ask for an itemized bill and question anything that looks wrong.",
        "For a medical bill, ask whether the provider has a financial assistance program.",
        "Ask for a payment plan you can afford, and get it in writing.",
        "Try to avoid payday loans and high-interest cards while a payment plan is still possible.",
    ]),
    ("behind", "I'm falling behind on bills", [
        "Write down everything you owe, with the amount and the due date.",
        "Pay first what keeps you safe: housing, utilities, food, getting to work and insurance.",
        "Call each company before you miss a payment. Ask about hardship programs, lower payments or a new due date.",
        "Talk with a nonprofit credit counselor for a free plan.",
        'When things are steadier, make a plan with the <a href="/calculators/debt-payoff">debt payoff planner</a>.',
    ]),
    ("scam", "I think I've been scammed", [
        "Stop sending money, and never share a code someone texts or emails you.",
        "Call your bank or card company at the number on the back of your card or on its official website.",
        'Report it at <a href="https://reportfraud.ftc.gov/">ReportFraud.ftc.gov</a>.',
        "Change your passwords and turn on two-step sign-in for your email and bank.",
        'Then take the <a href="/protect">protection checkup</a> to close the doors scammers use.',
    ]),
]


def first_aid_page():
    situations = "".join(
        f'<div class="card" id="{slug}"><h3>{escape(title)}</h3><ol>'
        + "".join(f"<li>{step}</li>" for step in steps)
        + "</ol></div>"
        for slug, title, steps in FIRST_AID_SITUATIONS
    )
    jump = " &middot; ".join(
        f'<a href="#{slug}">{escape(title)}</a>' for slug, title, _ in FIRST_AID_SITUATIONS
    )
    helpers = "".join(
        f'<div class="card"><h3><a href="{url}" rel="noopener">{name}</a></h3><p>{text}</p></div>'
        for name, url, text in FIRST_AID_HELP
    )
    body = f"""
<section class="hero" style="padding-bottom:24px">
  <p><span class="chip">Money first aid</span></p>
  <h1>Hard money moment? Start here.</h1>
  <p class="lead">A lost job, a surprise bill or a scam can shake anyone. These calm, simple steps help you
  steady things first, then find free help you can trust.</p>
  <p class="note">Nothing on this page is saved, and you don't need to sign in.</p>
  <p class="note">Jump to: {jump}</p>
</section>

<section class="promise">
  <h2>First, three steady steps</h2>
  <div class="grid">
    <div><div class="step-num">1</div><h3>Pause</h3><p>Take a breath before you pay, sign or borrow anything. A day to think rarely costs you.</p></div>
    <div><div class="step-num">2</div><h3>Protect the essentials</h3><p>Keep a roof over your head, the lights on, food on the table and a way to get to work.</p></div>
    <div><div class="step-num honey">3</div><h3>Reach out early</h3><p>Call the people you owe before you miss a payment. Many have hardship plans they don't advertise.</p></div>
  </div>
</section>

<section>
  <h2>What's happening?</h2>
  <div class="grid">{situations}</div>
</section>

<div class="band"><section style="padding:56px 24px">
  <h2>Free help you can trust</h2>
  <p class="lead" style="max-width:640px">These are government and nonprofit services. Earned100 isn't connected to them and gets nothing for sending you there.</p>
  <div class="grid">{helpers}</div>
</section></div>

<section class="card">
  <h2>Watch out for "too good to be true"</h2>
  <ul>
    <li>Be careful with anyone who wants a big fee before doing any work, or promises to make your debt disappear.</li>
    <li>Be careful with anyone who tells you to stop talking to the people you owe.</li>
    <li>Real help won't rush you, ask for gift cards or ask for your passwords.</li>
  </ul>
</section>

<section class="center" style="padding:56px 0">
  <h2>When things feel steadier</h2>
  <p class="lead">Your score shows where you stand today and the next small step worth the most.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>
"""
    return layout("Money first aid | Earned100", body,
                  "Calm steps for a lost job, a surprise bill, falling behind or a scam, plus free help from trusted government and nonprofit services.")


# ---- 30-day action plan ----------------------------------------------------
# The plan is rebuilt from the answers on the server and never stored there.
# Ticks and the plan itself are kept only in this browser (localStorage).

PLAN_STYLE = """
.plan-day { display:flex; gap:14px; align-items:flex-start; padding:16px 18px; border:1px solid #ECE6D8;
  border-radius:16px; background:var(--card); margin:0 0 10px; }
.plan-day input { width:22px; height:22px; margin-top:4px; flex:none; accent-color:var(--green); }
.plan-day .num { flex:none; min-width:58px; font-weight:700; color:var(--green); }
.plan-day .area { display:block; font-size:13px; font-weight:600; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }
.plan-day.today { border:2px solid var(--gold); }
.plan-day.done p { color:var(--muted); text-decoration:line-through; }
.plan-day p { margin:0; }
.plan-week { margin:26px 0 10px; font-family:var(--serif); font-size:22px; }
"""

_SAFE_OUTSIDE_LINKS = ("https://www.annualcreditreport.com/",)

PLAN_SCRIPT = """
<script>
(function () {
  var KEY = "earned100.plan.v1";
  var SAFE = %(safe)s;
  function safeLink(href) {
    if (typeof href !== "string") return null;
    if (href.charAt(0) === "/" && href.charAt(1) !== "/") return href;
    return SAFE.indexOf(href) >= 0 ? href : null;
  }
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } }
  function store(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) {} }
  var fresh = %(fresh)s;
  var plan = fresh || load();
  var box = document.getElementById("plan");
  var empty = document.getElementById("plan-empty");
  if (!plan || !plan.days || !plan.days.length) { if (empty) empty.hidden = false; return; }
  if (fresh) { fresh.started = new Date().toISOString().slice(0, 10); fresh.done = []; store(fresh); }
  var start = new Date(plan.started + "T00:00:00");
  var today = Math.floor((new Date() - start) / 86400000) + 1;
  document.getElementById("plan-score").textContent = plan.score;
  document.getElementById("plan-level").textContent = plan.level;
  document.getElementById("plan-today").textContent =
    today > 30 ? "Your 30 days are up. Retake your score and make a new plan." :
    "Today is day " + Math.max(1, today) + " of 30.";
  var done = plan.done || [];
  function count() {
    document.getElementById("plan-count").textContent = done.length + " of 30 steps done";
    document.getElementById("plan-bar").style.width = Math.round(100 * done.length / 30) + "%%";
  }
  plan.days.forEach(function (d) {
    if ((d.day - 1) %% 7 === 0) {
      var h = document.createElement("h3"); h.className = "plan-week";
      h.textContent = "Week " + (Math.floor((d.day - 1) / 7) + 1); box.appendChild(h);
    }
    var row = document.createElement("label"); row.className = "plan-day";
    if (d.day === today) row.className += " today";
    var cb = document.createElement("input"); cb.type = "checkbox";
    cb.checked = done.indexOf(d.day) >= 0; if (cb.checked) row.className += " done";
    var num = document.createElement("span"); num.className = "num"; num.textContent = "Day " + d.day;
    var body = document.createElement("span");
    var area = document.createElement("span"); area.className = "area"; area.textContent = d.area;
    var p = document.createElement("p"); p.textContent = d.text;
    body.appendChild(area); body.appendChild(p);
    var href = safeLink(d.link);
    if (href && d.link_text) {
      var a = document.createElement("a"); a.href = href; a.textContent = d.link_text;
      var lp = document.createElement("p"); lp.appendChild(a); body.appendChild(lp);
    }
    cb.addEventListener("change", function () {
      done = done.filter(function (n) { return n !== d.day; });
      if (cb.checked) done.push(d.day);
      row.classList.toggle("done", cb.checked);
      plan.done = done; store(plan); count();
    });
    row.appendChild(cb); row.appendChild(num); row.appendChild(body); box.appendChild(row);
  });
  document.getElementById("plan-head").hidden = false;
  count();
  document.getElementById("plan-clear").addEventListener("click", function () {
    try { localStorage.removeItem(KEY); } catch (e) {}
    box.innerHTML = ""; document.getElementById("plan-head").hidden = true;
    if (empty) empty.hidden = false;
  });
})();
</script>
"""


def _plan_json(result, days):
    """The plan as JSON that is safe to put inside a script tag."""
    data = {"score": int(result["score"]), "level": result["level"], "days": days}
    return (json.dumps(data).replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("&", "\\u0026"))


def plan_page(result=None, days=None):
    """With result and days: a new plan from the assessment.
    Without them: the plan saved in this browser, if there is one."""
    fresh = _plan_json(result, days) if days else "null"
    script = PLAN_SCRIPT % {"fresh": fresh, "safe": json.dumps(list(_SAFE_OUTSIDE_LINKS))}
    body = f"""
<style>{PLAN_STYLE}</style>
<section class="hero" style="padding-bottom:12px">
  <p><span class="chip">Your 30-day plan</span></p>
  <h1>One small step a day.</h1>
  <p class="lead">Your plan starts with the areas worth the most points for you, and mixes in a short check-in each week.
  Tick each step as you go.</p>
  <p class="note">Your plan and your ticks are kept only in this browser, on this device. We don't store your answers.</p>
</section>

<section id="plan-head" hidden>
  <div class="card" style="display:flex;flex-wrap:wrap;gap:24px;align-items:center">
    <div><span class="note">Score when you started</span><br><b class="big" id="plan-score"></b></div>
    <div><span class="note">Level</span><br><b style="font-family:var(--serif);font-size:26px" id="plan-level"></b></div>
    <div style="flex:1 1 240px"><p id="plan-today" style="margin:0 0 6px;font-weight:600"></p>
      <div class="bar"><span id="plan-bar" style="width:0"></span></div><p class="note" id="plan-count" style="margin:4px 0 0"></p></div>
  </div>
  <div id="plan"></div>
  <p><a class="btn" href="/assessment">Retake my score</a>
  <button class="btn secondary" type="button" id="plan-clear">Clear this plan from my browser</button></p>
</section>

<section id="plan-empty" class="promise" hidden>
  <h2>No plan here yet</h2>
  <p>Take the free 2-minute assessment, then press Make my 30-day plan on your results.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>

<noscript><p class="error">Your plan needs JavaScript turned on, so it can be kept in your browser.</p></noscript>
{script}
"""
    return layout("Your 30-day plan | Earned100", body,
                  "A free 30-day plan of small daily money steps, built from your Earned100 score.")


def _plan_box(answers):
    if not answers:
        return ""
    hidden = "".join(f'<input type="hidden" name="{escape(k)}" value="{escape(v)}">'
                     for k, v in answers.items())
    return f"""
<section class="card">
  <h2>Turn this into a 30-day plan</h2>
  <p>Get one small step a day, starting with the areas worth the most points for you. Your plan is kept only in this browser.</p>
  <form action="/plan" method="post">{hidden}<button class="btn" type="submit">Make my 30-day plan</button></form>
</section>
"""


# ---- Protection checkup ----------------------------------------------------
# A public checklist. Ticks are kept only in this browser (localStorage).

PROTECT_STYLE = """
.check-item { display:flex; gap:14px; align-items:flex-start; padding:16px 18px; border:1px solid #ECE6D8;
  border-radius:16px; background:var(--card); margin:0 0 10px; }
.check-item > input { width:22px; height:22px; margin-top:4px; flex:none; accent-color:var(--green); }
.check-item p { margin:0 0 4px; }
.check-item .why { color:var(--muted); font-size:15px; }
.check-item .skip { font-size:14px; color:var(--muted); display:inline-flex; gap:6px; align-items:center; margin-top:4px; }
.check-item.done { border-color:var(--mint); background:var(--soft); }
.check-item.na { opacity:.55; }
"""


def protect_page():
    from app.protect import SECTIONS
    total = sum(len(items) for _, items in SECTIONS)
    sections = ""
    for title, items in SECTIONS:
        rows = ""
        for item_id, step, why, link, link_text in items:
            link_html = (f' <a href="{escape(link)}">{escape(link_text)}</a>' if link else "")
            rows += f"""
<div class="check-item" data-id="{escape(item_id)}">
  <input type="checkbox" id="pc-{escape(item_id)}" class="pc-done">
  <div><p><label for="pc-{escape(item_id)}"><b>{escape(step)}</b></label></p>
  <p class="why">{escape(why)}{link_html}</p>
  <label class="skip"><input type="checkbox" class="pc-na"> Doesn't apply to me</label></div>
</div>"""
        sections += f'<h2 style="font-size:28px;margin-top:30px">{escape(title)}</h2>{rows}'
    body = f"""
<style>{PROTECT_STYLE}</style>
<section class="hero" style="padding-bottom:12px">
  <p><span class="chip">Protection checkup</span></p>
  <h1>Protect what you've built.</h1>
  <p class="lead">A few one-time steps keep a scam, a stolen identity or a bad month from undoing your hard work.
  Tick each one as you finish it.</p>
  <p class="note">Your ticks are kept only in this browser, on this device. We never ask for passwords or account numbers.</p>
</section>

<section class="card" style="display:flex;flex-wrap:wrap;gap:24px;align-items:center">
  <div><span class="note">Protected so far</span><br><b class="big" id="pc-count">0 of {total}</b></div>
  <div style="flex:1 1 260px"><div class="bar"><span id="pc-bar" style="width:0"></span></div>
  <p class="note" id="pc-msg" style="margin:6px 0 0">Start with any step. Each one makes you a little safer.</p></div>
</section>

<section>{sections}</section>

<section class="center" style="padding:40px 0">
  <p><button class="btn secondary" type="button" id="pc-clear">Clear my ticks from this browser</button></p>
  <p class="note">Going through a hard money moment right now? <a href="/first-aid">Start with money first aid</a>.</p>
</section>

<script>
(function () {{
  var KEY = "earned100.protect.v1";
  var state = {{}};
  try {{ state = JSON.parse(localStorage.getItem(KEY) || "{{}}") || {{}}; }} catch (e) {{ state = {{}}; }}
  var rows = Array.prototype.slice.call(document.querySelectorAll(".check-item"));
  function save() {{ try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch (e) {{}} }}
  function paint() {{
    var done = 0, counted = 0;
    rows.forEach(function (row) {{
      var s = state[row.getAttribute("data-id")];
      row.querySelector(".pc-done").checked = s === "done";
      row.querySelector(".pc-na").checked = s === "na";
      row.querySelector(".pc-done").disabled = s === "na";
      row.classList.toggle("done", s === "done");
      row.classList.toggle("na", s === "na");
      if (s !== "na") counted++;
      if (s === "done") done++;
    }});
    document.getElementById("pc-count").textContent = done + " of " + counted;
    document.getElementById("pc-bar").style.width = (counted ? Math.round(100 * done / counted) : 0) + "%";
    document.getElementById("pc-msg").textContent =
      done === 0 ? "Start with any step. Each one makes you a little safer." :
      done < counted ? "Nice work. Every step you finish closes a door to trouble." :
      "Every step done. Come back once a year to check it's all still true.";
  }}
  rows.forEach(function (row) {{
    var id = row.getAttribute("data-id");
    row.querySelector(".pc-done").addEventListener("change", function (e) {{
      if (e.target.checked) {{ state[id] = "done"; }} else {{ delete state[id]; }}
      save(); paint();
    }});
    row.querySelector(".pc-na").addEventListener("change", function (e) {{
      if (e.target.checked) {{ state[id] = "na"; }} else {{ delete state[id]; }}
      save(); paint();
    }});
  }});
  document.getElementById("pc-clear").addEventListener("click", function () {{
    state = {{}};
    try {{ localStorage.removeItem(KEY); }} catch (e) {{}}
    paint();
  }});
  paint();
}})();
</script>
"""
    return layout("Protection checkup | Earned100", body,
                  "A free checklist to protect your money: two-step sign-in, a credit freeze, insurance, beneficiaries and scam-proofing.")


# ---- Learn library ---------------------------------------------------------
from app import learn as _learn

LEARN_STYLE = """
.guide { max-width: 720px; }
.guide h1 { font-size: clamp(34px, 5vw, 52px); line-height: 1.1; margin: 8px 0 14px; }
.guide h2 { font-size: 28px; margin: 34px 0 10px; }
.guide p, .guide li { font-size: 18px; line-height: 1.7; color: var(--body); }
.guide li { margin: 6px 0; }
.guide .tool { background: var(--soft); border-radius: 16px; padding: 16px 20px; margin: 22px 0; }
.guide .tool a { font-weight: 600; }
.topic-chip { display:inline-block; background: var(--sand); color: var(--body); font-size: 14px; font-weight: 600; padding: 6px 12px; border-radius: 999px; }
"""


def _guide_card(g):
    return (f'<div class="card"><p style="margin:0 0 6px"><span class="topic-chip">{escape(g["topic"])}</span> '
            f'<span class="note">{int(g["minutes"])} min read</span></p>'
            f'<h3><a href="/learn/{escape(g["slug"])}" style="color:var(--ink);text-decoration:none">{escape(g["title"])}</a></h3>'
            f'<p>{escape(g["summary"])}</p>'
            f'<p><a href="/learn/{escape(g["slug"])}">Read the guide</a></p></div>')


def learn_index_page():
    sections = ""
    for topic in _learn.TOPICS:
        guides = [g for g in _learn.GUIDES if g["topic"] == topic]
        if guides:
            sections += (f'<h2 style="font-size:28px;margin-top:34px">{escape(topic)}</h2>'
                         f'<div class="grid">{"".join(_guide_card(g) for g in guides)}</div>')
    body = f"""
<style>{LEARN_STYLE}</style>
<section class="hero" style="padding-bottom:12px">
  <p><span class="chip">Learn</span></p>
  <h1>Money, in plain words.</h1>
  <p class="lead">Short guides to the steps that move your score: saving, budgeting, paying down debt, and protecting what you've built.
  Each one takes a few minutes and ends with a free tool to try.</p>
</section>
<section>{sections}</section>
<section class="center" style="padding:48px 0">
  <h2>See where you stand</h2>
  <p class="lead">Your free score shows which of these steps is worth the most for you.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>
"""
    return layout("Learn: plain-language money guides | Earned100", body,
                  "Free, plain-language guides to emergency funds, budgeting, paying off debt, credit reports, credit freezes and spotting scams.")


def _guide_block(kind, value):
    if kind == "p":
        return f"<p>{escape(value)}</p>"
    if kind == "h2":
        return f"<h2>{escape(value)}</h2>"
    if kind in ("ul", "ol"):
        return f"<{kind}>" + "".join(f"<li>{escape(i)}</li>" for i in value) + f"</{kind}>"
    if kind == "tool":
        href, words = value
        return f'<div class="tool"><a href="{escape(href)}">{escape(words)}</a></div>'
    return ""


def learn_guide_page(guide):
    body_html = "".join(_guide_block(kind, value) for kind, value in guide["body"])
    more = "".join(_guide_card(g) for g in _learn.related(guide))
    body = f"""
<style>{LEARN_STYLE}</style>
<article class="guide" style="padding-top:28px">
  <p><a href="/learn">Learn</a> &middot; <span class="topic-chip">{escape(guide["topic"])}</span>
  <span class="note">{int(guide["minutes"])} min read</span></p>
  <h1>{escape(guide["title"])}</h1>
  <p class="lead" style="font-size:20px">{escape(guide["summary"])}</p>
  {body_html}
  <p class="note" style="margin-top:30px">This guide is general financial education, not personalized advice.
  For advice about your situation, talk with a qualified professional.</p>
</article>
<section class="promise">
  <h2>Put it into practice</h2>
  <p>Take the free 2-minute assessment to see your score and the next small step worth the most points for you.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>
<section>
  <h2>Keep learning</h2>
  <div class="grid">{more}</div>
</section>
"""
    return layout(f'{guide["title"]} | Earned100', body, guide["summary"])


def learn_missing_page():
    body = """
<section class="center" style="padding:60px 0">
  <h1>That guide isn't here</h1>
  <p class="lead">It may have moved. Every guide is listed in the Learn library.</p>
  <p><a class="btn" href="/learn">Go to the Learn library</a></p>
</section>
"""
    return layout("Guide not found | Earned100", body)


def sitemap_xml(site):
    urls = "".join(f"<url><loc>{escape(site + path)}</loc></url>" for path in _learn.PUBLIC_PATHS)
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>")


def robots_txt(site):
    private = ["/account", "/signin", "/my-goals", "/my-bills", "/scores", "/checkin", "/plan",
               "/wins/review", "/wins/new", "/reminders"]
    lines = ["User-agent: *"] + [f"Disallow: {p}" for p in private] + ["", f"Sitemap: {site}/sitemap.xml", ""]
    return "\n".join(lines)


def wins_page(posts, signed_in=False):
    share = ('<a class="btn" href="/wins/new">Share a win</a>' if signed_in
             else '<a class="btn" href="/signin">Sign in to share a win</a>')
    def extras(p):
        report = _report_button(f'/wins/{int(p["id"])}/report') if signed_in else ""
        return _cheer_bar(p, signed_in, p.get("cheered", False)) + report
    cards = "".join(_win_card(p, extras(p)) for p in posts) or (
        '<div class="card"><p>No wins posted yet. Yours could be the first.</p></div>')
    body = f"""
<section>
  <h1>Wins wall</h1>
  <p class="lead">Real people, real progress. Every step counts, and everyone here is rooting for you.</p>
  <p>{share}</p>
</section>
<section>{cards}</section>
<p class="note">Posts are members' own stories, not financial advice. We review every post and reply before it shows.
<a href="/community-rules">Community rules</a></p>
"""
    return layout("Earned100 wins wall", body,
                  "Real progress from Earned100 members: small wins, milestones and lessons learned.")


def win_form_page(error=None, values=None):
    v = values or {}
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    box = 'style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    types = "".join(
        f'<label class="opt"><input type="radio" name="post_type" value="{key}" required'
        f'{" checked" if v.get("post_type") == key else ""}><strong>{escape(label)}</strong>'
        f' <span class="note">{escape(hint)}</span></label>'
        for key, (label, hint) in _wins.POST_TYPES.items())
    levels = '<option value="">Don\'t show my level</option>' + "".join(
        f'<option{" selected" if v.get("level") == name else ""}>{escape(name)}</option>'
        for name in _wins.level_names())
    body = f"""
<section style="max-width:680px">
  <h1>Share a win</h1>
  <p>Big or small, every step forward is worth celebrating. Share what you did and how it felt.
  You don't need dollar amounts. Your level says how far you've come.</p>
  {err}
  <form action="/wins" method="post">
    <fieldset><legend>What kind of post?</legend>{types}</fieldset>
    <p><label>Title<br><input name="title" required maxlength="{_wins.MAX_TITLE}" value="{escape(v.get("title", ""))}" {box}></label></p>
    <p><label>Your story<br><textarea name="body" required maxlength="{_wins.MAX_BODY}" rows="7" {box}>{escape(v.get("body", ""))}</textarea></label></p>
    <p><label>Name to show (one first name or nickname)<br><input name="display_name" required maxlength="{_wins.MAX_NAME}" value="{escape(v.get("display_name", ""))}" {box}></label></p>
    <p><label>Your level (optional)<br><select name="level" {box}>{levels}</select></label></p>
    <p class="note">Please leave out contact details, usernames, links, where you live or go to school, your age
    and account numbers. We review each post before it shows, and you can delete it any time from your account page.
    <a href="/community-rules">Community rules</a></p>
    <button class="btn" type="submit">Send for review</button>
  </form>
</section>
"""
    return layout("Share a win", body)


def _reply_card(r, mine=False, actions="", can_report=False):
    text = "<br>".join(escape(line) for line in r["body"].split("\n"))
    delete = (f'<form action="/wins/replies/{int(r["id"])}/delete" method="post" style="display:inline">'
              '<button type="submit" class="btn secondary" style="padding:4px 12px;font-size:14px">Delete</button></form>'
              if mine else "")
    pending = ' · <em>waiting for review</em>' if r.get("status") == "pending" else ""
    if can_report and not mine and r.get("status") == "approved":
        delete += _report_button(f'/wins/replies/{int(r["id"])}/report')
    return f"""
<div class="card" style="margin:0 0 10px 24px;padding:16px">
  <p class="note" style="margin:0 0 4px">{escape(r["display_name"])} · {_date(r["created_at"])}{pending}</p>
  <p style="margin:0 0 6px">{text}</p>
  {delete}{actions}
</div>
"""


def win_detail_page(post, replies, signed_in=False, cheered=False, my_user_id=None,
                    error=None, values=None):
    v = values or {}
    box = 'style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    shown = "".join(_reply_card(r, mine=(my_user_id is not None and r.get("user_id") == my_user_id),
                                can_report=signed_in)
                    for r in replies) or '<p class="note" style="margin-left:24px">No replies yet. Be the first to cheer them on.</p>'
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    ideas = "".join(f"<li>{escape(i)}</li>" for i in _wins.REPLY_IDEAS)
    if signed_in:
        form = f"""
<section class="card" id="reply">
  <h2>Add an encouraging reply</h2>
  <p>A few kind words go a long way. Some ideas:</p>
  <ul>{ideas}</ul>
  {err}
  <form action="/wins/{int(post["id"])}/replies" method="post">
    <p><label>Your reply<br><textarea name="body" required maxlength="{_wins.MAX_REPLY}" rows="4" {box}>{escape(v.get("body", ""))}</textarea></label></p>
    <p><label>Name to show (one first name or nickname)<br><input name="display_name" required maxlength="{_wins.MAX_NAME}" value="{escape(v.get("display_name", ""))}" {box}></label></p>
    <p class="note">Every reply is reviewed before it shows. Please keep contact details, usernames,
    links and where you live or go to school out of it. <a href="/community-rules">Community rules</a></p>
    <button class="btn" type="submit">Send my reply</button>
  </form>
</section>
"""
    else:
        form = '<section class="card"><p><a class="btn" href="/signin">Sign in to reply</a></p></section>'
    body = f"""
<p><a href="/wins">&larr; All wins</a></p>
{_win_card(post, _cheer_bar(post, signed_in, cheered, link=False)
           + (_report_button(f'/wins/{int(post["id"])}/report') if signed_in else ""))}
<section><h2>Replies</h2>{shown}</section>
{form}
"""
    return layout(f'{post["title"]} | Earned100 wins', body)


def reply_sent_page(post_id):
    body = f"""
<section class="center">
  <h1>Thank you for the encouragement</h1>
  <p>Your reply will show under the post once it's reviewed.</p>
  <p><a class="btn" href="/wins/{int(post_id)}">Back to the post</a></p>
</section>
"""
    return layout("Thanks for your reply", body)


def win_sent_page():
    body = """
<section class="center">
  <h1>Thanks for sharing</h1>
  <p>Your post will show on the wins wall once it's reviewed. You can see where it stands on your account page.</p>
  <p><a class="btn" href="/account">Go to my account</a></p>
</section>
"""
    return layout("Thanks for sharing", body)


def win_review_page(posts, replies=None):
    def actions(p):
        return f"""
  <form action="/wins/{int(p["id"])}/approve" method="post" style="display:inline"><button class="btn" type="submit">Approve</button></form>
  <form action="/wins/{int(p["id"])}/decline" method="post" style="display:inline;margin-left:8px"><button class="btn secondary" type="submit">Decline</button></form>
"""
    cards = "".join(_win_card(p, actions(p)) for p in posts) or (
        '<div class="card"><p>No posts waiting.</p></div>')

    def reply_actions(r):
        rid = int(r["id"])
        return f"""
  <p class="note" style="margin:6px 0">Reply to: <a href="/wins/{int(r["post_id"])}">{escape(r.get("post_title", "a post"))}</a></p>
  <form action="/wins/replies/{rid}/approve" method="post" style="display:inline"><button class="btn" type="submit">Approve</button></form>
  <form action="/wins/replies/{rid}/decline" method="post" style="display:inline;margin-left:8px"><button class="btn secondary" type="submit">Decline</button></form>
"""
    reply_cards = "".join(_reply_card(r, actions=reply_actions(r)) for r in (replies or [])) or (
        '<div class="card"><p>No replies waiting.</p></div>')
    body = f"""
<section>
  <h1>Waiting for review</h1>
  <p>Approve to show it on the wins wall, or decline to keep it off.</p>
</section>
<section><h2>Posts</h2>{cards}</section>
<section><h2>Replies</h2>{reply_cards}</section>
"""
    return layout("Review wins", body)


def _my_posts(posts):
    if not posts:
        return '<p>You haven\'t shared a win yet. <a href="/wins/new">Share your first one</a>.</p>'
    status_text = {"pending": "Waiting for review", "approved": "On the wins wall", "declined": "Not shown"}
    rows = "".join(
        f'<li><strong>{escape(p["title"])}</strong> · {escape(status_text.get(p["status"], p["status"]))}'
        f'<form action="/wins/{int(p["id"])}/delete" method="post" style="display:inline;margin-left:10px">'
        f'<button type="submit" class="btn secondary" style="padding:4px 12px;font-size:14px">Delete</button></form></li>'
        for p in posts)
    return f"<ul>{rows}</ul>"



# ---- Weekly check-in -----------------------------------------------------------

from app import checkins as _checkins


def _checkin_card(summary):
    """The check-in panel on the account page. summary has this_week (a check-in
    dict or None), streak and recent (a list of past check-ins)."""
    if summary is None:
        return ""
    this_week = summary.get("this_week")
    streak = int(summary.get("streak", 0))
    streak_text = (f"{streak} week{'s' if streak != 1 else ''} in a row" if streak else "Start your streak this week")
    if this_week:
        step = _checkins.STEPS.get(this_week["step"], "")
        top = f"""<p>You've checked in this week. Your step for the week ahead:</p>
  <p class="big" style="font-size:24px">{escape(step)}</p>
  <p><a class="btn secondary" href="/checkin">Update this week's check-in</a></p>"""
    else:
        top = """<p>Take 5 minutes to look back on your week and pick one small step for the next.</p>
  <p><a class="btn" href="/checkin">Do this week's check-in</a></p>"""
    recent = summary.get("recent") or []
    rows = "".join(
        f'<li>Week of {escape(_week_label(c["week_start"]))}: '
        f'{escape(_checkins.SPENDING.get(c["spending"], ""))} · {escape(_checkins.STEPS.get(c["step"], ""))}</li>'
        for c in recent)
    history = f'<details><summary>Your past weeks</summary><ul>{rows}</ul></details>' if rows else ""
    return f"""
<section class="promise">
  <h2>Your weekly check-in</h2>
  <p class="note">{escape(streak_text)}</p>
  {top}
  {history}
</section>
"""


def _week_label(iso):
    from datetime import date
    d = date.fromisoformat(iso)
    return d.strftime("%b %d").replace(" 0", " ")


def checkin_page(values=None, error=None, week_label=""):
    v = values or {}
    err = f'<p class="error">{escape(error)}</p>' if error else ""

    def radios(name, options):
        return "".join(
            f'<label class="opt"><input type="radio" name="{name}" value="{key}" required'
            f'{" checked" if v.get(name) == key else ""}>{escape(label)}</label>'
            for key, label in options.items())

    box = 'style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    body = f"""
<section style="max-width:680px">
  <h1>Your weekly check-in</h1>
  <p>Week of {escape(week_label)}. Five minutes, no judgment. Just an honest look back and one small step forward.</p>
  {err}
  <form action="/checkin" method="post">
    <fieldset><legend>How did spending go this week?</legend>{radios("spending", _checkins.SPENDING)}</fieldset>
    <fieldset><legend>Did you put anything toward savings or debt?</legend>{radios("saved", _checkins.SAVED)}</fieldset>
    <fieldset><legend>How are you feeling about money?</legend>{radios("feeling", _checkins.FEELING)}</fieldset>
    <fieldset><legend>Pick one small step for next week</legend>{radios("step", _checkins.STEPS)}</fieldset>
    <p><label>A private note to yourself (optional)<br>
      <textarea name="note" maxlength="{_checkins.MAX_NOTE}" rows="3" {box}>{escape(v.get("note", ""))}</textarea></label></p>
    <p class="note">Your check-ins are private. Only you can see them, and they never appear on the wins wall.</p>
    <button class="btn" type="submit">Save my check-in</button>
  </form>
  <form action="/checkin/delete" method="post" style="margin-top:28px">
    <p class="note">Want a clean slate? This deletes every check-in you've saved.
    <button type="submit" style="background:none;border:0;color:var(--blue);text-decoration:underline;cursor:pointer;font-size:15px;padding:0">Delete all my check-ins</button></p>
  </form>
</section>
"""
    return layout("Weekly check-in", body)


def checkins_deleted_page():
    body = """
<section class="center">
  <h1>Your check-ins are deleted</h1>
  <p>Every check-in you saved is gone. You can start fresh any time.</p>
  <p><a class="btn" href="/account">Back to my account</a></p>
</section>
"""
    return layout("Check-ins deleted", body)


def checkin_done_page(checkin, lines):
    step = _checkins.STEPS.get(checkin["step"], "")
    notes = "".join(f"<p>{escape(line)}</p>" for line in lines)
    body = f"""
<section class="center" style="max-width:640px;margin:0 auto">
  <h1>Thanks for checking in</h1>
  {notes}
  <div class="card" style="margin:22px 0">
    <p class="note" style="margin:0">Your step for next week</p>
    <p class="big" style="font-size:26px">{escape(step)}</p>
  </div>
  <p><a class="btn" href="/account">Back to my account</a>
  <a class="btn secondary" href="/wins">See the wins wall</a></p>
</section>
"""
    return layout("Thanks for checking in", body)



# ---- Saved score history ---------------------------------------------------------

from app import history as _history


def _score_tile(scores):
    if not scores:
        return ('<div class="card"><h3>Your score</h3><p>Take the assessment, then save your score '
                'to start your history.</p><p><a class="btn" href="/assessment">Take the assessment</a></p></div>')
    latest = scores[0]
    return f"""<div class="card"><h3>Your score</h3>
    <p class="big">{int(latest["score"])}<span class="note" style="font-size:16px"> / 100 · {escape(latest["level"])}</span></p>
    <p class="note">{escape(_history.change_text(scores))}</p>
    <p><a class="btn" href="/scores">See my progress</a></p></div>"""


def scores_page(scores):
    chart = _history.chart_svg(scores)
    chart_html = f'<div class="card">{chart}</div>' if chart else (
        '<p class="note">Save one more score, about a month from now, and your progress line will appear here.</p>')
    rows = "".join(
        f"""<tr><td>{escape(_history._short(sc["saved_on"]))}, {escape(sc["saved_on"][:4])}</td>
<td><strong>{int(sc["score"])}</strong></td><td>{escape(sc["level"])}</td>
<td><form action="/scores/{int(sc["id"])}/delete" method="post" style="margin:0">
<button type="submit" style="background:none;border:0;color:var(--blue);text-decoration:underline;cursor:pointer;font-size:15px;padding:0">Delete</button></form></td></tr>"""
        for sc in scores)
    table = (f'<table class="compare"><tr><th>Date</th><th>Score</th><th>Level</th><th></th></tr>{rows}</table>'
             if rows else '<p>You haven\'t saved a score yet.</p>')
    areas = ""
    if scores:
        parts = _history.parts_from_json(scores[0].get("parts", "{}"))
        prev = _history.parts_from_json(scores[1].get("parts", "{}")) if len(scores) > 1 else {}
        cells = []
        for name in _history.AREA_NAMES:
            if name not in parts:
                continue
            delta = ""
            if name in prev and parts[name] != prev[name]:
                d = parts[name] - prev[name]
                delta = f' <span class="note">({"+" if d > 0 else ""}{_fmt(d)})</span>'
            cells.append(f"<li>{escape(name)}: <strong>{_fmt(parts[name])}</strong>{delta}</li>")
        areas = f"<h2>Your latest score by area</h2><ul>{''.join(cells)}</ul>"
    body = f"""
<section>
  <h1>Your progress</h1>
  <p class="lead">{escape(_history.change_text(scores))}</p>
  {chart_html}
</section>
<section>{areas}</section>
<section>
  <h2>Saved scores</h2>
  {table}
  <p><a class="btn" href="/assessment">Take the assessment</a></p>
  <form action="/scores/delete-all" method="post" style="margin-top:20px">
    <p class="note">Want a clean slate?
    <button type="submit" style="background:none;border:0;color:var(--blue);text-decoration:underline;cursor:pointer;font-size:15px;padding:0">Delete all my saved scores</button></p>
  </form>
</section>
"""
    return layout("Your Earned100 progress", body)


def score_saved_page(score, level):
    body = f"""
<section class="center">
  <h1>Your score is saved</h1>
  <p class="big">{int(score)}</p>
  <p><span class="level">{escape(level)}</span></p>
  <p>Come back in about a month to save your next one and see how far you've come.</p>
  <p><a class="btn" href="/scores">See my progress</a></p>
</section>
"""
    return layout("Score saved", body)



# ---- Savings goals -----------------------------------------------------------------

from app import goals as _goals


def _goals_tile(goals):
    if goals is None:
        return ""
    active = [g for g in goals if not g.get("completed_on")]
    if not active:
        return ('<div class="card"><h3>Savings goals</h3><p>Set a goal, like a $1,000 emergency fund, '
                'and watch your progress grow.</p><p><a class="btn" href="/my-goals">Set a goal</a></p></div>')
    g = active[0]
    pct = _goals.percent(g["saved_cents"], g["target_cents"])
    more = f'<p class="note">and {len(active) - 1} more</p>' if len(active) > 1 else ""
    return f"""<div class="card"><h3>Savings goals</h3>
    <p><strong>{escape(g["name"])}</strong>: {pct}%</p>
    <div class="bar"><span style="width:{pct}%"></span></div>{more}
    <p><a class="btn" href="/my-goals">See my goals</a></p></div>"""


def _goal_card(g, today):
    gid = int(g["id"])
    pct = _goals.percent(g["saved_cents"], g["target_cents"])
    done = bool(g.get("completed_on"))
    small = 'style="background:none;border:0;color:var(--blue);text-decoration:underline;cursor:pointer;font-size:15px;padding:0"'
    box = 'style="width:140px;padding:10px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    add = "" if done else f"""
  <form action="/my-goals/{gid}/add" method="post" style="margin:12px 0 0">
    <label>Add to this goal <input name="amount" inputmode="decimal" placeholder="$50" required {box}></label>
    <button class="btn" type="submit" style="padding:10px 18px;font-size:15px">Add</button>
  </form>
  <p class="note" style="margin:6px 0 0">Took money out? Enter it with a minus sign, like -20.</p>"""
    share = ('<p><a href="/wins/new">Share this win on the wins wall</a> '
             '<span class="note">(no amounts needed)</span></p>' if done else "")
    return f"""
<div class="card" style="margin-bottom:16px">
  <p class="note" style="margin:0">{escape(_goals.KINDS.get(g["kind"], "Goal"))}{" · Reached!" if done else ""}</p>
  <h3>{escape(g["name"])}</h3>
  <p style="margin:4px 0"><strong>{_goals.dollars(g["saved_cents"])}</strong> of {_goals.dollars(g["target_cents"])} · {pct}%</p>
  <div class="bar" style="height:14px"><span style="width:{pct}%"></span></div>
  <p>{escape(_goals.plan_line(g, today))}</p>
  {share}{add}
  <form action="/my-goals/{gid}/delete" method="post" style="margin:12px 0 0">
    <button type="submit" {small}>Delete this goal</button>
  </form>
</div>"""


def goals_page(goals, today, error=None, values=None):
    v = values or {}
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    active = [g for g in goals if not g.get("completed_on")]
    reached = [g for g in goals if g.get("completed_on")]
    cards = "".join(_goal_card(g, today) for g in active) or (
        '<p>No goals yet. Start with one small, clear goal below.</p>')
    reached_html = ("<h2>Goals you've reached</h2>" + "".join(_goal_card(g, today) for g in reached)
                    if reached else "")
    box = 'style="width:100%;max-width:360px;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    kinds = "".join(
        f'<label class="opt"><input type="radio" name="kind" value="{k}" required'
        f'{" checked" if v.get("kind") == k else ""}>{escape(label)}</label>'
        for k, label in _goals.KINDS.items())
    if len(active) >= _goals.MAX_ACTIVE:
        form = (f'<p class="note">You have {_goals.MAX_ACTIVE} goals going. Finish or delete one to add another. '
                'Focusing on a few at a time works best.</p>')
    else:
        form = f"""
  <form action="/my-goals" method="post">
    <fieldset><legend>What kind of goal?</legend>{kinds}</fieldset>
    <p><label>Name it (optional)<br><input name="name" maxlength="{_goals.MAX_NAME}" placeholder="Like: Car repair fund" value="{escape(v.get("name", ""))}" {box}></label></p>
    <p><label>Target amount<br><input name="target" inputmode="decimal" placeholder="$1,000" required value="{escape(v.get("target", ""))}" {box}></label></p>
    <p><label>Target date (optional)<br><input type="date" name="target_date" value="{escape(v.get("target_date", ""))}" {box}></label></p>
    <button class="btn" type="submit">Set my goal</button>
  </form>"""
    body = f"""
<section>
  <h1>Your savings goals</h1>
  <p class="lead">Name what you're working toward, then add to it as you go. Every amount counts.</p>
  {err}
  {cards}
</section>
<section class="promise">
  <h2>Set a new goal</h2>
  {form}
  <p class="note">Your goals are private. Only you can see them.</p>
</section>
<section>{reached_html}</section>
"""
    return layout("Your savings goals", body)


def goal_reached_page(goal):
    body = f"""
<section class="center" style="max-width:640px;margin:0 auto">
  <h1>You reached your goal!</h1>
  <p class="big">{escape(goal["name"])}</p>
  <p>{_goals.dollars(goal["target_cents"])} saved. That's real, steady work, and it's worth celebrating.</p>
  <p><a class="btn" href="/wins/new">Share this win</a>
  <a class="btn secondary" href="/my-goals">Back to my goals</a></p>
  <p class="note">On the wins wall you can share what you did without any amounts.</p>
</section>
"""
    return layout("Goal reached", body)



# ---- Bill due-date tracker --------------------------------------------------
from app import bills as _bills

_BILL_TONE = {"late": "#FBEFE6", "today": "#FDF3DD", "soon": "#FDF3DD", "later": "#FFFFFF", "paid": "#E6F1E9"}
_BILL_TAG = {"late": "Past due", "today": "Due today", "soon": "Due soon", "later": "Coming up", "paid": "Paid"}


def _bills_tile(bills, today=None):
    if bills is None:
        return ""
    if not bills:
        return ('<div class="card"><h3>Bills</h3><p>List your monthly bills and see what\'s due next, so nothing '
                'slips by.</p><p><a class="btn" href="/my-bills">Add my bills</a></p></div>')
    from datetime import date as _date
    s = _bills.summary(bills, today or _date.today())
    line = (f'{s["late"]} past due' if s["late"] else
            f'{s["soon"]} due this week' if s["soon"] else "Nothing due this week")
    return f"""<div class="card"><h3>Bills</h3><p><strong>{escape(line)}</strong></p>
    <p class="note">{s["count"]} bill{"s" if s["count"] != 1 else ""} tracked</p>
    <p><a class="btn" href="/my-bills">See my bills</a></p></div>"""


def _bill_row(b, today):
    bid = int(b["id"])
    st = _bills.status(b, today)["state"]
    amount = _bills.dollars(b["amount_cents"]) if b["amount_cents"] else "Amount varies"
    auto = " · Autopay" if b.get("autopay") else ""
    small = 'style="background:none;border:0;color:var(--blue);text-decoration:underline;cursor:pointer;font-size:15px;padding:0"'
    if st == "paid":
        toggle = f'<form action="/my-bills/{bid}/paid" method="post" style="display:inline"><input type="hidden" name="paid" value="0"><button type="submit" {small}>Undo paid</button></form>'
    else:
        toggle = f'<form action="/my-bills/{bid}/paid" method="post" style="display:inline"><input type="hidden" name="paid" value="1"><button class="btn" type="submit" style="padding:8px 16px;font-size:15px">Mark paid</button></form>'
    return f"""
<div class="card" style="margin-bottom:12px;background:{_BILL_TONE[st]};display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between">
  <div style="flex:1 1 260px">
    <p class="note" style="margin:0">{_BILL_TAG[st]}{auto}</p>
    <h3 style="margin:2px 0">{escape(b["name"])} <span style="font-family:Inter,sans-serif;font-size:17px;font-weight:600;color:var(--body)">{amount}</span></h3>
    <p style="margin:0">{escape(_bills.status_line(b, today))}</p>
  </div>
  <div style="display:flex;gap:16px;align-items:center">{toggle}
    <form action="/my-bills/{bid}/delete" method="post" style="display:inline"><button type="submit" {small}>Delete</button></form>
  </div>
</div>"""


def _bill_reminder_box(box):
    """Plus bill reminders: a setting for Plus members, a short note for
    others when Plus is on, and nothing while Plus is hidden."""
    if not box:
        return ""
    if not box.get("plus"):
        return """<section class="card">
  <h3>Bill reminder emails</h3>
  <p>Earned100 Plus can email you a few days before each bill is due. Plus is coming soon, and every tool here stays free.</p>
</section>"""
    on = box.get("enabled")
    days = box.get("days", 3)
    opts = "".join(f'<option value="{d}"{" selected" if d == days else ""}>{d} day{"s" if d != 1 else ""} before</option>'
                   for d in (1, 3, 5, 7))
    state = (f"On. We'll email you {days} day{'s' if days != 1 else ''} before each unpaid bill is due."
             if on else "Off. Turn them on to get an email before each unpaid bill is due.")
    return f"""<section class="card">
  <h3>Bill reminder emails <span class="note">Plus</span></h3>
  <p>{escape(state)}</p>
  <form action="/my-bills/reminders" method="post" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
    <input type="hidden" name="enabled" value="{"0" if on else "1"}">
    <label>Remind me <select name="days">{opts}</select></label>
    <button class="btn" type="submit">{"Turn reminders off" if on else "Turn reminders on"}</button>
  </form>
  <p class="note">Emails list each bill's name, amount and due date, and go only to you. Bills you mark paid are skipped.</p>
</section>"""


def bills_page(bills, today, error=None, values=None, reminders=None):
    v = values or {}
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    rows = "".join(_bill_row(b, today) for b in _bills.sort_bills(bills, today)) or (
        "<p>No bills yet. Add your first one below, like rent, phone or a card payment.</p>")
    s = _bills.summary(bills, today)
    varies = (f'<p class="note" style="margin:6px 0 0">Plus {s["varies"]} bill{"s" if s["varies"] != 1 else ""} '
              f'where the amount varies.</p>' if s["varies"] else "")
    totals = "" if not bills else f"""
<section class="card" style="display:flex;flex-wrap:wrap;gap:28px;align-items:center">
  <div><span class="note">Bills this month</span><br><b class="big">{_bills.dollars(s["total"])}</b></div>
  <div><span class="note">Paid so far</span><br><b style="font-family:var(--serif);font-size:26px">{_bills.dollars(s["paid"])}</b></div>
  <div><span class="note">Still to pay</span><br><b style="font-family:var(--serif);font-size:26px">{_bills.dollars(s["left"])}</b></div>
  <div style="flex:1 1 200px">{varies}</div>
</section>"""
    box = 'style="width:100%;max-width:360px;padding:12px;border:1px solid var(--line);border-radius:10px;font-size:16px"'
    days = "".join(f'<option value="{d}"{" selected" if str(v.get("due_day", "")) == str(d) else ""}>{d}</option>'
                   for d in range(1, 32))
    if len(bills) >= _bills.MAX_BILLS:
        form = f'<p class="note">You\'re tracking {_bills.MAX_BILLS} bills, which is the most for now. Delete one to add another.</p>'
    else:
        form = f"""
  <form action="/my-bills" method="post">
    <p><label>Bill name<br><input name="name" maxlength="{_bills.MAX_NAME}" required placeholder="Like: Rent, Phone, Car payment" value="{escape(v.get("name", ""))}" {box}></label></p>
    <p><label>Amount (optional)<br><input name="amount" inputmode="decimal" placeholder="$85" value="{escape(v.get("amount", ""))}" {box}></label></p>
    <p><label>Due on day<br><select name="due_day" required {box}><option value="">Pick a day</option>{days}</select></label></p>
    <p><label><input type="checkbox" name="autopay" value="1"{" checked" if v.get("autopay") else ""}> This bill is on autopay</label></p>
    <button class="btn" type="submit">Add this bill</button>
  </form>"""
    body = f"""
<section>
  <h1>Your bills</h1>
  <p class="lead">See what's due next, mark bills paid as you go, and never be surprised by a due date again.</p>
  {err}
</section>
{totals}
<section>{rows}</section>
{_bill_reminder_box(reminders)}
<section class="promise">
  <h2>Add a bill</h2>
  {form}
  <p class="note">Your bills are private. Only you can see them. Never enter account numbers or passwords here.</p>
</section>
<section>
  <p class="note">Falling behind? <a href="/first-aid#behind">See money first aid</a> for steps and free help.</p>
</section>
"""
    return layout("Your bills", body)


def budget_page(values=None, result=None, error=None):
    v = values or {}

    def val(k, d=""):
        return escape(str(v.get(k, d)))
    err = f'<p class="error">{escape(error)}</p>' if error else ""
    form = f"""
<section>
  <h1>Budget builder</h1>
  <p class="note">Enter your monthly take-home pay, the amount that reaches your bank after taxes. Add what you spend now
  to see how it compares, or leave those blank. Nothing you enter is saved.</p>
  {err}
  <form method="post" action="/calculators/budget" class="card">
    <div class="field"><label for="pay">Monthly take-home pay ($)</label><input id="pay" name="take_home" inputmode="decimal" value="{val('take_home')}" required></div>
    <p class="note" style="margin:18px 0 8px"><strong>Optional:</strong> what you spend each month now</p>
    <div class="field"><label for="needs">Needs ($)</label><input id="needs" name="needs" inputmode="decimal" value="{val('needs')}"></div>
    <div class="field"><label for="wants">Wants ($)</label><input id="wants" name="wants" inputmode="decimal" value="{val('wants')}"></div>
    <div class="field"><label for="save">Savings and extra debt payments ($)</label><input id="save" name="savings" inputmode="decimal" value="{val('savings')}"></div>
    <button class="btn" type="submit">Build my budget</button>
  </form>
</section>"""
    out = ""
    if result:
        cards = "".join(
            f"""<div class="card"><p class="note" style="margin:0">{r["guide_percent"]}%</p><h3>{escape(r["label"])}</h3>
<p class="big" style="font-size:32px">{_money(r["guide_amount"])}</p><p class="note">{escape(r["examples"])}</p></div>"""
            for r in result["rows"])
        compare = ""
        if result["compared"]:
            rows = "".join(
                f"""<div class="cat-row"><div class="top"><span>{escape(r["label"])}</span>
<span>{_money(r["actual_amount"])} · {r["actual_percent"]}% <span class="note">(guide {r["guide_percent"]}%)</span></span></div>
<div class="bar"><span style="width:{min(100, r["actual_percent"])}%"></span></div></div>"""
                for r in result["rows"])
            notes = "".join(f"<p>{escape(n)}</p>" for n in result["notes"])
            compare = f"""
<section class="card">
  <h2>How your spending compares</h2>
  {rows}
  {notes}
</section>"""
        out = f"""
<section>
  <h2>A starting budget for {_money(result["take_home"])} a month</h2>
  <p class="note">This uses the 50/30/20 guide: about half for needs, 30% for wants and 20% for savings. It's a starting point,
  not a rule. Adjust it to fit your life.</p>
  <div class="grid">{cards}</div>
</section>
{compare}"""
    return layout("Budget builder | Earned100", form + out + CALC_CTA,
                  "Free 50/30/20 budget builder: split your take-home pay into needs, wants and savings, and see how your spending compares. Private, no sign-up.")


# The Key 100 logo: the key's bow is the two zeros of 100 and its blade is
# the 1, with four teeth that grow longer, one per level (Starting,
# Steadying, Building, Thriving). Served at /favicon.svg.
FAVICON_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="4 -3 112 112"><circle cx="30" cy="50" r="15" fill="none" stroke="#1F4D3A" stroke-width="8"></circle><circle cx="54" cy="50" r="15" fill="none" stroke="#1F4D3A" stroke-width="8"></circle><path d="M69 50 H108" stroke="#1F4D3A" stroke-width="9" stroke-linecap="round"></path><rect x="78" y="54" width="6" height="6" rx="2" fill="#B9D8C3"></rect><rect x="86" y="54" width="6" height="11" rx="2" fill="#7FB394"></rect><rect x="94" y="54" width="6" height="16" rx="2" fill="#1F4D3A"></rect><rect x="102" y="54" width="6" height="21" rx="2" fill="#E3A83B"></rect></svg>'


# ---- Earned100 Plus: monthly progress report --------------------------------

from app import report as _report


def _report_tile():
    return ('<div class="card"><h3>Monthly report <span class="note">Plus</span></h3>'
            '<p>Your score, check-ins, goals and bills for the month, with your next three steps.</p>'
            '<p><a class="btn" href="/my-report">See my report</a></p></div>')


def report_locked_page(show_note):
    note = ("<p>Monthly progress reports are part of Earned100 Plus, which is coming soon. "
            "Every free tool stays free.</p>" if show_note else "<p>This page isn't available yet.</p>")
    body = f"""
<section>
  <h1>Monthly report</h1>
  {note}
  <p><a class="btn secondary" href="/account">Back to your account</a></p>
</section>"""
    return layout("Monthly report", body)


def report_page(r, months, email_on):
    lines = "".join(f"<li>{escape(line)}</li>" for line in _report.highlights(r))
    steps = "".join(
        f'<li><strong>{escape(s["area"])}:</strong> {escape(s["text"])}'
        + (f' <a href="{escape(s["link"])}">{escape(s["words"])}</a>' if s["link"] else "")
        + "</li>"
        for s in r["steps"]) or '<li><a href="/assessment">Take the assessment</a> and save your score to get steps made for you.</li>'
    picker = "".join(
        f'<option value="{_report.month_key(y, m)}"{" selected" if _report.month_key(y, m) == r["key"] else ""}>'
        f'{escape(_month_name(m))} {y}</option>' for y, m in months)
    email_state = ("On. We'll email you a short summary on the 1st of each month."
                   if email_on else "Off. Turn it on to get a short summary on the 1st of each month.")
    body = f"""
<section>
  <h1>Your {escape(r["label"])} report</h1>
  <p class="lead">{escape(_report.score_line(r))}</p>
  <form action="/my-report" method="get" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
    <label>Month <select name="month">{picker}</select></label>
    <button class="btn secondary" type="submit">Show</button>
  </form>
</section>
<section class="card">
  <h2>This month at a glance</h2>
  <ul>{lines}</ul>
</section>
<section class="card">
  <h2>Your next three steps</h2>
  <p class="note">From the areas of your newest saved score with the most points still to earn.</p>
  <ol>{steps}</ol>
</section>
<section class="card">
  <h3>Report by email</h3>
  <p>{escape(email_state)}</p>
  <form action="/my-report/email" method="post">
    <input type="hidden" name="enabled" value="{"0" if email_on else "1"}">
    <button class="btn secondary" type="submit">{"Turn report emails off" if email_on else "Turn report emails on"}</button>
  </form>
  <p class="note">The email holds only your score and check-in count, with a link back here. Your report is private to you.</p>
</section>
<section>
  <p class="note">Earned100 offers education and encouragement, not financial advice.</p>
</section>"""
    return layout(f"Your {r['label']} report", body)


def _month_name(m):
    import calendar as _cal
    return _cal.month_name[m]


# ---- Shareable score card ---------------------------------------------------

def card_page(c):
    data = json.dumps({"score": c["score"], "level": c["level"], "step": c["step"],
                       "url": c["url"], "text": c["text"]})
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    title = f"An Earned100 score of {c['score']}: {c['level']}"
    head = f"""<meta property="og:type" content="website">
<meta property="og:title" content="{escape(f"My Earned100 score: {c['score']} out of 100")}">
<meta property="og:description" content="{escape(f"I'm {c['level']}. Get your free financial health score in 2 minutes.")}">
<meta property="og:image" content="{escape(c['image'])}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{escape(c['url'])}">
<meta name="twitter:card" content="summary_large_image">"""
    body = f"""
<section class="center">
  <h1>Earned100 score: {c['score']}</h1>
  <p><span class="level">{escape(c['level'])}</span></p>
  <p>{escape(c['meaning'])}</p>
  <canvas id="card" width="1200" height="630" style="width:100%;max-width:720px;border-radius:16px;border:1px solid var(--line)" aria-label="Score card picture"></canvas>
  <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:14px">
    <button class="btn" type="button" id="share">Share</button>
    <a class="btn secondary" id="download" download="earned100-score.png" href="#">Save picture</a>
    <button class="btn secondary" type="button" id="copy">Copy link</button>
  </div>
  <p id="status" class="note" role="status"></p>
  <p class="note">The card shows only a score and level. No answers, names or email addresses.</p>
</section>
<section class="promise center">
  <h2>Where do you stand?</h2>
  <p>Six questions, about 2 minutes, and nothing to sign up for.</p>
  <p><a class="btn" href="/assessment">Get your free score</a></p>
</section>
<script type="application/json" id="card-data">{data}</script>
<script>
(function () {{
  var d = JSON.parse(document.getElementById("card-data").textContent);
  var cv = document.getElementById("card"), ctx = cv.getContext("2d");
  var status = document.getElementById("status");
  var names = ["Starting", "Steadying", "Building", "Thriving"];
  var shades = ["#B9D8C3", "#7FB394", "#1F4D3A", "#E3A83B"];
  function draw() {{
    ctx.fillStyle = "#FAF6EE"; ctx.fillRect(0, 0, 1200, 630);
    ctx.fillStyle = "#17261F"; ctx.font = "700 56px Fraunces, Georgia, serif";
    ctx.fillText("Earned", 70, 110);
    var w = ctx.measureText("Earned").width;
    ctx.fillStyle = "#B07A1E"; ctx.fillText("100", 70 + w, 110);
    ctx.fillStyle = "#4D5A53"; ctx.font = "500 34px Inter, Arial, sans-serif";
    ctx.fillText("My financial health score", 70, 200);
    ctx.fillStyle = "#1F4D3A"; ctx.font = "700 150px Fraunces, Georgia, serif";
    ctx.fillText(String(d.score), 70, 345);
    var sw = ctx.measureText(String(d.score)).width;
    ctx.fillStyle = "#4D5A53"; ctx.font = "500 40px Inter, Arial, sans-serif";
    ctx.fillText("out of 100  \u00b7  " + d.level, 90 + sw, 345);
    for (var i = 0; i < 4; i++) {{
      var x = 70 + i * 264;
      ctx.fillStyle = i <= d.step ? shades[i] : "#ECE6D8";
      ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x, 420, 250, 22, 11) : ctx.rect(x, 420, 250, 22); ctx.fill();
      ctx.fillStyle = i === d.step ? "#17261F" : "#6B7770";
      ctx.font = (i === d.step ? "700" : "500") + " 26px Inter, Arial, sans-serif";
      ctx.fillText(names[i], x, 482);
    }}
    ctx.fillStyle = "#17261F"; ctx.font = "500 28px Inter, Arial, sans-serif";
    ctx.fillText("Get your free score in 2 minutes at earned100.com", 70, 575);
    document.getElementById("download").href = cv.toDataURL("image/png");
  }}
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(draw, draw);
  document.getElementById("copy").addEventListener("click", function () {{
    if (navigator.clipboard) {{
      navigator.clipboard.writeText(d.url).then(function () {{ status.textContent = "Link copied."; }},
        function () {{ status.textContent = "Copy this link: " + d.url; }});
    }} else {{ status.textContent = "Copy this link: " + d.url; }}
  }});
  document.getElementById("share").addEventListener("click", function () {{
    if (!navigator.share) {{ status.textContent = "Sharing isn't available here. Save the picture or copy the link instead."; return; }}
    cv.toBlob(function (blob) {{
      var file = blob ? new File([blob], "earned100-score.png", {{type: "image/png"}}) : null;
      var payload = {{title: "My Earned100 score", text: d.text, url: d.url}};
      if (file && navigator.canShare && navigator.canShare({{files: [file]}})) payload.files = [file];
      navigator.share(payload).catch(function () {{}});
    }}, "image/png");
  }});
}})();
</script>"""
    return layout(title, body, f"An Earned100 financial health score of {c['score']} out of 100. Get your own free score in 2 minutes.", head)
