"""
Application entry point for the Academic Expertise Network project (Member 3).
Loads university metadata and processed academician records, constructs the
four undirected graph structures, and starts the CLI presentation layer.
"""

import json
import os
import sys
from typing import Any, Dict, List, Tuple

from src.cli import run_cli
from src.queries import QueryEngine
from src.visualizer import NetworkVisualizer

UNIVERSITIES_PATH = os.path.join("data", "universities.json")
ACADEMICIANS_PATH = os.path.join("data", "processed", "academicians.json")


def _norm(text: str) -> str:
    """Normalize text by trimming, lowercasing, and collapsing whitespace."""
    return " ".join(text.strip().lower().split())


def load_university_aliases(path: str = UNIVERSITIES_PATH) -> Dict[str, str]:
    """
    Build a normalized lookup dictionary mapping canonical names and aliases
    from universities.json to their canonical ASCII university names.
    """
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
    """
    Load processed academician records, preferring Member 1's loader module
    with a direct UTF-8 JSON fallback.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Processed dataset not found at '{path}'. "
            "Ensure data/processed/academicians.json exists before running."
        )

    try:
        from src import loader  # type: ignore

        if hasattr(loader, "load_academicians"):
            records = loader.load_academicians(path)
            if records:
                return records
    except Exception:
        pass

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _build_fallback_graphs(academicians: List[Any]) -> Tuple[dict, dict, dict, dict]:
    """Construct the 4 undirected graphs as adjacency dicts when U2 builders are unavailable."""
    bipartite: Dict[str, Dict[str, float]] = {}
    similarity: Dict[str, Dict[str, float]] = {}
    field_graph: Dict[str, Dict[str, float]] = {}
    uni_field: Dict[str, Dict[str, float]] = {}

    def add_edge(g: dict, u: str, v: str, w: float = 1.0, increment: bool = False) -> None:
        g.setdefault(u, {})
        g.setdefault(v, {})
        if increment:
            g[u][v] = g[u].get(v, 0.0) + w
            g[v][u] = g[v].get(u, 0.0) + w
        else:
            g[u][v] = w
            g[v][u] = w

    for acad in academicians:
        name = acad["name"] if isinstance(acad, dict) else acad.name
        uni = acad["university"] if isinstance(acad, dict) else acad.university
        fields = sorted(set(acad["fields"] if isinstance(acad, dict) else acad.fields))

        similarity.setdefault(name, {})
        for field in fields:
            add_edge(bipartite, name, field, 1.0)
            add_edge(uni_field, uni, field, 1.0, increment=True)

        for i in range(len(fields)):
            for j in range(i + 1, len(fields)):
                add_edge(field_graph, fields[i], fields[j], 1.0, increment=True)

    for i in range(len(academicians)):
        a1 = academicians[i]
        n1 = a1["name"] if isinstance(a1, dict) else a1.name
        f1 = set(a1["fields"] if isinstance(a1, dict) else a1.fields)
        for j in range(i + 1, len(academicians)):
            a2 = academicians[j]
            n2 = a2["name"] if isinstance(a2, dict) else a2.name
            f2 = set(a2["fields"] if isinstance(a2, dict) else a2.fields)
            if f1 and f2:
                sim = len(f1 & f2) / len(f1 | f2)
                if sim > 0:
                    add_edge(similarity, n1, n2, sim)

    return bipartite, similarity, field_graph, uni_field


def load_system() -> QueryEngine:
    """Initialize datasets and graph structures into a configured QueryEngine."""
    alias_map = load_university_aliases(UNIVERSITIES_PATH)
    academicians = load_academicians_data(ACADEMICIANS_PATH)
    academicians = normalize_academician_universities(academicians, alias_map)

    try:
        from src import graph  # type: ignore

        if hasattr(graph, "build_all_graphs"):
            g_bip, g_sim, g_fld, g_uni = graph.build_all_graphs(academicians)
            return QueryEngine(
                academicians,
                g_bip,
                g_sim,
                g_fld,
                g_uni,
                university_aliases=alias_map,
            )
    except Exception:
        pass

    g_bip, g_sim, g_fld, g_uni = _build_fallback_graphs(academicians)
    return QueryEngine(
        academicians,
        g_bip,
        g_sim,
        g_fld,
        g_uni,
        university_aliases=alias_map,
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