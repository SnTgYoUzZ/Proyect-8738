from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pdf2image import convert_from_path
from PIL import Image, ImageFilter
import pytesseract
import os
from openpyxl import Workbook

app = FastAPI()

# ✅ Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://192.168.80.26:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 📂 Carpetas y archivos
PDF_FOLDER = "Pruebas/"
DPI = 300
OUTPUT_EXCEL = "resultados.xlsx"
ROI_FOLDER = "ROIs"

# Crear carpeta de ROIs si no existe
os.makedirs(ROI_FOLDER, exist_ok=True)

@app.post("/procesar")
async def procesar(request: Request):
    body = await request.json()
    rois_por_pagina = body.get("annotations", {})  # ✅
 # Estructura { "1": [ {...}, {...} ], "2": [...] }

    if not rois_por_pagina:
        return {"error": "Debes enviar al menos un ROI en el JSON"}

    resultados = []
    all_roi_names = set()  # Para generar headers dinámicos con los "name"

    # 🔹 Recorrer todos los PDFs en la carpeta
    for pdf_file in os.listdir(PDF_FOLDER):
        if not pdf_file.lower().endswith(".pdf"):
            continue

        pdf_path = os.path.join(PDF_FOLDER, pdf_file)
        images = convert_from_path(pdf_path, dpi=DPI)

        for i, image in enumerate(images):
            grayscale_image = image.convert("L")
            page_num = str(i + 1)

            page_data = {"pdf": pdf_file, "page": i + 1}

            if page_num in rois_por_pagina:
                for roi in rois_por_pagina[page_num]:
                    x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]
                    name = roi.get("name", f"ROI_{x}_{y}")

                    # Calcular coordenadas finales
                    x2, y2 = x + w, y + h

                    # Recortar ROI
                    cropped = grayscale_image.crop((x, y, x2, y2))

                    # Guardar imagen del ROI
                    roi_filename = f"{pdf_file}_page{i+1}_{name}.png"
                    cropped_path = os.path.join(ROI_FOLDER, roi_filename)
                    cropped.save(cropped_path)

                    # Procesar para OCR
                    enhanced = cropped.filter(ImageFilter.EDGE_ENHANCE)
                    bw = enhanced.point(lambda p: p > 128 and 255)

                    custom_config = r"--oem 3 --psm 7"
                    extracted = pytesseract.image_to_string(bw, config=custom_config)
                    cleaned = extracted.replace("\n", " ").strip()

                    page_data[name] = cleaned
                    all_roi_names.add(name)

            resultados.append(page_data)

    # 🔹 Crear Excel con los resultados
    wb = Workbook()
    ws = wb.active
    ws.title = "Resultados"

    # Headers: PDF, Página + todos los nombres de ROI
    headers = ["PDF", "Página"] + sorted(list(all_roi_names))
    ws.append(headers)

    # Llenar datos
    for row in resultados:
        ws.append(
            [row["pdf"], row["page"]] + [row.get(name, "") for name in sorted(all_roi_names)]
        )

    # Guardar Excel
    wb.save(OUTPUT_EXCEL)

    return {
        "mensaje": f"Proceso completado. Excel generado en {OUTPUT_EXCEL}. Imágenes guardadas en {ROI_FOLDER}/",
        "resultados": resultados,
    }
