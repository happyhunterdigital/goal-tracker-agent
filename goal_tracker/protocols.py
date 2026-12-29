"""The 2027 Goal Strategy field guide (10 practical protocols).

Transcribed from the "Goal Strategy - Field Guide for Builders 2027" cards
(@KonWrites) supplied by the user in C:/Users/CORE i5/Pictures/2027 Goal.

Each protocol is stored as data so the agent can coach from the same source
the user follows, instead of inventing goal advice.
"""

from __future__ import annotations

PROTOCOLS: list[dict[str, object]] = [
    {
        "number": 1,
        "name": "Choosing the hard goal",
        "principle": "Skip the easier version. Choose the difficult goal on purpose.",
        "why": (
            "Most founders pick the easier goal because the difficult one feels costly upfront. "
            "A difficult goal asks for time, uncertainty and repeated effort - that cost makes it worthwhile."
        ),
        "steps": [
            "Name the hard goal: write the outcome you want, not a safer version.",
            "Drop the easy substitute: stop treating a smaller target as the real goal.",
            "Commit to the climb: choose the hard goal before it feels comfortable.",
        ],
        "questions": [
            "What outcome do you actually want, not the safer version?",
            "What easy substitute have you been treating as the real goal?",
        ],
    },
    {
        "number": 2,
        "name": "The early wall",
        "principle": "Expect early discomfort: it is the wall, not your limit.",
        "why": (
            "Every difficult goal starts with doubt. Early progress is slow and quitting looks smarter. "
            "Resistance is temporary - stay until momentum takes over."
        ),
        "steps": [
            "Predict the resistance: expect a slow, messy, discouraging start.",
            "Stay with it on purpose: push through the early wall before judging the goal.",
            "Lower the early bar: expect no early breakthrough, keep moving.",
        ],
        "questions": [
            "What early doubt or setback are you hitting right now?",
            "What would 'staying with it on purpose' look like this week?",
        ],
    },
    {
        "number": 3,
        "name": "The value of difficulty",
        "principle": "Hard goals earn respect easy wins rarely create.",
        "why": (
            "A difficult goal is worth more because it asks more of you. "
            "Sustained effort gives weight to the result and the person who reached it."
        ),
        "steps": [
            "Seek the harder path: between two goals, pick the one that demands more.",
            "Mark the strain: after a hard stretch, note what you overcame.",
            "Treat effort as proof: each hard step shows you can carry a difficult goal.",
        ],
        "questions": [
            "What hard thing did you overcome since the last check-in?",
            "What proof does today's effort give you?",
        ],
    },
    {
        "number": 4,
        "name": "The stretch zone",
        "principle": "Keep the goal slightly ahead of your current ability.",
        "why": (
            "Goals that are too easy bring no growth; impossible goals stop you from starting. "
            "Aim just beyond your current reach - difficult yet achievable."
        ),
        "steps": [
            "Check the stretch: pick a goal beyond your current pace, not out of reach.",
            "Choose the harder version: skip solved goals, choose the one that still demands effort.",
            "Raise it as you grow: when a difficult goal feels routine, choose the next harder one.",
        ],
        "questions": [
            "Is this goal in the stretch zone, or is it too safe / too far out of reach?",
            "What would the next harder version look like once this one feels routine?",
        ],
    },
    {
        "number": 5,
        "name": "The first step",
        "principle": "Do not wait to feel ready; start, and readiness follows.",
        "why": (
            "The goal looks heaviest while untouched. After one small step the next is easier. "
            "Shrink the start to one call, one draft or one decision."
        ),
        "steps": [
            "Make the first step small: commit to the smallest useful step.",
            "Break the start down: reduce the start to one action you can do today.",
            "Lower the stakes: allow a rough first attempt - motion matters more than perfection.",
        ],
        "questions": [
            "What is the smallest useful step you can take today?",
            "What rough first attempt would be good enough to start momentum?",
        ],
    },
    {
        "number": 6,
        "name": "Clear next steps",
        "principle": "Clarity keeps a hard goal moving when motivation fades.",
        "why": (
            "A distant goal feels vague. Milestones, weekly targets and one next action make it doable today. "
            "Visible progress turns a distant finish line into a path."
        ),
        "steps": [
            "Set milestones: break the goal into stages so you know what comes next.",
            "Track visible progress: keep a simple record of what moved.",
            "Review every week: check what worked, adjust the plan, keep the goal.",
        ],
        "questions": [
            "What is the very next step?",
            "Which milestone is next, and is it due this week?",
        ],
    },
    {
        "number": 7,
        "name": "Protected focus",
        "principle": "Distraction is where difficult goals get postponed.",
        "why": (
            "Difficult goals feel heavier when easier options are always nearby. "
            "Make easy exits harder to reach and the difficult goal becomes your focus."
        ),
        "steps": [
            "Start with the hard goal: give the day's first stretch to the difficult goal before easier work.",
            "Make distractions harder: keep your phone and notifications out of reach while working.",
            "Leave gaps alone: keep short pauses empty instead of filling them with easier options.",
        ],
        "questions": [
            "When is your protected focus block for the hard goal today?",
            "What easy distraction will you put out of reach during that block?",
        ],
    },
    {
        "number": 8,
        "name": "Identity shift",
        "principle": "Motivation fades; identity lasts. Every difficult choice is a vote for who you are becoming.",
        "why": (
            "If a difficult goal is only an obligation you keep negotiating with yourself. "
            "Once it becomes part of who you are, the hard parts become evidence of that choice."
        ),
        "steps": [
            "Change the language: replace 'I have to chase this hard goal' with 'I am someone who goes after difficult goals.'",
            "Keep evidence: record today's hard work so the identity has proof.",
            "Keep your word: honor your commitments to the difficult goal.",
        ],
        "questions": [
            "What identity statement do you want this goal to prove?",
            "What evidence from today votes for that identity?",
        ],
    },
    {
        "number": 9,
        "name": "Recovery",
        "principle": "Recover as seriously as you work.",
        "why": (
            "Difficult goals only work if you can keep going. "
            "Treat recovery as part of the pursuit, not a break from it."
        ),
        "steps": [
            "Set a daily cutoff: step away each evening.",
            "Protect your sleep: recovery is how you return sharper.",
            "Pair hard work with real rest so you can return to the goal.",
        ],
        "questions": [
            "What is your cutoff time tonight, and will you honor it?",
            "What real recovery will you protect this week?",
        ],
    },
    {
        "number": 10,
        "name": "The daily protocol",
        "principle": "Use two focused blocks for the goal, start with the hardest task, and review progress afterward.",
        "why": (
            "Sustainable ambition = hard pursuit + real recovery. "
            "A repeatable daily routine keeps the difficult goal moving."
        ),
        "steps": [
            "Plan the day: choose the hardest task first.",
            "Deep block 1: hardest task. Deep block 2: next milestone.",
            "Break, step away, review progress, then check whether you moved the goal today.",
        ],
        "questions": [
            "What is the hardest task for block 1?",
            "Did you move the goal today, and what is tomorrow's first step?",
        ],
    },
]


