import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
import argparse

class ConstanciaGenerator:
    def __init__(self, template_path, output_dir="constancias_generadas", page_format="A4"):
        """
        Inicializa el generador de constancias
        
        Args:
            template_path (str): Ruta de la imagen template de la constancia
            output_dir (str): Directorio donde se guardarán las constancias generadas
            page_format (str): Formato de página ("A4" o "CARTA")
        """
        self.template_path = template_path
        self.output_dir = output_dir
        self.page_format = page_format.upper()
        
        # Configurar dimensiones según el formato
        if self.page_format == "CARTA":
            self.page_size = letter  # 612 x 792 puntos (8.5" x 11")
            self.format_name = "Carta (8.5 x 11 pulgadas)"
        else:  # A4 por defecto
            self.page_size = A4  # 595.27 x 841.89 puntos (210 x 297 mm)
            self.format_name = "A4 (210 x 297 mm)"
            
        print(f"Configurado para formato: {self.format_name}")
        
        # Crear directorio de salida si no existe
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(f"{output_dir}/png", exist_ok=True)
        os.makedirs(f"{output_dir}/pdf", exist_ok=True)  # Carpeta para PDFs individuales
        
        # ============================================================
        # CONFIGURACIÓN DE FUENTES Y COLORES
        # ============================================================
        
        # CONFIGURACIÓN PARA EL NOMBRE
        self.nombre_config = {
            'size': 65,  # Tamaño de fuente para el nombre
            'color': (3, 25, 61),  # Color RGB 
            'font_name': 'PlayfairDisplay-Italic.ttf'  # Nombre del archivo de fuente
        }
        
        # Cargar la fuente
        self.fonts = {
            'nombre': self.get_system_font(self.nombre_config['font_name'], self.nombre_config['size'])
        }
        
    def get_system_font(self, font_name, size):
        """Intenta cargar una fuente del sistema, usa fuente por defecto si falla"""
        try:
            # Rutas comunes de fuentes en diferentes sistemas
            font_paths = [
                f"/System/Library/Fonts/{font_name}",  # macOS
                f"/usr/share/fonts/truetype/dejavu/{font_name}",  # Linux
                f"C:/Windows/Fonts/{font_name}",  # Windows
                font_name  # Intenta cargar directamente
            ]
            
            for path in font_paths:
                try:
                    return ImageFont.truetype(path, size)
                except:
                    continue
            
            # Si no encuentra ninguna fuente, usa la por defecto
            print(f"Advertencia: No se pudo cargar la fuente {font_name}, usando fuente por defecto")
            return ImageFont.load_default()
        except:
            return ImageFont.load_default()
    
    def set_font_config(self, size=None, color=None, font_name=None):
        """
        Método para actualizar la configuración de fuentes programáticamente
        
        Args:
            size (int): Tamaño de la fuente
            color (tuple): Color RGB como tupla (r, g, b)
            font_name (str): Nombre del archivo de fuente
        """
        if size is not None:
            self.nombre_config['size'] = size
        if color is not None:
            self.nombre_config['color'] = color
        if font_name is not None:
            self.nombre_config['font_name'] = font_name
        
        # Recargar la fuente con la nueva configuración
        self.fonts['nombre'] = self.get_system_font(self.nombre_config['font_name'], self.nombre_config['size'])
    
    def load_csv_data(self, csv_path):
        """
        Carga los datos del CSV
        
        Formato esperado del CSV:
        num_de_cuenta,nombre
        12345,Juan Pérez Rodríguez
        67890,María García López
        """
        try:
            df = pd.read_csv(csv_path)
            return df
        except Exception as e:
            print(f"Error al cargar el archivo CSV: {e}")
            return None
    
    def create_constancia(self, nombre, output_path):
        """
        Genera la constancia
        
        Args:
            nombre (str): Nombre completo del participante
            output_path (str): Ruta donde guardar la imagen
        """
        # Abrir imagen template
        img = Image.open(self.template_path)
        draw = ImageDraw.Draw(img)
        
        # Obtener dimensiones de la imagen
        width, height = img.size
        
        # ============================================================
        # CONFIGURAR ESTAS POSICIONES SEGÚN TU PLANTILLA
        # ============================================================
        # Posición Y para el nombre del participante (se centra automáticamente en X)
        nombre_pos_y = height // 2 - 230  # Ajustar según tu plantilla
        
        # Dibujar nombre (centrado horizontalmente) con color personalizado
        nombre_bbox = draw.textbbox((0, 0), nombre, font=self.fonts['nombre'])
        nombre_width = nombre_bbox[2] - nombre_bbox[0]
        nombre_x = (width - nombre_width) // 2
        draw.text((nombre_x, nombre_pos_y), nombre, 
                 fill=self.nombre_config['color'], 
                 font=self.fonts['nombre'])
        
        # Guardar imagen
        img.save(output_path)
        print(f"Constancia creada: {output_path}")
    
    def create_pdf_from_png(self, png_path, output_pdf_path):
        """
        Crea un PDF individual a partir de una imagen PNG
        
        Args:
            png_path (str): Ruta de la imagen PNG
            output_pdf_path (str): Ruta donde guardar el PDF
        """
        try:
            from reportlab.lib.utils import ImageReader
            
            # Configurar PDF con el formato seleccionado
            c = canvas.Canvas(output_pdf_path, pagesize=self.page_size)
            page_width, page_height = self.page_size
            
            # Cargar imagen
            img = ImageReader(png_path)
            
            # Ajustar imagen para llenar completamente la página
            c.drawImage(img, 0, 0, 
                      width=page_width, 
                      height=page_height, 
                      preserveAspectRatio=True,
                      anchor='c')
            
            c.save()
            print(f"PDF individual creado: {output_pdf_path}")
            
        except Exception as e:
            print(f"Error al crear PDF individual: {e}")
    
    def create_combined_pdf(self, png_paths, output_pdf_path):
        """
        Crea un solo PDF con todas las constancias en el formato especificado
        
        Args:
            png_paths (list): Lista de rutas de imágenes PNG
            output_pdf_path (str): Ruta donde guardar el PDF combinado
        """
        try:
            from reportlab.lib.utils import ImageReader
            
            # Configurar PDF con el formato seleccionado
            c = canvas.Canvas(output_pdf_path, pagesize=self.page_size)
            page_width, page_height = self.page_size
            
            print(f"Creando PDF {self.page_format} - Dimensiones: {page_width:.1f} x {page_height:.1f} puntos")
            
            for i, png_path in enumerate(png_paths):
                if i > 0:  # Nueva página para cada constancia (excepto la primera)
                    c.showPage()
                
                # Cargar imagen
                img = ImageReader(png_path)
                
                # Ajustar imagen para llenar completamente la página
                c.drawImage(img, 0, 0, 
                          width=page_width, 
                          height=page_height, 
                          preserveAspectRatio=True,
                          anchor='c')
                
                print(f"Agregada al PDF {self.page_format}: {os.path.basename(png_path)}")
            
            c.save()
            print(f"PDF {self.page_format} combinado creado: {output_pdf_path}")
            print(f"Total de constancias en el PDF: {len(png_paths)}")
            print(f"Formato final: {self.format_name}")
            
        except Exception as e:
            print(f"Error al crear PDF combinado: {e}")
    
    def generate_constancias(self, csv_path):
        """
        Genera todas las constancias basadas en los datos del CSV
        
        Args:
            csv_path (str): Ruta del archivo CSV con los datos
        """
        # Cargar datos
        df = self.load_csv_data(csv_path)
        if df is None:
            return
        
        # Verificar que existen las columnas necesarias
        if 'num_de_cuenta' not in df.columns or 'nombre' not in df.columns:
            print("Error: El CSV debe contener las columnas 'num_de_cuenta' y 'nombre'")
            return
        
        print(f"Procesando {len(df)} constancias...")
        
        # Lista para almacenar rutas de PNG generados
        png_paths = []
        
        for index, row in df.iterrows():
            try:
                # Obtener datos del participante
                num_de_cuenta_raw = str(row['num_de_cuenta']).strip()
                # Formatear el número de cuenta a 9 dígitos (agregar ceros a la izquierda si es necesario)
                num_de_cuenta = num_de_cuenta_raw.zfill(9)
                nombre = row['nombre']
                
                # Crear nombres de archivos usando el número de cuenta formateado
                constancia_png = f"{self.output_dir}/png/{num_de_cuenta}.png"
                constancia_pdf = f"{self.output_dir}/pdf/{num_de_cuenta}.pdf"
                
                # Generar constancia PNG
                self.create_constancia(nombre, constancia_png)
                png_paths.append(constancia_png)
                
                # Generar PDF individual
                self.create_pdf_from_png(constancia_png, constancia_pdf)
                
                print(f"Constancia creada para {nombre} (Cuenta: {num_de_cuenta})")
                
            except Exception as e:
                print(f"Error procesando constancia para {row.get('nombre', 'desconocido')}: {e}")
        
        # Generar un PDF combinado con todas las constancias
        if png_paths:
            pdf_filename = f"TODAS_LAS_CONSTANCIAS_{self.page_format}.pdf"
            combined_pdf_path = f"{self.output_dir}/{pdf_filename}"
            self.create_combined_pdf(png_paths, combined_pdf_path)
        
        print("\n¡Proceso completado!")
        print(f"📄 PDFs individuales en: {self.output_dir}/pdf/")
        print(f"📄 PDF combinado en: {combined_pdf_path}")
        print(f"🖼️  Imágenes PNG en: {self.output_dir}/png/")
        print(f"📏 Formato: {self.format_name}")

