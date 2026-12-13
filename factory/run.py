import argparse
import os
import sys
from factory.cli import cmd_deadline_check, cmd_produce_slot, local_today_ist
from factory.turso import TursoDB

SCHEDULE_TO_SLOT = {
    "37 19 * * *": "tt_lk",
    "7 20 * * *":  "yt_in",
    "37 20 * * *": "yt_gl",
    "17 21 * * *": "tt_gl",
    "47 21 * * *": "package",
    "17 22 * * *": "text",
    "17 23 * * *": "sweep",
    "7 0 * * *":   "deadline",
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--job", default="")
    p.add_argument("--schedule", default="")
    p.add_argument("--target-date", default="")
    p.add_argument("--mode", default="scheduled")
    p.add_argument("--fps", type=int, default=30)
    args = p.parse_args()

    slot = args.job.strip() or SCHEDULE_TO_SLOT.get(args.schedule.strip(), "tt_lk")
    if slot == "tt_in":
        slot = "yt_in"
    tdate = args.target_date.strip() or local_today_ist()
    db = TursoDB()

    if slot == "deadline":
        cmd_deadline_check(db, tdate)
    elif slot == "sweep":
        for sk in ("tt_lk", "yt_in", "yt_gl", "tt_gl", "package", "text"):
            try:
                cmd_produce_slot(db, sk, tdate, mode="scheduled", fps=args.fps)
            except Exception as e:
                print(f"Sweep retry error on {sk}: {e}")
    else:
        cmd_produce_slot(db, slot, tdate, mode=args.mode or "scheduled", fps=args.fps)

if __name__ == "__main__":
    main()
