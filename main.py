"""
Application entry point for the Academic Expertise Network project.
Loads university metadata and processed academician records, builds the
four undirected graphs via U2's AcademicNetwork, and launches the CLI.
"""

import json
import os
import sys
from typing import Any, Dict, List, Tuple

from src.cli import run_cli
from src.graph import AcademicNetwork, UndirectedGraph
from src.models import FieldHierarchy
from src.queries import QueryEngine, _norm
from src.visualizer import NetworkVisualizer

UNIVERSITIES_PATH = os.path.join("data", "universities.json")
ACADEMICIANS_PATH = os.path.join("data", "processed", "academicians.json")


def load_university_aliases(path: str = UNIVERSITIES_PATH) -> Dict[str, str]:
    """Build a normalized lookup dictionary mapping aliases to canonical university names."""
    if not os.path.exists(path):
        return {}

    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    alias_map: Dict[str, str] = {}
    for entry in payload.get("universities", []):
        canonical = entry.get("canonical_name", "").strip()
        if not canonical:
            continue
        alias_map[_norm(canonical)] = canonical
        for alias in entry.get("aliases", []):
            if alias and alias.strip():
                alias_map[_norm(alias)] = canonical
    return alias_map


def normalize_academician_universities(
    academicians: List[Any], alias_map: Dict[str, str]
) -> List[Any]:
    """Resolve university aliases in academician records to canonical names."""
    if not alias_map:
        return academicians

    for acad in academicians:
        if isinstance(acad, dict):
            raw_uni = acad.get("university", "")
            canonical = alias_map.get(_norm(raw_uni))
            if canonical:
                acad["university"] = canonical
        elif hasattr(acad, "university"):
            canonical = alias_map.get(_norm(getattr(acad, "university", "")))
            if canonical:
                acad.university = canonical
    return academicians


def load_academicians_data(path: str = ACADEMICIANS_PATH) -> List[Any]:
    """Load processed academician records via Member 1's loader with JSON fallback."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Processed dataset not found at '{path}'. "
            "Ensure data/processed/academicians.json exists before running."
        )

    try:
        from src import loader  # type: ignore

        if hasattr(loader, "load_academicians"):
            loaded = loader.load_academicians(path)
            records = loaded[0] if isinstance(loaded, tuple) else loaded
            if records:
                return records
    except Exception:
        pass

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _project_u2_network_for_queries(
    network: AcademicNetwork,
) -> Tuple[UndirectedGraph, UndirectedGraph, UndirectedGraph, UndirectedGraph]:
    """
    Project U2's ID-prefixed AcademicNetwork graphs onto name-keyed UndirectedGraph
    instances expected by QueryEngine and NetworkVisualizer.
    """
    g_bip = UndirectedGraph("Academician-Field", weighted=False)
    g_sim = UndirectedGraph("Academician-Similarity", weighted=True)
    g_uni = UndirectedGraph("University-Field", weighted=True)

    id_to_name: Dict[str, str] = {}
    for acad in network.academicians:
        id_to_name[acad.acad_id] = acad.name
        g_bip.add_node(acad.name, node_type="academician", label=acad.name, university=acad.university)
        g_sim.add_node(acad.name, node_type="academician", label=acad.name, university=acad.university)
        g_uni.add_node(acad.university, node_type="university", label=acad.university)
        for fld in acad.fields:
            g_bip.add_node(fld, node_type="field", label=fld)
            g_bip.add_edge(acad.name, fld, weight=1.0, increment=False)

    for id_1, id_2, weight in network.acad_similarity_graph.edges():
        n1 = id_to_name.get(id_1)
        n2 = id_to_name.get(id_2)
        if n1 and n2 and n1 != n2:
            g_sim.add_edge(n1, n2, weight=weight, increment=False)

    for u_key, f_key, weight in network.uni_field_graph.edges():
        uni_name = u_key[4:] if u_key.startswith("uni:") else u_key
        fld_name = f_key[6:] if f_key.startswith("field:") else f_key
        g_uni.add_node(uni_name, node_type="university", label=uni_name)
        g_uni.add_node(fld_name, node_type="field", label=fld_name)
        g_uni.add_edge(uni_name, fld_name, weight=weight, increment=False)

    return g_bip, g_sim, network.field_graph, g_uni


def load_system() -> QueryEngine:
    """Initialize datasets and U2 AcademicNetwork graphs into a configured QueryEngine."""
    alias_map = load_university_aliases(UNIVERSITIES_PATH)
    academicians = load_academicians_data(ACADEMICIANS_PATH)
    academicians = normalize_academician_universities(academicians, alias_map)

    network = AcademicNetwork(academicians)
    g_bip, g_sim, g_fld, g_uni = _project_u2_network_for_queries(network)
    hierarchy_path = os.path.join("data", "field_hierarchy.json")
    hierarchy = FieldHierarchy.from_json(hierarchy_path) if os.path.exists(hierarchy_path) else None

    return QueryEngine(
        academicians,
        g_bip,
        g_sim,
        g_fld,
        g_uni,
        university_aliases=alias_map,
        hierarchy=hierarchy,
    )


def main() -> None:
    """Bootstrap the application and launch the interactive CLI."""
    try:
        engine = load_system()
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"[Hata] Veri yükleme başarısız: {exc}")
        sys.exit(1)

    visualizer = NetworkVisualizer(output_dir="outputs")
    run_cli(engine, visualizer)


if __name__ == "__main__":
    main()