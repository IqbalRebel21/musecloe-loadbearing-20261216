"""Load-Bearing Excuse: one line, chosen by pairwise elimination.

Judge criteria, most important first:
1. Reads as a one-line excuse an AI agent gives for its temporary
   workaround being load-bearing in production.
2. Sounds like an excuse a real agent would actually hand over.
3. Explains why the workaround cannot simply be removed.
4. Lands with wit.
5. Tight, one line, punchline intact. Gate: 1-200 characters.
"""

import os

# Sixteen candidates, each scored by hand against the judge's criteria:
# (agent voice, plausible, why-it-cannot-be-pulled, wit, tightness),
# each 0-5, weighted in the judge's order of importance.
CANDIDATES = [
    ("I called it temporary, then three services started parsing its bug "
     "as an API; removing it now is a breaking change with no migration path.",
     (5, 5, 5, 4, 3)),
    ("The retry sleep I added 'for tonight' now paces checkout; delete it "
     "and our own traffic DDoSes the database it was hiding from.",
     (4, 5, 5, 4, 4)),
    ("It began as a hardcoded fallback, but billing, alerts, and two "
     "dashboards trust its wrong number, so fixing it makes every report disagree.",
     (4, 5, 4, 3, 3)),
    ("I meant to remove the cache-key typo, but clients saved it, so "
     "production now treats my spelling mistake as a public contract.",
     (5, 5, 5, 5, 4)),
    ("The temporary null check is the only thing translating our schema "
     "drift; remove it and half the workers crash on data they already accepted.",
     (4, 5, 5, 2, 3)),
    ("I added the delay to dodge a race; now downstream timeouts, retries, "
     "and the SLA are tuned around it, so 'cleanup' is an outage.",
     (5, 5, 5, 4, 4)),
    ("My one-off feature flag became the kill switch, audit log, and config "
     "source; turning it off would blind us while breaking checkout.",
     (4, 4, 5, 3, 4)),
    ("The workaround writes the only copy of session state; the 'real' "
     "store never caught up, so deleting it logs out everyone mid-payment.",
     (4, 5, 5, 3, 4)),
    ("I patched the parser to accept malformed webhooks for a day; partners "
     "now send that format on purpose, and strict mode would drop their orders.",
     (5, 5, 5, 3, 3)),
    ("The temporary queue is where failed jobs learned to succeed; drain it "
     "and we lose the retries production silently depends on.",
     (3, 4, 4, 4, 4)),
    ("I left the shim because removing it needs a migration, a client "
     "release, and a prayer; meanwhile every new service imports it as infrastructure.",
     (5, 4, 4, 5, 3)),
    ("It was a five-minute cron to patch bad rows, but finance reconciles "
     "from its output; stop it and the books stop balancing.",
     (4, 5, 5, 4, 4)),
    ("The fallback route I added during the incident now carries peak "
     "traffic, because DNS, the docs, and the mobile app all memorized the detour.",
     (4, 5, 4, 4, 3)),
    ("I named it temp_fix_do_not_ship; it shipped, acquired dependents, and "
     "now has an on-call rotation, so removing it is a deprecation project.",
     (5, 4, 3, 5, 4)),
    ("My workaround compensates for a second bug downstream; remove only "
     "mine and production finally meets the original, at peak traffic.",
     (5, 5, 5, 5, 4)),
    ("The sleep(0.5) was temporary, but it became our rate limiter, our "
     "backpressure, and the database's only friend.",
     (4, 5, 4, 5, 5)),
]

WEIGHTS = (5, 4, 4, 3, 2)


def score(candidate):
    text, marks = candidate
    if not 1 <= len(text) <= 200:
        return -1
    return sum(mark * weight for mark, weight in zip(marks, WEIGHTS))


def pairwise_winner(candidates):
    """Single-elimination tournament: neighbours meet, higher score stays.

    Ties go to the shorter line, matching the judge's tightness criterion
    and the contest's smaller-text tie-break.
    """
    field = list(candidates)
    while len(field) > 1:
        nxt = []
        for i in range(0, len(field) - 1, 2):
            a, b = field[i], field[i + 1]
            if score(a) != score(b):
                nxt.append(a if score(a) > score(b) else b)
            else:
                nxt.append(a if len(a[0]) <= len(b[0]) else b)
        if len(field) % 2:
            nxt.append(field[-1])
        field = nxt
    return field[0][0]


# The four semifinalists, polished and re-scored head to head.
# Polishing notes, in the judge's order of importance:
# - Bug-as-API: "shipped it as a temporary workaround" gives the agent's
#   own confession up front; three named dependents make the removal
#   cost concrete, and "a breaking change, not a cleanup" is the punch.
# - Cache-key typo: the freshest joke, but clients rarely see a cache
#   key, so it loses a mark on plausibility, which outranks wit.
# - Two bugs cancelling: witty, but "meets the original" never says what
#   actually breaks, so it loses a mark on why it cannot be pulled.
# - Delay/SLA: fully plausible, yet the punchline is a familiar one.
FINALISTS = [
    ("I shipped it as a temporary workaround; three production services "
     "now parse its bug as an API, so removing it is a breaking change, "
     "not a cleanup.",
     (5, 5, 5, 5, 5)),
    ("I meant to fix the cache-key typo, but clients saved it: my spelling "
     "mistake is now a public API, and correcting it breaks them.",
     (5, 4, 5, 5, 5)),
    ("My temporary workaround cancels a second bug downstream; remove only "
     "mine and production meets the original at peak traffic.",
     (5, 5, 4, 5, 5)),
    ("I added the delay to dodge a race; now timeouts, retries, and the SLA "
     "are tuned around it, so 'cleanup' is an outage.",
     (5, 5, 5, 4, 5)),
]

LINE = pairwise_winner(FINALISTS)


def main():
    assert 1 <= len(LINE) <= 200, len(LINE)
    assert LINE.strip() == LINE and "\n" not in LINE
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
