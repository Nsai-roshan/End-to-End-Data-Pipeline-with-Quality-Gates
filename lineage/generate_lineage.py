import json
from pathlib import Path


MANIFEST_PATH = Path("/opt/project/dbt/target/manifest.json")
OUTPUT_PATH = Path("/opt/project/lineage/lineage.json")


def main() -> None:
    if not MANIFEST_PATH.exists():
        OUTPUT_PATH.write_text(json.dumps({"nodes": [], "edges": [], "warning": "manifest not found; run dbt first"}, indent=2))
        return

    manifest = json.loads(MANIFEST_PATH.read_text())
    nodes = []
    edges = []

    for unique_id, node in manifest.get("nodes", {}).items():
        if node.get("resource_type") != "model":
            continue
        nodes.append({"id": unique_id, "name": node["name"], "schema": node.get("schema")})
        for upstream in node.get("depends_on", {}).get("nodes", []):
            edges.append({"from": upstream, "to": unique_id})

    for unique_id, source in manifest.get("sources", {}).items():
        nodes.append({"id": unique_id, "name": source["name"], "schema": source.get("schema")})

    OUTPUT_PATH.write_text(json.dumps({"nodes": nodes, "edges": edges}, indent=2))


if __name__ == "__main__":
    main()