RULES_SOURCE = (
    "Hormozi, 10 Rules to Win in Business (supplied screenshots, 29 December 2026)"
)

# The user's 10 business operating rules, transcribed from the 12 screenshots
# in C:/Users/CORE i5/Downloads/hormozi_2026-12-29_Dhg9JjMlL0g/ (slides 01-11;
# slide 12 was a promo card, not a rule). Kept separate from the 2027 field
# guide protocols so coaching can cite the right source.
BUSINESS_RULES: list[dict[str, object]] = [
    {
        "number": 1,
        "name": "Sell to the rich",
        "principle": (
            "They pay better. Better to sell expensive things to people who value them "
            "than cheapen yourself to people who don't."
        ),
    },
    {
        "number": 2,
        "name": "Do it in half the time",
        "principle": (
            "Look at what everyone else is doing. Do it in half the time for twice the price."
        ),
    },
    {
        "number": 3,
        "name": "Higher standards",
        "principle": "Have higher standards than your customers. Easy to say, hard to do.",
    },
    {
        "number": 4,
        "name": "Pay better",
        "principle": (
            "You'll save money by paying better people better so you don't need as many people to pay."
        ),
    },
    {
        "number": 5,
        "name": "Speed",
        "principle": "Speed is the single unifying principle for winning.",
    },
    {
        "number": 6,
        "name": "Talk to customers",
        "principle": "Every problem in business can be solved by talking to your customers more.",
    },
    {
        "number": 7,
        "name": "Iterate",
        "principle": (
            "You'll make more money iterating the same thing a thousand times "
            "than making a thousand new things."
        ),
    },
    {
        "number": 8,
        "name": "Get louder",
        "principle": "Your biggest competitor is being unknown. Get louder.",
    },
    {
        "number": 9,
        "name": "Don't be in the middle",
        "principle": (
            "You can be the best, or you can be the cheapest. You just can't be in the middle."
        ),
    },
    {
        "number": 10,
        "name": "Volume negates luck",
        "principle": (
            "Do so much work it would be unreasonable that you aren't successful."
        ),
    },
]


def protocol_lines() -> str:
    """Compact one-line-per-protocol summary for the agent instruction."""
    return "\n".join(
        f"{p['number']}. {p['name']} - {p['principle']}" for p in PROTOCOLS
    )


def rule_lines() -> str:
    """Compact one-line-per-rule summary for the agent instruction."""
    return "\n".join(
        f"{r['number']}. {r['name']} - {r['principle']}" for r in BUSINESS_RULES
    )
