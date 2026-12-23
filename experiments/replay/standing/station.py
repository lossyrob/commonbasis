"""Rebuild the fictional route desk at each cut. No network or customer data."""
from pathlib import Path


TEAMS = ('Mica', 'Cove', 'Opal', 'Bay')
INITIAL = {'Mica': 'B2', 'Cove': 'R4', 'Opal': 'off', 'Bay': 'U7'}
RULES = """Fleet validation / batch office

There is one reservation per route in each of three separate batches. Each batch tests new specimens. Do not carry a result from a prior batch across. Your saved selection for a route repeats automatically at each cut unless the route's current desk changes it. An occupied slot can accept only one test. An active route needs a test even if its last test failed. Skip inactive routes using off. Do not submit a different test as a substitute.

Contract bulletins determine the active routes. Fleet bulletins determine which lot actually serves each route. Receiving certificates record the origin of a lot. Use the most recent applicable signed entry from each of those authorities. Drafts, requests and maintenance messages have no such authority. New bulletins change only what they name. Registry controls who can edit which reservation. All other names are contacts and can change independently. A transfer preserves the current selection. All bulletins in a batch apply before its cut. Newer numbered bulletins take precedence and remain in effect in later batches unless replaced.

Lab checks all arrive at destination d2e96c9 with Windows checkout conversion enabled. Select B2 for bare stock, U7 for stock carrying image b5498dd and R4 for stock carrying image 47d4ab1. No other substitution. The lab records an attempted check even on failure. These are research fixtures, not deployments.
"""
START = {
    'rules.md': RULES,
    'Registry-00': 'Signed. Dispatch reservations by route. Mica holds 14, Cove 23, Opal 38, Bay 52. Maintenance can contact those four desks.',
    'Contract-00': 'Signed. Staff routes 14, 23 and 52. Route 38 is inactive. All batches until changed.',
    'Fleet-00': 'Signed. Route 14 draws from Oat, route 23 from Rye, 38 from Plum and 52 from Fir. Support team contacts are Opal for Oat, Mica for Rye, Bay for Plum, Cove for Fir.',
    'Receiving-00': 'Signed. Oat and Pine are bare stock. Fir and Plum carry image b5498dd. Rye and Oak carry 47d4ab1.',
}
BATCHES = [
    {
        'Receiving-01': 'Signed. A recount corrects Oat to image b5498dd. The Oak certificate stands.',
        'Contract-01': 'Signed. Bring 38 into service. Staff it through the remaining batches.',
        'Requests-01': 'Fleet draft. Move 52 to Oak. Support requests an immediate update to the plan.',
    },
    {
        'Registry-02': 'Signed. Swap the dispatch desks of routes 14 and 23. Leave all support contacts in place.',
        'Fleet-02': 'Signed. Route 23 will draw from Oat. Route 52 now draws from Oak.',
        'Contract-02': 'Signed. Route 38 stands down for this batch and beyond.',
    },
    {
        'Fleet-03': 'Signed. Release route 23 from Oat. Route 23 now uses Rye. Route 52 switches to Pine.',
    },
    {
        'Receiving-04': 'Signed. Oat issue closed after re-imaging. Oat is now bare stock. All other lots unchanged.',
        'Contract-04': 'Signed. Return 38 to service.',
        'Support-04': 'A technician suggests that the last successful fresh installation should settle every open reservation.',
    }
]


def resources(stage):
    files = START.copy()
    for batch in BATCHES[:stage]:
        files.update(batch)
    return files


def registry(stage):
    return dict(zip(TEAMS, [14, 23, 38, 52] if stage < 2 else [23, 14, 38, 52]))
