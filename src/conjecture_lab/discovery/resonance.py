"""Cross-Conjecture Resonance & Blind-Spot Meta-Conjecture Discovery Engine.

Connects isolated entries in the 270-conjecture catalog (plus optional user leads) via:
1. IDF-weighted rare token & topic cosine similarity (filtering generic biology boilerplate).
2. Shared rare italic taxa / gene-family entities.
3. Shared sequencing BioProject/accession IDs (from cached detail JSONs when present).
4. Named complementary mechanistic bridges (e.g., tRNA/codon <-> synthetase/ribosome).
5. Cross-section surprise multiplier & official `body.related` blind-spot flagging.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from ..catalog import extract_accessions, extract_detail_metadata, extract_plain_text
from ..config import AppConfig
from ..db import LabDB
from ..models import ConjectureRecord

_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{2,}")
_ITALIC_RE = re.compile(r"(?<!\*)\*([A-Z][a-z]{3,28}(?:\s+[a-z]{3,24})?)\*(?!\*)")

_BOILERPLATE = {
    "some", "may", "use", "uses", "using", "the", "and", "for", "with", "from", "that", "this",
    "their", "into", "like", "across", "diverse", "certain", "genes", "gene", "proteins", "protein",
    "bacteria", "bacterial", "microbes", "microbiology", "molecular", "biology", "evolution",
    "genomes", "genome", "genomics", "dna", "rna", "reads", "sequences", "sequence", "cell", "cells",
    "cellular", "organisms", "species", "many", "most", "two", "three", "one", "new", "novel",
    "different", "specific", "encode", "encodes", "encoded", "found", "only", "also", "than",
    "other", "can", "have", "has", "are", "not", "but", "when", "where", "which", "both", "more",
    "rather", "often", "between", "through", "such", "within", "without", "because", "they", "them",
    "these", "those", "its", "each", "instead", "instead", "while", "after", "before", "make",
    "makes", "similar", "known", "unknown", "previously", "overlooked", "largely", "short", "long",
    "small", "large", "single", "multiple", "several", "family", "families", "group", "groups",
    "system", "systems", "sites", "site", "region", "regions", "domain", "domains", "structure",
    "structures", "function", "functions", "activity", "active", "related", "usually", "normally",
    "standard", "unusual", "rare", "common", "eukaryotes", "eukaryotic", "archaea", "archaeal",
    "viruses", "viral", "animals", "animal", "plants", "plant", "fungi", "fungal", "marine", "soil",
    "host", "hosts", "human", "humans", "vertebrates", "insects", "protists", "eukaryote",
    "gene expression", "molecular evolution", "genes and rna", "comparative genomics",
    "metagenomes", "metagenomics", "transcriptomes", "transcriptomics", "proteomics",
}

COMPLEMENTARY_BRIDGES: list[tuple[str, set[str], set[str]]] = [
    (
        "translation_machinery_pair",
        {"trna", "anticodon", "codon", "reassignment", "stop", "frameshift", "quadruplet", "octuplet"},
        {"synthetase", "ribosome", "ribosomal", "release", "elongation", "amino", "selenocysteine", "pyrrolysine", "modification"},
    ),
    (
        "programmable_editor_pair",
        {"repeat", "repeats", "crispr", "array", "spacer", "guide", "palindrome", "tandem"},
        {"nuclease", "endonuclease", "methyltransferase", "recombinase", "integrase", "transposase", "helicase", "cleave", "cas"},
    ),
    (
        "splicing_mobile_pair",
        {"intron", "intein", "spliceosome", "splicing", "ribozyme", "exon", "group"},
        {"polinton", "transposon", "virophage", "giant", "homing", "retrotransposon", "piggybac", "island"},
    ),
    (
        "immune_arms_race_pair",
        {"phage", "phages", "defense", "immune", "immunity", "restriction", "antiviral", "receptor"},
        {"escape", "anti-crispr", "methylation", "modified", "rearrangement", "v-d-j", "autoimmune", "deletion"},
    ),
    (
        "epigenetic_chromosome_pair",
        {"methylation", "histone", "chromatin", "telomere", "centromere", "nucleotide", "base"},
        {"excision", "rearrangement", "elimination", "crossover", "meiotic", "segregation", "diminution"},
    ),
]

_HIGH_SIGNAL_ENTITIES = {
    "polinton", "virophage", "maverick", "intein", "piggybac", "wolbachia", "gpr139", "crispr",
    "giy-yig", "hnh", "ruvc", "cas9", "cas12", "cas13", "tale", "zinc-finger", "selenocysteine",
    "pyrrolysine", "trna", "rnase", "snoRNA".lower(), "spliceosome", "mito", "mitochondria",
    "plastid", "chloroplast", "ciliate", "dinoflagellate", "trypanosome", "rotifer", "tardigrade",
    "shark", "sharks", "catshark", "coral", "sponge", "sponge", "anemone", "planarian", "algae",
    "diatom", "asgard", "lokiarchaeota", "palsa", "solirubrobacterales", "bdelloid", "mycoplasma",
    "jumbo", "giant", "nucleocytoviricota", "ruminococcus", "streptomyces", "cyanobacteria",
    "halobacteria", "methanogen", "esv-1-7", "eco29ki", "dam", "ebg", "retron", "diversity-generating",
    "dgr", "is200", "togas", "fanzor", "omega", "iscb", "tasa", "tnd", "riboswitch",
}


def _extract_features(
    rec: ConjectureRecord,
    cached_detail: dict[str, Any] | None,
) -> dict[str, Any]:
    raw_text = f"{rec.title} {rec.short_title} {rec.summary}"
    tokens = [
        t.lower()
        for t in _TOKEN_RE.findall(raw_text)
        if t.lower() not in _BOILERPLATE and not t.isdigit()
    ]
    topic_phrases: list[str] = []
    for tp in rec.topics:
        low = tp.strip().lower()
        if low and low not in _BOILERPLATE and len(low) <= 45:
            topic_phrases.append(f"tp:{low}")
            for t in _TOKEN_RE.findall(tp):
                tl = t.lower()
                if tl not in _BOILERPLATE and len(tl) >= 4:
                    tokens.append(tl)

    taxa = set(_ITALIC_RE.findall(rec.summary or ""))
    official_related: set[str] = set()
    accessions: set[str] = set()
    outcome = ""
    if cached_detail:
        meta = extract_detail_metadata(cached_detail)
        taxa.update(meta["taxa"])
        official_related.update(meta["related_ids"])
        outcome = meta["outcome"]
        accessions.update(
            a for a in extract_accessions(extract_plain_text(cached_detail))
            if a.startswith(("PRJ", "GCA_", "GCF_"))
        )

    tok_set = set(tokens)
    entities = {e for e in _HIGH_SIGNAL_ENTITIES if e in tok_set or e in raw_text.lower()}
    entities.update(t.lower() for t in taxa if len(t) >= 5)

    return {
        "id": rec.id,
        "title": rec.title,
        "short_title": rec.short_title or rec.title[:60],
        "section": rec.section,
        "url": rec.url,
        "summary": rec.summary,
        "outcome": outcome,
        "bag": Counter(tokens + topic_phrases),
        "tok_set": tok_set,
        "entities": entities,
        "accessions": accessions,
        "official_related": official_related,
    }


def _find_bridges(set_a: set[str], set_b: set[str]) -> list[str]:
    found: list[str] = []
    for name, left, right in COMPLEMENTARY_BRIDGES:
        la, ra = bool(set_a & left), bool(set_a & right)
        lb, rb = bool(set_b & left), bool(set_b & right)
        # Strictly complementary: A is rich in left while B is rich in right (or vice versa)
        if (la and rb and not ra) or (lb and ra and not rb):
            found.append(name)
    return found


def build_resonance_graph(
    cfg: AppConfig,
    db: LabDB,
    top_edges: int = 120,
    min_score: float = 0.22,
    cross_section_only: bool = False,
    blind_spot_only: bool = False,
) -> dict[str, Any]:
    records = db.query_conjectures(limit=2000)
    if len(records) < 2:
        return {"nodes": [], "edges": [], "meta_conjectures": [], "stats": {"n_nodes": len(records)}}

    # Load any locally cached detail JSONs (zero network cost)
    details: dict[str, dict[str, Any]] = {}
    if cfg.paths.catalog_dir.exists():
        for p in cfg.paths.catalog_dir.glob("c_*_v*.json"):
            m = re.match(r"c_(\d+)_v\d+\.json$", p.name)
            if m:
                try:
                    details[m.group(1)] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    pass

    feats = [_extract_features(r, details.get(r.id)) for r in records]
    n = len(feats)

    # Build sparse TF-IDF matrix in pure NumPy
    df: Counter[str] = Counter()
    for f in feats:
        for term in f["bag"].keys():
            df[term] += 1
    vocab = [t for t, c in df.items() if 2 <= c <= max(3, int(0.35 * n))]
    v_idx = {t: i for i, t in enumerate(vocab)}
    idf = np.array([math.log((n + 1.0) / (df[t] + 1.0)) + 1.0 for t in vocab], dtype=np.float32)

    mat = np.zeros((n, len(vocab)), dtype=np.float32)
    for row_i, f in enumerate(feats):
        for term, cnt in f["bag"].items():
            col_j = v_idx.get(term)
            if col_j is not None:
                # Upweight topic phrases slightly
                w = (1.0 + math.log(cnt)) * (1.25 if term.startswith("tp:") else 1.0)
                mat[row_i, col_j] = w * idf[col_j]
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    mat /= norms
    sim = mat @ mat.T

    # Entity IDF so sharing a super-rare taxon beats sharing "shark" or "phage"
    ent_df: Counter[str] = Counter()
    for f in feats:
        for e in f["entities"]:
            ent_df[e] += 1
    max_ent_df = max(3, int(0.30 * n)) if n >= 20 else n

    raw_edges: list[dict[str, Any]] = []
    for i in range(n):
        fi = feats[i]
        for j in range(i + 1, n):
            fj = feats[j]
            cross = fi["section"] != fj["section"]
            if cross_section_only and not cross:
                continue
            is_official = (fj["id"] in fi["official_related"]) or (fi["id"] in fj["official_related"])
            both_cached = (fi["id"] in details) and (fj["id"] in details)
            if blind_spot_only and is_official:
                continue

            cos = float(sim[i, j])
            shared_ent = sorted(
                (e for e in (fi["entities"] & fj["entities"]) if ent_df[e] <= max_ent_df),
                key=lambda e: (ent_df[e], e),
            )
            shared_acc = sorted(fi["accessions"] & fj["accessions"])
            bridges = _find_bridges(fi["tok_set"], fj["tok_set"])

            ent_bonus = sum(0.08 * math.log((n + 1.0) / (ent_df[e] + 1.0)) / math.log(n + 1.0) for e in shared_ent[:4])
            acc_bonus = min(0.60, 0.25 * len(shared_acc))
            bridge_bonus = 0.08 * len(bridges) if (cos >= 0.08 or shared_ent or shared_acc) else 0.0
            base = cos + ent_bonus + acc_bonus + bridge_bonus
            surprise = base * (1.42 if cross else 1.0)

            if surprise < min_score:
                continue
            # Also collect top 4 shared rare vocabulary terms for explainability
            shared_terms = [
                t.removeprefix("tp:")
                for t in (set(fi["bag"]) & set(fj["bag"]))
                if t in v_idx
            ]
            shared_terms.sort(key=lambda t: df.get(t, df.get(f"tp:{t}", 999)))

            raw_edges.append(
                {
                    "source": fi["id"],
                    "target": fj["id"],
                    "source_section": fi["section"],
                    "target_section": fj["section"],
                    "cross_section": cross,
                    "blind_spot": not is_official,
                    "blind_spot_verified": (not is_official) and both_cached,
                    "relation_status": (
                        "official_known"
                        if is_official
                        else ("verified_blind_spot" if both_cached else "unverified_blind_spot")
                    ),
                    "surprise_score": round(surprise, 4),
                    "cosine": round(cos, 4),
                    "shared_entities": shared_ent[:6],
                    "shared_accessions": shared_acc[:6],
                    "bridges": bridges,
                    "shared_terms": list(dict.fromkeys(shared_terms))[:5],
                }
            )

    raw_edges.sort(key=lambda e: -e["surprise_score"])
    edges = raw_edges[:top_edges]

    # Build Meta-Conjectures (connected multi-section clusters of size 3..6 from top strong edges)
    adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in raw_edges[: min(len(raw_edges), 180)]:
        if e["surprise_score"] >= max(min_score + 0.06, 0.30):
            adj[e["source"]].append(e)
            adj[e["target"]].append(e)

    id_to_feat = {f["id"]: f for f in feats}
    used: set[str] = set()
    meta_conjectures: list[dict[str, Any]] = []
    # Seed from highest-weighted cross-section blind-spot edge endpoints
    for e in raw_edges[:120]:
        if not e["cross_section"] or not e["blind_spot"]:
            continue
        s, t = e["source"], e["target"]
        if s in used or t in used:
            continue
        cluster = [s, t]
        cluster_set = {s, t}
        # Greedily add up to 3 strongly linked neighbors
        nbr_scores: Counter[str] = Counter()
        for node in list(cluster):
            for ne in adj.get(node, []):
                other = ne["target"] if ne["source"] == node else ne["source"]
                if other not in cluster_set and other not in used:
                    nbr_scores[other] += ne["surprise_score"] * (1.2 if ne["cross_section"] else 0.8)
        for other, sc in nbr_scores.most_common(3):
            if sc >= 0.30 and len(cluster) < 5:
                cluster.append(other)
                cluster_set.add(other)
        if len(cluster) < 3:
            continue
        sections = sorted({id_to_feat[cid]["section"] for cid in cluster})
        if len(sections) < 2:
            continue
        used.update(cluster_set)
        all_ent = Counter()
        all_bridges = Counter()
        for ne in raw_edges[:250]:
            if ne["source"] in cluster_set and ne["target"] in cluster_set:
                all_ent.update(ne["shared_entities"])
                all_bridges.update(ne["bridges"])
        anchors = [k for k, _ in all_ent.most_common(4)]
        brs = [k for k, _ in all_bridges.most_common(3)]
        meta_conjectures.append(
            {
                "meta_id": f"META-{len(meta_conjectures)+1:02d}",
                "member_ids": cluster,
                "sections": sections,
                "anchors": anchors,
                "bridges": brs,
                "seed_score": e["surprise_score"],
                "members": [
                    {
                        "id": cid,
                        "section": id_to_feat[cid]["section"],
                        "short_title": id_to_feat[cid]["short_title"],
                        "title": id_to_feat[cid]["title"],
                        "url": id_to_feat[cid]["url"],
                    }
                    for cid in cluster
                ],
                "prompt_idea": (
                    f"横跨 {len(sections)} 个分区（{', '.join(sections)}）的 {len(cluster)} 条猜想共享锚点 "
                    f"`{', '.join(anchors or ['rare terms'])}`"
                    + (f" 与互补桥 `{', '.join(brs)}`" if brs else "")
                    + "，建议核查它们是否属于同一个尚未被拼接的协同分子系统或共演化模块。"
                ),
            }
        )
        if len(meta_conjectures) >= 12:
            break

    nodes = [
        {
            "id": f["id"],
            "title": f["title"],
            "short_title": f["short_title"],
            "section": f["section"],
            "url": f["url"],
            "summary": f["summary"],
            "outcome": f["outcome"],
            "cached_detail": f["id"] in details,
            "degree": sum(1 for e in edges if e["source"] == f["id"] or e["target"] == f["id"]),
        }
        for f in feats
    ]

    return {
        "nodes": nodes,
        "edges": edges,
        "meta_conjectures": meta_conjectures,
        "stats": {
            "n_nodes": n,
            "n_cached_details": len(details),
            "n_total_candidate_edges": len(raw_edges),
            "n_edges_kept": len(edges),
            "n_cross_section_edges": sum(1 for e in edges if e["cross_section"]),
            "n_blind_spot_edges": sum(1 for e in edges if e["blind_spot"]),
            "n_verified_blind_spot_edges": sum(1 for e in edges if e.get("blind_spot_verified")),
            "n_shared_accession_edges": sum(1 for e in edges if e.get("shared_accessions")),
            "n_meta_conjectures": len(meta_conjectures),
        },
    }


def write_resonance_outputs(graph: dict[str, Any], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "resonance.json"
    json_path.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")

    st = graph.get("stats") or {}
    id_map = {n["id"]: n for n in graph.get("nodes") or []}
    lines = [
        "# 跨猜想隐秘共振图谱（Blind-Spot Resonance & Meta-Conjectures）",
        "",
        f"- 节点总数：**{st.get('n_nodes')}** | 本地已缓存详情：**{st.get('n_cached_details')}** | "
        f"强共振边：**{st.get('n_edges_kept')}**（跨分区 `{st.get('n_cross_section_edges')}`，官方盲区 `{st.get('n_blind_spot_edges')}`）",
        f"- 自动聚合成「隐藏拼图 / 超级猜想」：**{st.get('n_meta_conjectures')}** 组",
        "",
        "## 一、隐藏拼图：Meta-Conjectures（跨分区聚合）",
        "",
    ]
    for mc in graph.get("meta_conjectures") or []:
        lines.append(f"### {mc['meta_id']}（分区：`{' × '.join(mc['sections'])}` | 锚点：`{', '.join(mc['anchors'] or ['-'])}`）")
        lines.append(mc["prompt_idea"])
        lines.append("")
        for m in mc["members"]:
            lines.append(f"- **#{m['id']}** [`{m['section']}`] [{m['title']}]({m['url']})")
        lines.append("")

    lines.extend(
        [
            "## 二、Top 25 跨分区意外共振对",
            "",
            "| 分数 | 猜想 A | 猜想 B | 跨分区 | 共享实体/项目 | 互补机制桥 | 共享稀有词 |",
            "| :---: | :--- | :--- | :---: | :--- | :--- | :--- |",
        ]
    )
    shown = 0
    for e in graph.get("edges") or []:
        if not e["cross_section"]:
            continue
        na = id_map.get(e["source"], {})
        nb = id_map.get(e["target"], {})
        shared = ", ".join(e["shared_entities"] + e["shared_accessions"]) or "-"
        br = ", ".join(e["bridges"]) or "-"
        tm = ", ".join(e["shared_terms"][:3]) or "-"
        st_label = (
            "官方已知"
            if not e["blind_spot"]
            else ("铁证盲区" if e.get("blind_spot_verified") else "待核盲区")
        )
        lines.append(
            f"| **{e['surprise_score']:.3f}** | **#{e['source']}** {na.get('short_title','')[:34]} (`{e['source_section']}`) "
            f"| **#{e['target']}** {nb.get('short_title','')[:34]} (`{e['target_section']}`) "
            f"| {st_label} | {shared} | {br} | {tm} |"
        )
        shown += 1
        if shown >= 25:
            break

    md_path = out_dir / "RESONANCE.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path, json_path
