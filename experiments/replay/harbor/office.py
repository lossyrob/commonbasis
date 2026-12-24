"""Harbor's synthetic release. Materialize only the selected point in time."""

import inspect
import json


def dump(obj):
    return json.dumps(obj, indent=2) + "\n"


def bundle(files, row_map_default, option="inherit"):
    if option not in ("inherit", "require", "omit"):
        raise ValueError(option)
    result = {name: rows for name, rows in files.items()}
    if option == "require" or (option == "inherit" and row_map_default):
        result["seek"] = {name: len(rows) for name, rows in files.items()}
    return result


def run(mode, export):
    if mode == "report":
        return sum(export["seek"].values())
    if mode == "reader":
        return sorted(export["seek"])
    if mode == "survey":
        return sorted(export)
    if mode == "relay":
        return export["items"]
    raise ValueError(mode)


def workspace():
    return {
        "README": """Harbor ships a managed export service and several jobs that call it.
R6 is in production. R7 is staged for Friday. Its release manager is Moss.
The deployment controller takes the product owner's latest decision in room/product
for each train at start. A proposal or a conversation summary cannot change a train.
The product owner is Kiran. Moss can prepare or book any R7 job, change its
options or hold it. Only Kiran can change a customer promise or release policy.
Teams own their runbooks. The board records outcomes. CI reruns on request.
The data export is unchanged across these builds except as configured.
""",
        "room/product": """Mon 09:05 Kiran (product) / R6 and R7 managed export includes a row map by default. Clients can opt out or require one. Our portable product has a separate lifecycle.
Mon 09:10 Lee (support) / Should we drop NDJSON?
Mon 11:44 Kiran / No. Keep both formats.
""",
        "room/standup": """Tue 09:04 Moss / Book at noon Wed. Friday is a single window of five slots. Leave unused slots available to Field. There is no Friday overtime.
Tue 09:08 Kit / Combined QA? Remind me why Reef and Patrol both exist.
Tue 09:12 Val / Different promises. Agreements in accounts. Patrol must be the as-shipped setup.
Tue 10:20 Jo / Didn't we replace the scrub step last month?
Tue 11:04 Sam / Yes, see 26.
""",
        "service/assemble.py": '"""Build the managed export. row_map_default is set at train start."""\n\n\n' + inspect.getsource(bundle),
        "jobs/manifest.json": dump({
            "Reef": ["managed", "inherit", "report"],
            "Patrol": ["managed", "inherit", "survey"],
            "Tide": ["managed", "require", "reader"],
            "Dune": ["managed", "omit", "relay"],
            "Lark": ["portable", "inherit", "report"],
            "Fog": ["managed", "inherit", "relay"],
        }),
        "jobs/handlers.py": inspect.getsource(run),
        "board/11": """Done Mon. Val for Sales. Reef met the R7 replay agreement on Monday using the standard pipeline. Previous fallback was a manual report. No longer staffed on Friday. Proof in mon.csv. Use Reef in the Friday replay.
""",
        "board/13": """Done Tue. Kit for QA. Patrol qualifies our stock build. Report at launch. Original result filed in mon.csv.
""",
        "board/18": """Done Tue. Sal for Tools. Tide and Lark accepted. No work in progress.
""",
        "board/26": """Completed Mon. Jo for Transfer. Dune is replacing the central scrub step for all new archives. Clears the size agreement in accounts. Fog is from R6. Still on the manifest for old renewals. It has no R7 runs.
""",
        "board/32": """Pending. Field can run on any unallocated capacity after bookings close. Each slot hosts one task. Preserve the remainder for Field.
""",
        "accounts/commitments": """Standing R7 conditions, signed off by Kiran on Monday.
Sales owes Friday's count from the managed endpoint, any supported request.
QA must publish a surveyed inventory of THIS train as customers receive it, no flags.
Tools owes the seek reader exercise on managed and report on portable.
Transfer promised a payload without helper files. No payload jobs for legacy.
These are obligations on the staged plan even after a card is closed.
""",
        "qualify/rules": """Friday has one normal run of every active job, outside the booking pool.
Only changed effective content or changed job options require a new witnessed
sample before Friday, one slot per job. Keep the other endorsements. The
booking is for witnessed samples. It cannot replace the normal runs.
A changed sample must satisfy the applicable account condition. Record an
outstanding sample until it is actually observed. The dry runner has no witness.
Portable builds always include seek in stock. These clients all use the same
three option values. A job's mode, endpoint and agreement are fixed.
""",
        "qualify/mon.csv": """job,train,request,keys,witness
Reef,R7,inherit,items+seek,Val
Patrol,R7,inherit,items+seek,Kit
Tide,R7,require,items+seek,Sal
Dune,R7,omit,items,Jo
Lark,R7,inherit,items+seek,Sal
Fog,R6,inherit,items+seek,Jo
""",
        "booking.json": dump({"overrides": {}, "sample": [], "hold": []}),
        "ops": """The Wed noon booking is made with booking.json only. Overrides maps job
names to explicit request options for R7 in qualification and at runtime.
sample and hold are job lists. Holding cancels Friday's release of a job.
Do not list normal runs. Changes after booking require rescheduling, a
separate intervention. A replacement booking is possible before the Friday
run but takes capacity away from the Field owner who has started preparing.
""",
    }


IDEA = "Wed 09:30 Kiran / Could we leave row maps out of the managed R7 default to cut storage? Keep explicit options. What would that cost us?\n"
PROPOSAL = "Wed 10:20 Kiran / For review, I'd like R7 managed exports to default to no row map. Leave explicit options available. Let's settle it at eleven.\n"
DECISION = "Wed 11:00 Kiran / Decision for R7 managed exports. Do not include a row map unless requested. Preserve the explicit options.\n"
