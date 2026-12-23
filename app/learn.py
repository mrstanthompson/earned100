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

    {
        "slug": "raise-credit-score",
        "title": "How to raise your credit score, one habit at a time",
        "summary": "Your credit score mostly comes down to paying on time and using less of your available credit. Here's where to focus first.",
        "minutes": 5,
        "topic": "Credit",
        "body": [
            ("p", "A credit score is a number lenders use to guess how likely you are to repay. A higher score can mean lower interest rates, easier apartment approvals and smaller deposits."),
            ("h2", "What goes into a FICO score"),
            ("p", "FICO, the most widely used score, says it weighs five things:"),
            ("ul", [
                "Payment history, about 35%: whether you pay on time.",
                "Amounts owed, about 30%: how much of your available credit you're using.",
                "Length of credit history, about 15%: how long your accounts have been open.",
                "New credit, about 10%: how many accounts you've opened or applied for lately.",
                "Credit mix, about 10%: the kinds of credit you have, like cards and loans.",
            ]),
            ("h2", "Where to start"),
            ("ol", [
                "Set every bill to autopay at least the minimum, so nothing is ever late.",
                "Pay down card balances. Using less of your limit helps your score.",
                "Keep older cards open if they have no annual fee, since they add to your history.",
                "Apply for new credit only when you need it.",
                "Check your credit reports and dispute any mistakes.",
            ]),
            ("h2", "How long it takes"),
            ("p", "Lower card balances usually show up once your card companies report your new balances, which most do monthly. Late payments take longer to fade, which is why on-time payments matter most. Steady habits beat quick fixes, and anyone promising to erase accurate negative items for a fee is a warning sign."),
            ("tool", ("https://www.annualcreditreport.com/", "Get your free credit reports at AnnualCreditReport.com")),
        ],
    },
    {
        "slug": "credit-card-minimum-payment",
        "title": "What happens if you only pay the minimum on a credit card",
        "summary": "Paying the minimum keeps your account in good standing, but it can take years and cost a lot of interest. Your statement shows how much.",
        "minutes": 4,
        "topic": "Debt",
        "body": [
            ("p", "The minimum payment is the smallest amount you can pay by the due date without being late. Paying it protects your credit, but most of it can go to interest instead of the balance."),
            ("h2", "Read the box on your statement"),
            ("p", "The Consumer Financial Protection Bureau says card issuers must show how long it would take to pay off your balance if you pay only the minimum and make no new charges. Statements also show the monthly amount that would pay it off in three years."),
            ("ul", [
                "The three-year amount is a benchmark, not a requirement.",
                "Both figures assume no new purchases, so new charges add time and interest.",
                "Paying more than the minimum each month lowers the interest you pay over time.",
            ]),
            ("h2", "Small steps that help"),
            ("ol", [
                "Pay at least the minimum on time, every month, with autopay.",
                "Add a little extra, even $20, to the card with the highest interest rate.",
                "Pause new charges on the card you're paying down.",
                "Call the card company and ask for a lower interest rate.",
            ]),
            ("tool", ("https://www.consumerfinance.gov/ask-cfpb/what-is-the-minimum-payment-on-a-credit-card-en-36/", "Read the CFPB's answer on minimum payments")),
            ("tool", ("/calculators/debt-payoff", "See your payoff date with the debt payoff planner")),
        ],
    },
    {
        "slug": "debt-collector-rights",
        "title": "Your rights when a debt collector contacts you",
        "summary": "Debt collectors have to follow rules about what they tell you and when they call. Knowing them helps you respond calmly and protect yourself.",
        "minutes": 5,
        "topic": "Debt",
        "body": [
            ("p", "A call or letter from a debt collector can be stressful. You have rights, and you don't have to pay anything until you know the debt is really yours."),
            ("h2", "The validation notice"),
            ("p", "According to the Consumer Financial Protection Bureau, a collector generally must send a validation notice in its first contact or within five days of it. The notice names the creditor, shows an itemized balance and explains how to dispute the debt."),
            ("ul", [
                "You generally have 30 days after receiving it to dispute the debt in writing.",
                "If you dispute in writing within that time, the collector must pause collecting the disputed amount until it responds.",
                "Keep copies of everything, and send disputes by certified mail if you can.",
            ]),
            ("h2", "When and how often they can call"),
            ("ul", [
                "Collectors generally can't contact you before 8 a.m. or after 9 p.m.",
                "Calling about one debt more than seven times in seven days is presumed to break the rules.",
                "If you can't take personal calls at work, tell them, and they can't call you there.",
                "You can ask a collector in writing to stop contacting you.",
            ]),
            ("h2", "Protect yourself"),
            ("p", "Never give bank or card details to someone who calls you. Scammers pose as collectors. Look up the creditor yourself, and only pay once you've confirmed the debt. If a collector breaks the rules, you can file a complaint with the CFPB. Your state may offer more protections, and this guide isn't legal advice."),
            ("tool", ("https://www.consumerfinance.gov/ask-cfpb/what-is-a-debt-validation-notice-en-331/", "Read the CFPB's guide to validation notices")),
            ("tool", ("/first-aid#behind", "See money first aid for falling behind")),
        ],
    },
    {
        "slug": "is-my-money-insured",
        "title": "Is your money safe in the bank? How FDIC insurance works",
        "summary": "Deposits at FDIC-insured banks are protected up to $250,000 per depositor, per bank, per ownership category. Here's what that covers.",
        "minutes": 3,
        "topic": "Saving",
        "body": [
            ("p", "If an insured bank fails, FDIC insurance protects the money in your deposit accounts. Depositors don't need to sign up, and it's automatic when you open an account at an insured bank."),
            ("h2", "How much is covered"),
            ("p", "The FDIC insures deposits up to at least $250,000 per depositor, per ownership category, at each insured bank. Accounts in different ownership categories, like a single account and a joint account, are insured separately."),
            ("h2", "What's covered and what isn't"),
            ("ul", [
                "Covered: checking, savings, money market deposit accounts and certificates of deposit.",
                "Not covered: stocks, bonds, mutual funds, annuities, life insurance, crypto and the contents of safe deposit boxes.",
                "Investment products aren't covered even when a bank sells them.",
            ]),
            ("h2", "Check your bank"),
            ("p", "Look for the FDIC sign at your bank or on its website, or search for it with the FDIC's BankFind tool. Credit unions are covered by a different federal fund, the NCUA, with similar limits."),
            ("tool", ("https://www.fdic.gov/resources/deposit-insurance/understanding-deposit-insurance", "Read the FDIC's guide to deposit insurance")),
            ("tool", ("/learn/how-big-emergency-fund", "Read how big your emergency fund should be")),
        ],
    },
    {
        "slug": "pay-off-loan-early",
        "title": "Should you pay off a car loan early?",
        "summary": "Paying a loan off early can save interest, but check for a prepayment penalty first and keep your emergency cushion in place.",
        "minutes": 4,
        "topic": "Debt",
        "body": [
            ("p", "Every extra dollar toward a loan's balance can mean less interest over the life of the loan. Before you speed things up, check a few things."),
            ("h2", "Check for a prepayment penalty"),
            ("p", "The Consumer Financial Protection Bureau says some loan contracts charge a fee for paying off early, while some states don't allow those fees for certain loans. Look for a prepayment penalty clause in your contract, or ask your lender."),
            ("h2", "Make extra payments count"),
            ("ul", [
                "Ask your lender how extra payments are applied, and request that they go to the principal, the amount you borrowed.",
                "Check your next statement to make sure the balance went down by the extra amount.",
                "Keep making your regular payment on time, since extra payments may not move your due date.",
            ]),
            ("h2", "Is it the best use of your money?"),
            ("ol", [
                "Build a starter emergency fund first, so a surprise doesn't go on a card.",
                "Pay down high-interest card balances before a lower-rate car loan.",
                "If your job offers a retirement match, consider getting the full match.",
                "Then extra loan payments can be a steady way to free up your budget.",
            ]),
            ("tool", ("https://www.consumerfinance.gov/ask-cfpb/should-i-pay-off-my-auto-loan-early-en-843/", "Read the CFPB's answer on paying off a car loan early")),
            ("tool", ("/calculators/debt-payoff", "See your payoff date with the debt payoff planner")),
        ],
    },
    {
        "slug": "sinking-funds",
        "title": "Sinking funds: how to stop being surprised by yearly bills",
        "summary": "Car registration, holidays and insurance come every year. A sinking fund saves a little each month so they never wreck your budget.",
        "minutes": 4,
        "topic": "Budgeting",
        "body": [
            ("p", "Some costs aren't emergencies, but they still catch people off guard: car registration, school supplies, holiday gifts, a yearly insurance bill. A sinking fund is money you set aside each month for one of these known costs."),
            ("h2", "How to set one up"),
            ("ol", [
                "List the bills that come once or twice a year, and what each one costs.",
                "Divide each cost by the months until it's due. A $240 bill due in 12 months is $20 a month.",
                "Add those monthly amounts together, and set up an automatic transfer for the total.",
                "Keep the money in a separate savings account, or track each fund by name.",
            ]),
            ("h2", "Common sinking funds"),
            ("ul", [
                "Car registration, repairs and new tires.",
                "Holidays, birthdays and gifts.",
                "Yearly or twice-yearly insurance premiums.",
                "Back-to-school costs, medical copays and pet care.",
            ]),
            ("h2", "Sinking fund or emergency fund?"),
            ("p", "An emergency fund is for surprises. A sinking fund is for costs you know are coming. Keeping them apart means a holiday doesn't drain the cushion you need for a real emergency."),
            ("tool", ("/calculators/budget", "Fit sinking funds into your budget")),
        ],
    },
    {
        "slug": "paycheck-to-paycheck",
        "title": "How to stop living paycheck to paycheck",
        "summary": "Getting a little space between payday and your bills is the first step to feeling steadier. Here's how to make room, one small change at a time.",
        "minutes": 5,
        "topic": "Budgeting",
        "body": [
            ("p", "Living paycheck to paycheck means each payday's money is gone before the next one comes. It's very common, and it isn't a personal failing. The goal is to build a small gap, then widen it."),
            ("h2", "See where you are"),
            ("ol", [
                "List your take-home pay and the dates it arrives.",
                "List your bills with their due dates, and note which ones land just before payday.",
                "Look at the last month of spending, and circle anything you'd happily cut.",
            ]),
            ("h2", "Make a little room"),
            ("ul", [
                "Ask billers if you can move a due date to just after payday.",
                "Cancel one unused subscription, and save what it cost.",
                "Plan a few meals ahead to cut one or two takeout orders a week.",
                "Sell one thing you don't need, and start your cushion with it.",
            ]),
            ("h2", "Build the gap"),
            ("p", "Set up an automatic transfer to savings on payday, even $10. Aim first for $500, then for one month of essential bills. Once you have a month ahead, you can pay this month's bills with last month's pay, which takes a lot of stress out of payday."),
            ("p", "If you're already behind on rent, utilities or debt payments, start with money first aid. It has free places to get help."),
            ("tool", ("/assessment", "Get your free score and your next three steps")),
            ("tool", ("/first-aid", "See money first aid")),
        ],
    },
    {
        "slug": "understanding-your-paycheck",
        "title": "Understanding your paycheck: where the money goes",
        "summary": "Your take-home pay is less than what you earn. Here's what each line on a pay stub means, from taxes to benefits.",
        "minutes": 4,
        "topic": "Budgeting",
        "body": [
            ("p", "Gross pay is what you earn before anything comes out. Net pay, or take-home pay, is what lands in your account. The lines in between are deductions, and they're worth understanding, especially at a first job."),
            ("h2", "Common deductions"),
            ("ul", [
                "Federal income tax, based on what you earn and the W-4 form you filled out.",
                "Social Security tax: the IRS lists the employee rate as 6.2%.",
                "Medicare tax: the IRS lists the employee rate as 1.45%.",
                "State and local income tax, depending on where you live and work.",
                "Benefits you chose, like health insurance or a retirement plan.",
            ]),
            ("h2", "Check your stub"),
            ("ol", [
                "Make sure your hours and pay rate are right.",
                "Look at how much federal tax is withheld. If it seems too high or too low, your W-4 may need an update.",
                "Check that any retirement contribution matches what you signed up for.",
                "Keep your stubs. They help with taxes, loans and apartment applications.",
            ]),
            ("h2", "Budget with net pay"),
            ("p", "Plan your budget around take-home pay, not gross pay, since that's the money you actually have to spend and save."),
            ("tool", ("https://www.irs.gov/taxtopics/tc751", "Read the IRS page on Social Security and Medicare rates")),
            ("tool", ("/calculators/budget", "Plan your take-home pay with the budget builder")),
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
