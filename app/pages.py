"""HTML for the public pages: home, assessment, results and privacy.

Plain Python with no dependencies, so the pages can be tested on their own.
All dynamic text is escaped.
"""

from html import escape

from app.scoring import CATEGORIES, LEVELS

CONTACT_EMAIL = "hello@earned100.com"

DISCLAIMER = (
    "Earned100 is an educational tool, not financial, tax or legal advice. "
    "For advice about your situation, talk with a qualified professional."
)

STYLE = """
:root {
  --navy: #12365a; --blue: #1f4e79; --green: #1e8e5a; --gold: #f2b134;
  --ink: #1d2733; --muted: #5b6878; --line: #e3e8ef; --bg: #f5f7fa; --card: #ffffff;
}
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  color: var(--ink); background: var(--bg); line-height: 1.55; }
a { color: var(--blue); }
.wrap { max-width: 960px; margin: 0 auto; padding: 0 20px; }
header.site { background: var(--card); border-bottom: 1px solid var(--line); }
header.site .wrap { display: flex; align-items: center; justify-content: space-between; height: 64px; }
.brand { font-weight: 800; font-size: 20px; color: var(--navy); text-decoration: none; }
.brand span { color: var(--green); }
nav a { margin-left: 18px; text-decoration: none; color: var(--muted); font-weight: 600; }
.hero { padding: 64px 0 40px; }
.hero h1 { font-size: clamp(32px, 5vw, 48px); line-height: 1.15; margin: 0 0 16px; color: var(--navy); }
.hero p.lead { font-size: 19px; color: var(--muted); max-width: 620px; margin: 0 0 28px; }
.btn { display: inline-block; background: var(--green); color: #fff; padding: 14px 26px; border-radius: 10px;
  font-weight: 700; text-decoration: none; border: 0; font-size: 17px; cursor: pointer; }
.btn.secondary { background: transparent; color: var(--blue); border: 2px solid var(--blue); }
.note { color: var(--muted); font-size: 14px; }
.grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 22px; }
.card h3 { margin: 0 0 6px; color: var(--navy); }
section { padding: 28px 0; }
section h2 { color: var(--navy); }
.step-num { display: inline-block; width: 30px; height: 30px; border-radius: 50%; background: var(--navy);
  color: #fff; text-align: center; line-height: 30px; font-weight: 700; margin-bottom: 8px; }
fieldset { border: 1px solid var(--line); border-radius: 14px; background: var(--card); padding: 18px 22px; margin: 0 0 18px; }
legend { font-weight: 700; color: var(--navy); padding: 0 6px; }
.q { margin: 4px 0 12px; }
.opt { display: block; padding: 10px 12px; border: 1px solid var(--line); border-radius: 10px; margin: 8px 0; cursor: pointer; }
.opt:hover { border-color: var(--blue); }
.opt input { margin-right: 10px; }
.progress-note { color: var(--muted); }
.score-ring { --pct: 0; width: 200px; height: 200px; border-radius: 50%; margin: 0 auto 12px;
  background: conic-gradient(var(--green) calc(var(--pct) * 1%), var(--line) 0);
  display: grid; place-items: center; }
.score-ring div { width: 160px; height: 160px; border-radius: 50%; background: var(--card);
  display: grid; place-items: center; }
.score-ring strong { font-size: 56px; color: var(--navy); line-height: 1; }
.score-ring small { display: block; color: var(--muted); }
.level { display: inline-block; background: #e8f4ee; color: var(--green); font-weight: 700; padding: 6px 14px; border-radius: 999px; }
.center { text-align: center; }
.bar { height: 10px; background: var(--line); border-radius: 999px; overflow: hidden; margin: 6px 0 2px; }
.bar span { display: block; height: 100%; background: var(--blue); }
.cat-row { margin-bottom: 14px; }
.cat-row .top { display: flex; justify-content: space-between; font-weight: 600; }
.move { display: flex; gap: 14px; align-items: flex-start; }
.move .pts { flex: none; background: var(--gold); color: #3b2a00; font-weight: 800; border-radius: 10px; padding: 8px 10px; min-width: 64px; text-align: center; }
.error { background: #fdecec; border: 1px solid #f3b9b9; padding: 12px 16px; border-radius: 10px; }
footer.site { border-top: 1px solid var(--line); margin-top: 40px; padding: 24px 0; color: var(--muted); font-size: 14px; }
"""


