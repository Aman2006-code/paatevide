import numpy as np
from paddleocr import PaddleOCR
from pathlib import Path
import filetype
from pprint import pprint

def tokenize_text(text_list, rect_list, poly_list):
    # 1. Get the text, center, length, font size and angle of each word
    words = []
    for text, rect, poly in zip(text_list, rect_list, poly_list):
        text = str(text).strip()
        if not text:
            continue

        pts = np.asarray(poly, dtype=float).reshape(-1, 2)
        if len(pts) != 4:  # fall back to the rect
            x1, y1, x2, y2 = np.asarray(rect, dtype=float).reshape(-1)
            pts = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])

        along = pts[1] - pts[0]
        across = pts[3] - pts[0]

        # Vertical text: the longer side is the reading direction.
        # A single character is skipped, as it is naturally taller than wide.
        if len(text) > 1 and np.linalg.norm(across) > np.linalg.norm(along):
            along, across = across, along

        length = np.linalg.norm(along)
        size = np.linalg.norm(across)  # font size
        if length > 0 and size > 0:
            angle = np.degrees(np.arctan2(along[1], along[0]))
            words.append((text, pts.mean(axis=0), length, size, angle))

    # 2. Decide whether two words belong together
    def related(a, b):
        _, c1, len1, size1, a1 = a
        _, c2, len2, size2, a2 = b
        size = max(size1, size2)

        # similar orientation and font size
        if abs((a1 - a2 + 90) % 180 - 90) > 12 or min(size1, size2) < 0.7 * size:
            return False

        # distance between centers, measured along and across the text direction
        t = np.radians(a1)
        d = c2 - c1
        d_along = abs(d @ [np.cos(t), np.sin(t)])
        d_across = abs(d @ [-np.sin(t), np.cos(t)])

        # empty space between the two boxes
        gap_along = d_along - (len1 + len2) / 2
        gap_across = d_across - (size1 + size2) / 2

        same_line = d_across <= 0.6 * size and gap_along <= 2.5 * size
        stacked = gap_across <= 1.25 * size and gap_along <= 0.75 * size
        return same_line or stacked

    # 3. Merge related words into groups
    groups = []
    for word in words:
        merged, others = [word], []
        for group in groups:
            if any(related(word, other) for other in group):
                merged += group
            else:
                others.append(group)
        groups = others + [merged]

    # 4. Order groups by font size
    def font_size(group):
        return np.mean([w[3] for w in group])

    def reading_order(group):
        t = np.radians(group[0][4])
        along = np.array([np.cos(t), np.sin(t)])
        across = np.array([-np.sin(t), np.cos(t)])

        lines = []
        for word in sorted(group, key=lambda w: w[1] @ across):
            if lines and (word[1] - lines[-1][-1][1]) @ across <= 0.6 * word[3]:
                lines[-1].append(word)
            else:
                lines.append([word])

        return [w[0] for line in lines for w in sorted(line, key=lambda w: w[1] @ along)]

    groups.sort(key=font_size, reverse=True)
    return [reading_order(g) for g in groups]


posters_dir = Path("test posters")
poster_details = []

ocr = PaddleOCR(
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
        poster_details.append(tokenize_text(extracted_text,box,polys))


    else:
        print(f"Skipping {poster.name} as it is not an image file.")

for det in poster_details:
    pprint(det, width=100, sort_dicts=False)
    print("**************************************\n\n")
