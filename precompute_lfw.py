"""
precompute_lfw.py – Local helper to precompute LFW evaluation distances for TrashLock.

Run locally before deploying so Streamlit Community Cloud never downloads LFW at runtime:
    python precompute_lfw.py

Outputs:
    data/lfw_results.npz containing ONLY:
        - genuine_distances  (1D float64 array)
        - impostor_distances (1D float64 array)
        - num_people         (int64 scalar)
        - num_genuine_pairs  (int64 scalar)
        - num_impostor_pairs (int64 scalar)
"""

import os
from collections import defaultdict
from itertools import combinations
import cv2
import numpy as np
from sklearn.datasets import fetch_lfw_people

from face_utils import get_embedding, cosine_distance


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    lfw_dir = os.path.join(base_dir, "lfw_data")
    out_dir = os.path.join(base_dir, "data")
    out_path = os.path.join(out_dir, "lfw_results.npz")

    if not os.path.isdir(lfw_dir):
        print(f"lfw_data not found at {lfw_dir}; fetch_lfw_people will download it locally...")

    lfw = fetch_lfw_people(data_home=lfw_dir, min_faces_per_person=10, color=True)

    people_indices = defaultdict(list)
    for idx, target_id in enumerate(lfw.target):
        people_indices[target_id].append(idx)

    # Select up to 14 people with at least 5 images each
    max_people = 14
    max_images_per_person = 5
    selected = []
    for target_id, indices in people_indices.items():
        if len(indices) >= max_images_per_person:
            selected.append((target_id, indices[:max_images_per_person]))
            if len(selected) >= max_people:
                break

    person_embeddings = defaultdict(list)
    skipped_faces = 0
    total_images = sum(len(indices) for _, indices in selected)

    print(f"Extracting 512-d embeddings for {total_images} images across {len(selected)} people...")
    for target_id, indices in selected:
        person_name = lfw.target_names[target_id]
        for idx in indices:
            img = lfw.images[idx]
            arr = (img * 255).astype(np.uint8) if img.max() <= 1.0 else img.astype(np.uint8)
            bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
            _, buf = cv2.imencode(".jpg", bgr)
            try:
                emb = get_embedding(buf.tobytes())
                person_embeddings[person_name].append(emb)
            except ValueError:
                skipped_faces += 1

    valid_embeddings = {k: v for k, v in person_embeddings.items() if len(v) >= 2}

    genuine_distances = []
    impostor_distances = []

    for embs in valid_embeddings.values():
        for e1, e2 in combinations(embs, 2):
            genuine_distances.append(cosine_distance(e1, e2))

    person_names = list(valid_embeddings.keys())
    for i in range(len(person_names)):
        for j in range(i + 1, len(person_names)):
            for e1 in valid_embeddings[person_names[i]]:
                for e2 in valid_embeddings[person_names[j]]:
                    impostor_distances.append(cosine_distance(e1, e2))

    gen_arr = np.array(genuine_distances, dtype=np.float64)
    imp_arr = np.array(impostor_distances, dtype=np.float64)

    os.makedirs(out_dir, exist_ok=True)
    np.savez_compressed(
        out_path,
        genuine_distances=gen_arr,
        impostor_distances=imp_arr,
        num_people=np.array(len(valid_embeddings), dtype=np.int64),
        num_genuine_pairs=np.array(len(gen_arr), dtype=np.int64),
        num_impostor_pairs=np.array(len(imp_arr), dtype=np.int64),
    )

    print(f"Saved precomputed distances to {out_path}")
    print(
        f"Summary: {len(valid_embeddings)} people, "
        f"{len(gen_arr)} genuine pairs, "
        f"{len(imp_arr)} impostor pairs ({skipped_faces} images skipped)"
    )


if __name__ == "__main__":
    main()
