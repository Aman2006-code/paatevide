from turtle import pos
import numpy as np
import statistics
from paddleocr import PaddleOCR
from pathlib import Path
import filetype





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
        for i in range(len(extracted_text)):
            temp.append(extracted_text[i])
            print(f"Text : {extracted_text[i]}")
            print(f"box : {box[i]}")
            print(f"poly : {polys[i]}")
        poster_details.append({poster.name: temp})
    else:
        print(f"Skipping {poster.name} as it is not an image file.")

for det in poster_details:
    print(det)
    print("**************************************\n\n")
