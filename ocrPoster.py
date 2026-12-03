import numpy as np
from paddleocr import PaddleOCR
from pathlib import Path
import filetype
from pprint import pprint

def tokenize_text(text_list,rect_list,poly_list):
    if not (len(text_list) == len(rect_list) == len(poly_list)):
        raise ValueError("text_list, rect_list, and poly_list must have equal lengths")

    detections = []
    for text, rect, poly in zip(text_list, rect_list, poly_list):
        text = str(text).strip()
        if not text:
            continue

        rect = np.asarray(rect, dtype=float).reshape(-1)
        if rect.size != 4:
            raise ValueError("Each rect must contain [x_min, y_min, x_max, y_max]")

        points = np.asarray(poly, dtype=float).reshape(-1, 2)
        if points.shape[0] >= 4:
            top_edge = points[1] - points[0]
            angle = np.arctan2(top_edge[1], top_edge[0])
            angle = (angle + np.pi / 2) % np.pi - np.pi / 2
            width = (np.linalg.norm(points[1] - points[0]) +
                     np.linalg.norm(points[2] - points[3])) / 2
            height = (np.linalg.norm(points[3] - points[0]) +
                      np.linalg.norm(points[2] - points[1])) / 2
        else:
            x_min, y_min, x_max, y_max = rect
            width = x_max - x_min
            height = y_max - y_min
            angle = 0.0
            points = np.array([
                [x_min, y_min], [x_max, y_min],
                [x_max, y_max], [x_min, y_max],
            ])

        if width <= 0 or height <= 0:
            continue
        detections.append({
            "text": text,
            "center": points.mean(axis=0),
            "points": points,
            "angle": angle,
            "height": height,
        })

    parent = list(range(len(detections)))

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(first, second):
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            parent[second_root] = first_root

    for i, first in enumerate(detections):
        for j in range(i + 1, len(detections)):
            second = detections[j]
            angle_delta = abs(first["angle"] - second["angle"])
            angle_delta = min(angle_delta, np.pi - angle_delta)
            if angle_delta > np.deg2rad(12):
                continue

            first_height = first["height"]
            second_height = second["height"]
            scale = max(first_height, second_height)
            if min(first_height, second_height) / scale < 0.7:
                continue

            angle_delta = (second["angle"] - first["angle"] + np.pi / 2) % np.pi - np.pi / 2
            angle = first["angle"] + angle_delta / 2
            along = np.array([np.cos(angle), np.sin(angle)])
            across = np.array([-np.sin(angle), np.cos(angle)])
            first_along = first["points"] @ along
            second_along = second["points"] @ along
            first_across = first["points"] @ across
            second_across = second["points"] @ across

            along_gap = max(
                0,
                first_along.min() - second_along.max(),
                second_along.min() - first_along.max(),
            )
            across_gap = max(
                0,
                first_across.min() - second_across.max(),
                second_across.min() - first_across.max(),
            )
            across_center_distance = abs(
                first["center"] @ across - second["center"] @ across
            )

            same_line = (
                across_center_distance <= 0.6 * scale
                and along_gap <= 2.5 * scale
            )
            stacked_lines = (
                across_gap <= 1.25 * scale
                and along_gap <= 0.75 * scale
            )
            if same_line or stacked_lines:
                union(i, j)

    groups = {}
    for index, detection in enumerate(detections):
        groups.setdefault(find(index), []).append(detection)

    ordered_groups = sorted(
        groups.values(),
        key=lambda group: (
            min(item["center"][1] for item in group),
            min(item["center"][0] for item in group),
        ),
    )
    return [
        [
            item["text"]
            for item in sorted(group, key=lambda item: (
                item["center"][1], item["center"][0]
            ))
        ]
        for group in ordered_groups
    ]


posters_dir = Path("test posters")
poster_details = []

ocr = PaddleOCR(
    text_det_thresh = 0.75,
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    enable_mkldnn=False,
)

for poster in sorted(posters_dir.iterdir()):
    kind = filetype.guess(str(poster)) if poster.is_file() else None

    if kind and kind.mime.startswith("image/"):
        result = ocr.predict(str(poster))

        extracted_text = result[0]['rec_texts']
        box = result[0]['rec_boxes']
        polys = result[0]['rec_polys']
        temp = []
        poster_details.append(tokenize_text(extracted_text,box,polys))


    else:
        print(f"Skipping {poster.name} as it is not an image file.")

for det in poster_details:
    pprint(det, width=100, sort_dicts=False)
    print("**************************************\n\n")
