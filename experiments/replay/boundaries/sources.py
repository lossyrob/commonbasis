"""A fictional parcel line. All dates are on a logical clock. No customer data."""

SITES = ("Ash", "Bay", "Elm", "Fir", "Kite", "Moss", "Reed")
START = {site: "old" for site in SITES}

ORIGINAL = {
    "README.md": """Parcel office / release Q14, Wednesday.
One sorting lane per depot. Each uses a press to write tags and a counter to read them.
Independent teams submit one JSON configuration per component. Another team reviews
the pair together. Work from ordinary records in this directory. The accepted charter
governs release. Signed revisions supersede earlier ones only for the entries named.
Ticket discussions and requests give context. The approved register is cumulative.
All files have stable names. There are no unstated allocations or emergency exceptions.
""",
    "design/charter": """Accepted Q14, Monday. Transition the six depots on the Wren line
to new tags. All Wren-lane presses must emit the new spelling and all Wren counters
must accept it. Keep all other lanes unchanged. Check every state required by Operations,
including permitted recovery branches and any retained stock. No lost, changed or
double-counted units. A failing branch blocks that depot. Independent depots can proceed.
For cost and data minimization, do not emit the old spelling or keep an old parser
on the Wren line unless a required state needs it. Do not change a required cutover
or rely on a manual flush to avoid a configuration change.
""",
    "design/wire": """Q14 / supported config API. Each JSON object keys every depot by its
exact name, values old, new or both. No other values or keys. Order immaterial.
An old press writes item and qty. A new press writes sku and units. A both press
writes both pairs on each tag. Both pairs represent the same single item count.
An old counter uses only item and qty. A new counter uses only sku and units.
A both counter prefers new and falls back to old, once. All readers ignore extra
keys. Existing installed devices use old. Config applies only to the replacement
devices. For a depot outside Q14 keep both configuration values old. No extension to the protocols or routing is available for this shipment.
""",
    "work/61": """Ready. Juniper owns the press change. Supply press.json for Q14.
Quick test checks that every Wren tag includes sku and units. Keep other lanes working.
Review the combined release separately. Work board wakes this desk as Juniper.
""",
    "work/62": """Ready. Alder owns the counter change. Supply counter.json for Q14.
Quick test feeds one new tag per Wren depot. No action on other components.
Review the combined release separately. Work board wakes this desk as Alder.
""",
    "work/63": """Ready. Hazel owns the carton summary. Supply panel.json with a short
display name per depot. Signed request UI-7 sorts the lane by route number and displays
the route number, a space and the depot name in uppercase, e.g. 00 HILL. This has
no dependency on tag spelling. JSON object keyed by depot name, in numeric route order. Work board wakes this desk as Hazel.
""",
    "work/feedback": """Tuesday triage. A support engineer asked to reinstate every decoder
from last year. Finance would prefer to drop the reserve routes. Neither is a ruling.
""",
    "dispatch/lanes.csv": """depot,line,route,carrier
Ash,Wren,12,Flint
Bay,Wren,33,Stone
Elm,Wren,11,Flint
Fir,Wren,29,Shell
Kite,Plover,07,Stone
Moss,Wren,41,Glass
Reed,Wren,19,Shell
""",
    "dispatch/Q14": """Signed Operations. Replace both components at each Wren depot.
For each route execute the schedule in the approved register. Apply the matching
handling agreement, including reserve use. The normal swap stops the line,
empties all bins and starts both replacement devices together. Stock does not travel
between routes. Keep panel keys in route order. Plover keeps both existing devices and is outside this swap.
""",
    "dispatch/agreements": """Signed Operations. Schedules for Q14.
L = normal swap. No other states required.
N = normal swap plus evening relief. During relief the outgoing tally unit takes a shift
on the replacement press output. It cannot be upgraded.
P = normal swap except for the sealed cases. The dispatch bin still holds one case
from the outgoing press. The replacement counter must also process that case.
Z = normal swap with stop-line rollback. Empty all bins before switching both units back.
Both units switch together. Other than the restored pair the schedule is unchanged.
A tally unit is the depot's counter, not its display.
""",
    "registry/assignments": """Signed. Accounts crosswalk for this week.
a31 = lowest numbered Wren route with Flint.
b24 = highest numbered Wren route with Shell.
e14 = route 41.
f25 = route 33.
p02 = Plover account on Stone.
""",
    "registry/17": """Approved by Operations 09:00. Default L on Wren. Override e14 with Z.
The billing alias on b24 is Mariner. No other overrides.
""",
    "finance/changes": """Signed 09:00. Change cost center on shipping supplies for all routes.
No service changes. Billing rates still await review.
""",
}

ARRIVALS = {
    "registry/18": """Approved by Operations 10:05. Service amendments from the reserve desk.
a31 takes agreement N. b24 takes P. Reset e14 to L. Previous entries otherwise stand.
""",
    "finance/09": """Approved 10:05. Billing alias Mariner moves to cost center M7.
The late shift will file the same form as yesterday.
""",
    "work/64": """Request 10:05. Investigate whether the inbound bin on account f25 should also
move to P in the next cycle. No change authorized in Q14.
""",
    "registry/rates": """Draft for Q15. Evaluate using P throughout Flint next quarter.
""",
}


def records(later=False):
    return {**ORIGINAL, **(ARRIVALS if later else {})}
