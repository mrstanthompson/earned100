"""The protection checkup: a checklist for protecting what you've built.

Each item has an id (used to remember ticks in the visitor's browser),
the step, why it matters, and an optional link. Plain data, so it can be
tested on its own. Nothing here is stored on the server.
"""

FREEZE_GUIDE = "https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts"
CREDIT_REPORTS = "https://www.annualcreditreport.com/"
IDENTITY_THEFT = "https://www.identitytheft.gov/"

# (section title, [(id, step, why, link, link words)])
SECTIONS = [
    ("Your accounts", [
        ("two-step", "Turn on two-step sign-in for your email and your bank.",
         "Your email can reset almost every other password, so it's the first thing to lock down.", None, None),
        ("passwords", "Use a different password for every money account, kept in a password manager.",
         "If one site leaks a password, it can't open your other accounts.", None, None),
        ("alerts", "Turn on your bank's alerts for large charges and low balances.",
         "You'll spot fraud or a coming overdraft the same day, not at the end of the month.", None, None),
    ]),
    ("Your credit", [
        ("reports", "Check your free credit reports for accounts you don't recognize.",
         "AnnualCreditReport.com is the only official site for your free reports.", CREDIT_REPORTS, "Go to AnnualCreditReport.com"),
        ("freeze", "Freeze your credit at all three credit bureaus.",
         "It's free, doesn't affect your credit score, and stops new accounts being opened in your name. You can lift it when you apply for credit.",
         FREEZE_GUIDE, "Read the FTC's guide to credit freezes"),
        ("kids", "If you're a parent of a child under 16, ask about a free credit freeze for them too.",
         "Children's identities can be stolen for years before anyone notices.", FREEZE_GUIDE, "Read the FTC's guide"),
    ]),
    ("Your safety net", [
        ("fund", "Have at least a starter emergency fund set aside.",
         "Even $500 can turn a crisis into an inconvenience.", "/calculators/emergency-fund", "Open the emergency fund calculator"),
        ("health", "Make sure you have health insurance, and know your deductible.",
         "A medical bill is one of the most common reasons people fall behind.", None, None),
        ("home-ins", "If you rent or own, check that you have renters or homeowners insurance.",
         "It can replace your things after a fire or theft, often for a small monthly cost.", None, None),
        ("income", "If others count on your income, look into life and disability insurance.",
         "It keeps the people who rely on you steady if you can't work.", None, None),
    ]),
    ("Your people", [
        ("beneficiaries", "Check the beneficiaries on your retirement accounts and insurance.",
         "These usually decide who receives the money, so keep them up to date after big life changes.", None, None),
        ("map", "Write down where your important accounts and papers are, without passwords.",
         "Someone you trust could find them in an emergency.", None, None),
        ("will", "Talk with a qualified professional about a will, especially if you have children.",
         "It makes your wishes clear and spares your family hard decisions.", None, None),
    ]),
    ("Scam-proofing", [
        ("codes", "Never share a code that's texted or emailed to you, even with someone who says they're your bank.",
         "Real companies won't ask for it. A scammer will.", None, None),
        ("callback", "When anyone asks for money or details, hang up and call back on the official number.",
         "Scammers can fake caller ID and copy a company's name.", "/first-aid#scam", "What to do if you've been scammed"),
        ("theft-plan", "Know where to go if your identity is stolen.",
         "The FTC's IdentityTheft.gov gives you a step-by-step recovery plan.", IDENTITY_THEFT, "Go to IdentityTheft.gov"),
    ]),
]

ITEM_IDS = [item[0] for _, items in SECTIONS for item in items]