def main():
    parser = argparse.ArgumentParser(description='Generador de Constancias Automatizado')
    parser.add_argument('--csv', required=True, help='Ruta del archivo CSV con los datos')
    parser.add_argument('--template', required=True, help='Ruta del template de constancia PNG')
    parser.add_argument('--output', default='constancias_generadas', help='Directorio de salida')
    parser.add_argument('--formato', choices=['A4', 'CARTA'], default='A4', 
                       help='Formato de página: A4 (210x297mm) o CARTA (8.5x11in)')
    
    args = parser.parse_args()
    
    # Verificar que los archivos existan
    if not os.path.exists(args.csv):
        print(f"Error: No se encuentra el archivo CSV: {args.csv}")
        return
    
    if not os.path.exists(args.template):
        print(f"Error: No se encuentra el template: {args.template}")
        return
    
    # Crear generador y procesar constancias
    generator = ConstanciaGenerator(args.template, args.output, args.formato)
    
    # ============================================================
    # EJEMPLO DE PERSONALIZACIÓN DE COLORES Y TAMAÑOS
    # ============================================================
    # Puedes descomentar y modificar estas líneas para personalizar:
    
    # generator.set_font_config(size=90, color=(255, 215, 0))  # Dorado, tamaño 90
    # generator.set_font_config(size=70, color=(0, 0, 255))    # Azul, tamaño 70
    # generator.set_font_config(size=100, color=(128, 0, 128)) # Púrpura, tamaño 100
    
    generator.generate_constancias(args.csv)

