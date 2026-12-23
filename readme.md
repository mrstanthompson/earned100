# Earned100

Earned100 helps people build momentum through goals, progress tracking, achievement scoring, and consistency.

## Current Features

- Users
- Goals
- Progress
- Momentum API

## Stack

- Linux Mint XFCE
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- GitHub

## Earned100 Score

The public assessment (`/assessment`) and results page (`/results`) use
`app/scoring.py`, the single source of truth for the questions, answer
choices, points (0 to 100) and next-step advice. The page HTML lives in
`app/pages.py`. Answers on the public pages are used only to calculate the
score and are not stored; score history is kept in the visitor's own browser.

## Tests

```
python -m unittest discover tests
```

## Owner-only pages

Pages that read or change saved data (users, posts, comments, saved answers,
score history, dashboard, goals) need the `ADMIN_API_KEY` environment variable
to be set and the same value sent in the `X-Admin-Key` header. Without the key
they answer "Not Found". See `app/security.py`.

## Monthly reminder signups

When `DATABASE_URL` is set, the results page offers a monthly reminder signup.
Only the email address, signup date and a private unsubscribe token are saved
(table `subscribers`, created by `create_tables.py`). `/reminders/list`
(owner's key required) returns a CSV with each person's stop link to use in
the reminder email. Sending the emails needs an email service, which isn't
set up yet.

## Sending the monthly reminders

`app/mailer.py` emails each person on the list through Resend. It needs
`RESEND_API_KEY` (and optionally `REMINDER_FROM`) set on the web app, and
the sending domain verified in Resend. `POST /reminders/send` (owner's key)
reports how many would be sent; add `?confirm=yes` to send. The workflow
`.github/workflows/monthly_reminders.yml` calls it on the 1st of each month
once the `ADMIN_API_KEY` repository secret is set. Each run sends at most 95
emails to stay under Resend's free-plan daily limit.

## Free calculators

`/calculators`, `/calculators/emergency-fund` and `/calculators/debt-payoff`
are public tools that bring in visitors and lead them to the assessment. The
math lives in `app/calculators.py` and the pages in `app/pages.py`. Nothing
entered is stored or logged.

## Member accounts (email sign-in)

Members sign in with a one-time link emailed to them; there are no passwords.

- `/signin` asks for an email and sends a link through Resend. The page always says "check your email", so it never reveals who has an account. Each address can get 3 links per 15 minutes.
- Links work once and expire after 15 minutes. Opening a link shows a "Sign me in" button, so email scanners can't use it up.
- Signing in sets an `e100_session` cookie (HttpOnly, Secure, SameSite=Lax) for 30 days. `/account` shows the member's page; `/signout` ends the session.
- Only SHA-256 hashes of links and cookies are stored (tables `login_links` and `member_sessions`; accounts live in `users`).
- Sign-in turns on when both `DATABASE_URL` and `RESEND_API_KEY` are set. Until then `/signin` shows "Accounts are coming soon".

## Wins wall

Signed-in members share wins at `/wins/new` using four templates (small win, progress update, lesson learned, milestone). Posts show on `/wins` only after the owner approves them.

- Each post shows the name the member picks, their level if they choose one, and the date. Never their email.
- The form refuses long numbers (account, card or phone numbers), email addresses and links. Members can post 3 times a day and delete their own posts from `/account`.
- The owner reviews posts at `/wins/review` after signing in. Set `OWNER_EMAIL` in the app settings to the owner's email (several addresses can be separated by commas). Without it, nobody can open the review page.

### Cheers and replies

Each approved win has its own page at `/wins/{id}`. Signed-in members can cheer a post (one cheer each; a second tap takes it back) and write an encouraging reply. Cheers show only as a count. Replies wait for the owner's approval at `/wins/review`, use the same private-details checks as posts, are limited to 10 per member a day, and members can delete their own. Deleting a post removes its cheers and replies.

### Safety for members 13 and older

- Sign-in asks members to confirm they're 13 or older; nothing is saved for anyone who doesn't.
- There are no private messages, profiles, follows or photo uploads. Everything is public and reviewed first.
- Posts, replies and names refuse email addresses, phone and long numbers, links and website names, @handles, social and messaging app names, "contact me" phrases, street addresses, zip codes, school names, ages, birthdays and full names (`app/wins.py`). Display names are one word of letters.
- Any member can press Report on a post or reply. It's hidden at once and goes back to `/wins/review`.
- `/community-rules` explains the rules, and the Privacy page covers members under 18.

## Weekly check-in

Signed-in members do a 5-minute check-in at `/checkin`: how spending went, whether they put anything toward savings or debt, how they feel about money, and one small step for next week, plus an optional private note. One check-in per week (Monday start); saving again that week updates it. The account page shows this week's step, a weeks-in-a-row streak and past weeks. Check-ins are private to the member, never shown on the wins wall, and members can delete them all from the check-in page. The encouragement after saving is supportive, never advice (`app/checkins.py`).

## Saved score history

Signed-in members see "Save this score" on their results. The save works the score out again on the server from the answers, so it can't be faked, and keeps only the total, level and points for each area (`saved_scores` table), never the answers. One saved score per day; saving again replaces it. `/scores` shows a progress line chart, the latest points by area with changes, and the list of saved scores, which members can delete one at a time or all at once. The account page shows the latest score and the change since the last one. Visitors who aren't signed in see an invitation to create an account once sign-in is on.

## Savings goals

Signed-in members set private goals at `/my-goals` (emergency fund, pay off a debt, save for something, start investing) with a target amount and an optional date, up to 5 at a time. They add amounts as they go (a minus sign takes money back out), see a progress bar and, with a date, about how much a month keeps them on track. Reaching a goal shows a celebration with an invitation to share the win on the wins wall without amounts. Amounts are stored in whole cents (`member_goals` and `goal_entries`). Deleting a goal removes its amounts. Paths use `/my-goals` so they don't meet the older owner-only `/goals` routes.

### Budget builder

`/calculators/budget` splits monthly take-home pay with the 50/30/20 guide (needs, wants, savings). If a visitor also enters what they spend now, it shows each share against the guide, what's left over or overspent, and a few warm notes. Nothing is saved, and no sign-in is needed (`calculators.budget_plan`).

## 30-day action plan

On the results page, **Make my 30-day plan** sends the six answers to `POST /plan`. `app/plan.py` rebuilds the score and makes one small step a day for 30 days: areas with the most points still to earn come first, steps rotate between areas, days 7, 14, 21 and 28 are weekly check-ins, and day 30 is a retake. People near the top get "keep going" steps and a few rest days instead of repeats. The answers are never stored on the server. The plan and the ticked steps are kept only in the visitor's browser (localStorage), and `GET /plan` (the **My plan** link) shows the saved plan again.

## Learn library

`/learn` lists short, plain-language guides, and each guide lives at `/learn/<slug>`: a starter emergency fund, how big an emergency fund should be, snowball vs. avalanche, the 50/30/20 budget, free credit reports, credit freezes, employer retirement matches, spotting scams, raising a credit score, credit card minimum payments, debt collector rights, FDIC insurance, paying off a car loan early, sinking funds, getting off the paycheck-to-paycheck cycle and reading a pay stub. Facts come from official sources like the CFPB, FDIC, FTC and IRS, which the guides link to. Each guide ends with a free Earned100 tool to try and a note that it's general education, not advice. The guides are plain data in `app/learn.py`, so adding one is a matter of adding an entry. `/sitemap.xml` lists every public page for search engines, and `/robots.txt` points to it and keeps member pages out of search results.

## Bill due-date tracker

Signed-in members can list their monthly bills at `/my-bills`: a name, an optional amount, the day of the month it's due and whether it's on autopay. The page sorts bills by what needs attention (past due, due today, due this week, coming up, paid), totals the month, and lets members mark a bill paid for the month. A bill due on the 31st is due on the last day of shorter months. Names that look like account numbers are refused, and bills are private to each member. The rules are in `app/bills.py`; the table is `member_bills`. Like the other member features, it turns on once sign-in is set up.

## Earned100 Plus (hidden until launch)

Plus is an optional paid membership. The `PLUS_MODE` app setting in Azure controls it:

- unset or `off`: Plus is hidden and no Plus feature runs. This is the default.
- `test`: only members with Plus see Plus features, and nobody else sees any mention of Plus. The owner (`OWNER_EMAIL`) always has Plus, so this mode lets the owner try everything privately.
- `on`: Plus features run for Plus members, and other members see a short "coming soon" note.

Payments aren't set up yet. The `member_plans` table records who has Plus and never holds payment details.

### Bill reminder emails (Plus)

Plus members can turn on reminder emails from their bills page and choose 1, 3, 5 or 7 days' notice. Each day at 8 AM Pacific, `.github/workflows/bill_reminders.yml` calls the owner-only `POST /bills/reminders/send?confirm=yes`. Each member gets at most one email a day, listing unpaid bills due within their window. Each bill's due date is reminded only once, and paid and late bills are skipped. Without `confirm=yes`, the page only reports how many emails would go out. Logs never hold addresses or bill names.

### Monthly progress report (Plus)

Plus members get `/my-report`: their score change, weekly check-ins, money added to goals, goals reached and bills marked paid for a month, plus the next three steps from their newest saved score. It's built only from what they already saved. They can turn on a short email on the 1st of each month, sent by `.github/workflows/monthly_report.yml` through the owner-only `POST /report/send?confirm=yes`. The email holds only the score and check-in count, with a link back. Each month goes out once per member.

## Protection checkup

`/protect` is a public checklist of one-time steps that protect what people have built: two-step sign-in, unique passwords and bank alerts; free credit reports and a credit freeze; an emergency fund and insurance; beneficiaries and a will; and scam-proofing. The items live in `app/protect.py`. Each one can be ticked as done or marked "Doesn't apply to me", and the ticks are kept only in the visitor's browser (localStorage). Outside links go only to AnnualCreditReport.com, the FTC's credit freeze guide and IdentityTheft.gov.

## Money first aid

`/first-aid` is a public page with calm steps for four hard moments: a lost job, a surprise bill, falling behind on bills and a scam. It links only to free government and nonprofit help (211, NFCC nonprofit credit counseling, USA.gov financial hardship help, the CFPB complaint page, ReportFraud.ftc.gov and the 988 Lifeline). It has no form and saves nothing. The footer, the home page and the results page link to it.

## Shareable score card

The results page links to `/card?score=N`, a public page that shows only the score and level, with Share, Save picture and Copy link buttons and a link to the free assessment. The picture is drawn in the browser. Link previews on social sites and texts use one of four level pictures in `app/static/og/`, served at `/og/<level>.png`. The link never holds answers, names or email addresses. Opens are counted on the owner stats page.

## Owner stats

When signed in with an `OWNER_EMAIL` address, the account page links to `/owner/stats`. It shows how many assessments were finished and 30-day plans made each day (Pacific time), plus totals of members, saved scores, check-ins, goals, bills and reminder signups. The `daily_counts` table holds one number per day for each count, with no answers and nothing about who did it. Counting starts when this page is deployed.

## Brand

Colors: Evergreen #1F4D3A, Deep Pine #17261F, Honey #E3A83B, Mint #CFE6D6, Cream #FAF6EE, Honey dark #A86A12. Fonts: Fraunces for headings and Inter for text, loaded from Google Fonts (the Privacy page says so). The growth-ring logo is inline SVG in `pages.layout`. Levels: Starting 0–24, Steadying 25–49, Building 50–74, Thriving 75–100.

The logo is Key 100: the key's bow is the two zeros of 100 and its blade is the 1, with four teeth that grow longer, one for each level (Starting #B9D8C3, Steadying #7FB394, Building #1F4D3A, Thriving #E3A83B). It's in the header and served as the browser tab icon at `/favicon.svg` (`pages.FAVICON_SVG`).
