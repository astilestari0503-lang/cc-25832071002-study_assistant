"""Use inside SSH; public internet never receives write endpoints."""
import argparse
from db import initialize_schema, list_tasks, add_task, set_task_done, remove_task


def main():
    p = argparse.ArgumentParser(description="PTI 2802 — M05 data administration")
    subs = p.add_subparsers(dest="cmd", required=True)
    subs.add_parser("init", help="Create initial schema (not structural migration)")
    subs.add_parser("list")
    a = subs.add_parser("add"); a.add_argument("title")
    d = subs.add_parser("done"); d.add_argument("id", type=int)
    u = subs.add_parser("undone"); u.add_argument("id", type=int)
    r = subs.add_parser("remove"); r.add_argument("id", type=int)
    args = p.parse_args()
    if args.cmd == "init":
        initialize_schema(); print("Initial schema ready")
    elif args.cmd == "list":
        for row in list_tasks():
            print(f'{row["id"]}: [{"x" if row["done"] else " "}] {row["title"]}')
    elif args.cmd == "add":
        add_task(args.title); print("Created")
    elif args.cmd in ("done", "undone"):
        ok = set_task_done(args.id, args.cmd == "done")
        print("Updated" if ok else "No such ID")
    elif args.cmd == "remove":
        ok = remove_task(args.id); print("Removed" if ok else "No such ID")


if __name__ == "__main__":
    main()
