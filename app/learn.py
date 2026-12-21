"""The Learn library: short, plain-language money guides.

Each guide is plain data so it can be tested on its own. Body blocks are
("p", text), ("h2", text), ("ul", [items]), ("ol", [items]) or
("tool", (href, words)). All text is escaped when the page is drawn, so
guides hold no HTML. Guides are general education, not advice.
"""

GUIDES = [
    {
        "slug": "starter-emergency-fund",
        "title": "How to build a $500 starter emergency fund",
        "summary": "A small cushion turns a flat tire or a surprise bill into an inconvenience instead of a crisis. Here's how to build one, a little at a time.",
        "minutes": 4,
        "topic": "Saving",
        "body": [
            ("p", "An emergency fund is money set aside only for surprises: a car repair, a medical bill, a lost shift. A first goal of $500 is small enough to reach in a few months and big enough to cover many common surprises."),
            ("h2", "Why start with $500"),
            ("p", "Without any cushion, a surprise often goes on a credit card or turns into a late fee. Even a small fund breaks that cycle, and reaching a first goal builds the habit that carries you to a bigger one."),
            ("h2", "Five steps to get there"),
            ("ol", [
                "Pick one savings account to use only for emergencies, separate from your everyday spending.",
                "Set up an automatic transfer on payday. Even $10 or $25 counts.",
                "Find one repeat charge you don't use, cancel it, and send that amount to savings.",
                "Put windfalls like a tax refund, a gift or money from selling something straight into the fund.",
                "Write your goal where you'll see it, and track your progress every week.",
            ]),
            ("h2", "What counts as an emergency"),
            ("p", "Decide ahead of time. A good test is: is it necessary, is it urgent, and was it unexpected? A sale or a night out doesn't pass. A broken water heater does."),
            ("h2", "After $500"),
            ("p", "Once you reach $500, keep the transfer going toward one full month of essential bills, then three months. If you use the fund, refill it before raising other goals."),
            ("tool", ("/calculators/emergency-fund", "See your full goal with the emergency fund calculator")),
        ],
    },
    {
        "slug": "how-big-emergency-fund",
        "title": "How big should your emergency fund be?",
        "summary": "Three to six months of essential bills is the common target. Here's how to work out your number and when you might want more.",
        "minutes": 4,
        "topic": "Saving",
        "body": [
            ("p", "A common target is three to six months of essential bills. Essentials are what you must pay to keep life running: housing, utilities, food, getting to work, insurance and the minimum on each debt."),
            ("h2", "Work out your number"),
            ("ol", [
                "Add up one month of essential bills. Leave out extras you could pause in a pinch.",
                "Multiply by three for a solid cushion, or by six for a strong one.",
                "Subtract what you already have saved for emergencies. That's what's left to build.",
            ]),
            ("h2", "When to aim higher"),
            ("ul", [
                "Your income changes from month to month, like tips, commission or gig work.",
                "You're the only earner in your home, or others count on your income.",
                "You work in a field where finding a new job can take a while.",
            ]),
            ("h2", "Where to keep it"),
            ("p", "Keep it somewhere safe and easy to reach, separate from your everyday account so it doesn't get spent by accident. It's worth comparing interest rates between savings accounts, since some pay much more than others."),
            ("tool", ("/calculators/emergency-fund", "Find your number with the emergency fund calculator")),
        ],
    },
    {
        "slug": "snowball-vs-avalanche",
        "title": "Debt snowball vs. avalanche: which payoff method fits you?",
        "summary": "Two proven ways to pay off debt. One saves the most interest, the other builds momentum with quick wins. Both work if you stick with them.",
        "minutes": 5,
        "topic": "Debt",
        "body": [
            ("p", "Both methods start the same way: pay the minimum on every debt, then put every extra dollar toward one debt at a time. They only differ in which debt gets the extra first."),
            ("h2", "The avalanche: highest interest rate first"),
            ("p", "Put your extra money toward the debt with the highest interest rate. When it's paid off, roll that whole payment into the next-highest rate. This usually costs the least interest overall."),
            ("h2", "The snowball: smallest balance first"),
            ("p", "Put your extra money toward the smallest balance, whatever its rate. You pay off a debt quickly, which feels great, then roll that payment into the next-smallest. The quick wins help many people keep going."),
            ("h2", "How to choose"),
            ("ul", [
                "If staying motivated is the hard part, the snowball's early wins can help.",
                "If your debts have very different rates, the avalanche can save real money.",
                "The best method is the one you'll stick with. Either beats paying only the minimums.",
            ]),
            ("h2", "Make it stick"),
            ("ul", [
                "Set every debt to autopay at least the minimum so nothing is ever late.",
                "Pause new charges on the cards you're paying down.",
                "When a debt is gone, keep the same total payment going to the next one.",
            ]),
            ("p", "If you're already behind on payments, start with the steps in money first aid, and consider talking with a nonprofit credit counselor."),
            ("tool", ("/calculators/debt-payoff", "Compare both methods with the debt payoff planner")),
        ],
    },
    {
        "slug": "50-30-20-budget",
        "title": "The 50/30/20 budget, explained simply",
        "summary": "A simple way to split your take-home pay into needs, wants and savings, and what to do when your numbers don't fit.",
        "minutes": 4,
        "topic": "Budgeting",
        "body": [
            ("p", "The 50/30/20 guide splits your take-home pay, the money that lands in your account, into three groups. It's a starting point, not a rule."),
            ("ul", [
                "50% for needs: housing, utilities, groceries, getting to work, insurance and minimum debt payments.",
                "30% for wants: eating out, streaming, hobbies, trips and anything you could live without.",
                "20% for savings and extra debt payments: your emergency fund, retirement and paying debt down faster.",
            ]),
            ("h2", "When your numbers don't fit"),
            ("p", "If housing alone takes a big share of your pay, you're not alone, and it isn't a failure. Start by seeing where you are today, then move a little each month from wants toward savings."),
            ("h2", "Three ways to start"),
            ("ol", [
                "Look at last month's spending and sort it into needs, wants and savings.",
                "Pick one want to trim, and move that amount to savings automatically.",
                "Check again next month and celebrate any move in the right direction.",
            ]),
            ("tool", ("/calculators/budget", "Try it with the budget builder")),
        ],
    },
    {
        "slug": "free-credit-reports",
        "title": "How to check your credit reports for free",
        "summary": "Your credit reports affect loans, rentals and even some jobs. Here's where to get them free and what to look for.",
        "minutes": 4,
        "topic": "Credit",
        "body": [
            ("p", "Your credit reports list your loans, cards and payment history. Lenders and landlords use them, so mistakes or accounts you don't recognize can cost you."),
            ("h2", "Where to get them"),
            ("p", "AnnualCreditReport.com is the only website authorized to fill orders for your free reports from the three nationwide credit bureaus. The FTC says each bureau now offers free weekly reports there. Be careful with look-alike sites that ask for a card number."),
            ("tool", ("https://www.annualcreditreport.com/", "Go to AnnualCreditReport.com")),
            ("h2", "What to look for"),
            ("ul", [
                "Accounts you didn't open, which can be a sign of identity theft.",
                "Late payments you believe were on time.",
                "Wrong balances, credit limits or personal details.",
                "Old debts that should have dropped off.",
            ]),
            ("h2", "If something's wrong"),
            ("p", "You can dispute an error with the credit bureau that shows it. Keep copies of what you send. If an account isn't yours, the FTC's IdentityTheft.gov has a step-by-step recovery plan."),
            ("tool", ("https://www.identitytheft.gov/", "Go to IdentityTheft.gov")),
        ],
    },
    {
        "slug": "credit-freeze",
        "title": "What a credit freeze is, and why it's worth doing",
        "summary": "A free, simple step that makes it much harder for someone to open new credit in your name.",
        "minutes": 3,
        "topic": "Protection",
        "body": [
            ("p", "A credit freeze stops new lenders from seeing your credit report, which makes it hard for anyone to open a new account in your name."),
            ("h2", "The key facts"),
            ("p", "According to the FTC, there's no cost to place or lift a freeze, and a freeze doesn't affect your credit score. You need to contact all three nationwide credit bureaus, since a freeze at one doesn't cover the others."),
            ("ul", [
                "Your current cards and loans keep working normally.",
                "You can lift the freeze when you apply for a loan, a card or an apartment, then put it back.",
                "Parents can request a free freeze for a child under 16.",
            ]),
            ("h2", "Freeze or fraud alert?"),
            ("p", "A fraud alert asks lenders to check it's really you before opening an account. It's lighter than a freeze, and you only contact one bureau, which tells the other two. The FTC's guide explains both."),
            ("tool", ("https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts", "Read the FTC's guide to credit freezes and fraud alerts")),
            ("tool", ("/protect", "Take the protection checkup")),
        ],
    },
    {
        "slug": "employer-retirement-match",
        "title": "What an employer retirement match is",
        "summary": "If your job offers a match, it's money your employer adds when you save. Here's how it works and what to ask.",
        "minutes": 3,
        "topic": "Investing",
        "body": [
            ("p", "Some employers add money to your retirement account when you contribute to it. That's called a match. Every plan is different, so the details come from your employer, not from a rule."),
            ("h2", "How a match works"),
            ("p", "A plan might match part of what you put in, up to a limit. If you don't contribute, you don't get the match, so many people aim to contribute at least enough to get all of it."),
            ("h2", "Questions to ask HR or your benefits site"),
            ("ul", [
                "Does my job offer a retirement plan, and am I eligible yet?",
                "Is there a match, and how much do I need to put in to get all of it?",
                "Does the match take time to become fully mine? This is often called vesting.",
                "Can I set my contribution to rise a little each year automatically?",
            ]),
            ("h2", "Before you invest"),
            ("p", "Many people build a starter emergency fund first, so a surprise doesn't force them to pull money out of retirement. This guide is general education. For advice about your situation, talk with a qualified professional."),
            ("tool", ("/assessment", "See where you stand with your free score")),
        ],
    },
    {
        "slug": "spot-money-scams",
        "title": "How to spot a money scam",
        "summary": "Scammers rush you, scare you or promise too much. Learn the warning signs and what to do if you've been caught.",
        "minutes": 4,
        "topic": "Protection",
        "body": [
            ("p", "Most scams use the same few tricks: urgency, fear, or a deal that's too good to be true. Knowing the signs makes them much easier to spot."),
            ("h2", "Warning signs"),
            ("ul", [
                "Someone asks you to pay with gift cards, a wire transfer, a payment app or cryptocurrency.",
                "You're told to act right now, or something bad will happen.",
                "Someone asks for a code that was texted or emailed to you.",
                "A message says you've won something, but you have to pay a fee first.",
                "Someone offers to erase your debt for a big fee up front.",
            ]),
            ("h2", "A simple habit that stops most scams"),
            ("p", "When anyone asks for money or personal details, hang up or close the message. Then contact the company yourself using the number on your card, a bill or its official website. Real companies won't mind."),
            ("h2", "If you've been scammed"),
            ("ol", [
                "Stop sending money, and don't share any more codes or details.",
                "Call your bank or card company using the number on the back of your card.",
                "Report it at ReportFraud.ftc.gov.",
                "Change your passwords and turn on two-step sign-in for your email and bank.",
            ]),
            ("tool", ("/first-aid#scam", "See money first aid")),
            ("tool", ("https://reportfraud.ftc.gov/", "Go to ReportFraud.ftc.gov")),
        ],
    },
]

BY_SLUG = {g["slug"]: g for g in GUIDES}
TOPICS = ["Saving", "Budgeting", "Debt", "Credit", "Protection", "Investing"]


def find(slug):
    return BY_SLUG.get(slug)


def related(guide, count=2):
    """Other guides on the same topic first, then any others."""
    same = [g for g in GUIDES if g["topic"] == guide["topic"] and g is not guide]
    rest = [g for g in GUIDES if g["topic"] != guide["topic"]]
    return (same + rest)[:count]


# Every public page worth listing for search engines.
PUBLIC_PATHS = [
    "/", "/assessment", "/learn", "/calculators", "/calculators/emergency-fund",
    "/calculators/debt-payoff", "/calculators/budget", "/first-aid", "/protect",
    "/wins", "/community-rules", "/privacy",
] + [f"/learn/{g['slug']}" for g in GUIDES]