if __name__ == "__main__":
    main()

"""
============================================================
GUÍA DE USO Y CONFIGURACIÓN - GENERADOR DE CONSTANCIAS
============================================================

FORMATO DEL CSV (ACTUALIZADO):
===============================
El CSV necesita dos columnas: num_de_cuenta y nombre

num_de_cuenta,nombre
12345,Juan Pérez Rodríguez
67890,María García López
54321,Carlos López Martínez
98765,Ana Martínez Silva
11223,Roberto González Vega

NOTA IMPORTANTE SOBRE NÚMEROS DE CUENTA:
- Los números de cuenta SIEMPRE tendrán 9 dígitos en los archivos generados
- Si el número tiene menos de 9 dígitos, se agregarán ceros al inicio
- Ejemplos:
  * CSV: 12345 → Archivo: 000012345.pdf
  * CSV: 87654321 → Archivo: 087654321.pdf
  * CSV: 123456789 → Archivo: 123456789.pdf

CONFIGURACIÓN DE COLORES Y TAMAÑOS DE FUENTE:
=============================================

NOMBRE DEL PARTICIPANTE:
self.nombre_config = {
    'size': 65,              # Tamaño de fuente
    'color': (3, 25, 61),    # Color RGB
    'font_name': 'PlayfairDisplay-Italic.ttf'
}

EJEMPLOS DE COLORES RGB POPULARES:
=================================
- Negro: (0, 0, 0)
- Azul marino: (0, 0, 128)
- Azul oscuro: (0, 63, 136)
- Dorado: (255, 215, 0)
- Plateado: (192, 192, 192)
- Verde oscuro: (0, 100, 0)
- Rojo oscuro: (139, 0, 0)
- Púrpura: (128, 0, 128)
- Marrón: (139, 69, 19)

POSICIONAMIENTO:
===============
Modifica esta línea en create_constancia() para ajustar la posición vertical del nombre:
nombre_pos_y = height // 2 - 230  # Ajustar según tu plantilla

- Números positivos: mueve el texto hacia abajo
- Números negativos: mueve el texto hacia arriba

INSTALACIÓN DE DEPENDENCIAS:
============================
pip install pillow pandas reportlab

EJECUCIÓN DESDE LÍNEA DE COMANDOS:
==================================

# Para formato A4 (por defecto)
python constancia_generator.py --csv participantes.csv --template template_constancia.png

# Para formato A4 (explícito)
python constancia_generator.py --csv participantes.csv --template template_constancia.png --formato A4

# Para formato CARTA
python constancia_generator.py --csv participantes.csv --template template_constancia.png --formato CARTA

# Con directorio personalizado
python constancia_generator.py --csv participantes.csv --template template_constancia.png --formato A4 --output mis_constancias

USO DESDE OTRO SCRIPT PYTHON:
=============================
from constancia_generator import ConstanciaGenerator

# Para formato A4
gen_a4 = ConstanciaGenerator("template_constancia.png", "constancias_a4", "A4")

# Para formato Carta
gen_carta = ConstanciaGenerator("template_constancia.png", "constancias_carta", "CARTA")

# Personalizar fuente (opcional)
gen_a4.set_font_config(size=90, color=(255, 215, 0))  # Dorado grande

# Generar constancias
gen_a4.generate_constancias("participantes.csv")

ESTRUCTURA DE ARCHIVOS GENERADOS:
=================================
constancias_generadas/
├── png/
│   ├── 000012345.png
│   ├── 000067890.png
│   └── ...
├── pdf/
│   ├── 000012345.pdf     ← PDF individual (9 dígitos)
│   ├── 000067890.pdf     ← PDF individual (9 dígitos)
│   └── ...
└── TODAS_LAS_CONSTANCIAS_A4.pdf     ← PDF combinado con todas

ESPECIFICACIONES DE FORMATOS:
=============================
📏 A4:
   • Dimensiones: 210 x 297 mm
   • En puntos: 595.27 x 841.89
   • Estándar internacional
   • Ideal para: Europa, Asia, América del Sur

📏 CARTA:
   • Dimensiones: 8.5 x 11 pulgadas
   • En puntos: 612 x 792
   • Estándar norteamericano
   • Ideal para: Estados Unidos, Canadá, México

NOTAS IMPORTANTES:
==================
- ✅ Los números de cuenta se formatean automáticamente a 9 dígitos
- ✅ Se agregan ceros a la izquierda si el número tiene menos de 9 dígitos
- ✅ Se generan PDFs individuales con nombre {num_de_cuenta}.pdf (9 dígitos)
- ✅ También se genera un PDF combinado con todas las constancias
- ✅ Los archivos PNG también usan el número de cuenta formateado (9 dígitos)
- ✅ El CSV debe tener las columnas: num_de_cuenta, nombre
- ✅ Los nombres se centran automáticamente horizontalmente
- ✅ Si no se encuentra la fuente especificada, se usa la fuente por defecto

CONSEJOS PARA EL TEMPLATE:
=========================
- Usa una imagen PNG de alta resolución
- Deja espacio suficiente en el área donde se colocará el nombre
- Considera el contraste entre el fondo y el color del texto
- Prueba con nombres largos para asegurar que no se salgan del área designada
"""