import random
from faker import Faker
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import os # Importamos 'os' para manejo de directorios

# Inicializa Faker (para datos realistas en español)
fake = Faker('es_ES')

# --- 1. Función para generar datos de pago aleatorios ---
def generar_datos_aleatorios():
    """Genera un diccionario con datos aleatorios para un cliente."""
    
    # 1. Datos personales (realistas)
    nombre = fake.first_name()
    apellido = fake.last_name()
    # Genera un número de documento aleatorio de 10 dígitos
    documento = str(random.randint(1000000000, 9999999999))
    
    # 2. Datos de pago (aleatorios)
    total_deuda = round(random.uniform(1000.00, 5000.00), 2)
    # Total pagado es una porción aleatoria de la deuda
    total_pagado = round(random.uniform(100.00, total_deuda * 0.8), 2)
    restante_por_pagar = round(total_deuda - total_pagado, 2)
    
    # 3. Fechas y plazos
    fecha_actual = datetime.now().strftime("%d de %B de %Y")
    meses_restantes = random.randint(1, 12)

    return {
        "documento": documento,
        "nombre": nombre,
        "apellido": apellido,
        "fecha": fecha_actual,
        "total_pagado": total_pagado,
        "restante_por_pagar": restante_por_pagar,
        "meses_restantes": meses_restantes
    }

# --- 2. Función de generación de PDF ---
def generar_pdf_pago(datos):
    """
    Genera un archivo PDF tamaño CARTA para un conjunto de datos de pago.
    Lo guarda en la carpeta 'pdfs_generados'.
    """
    
    # Define la ruta y nombre del archivo dentro de la carpeta de salida
    nombre_archivo = os.path.join("pdfs_generados", f"pago_{datos['documento']}.pdf")
    
    # Configuración del documento (PAGESIZE=LETTER)
    doc = SimpleDocTemplate(
        nombre_archivo,
        pagesize=letter, # <-- ¡Tamaño Carta aplicado aquí!
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    elementos = []
    estilos = getSampleStyleSheet()
    
    # Estilos personalizados
    estilo_titulo = estilos['Heading1']
    estilo_titulo.alignment = 1 # Centrado
    estilo_datos = ParagraphStyle('DatosCliente', parent=estilos['BodyText'], spaceAfter=12)

    # --- Creación de la estructura del PDF ---
    
    # Título
    titulo = f"Recibo de Pago - Nro. {datos['documento']}"
    elementos.append(Paragraph(titulo, estilo_titulo))
    elementos.append(Spacer(1, 0.5 * inch))
    
    # Fecha de Emisión
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Fecha de Emisión:</font> {datos['fecha']}", estilo_datos))
    elementos.append(Spacer(1, 0.2 * inch))
    
    # Encabezado del Cliente
    elementos.append(Paragraph("--- Datos del Cliente ---", estilos['h2']))
    elementos.append(Spacer(1, 0.1 * inch))
    
    # Nombre Completo
    nombre_completo = f"{datos['nombre']} {datos['apellido']}"
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Cliente:</font> {nombre_completo}", estilo_datos))
    
    # Documento de Identidad
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Documento:</font> {datos['documento']}", estilo_datos))
    elementos.append(Spacer(1, 0.4 * inch))
    
    # --- Detalles del Pago ---
    
    elementos.append(Paragraph("--- Resumen del Pago ---", estilos['h2']))
    elementos.append(Spacer(1, 0.1 * inch))
    
    # Total Pagado (en verde)
    monto_pagado = f"${datos['total_pagado']:,.2f}"
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Total Pagado:</font> <font color='darkgreen'>{monto_pagado}</font>", estilo_datos))
    
    # Restante por Pagar (en rojo)
    monto_restante = f"${datos['restante_por_pagar']:,.2f}"
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Restante por Pagar:</font> <font color='red'>{monto_restante}</font>", estilo_datos))
    
    # Meses Restantes
    elementos.append(Paragraph(f"<font name='Helvetica-Bold'>Meses Restantes:</font> {datos['meses_restantes']}", estilo_datos))
    
    elementos.append(Spacer(1, 1 * inch))
    
    # Nota Final
    nota = "Este documento es una constancia de los valores reportados en la fecha de emisión."
    elementos.append(Paragraph(nota, estilos['Italic']))

    # Construir el PDF
    doc.build(elementos)
    
    print(f"✅ PDF (Carta) generado con éxito: {nombre_archivo}")


# ----------------------------------------------------------------------
# 3. Bloque Principal: Preguntar Cantidad y Generar
# ----------------------------------------------------------------------

def main():
    # 1. Crear la carpeta de salida si no existe
    directorio_salida = "pdfs_generados"
    if not os.path.exists(directorio_salida):
        os.makedirs(directorio_salida)
        print(f"Directorio de salida creado: '{directorio_salida}'")

    # 2. Pedir la cantidad de PDFs al usuario
    while True:
        try:
            # Pide la cantidad deseada al usuario
            num_pdfs = int(input("¿Cuántos archivos PDF aleatorios deseas generar (Tamaño Carta)? (Ingresa un número entero): "))
            if num_pdfs > 0:
                break
            else:
                print("Por favor, ingresa un número positivo.")
        except ValueError:
            print("Entrada inválida. Por favor, ingresa solo números.")

    # 3. Iniciar la generación
    print("-" * 40)
    print(f"Iniciando la generación de {num_pdfs} PDFs en formato CARTA...")
    print("-" * 40)

    for i in range(num_pdfs):
        datos_aleatorios = generar_datos_aleatorios()
        generar_pdf_pago(datos_aleatorios)

    print("-" * 40)
    print(f"¡Proceso finalizado! Se crearon {num_pdfs} archivos en la carpeta '{directorio_salida}/'.")

if __name__ == "__main__":
    main()
