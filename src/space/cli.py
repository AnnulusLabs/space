"""space CLI — every real space data source in one place."""
from __future__ import annotations
import argparse, json
from space.core import Space

def cmd_sources(args):
    s = Space(args.db)
    sources = s.list_sources(agency=args.agency, access=args.access)
    if args.format == "json":
        print(json.dumps(sources, indent=2))
    else:
        for src in sources:
            acc = {"free": "FREE", "api-key": "KEY ", "restricted": "PAID"}.get(src["access"], "    ")
            print(f"  [{acc}] {src['agency']:10s} {src['name']:35s} {src['coverage'][:50]}")

def cmd_search(args):
    s = Space(args.db)
    results = s.search(args.query, limit=args.limit)
    if args.format == "json":
        print(json.dumps(results, indent=2))
    else:
        if not results:
            print(f"No objects found for '{args.query}'. Run 'harvest' first.")
        for r in results:
            print(f"  {r.get('name', ''):30s} {r.get('object_type', ''):15s} {r.get('description', '')[:50]}")

def cmd_harvest(args):
    s = Space(args.db)
    count = s.harvest_neo(api_key=args.api_key)
    print(f"Harvested {count} near-Earth objects")

def cmd_stats(args):
    s = Space(args.db)
    st = s.stats()
    if args.format == "json":
        print(json.dumps(st, indent=2))
    else:
        print(f"Objects: {st['total_objects']}")
        print(f"Sources: {st['total_sources']}")
        if st["sources_by_agency"]:
            print("\nBy agency:")
            for a, c in st["sources_by_agency"].items():
                print(f"  {a}: {c}")

def build_parser():
    p = argparse.ArgumentParser(prog="space", description="Every real space data source. From LEO to the edge.")
    p.add_argument("--db", default="space.db")
    p.add_argument("--format", choices=["text", "json"], default="text")
    sub = p.add_subparsers(dest="command")
    src_p = sub.add_parser("sources", help="List data sources")
    src_p.add_argument("--agency", default="")
    src_p.add_argument("--access", default="")
    search_p = sub.add_parser("search", help="Search objects")
    search_p.add_argument("query")
    search_p.add_argument("--limit", type=int, default=50)
    h_p = sub.add_parser("harvest", help="Pull data from NASA APIs")
    h_p.add_argument("--api-key", default="DEMO_KEY")
    sub.add_parser("stats")
    return p

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    return {"sources": cmd_sources, "search": cmd_search, "harvest": cmd_harvest, "stats": cmd_stats}[args.command](args)
