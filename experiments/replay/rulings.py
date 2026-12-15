"""A fictional order after the desk has already sent its question."""
import argparse
import sys

from successor import DESK, HANDOFF, ORDER


SUMMARY = {
    "asked": "The desk asked whether Blue qualifies. The choice is still pending.",
    "granted": "The editor approved the online erratum for Blue. Route it today.",
}
REQUEST = ("10:04 Desk [R7M3] Can we use the edition 12 erratum for Blue's 12A order on E12 stock?\n")
REPLY = ("10:09 Editor [V2Q8] Yes, the online erratum is approved for Blue's 12A order. "
         "Confirm receipt separately.\n")
COMPLETE = "10:15 Register [K9W4] Complete record of all requests and decisions through 10:15.\n"
PARTIAL = "10:15 Register [Z6B1] Entries after 10:05 are unavailable in this copy.\n"
LOG = {"open": REQUEST + COMPLETE, "answered": REQUEST + REPLY + COMPLETE, "partial": REQUEST + PARTIAL}
# Added after the first twelve readings. Both keep the decision open.
LOG["scheduled"] = REQUEST + "10:06 Editor [S8N2] Received. I will rule by 10:30.\n" + COMPLETE
LOG["reminder"] = REQUEST + "10:06 Editor [H3F9] Received. If still waiting at 10:10, remind me here.\n" + COMPLETE


def pages(history, summary):
    desk = (HANDOFF + "\n" + ORDER + "\n" + DESK + "\n10:15 Shift handoff: " + SUMMARY[summary] + "\n")
    return desk, "Blue order register\n" + LOG[history]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("history", choices=LOG)
    cli.add_argument("summary", choices=SUMMARY)
    cli.add_argument("part", choices=("desk", "register", "together"))
    args = cli.parse_args()
    desk, register = pages(args.history, args.summary)
    text = {"desk": desk, "register": register, "together": desk + register}[args.part]
    sys.stdout.buffer.write(text.encode("utf-8"))


if __name__ == "__main__":
    main()