def layout(title, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="Take the free 2-minute Earned100 assessment, get your financial health score out of 100, and see the next steps worth the most points.">
<style>{STYLE}</style>
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="/">Earned<span>100</span>&trade;</a>
  <nav><a href="/assessment">Assessment</a><a href="/privacy">Privacy</a></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
  <p>{escape(DISCLAIMER)}</p>
  <p>A Thompson2 Company &middot; <a href="/privacy">Privacy</a> &middot; Contact: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
</div></footer>
</body>
</html>"""


def home_page():
    pillars = "".join(
        f'<div class="card"><h3>{escape(c.name)}</h3><p class="note">{escape(c.question)}</p>'
        f"<p><strong>Up to {c.max_points} points</strong></p></div>"
        for c in CATEGORIES
    )
    levels = "".join(
        f'<div class="card"><h3>{escape(name)}</h3><p class="note">{minimum}+ points</p><p>{escape(meaning)}</p></div>'
        for minimum, name, meaning in reversed(LEVELS)
    )
    body = f"""
<section class="hero">
  <h1>Build financial momentum, one step at a time.</h1>
  <p class="lead">Answer six quick questions and get your Earned100 Score, a clear picture of your financial health
  out of 100, plus the next three steps that will raise it the most.</p>
  <a class="btn" href="/assessment">Get my free score</a>
  <p class="note">About 2 minutes. No sign-up, no bank logins.</p>
</section>

<section>
  <h2>How it works</h2>
  <div class="grid">
    <div class="card"><div class="step-num">1</div><h3>Answer six questions</h3><p>Savings, cash flow, debt, habits, credit and investing.</p></div>
    <div class="card"><div class="step-num">2</div><h3>See your score</h3><p>A score out of 100, with points for each part of your finances.</p></div>
    <div class="card"><div class="step-num">3</div><h3>Earn your next points</h3><p>Get the three steps worth the most points, then come back monthly to track your progress.</p></div>
  </div>
</section>

<section>
  <h2>What your score measures</h2>
  <div class="grid">{pillars}</div>
</section>

<section>
  <h2>The four levels</h2>
  <div class="grid">{levels}</div>
</section>

<section class="center">
  <h2>Ready to find your starting point?</h2>
  <a class="btn" href="/assessment">Take the assessment</a>
</section>
"""
    return layout("Earned100: your financial health score out of 100", body)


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


def results_page(result, signup=False):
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
        moves_html = f'<h2>Your next points</h2><p class="note">The three steps worth the most points for you right now.</p><div class="grid">{moves}</div>'
    else:
        moves_html = "<h2>You've earned all 100</h2><p>Every area is at the top. Retake the assessment each month to keep it there.</p>"

    body = f"""
<section class="center">
  <h1>Your Earned100 Score</h1>
  <div class="score-ring" style="--pct:{score}"><div><span><strong>{score}</strong><small>out of 100</small></span></div></div>
  <p><span class="level">{escape(result["level"])}</span></p>
  <p>{escape(result["level_meaning"])}</p>
  <p id="change" class="note"></p>
</section>

<section>{moves_html}</section>

<section>
  <h2>Your score by area</h2>
  <div class="card">{rows}</div>
</section>

<section class="card">
  <h2>Track your progress</h2>
  <p>Your score is saved only in this browser, on this device, so you can see how it changes. Come back in about a month and retake the assessment.</p>
  <div id="history" class="note"></div>
  <p><a class="btn" href="/assessment">Retake the assessment</a>
  <button class="btn secondary" type="button" id="clear">Clear my saved scores</button></p>
</section>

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
      (diff > 0 ? "Up " + diff + " points since last time." : "Down " + (-diff) + " points since last time.");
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
    <li>Your answers are sent to our server only to calculate your score, and they aren't saved there.</li>
    <li>We never ask for bank logins, account numbers or your Social Security number.</li>
    <li>Your score history is kept only in your own browser. You can clear it any time from the results page.</li>
    <li>Any information saved on our servers can be read only by Earned100's owner, never by other visitors.</li>
  </ul>
  <h2>Monthly reminders</h2>
  <ul>
    <li>If you ask for a monthly reminder, we save your email address and the date you signed up. Nothing else, not your score or your answers.</li>
    <li>We use your email only to remind you to retake the assessment. We never sell it, and we share it only with Resend, the service that delivers the reminder emails.</li>
    <li>Every reminder has a link to stop them, and that removes you from the list.</li>
  </ul>
  <h2>Not advice</h2>
  <p>Earned100 is an educational tool. Your score and suggested steps are general guidance, not financial, tax or legal advice.</p>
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
