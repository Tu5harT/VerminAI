from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np
from sklearn.cluster import DBSCAN

from verimind_ai.pipeline.types import ClusterSummary, FailureDocument


@dataclass(frozen=True)
class ClusteringResult:
    clusters: list[ClusterSummary]
    labels: np.ndarray  # -1 indicates noise
    cluster_count: int


def cluster_failure_documents(
    documents: List[FailureDocument],
    embeddings: np.ndarray,
    eps: float = 0.35,
    min_samples: int = 5,
) -> ClusteringResult:
    if not documents:
        return ClusteringResult(clusters=[], labels=np.array([], dtype=int), cluster_count=0)

    if embeddings.shape[0] != len(documents):
        raise ValueError("embeddings rows must match documents length")

    def _run_dbscan(local_eps: float, local_min_samples: int) -> np.ndarray:
        # cosine distance with normalized vectors tends to work reasonably for MVP
        model = DBSCAN(eps=local_eps, min_samples=local_min_samples, metric="cosine")
        return model.fit_predict(embeddings)

    def _labels_to_clusters(local_labels: np.ndarray) -> list[ClusterSummary]:
        local_clusters: list[ClusterSummary] = []
        for label in sorted(set(local_labels.tolist())):
            if label == -1:
                continue

            idxs = np.where(local_labels == label)[0]
            sigs = [documents[i].signature for i in idxs.tolist()]
            rep_hit = documents[idxs[0]].hit if len(idxs) > 0 else None

            # Use failure_type_hint as cluster label for MVP
            failure_type = rep_hit.failure_type if rep_hit else "Unknown"
            name = f"{failure_type} Cluster {label}"

            local_clusters.append(
                ClusterSummary(
                    name=name,
                    label=failure_type,
                    count=int(len(idxs)),
                    signatures=sigs,
                    representative_failure=rep_hit,
                )
            )

        # Sort clusters by size desc for nicer CLI output
        local_clusters.sort(key=lambda c: c.count, reverse=True)
        return local_clusters

    labels = _run_dbscan(eps, min_samples)
    clusters = _labels_to_clusters(labels)

    # Fallback: small datasets often produce all-noise with conservative eps/min_samples.
    if len(clusters) == 0 and len(documents) >= 2:
        labels = _run_dbscan(max(eps * 1.6, 0.7), max(2, min_samples // 2))
        clusters = _labels_to_clusters(labels)

    return ClusteringResult(clusters=clusters, labels=labels, cluster_count=len(clusters))
