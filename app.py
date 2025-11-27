import streamlit as st
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
import shutil
import zipfile
from datetime import datetime
from script import ConstanciaGenerator

# Configuración de la página
st.set_page_config(
    page_title="Generador de Constancias",
    page_icon="📜",
    layout="wide"
)

# Título principal
st.title("📜 Generador Automático de Constancias")
st.markdown("---")

# Inicializar session state
if 'generator' not in st.session_state:
    st.session_state.generator = None
if 'df' not in st.session_state:
    st.session_state.df = None
if 'show_coordinates' not in st.session_state:
    st.session_state.show_coordinates = False

# Función para convertir hex a RGB
def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# Función para dibujar preview con coordenadas
def draw_preview_with_coords(image, y_coord, label="Nombre"):
    """Dibuja un preview de la imagen con las coordenadas marcadas"""
    img_copy = image.copy()
    draw = ImageDraw.Draw(img_copy)
    width, height = img_copy.size
    
    # Centro horizontal (X)
    x = width // 2
    y = y_coord
    
    # Dibujar línea horizontal en Y
    draw.line([(0, y), (width, y)], fill='red', width=2)
    
    # Dibujar cruz en el centro
    size = 30
    draw.line([(x-size, y), (x+size, y)], fill='red', width=3)
    draw.line([(x, y-size), (x, y+size)], fill='red', width=3)
    
    # Dibujar círculo
    draw.ellipse([(x-8, y-8), (x+8, y+8)], outline='red', width=3)
    
    # Dibujar etiqueta
    draw.text((x+40, y-20), label, fill='red', font=ImageFont.load_default())
    
    return img_copy

# Función para limpiar directorio de salida
def limpiar_directorio_salida(output_dir):
    """Elimina todos los archivos generados previamente"""
    try:
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
        os.makedirs(f"{output_dir}/png", exist_ok=True)
        os.makedirs(f"{output_dir}/pdf", exist_ok=True)
        return True
    except Exception as e:
        st.error(f"Error al limpiar directorio: {e}")
        return False

# Función para crear archivo ZIP con las constancias
def crear_zip_constancias(output_dir):
    """Crea un archivo ZIP con todas las constancias generadas"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"constancias_{timestamp}.zip"
        zip_path = os.path.join(output_dir, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Agregar todos los PDFs individuales
            pdf_dir = os.path.join(output_dir, 'pdf')
            if os.path.exists(pdf_dir):
                for filename in os.listdir(pdf_dir):
                    if filename.endswith('.pdf'):
                        file_path = os.path.join(pdf_dir, filename)
                        zipf.write(file_path, os.path.join('pdf', filename))
            
            # Agregar todos los PNGs
            png_dir = os.path.join(output_dir, 'png')
            if os.path.exists(png_dir):
                for filename in os.listdir(png_dir):
                    if filename.endswith('.png'):
                        file_path = os.path.join(png_dir, filename)
                        zipf.write(file_path, os.path.join('png', filename))
            
            # Agregar el PDF combinado si existe
            combined_pdf = None
            for filename in os.listdir(output_dir):
                if filename.startswith('TODAS_LAS_CONSTANCIAS_') and filename.endswith('.pdf'):
                    combined_pdf = os.path.join(output_dir, filename)
                    zipf.write(combined_pdf, filename)
                    break
        
        return zip_path
    except Exception as e:
        st.error(f"Error al crear ZIP: {e}")
        return None

# Sidebar para configuración
with st.sidebar:
    st.header("⚙️ Configuración")
    
    # Sección de archivos
    st.subheader("📁 Archivos")
    
    template_file = st.file_uploader("Plantilla de Constancia (PNG)", type=['png'], key='template')
    csv_file = st.file_uploader("Archivo CSV con datos", type=['csv'], key='csv')
    
    st.markdown("**Fuente personalizada (opcional)**")
    font_file = st.file_uploader("Fuente para el nombre (TTF)", type=['ttf', 'otf'], key='font_file', 
                                 help="Si no cargas nada, se usará Parisienne-Regular.ttf por defecto")
    
    # Formato de página
    st.markdown("---")
    st.subheader("📄 Formato de Página")
    page_format = st.selectbox("Formato de PDF", ["A4", "CARTA"], index=0)
    
    if page_format == "A4":
        st.caption("📏 210 x 297 mm (estándar internacional)")
    else:
        st.caption("📏 8.5 x 11 pulgadas (estándar norteamericano)")
    
    output_dir = st.text_input("Directorio de salida", value="constancias_generadas")

    st.markdown("---")

    # Formatos de salida
    st.subheader("🧾 Formatos de salida")
    generar_png = st.checkbox("Imágenes PNG individuales", value=True, key="generar_png")
    generar_pdf_individual = st.checkbox("PDFs individuales", value=True, key="generar_pdf_individual")
    generar_pdf_combinado = st.checkbox("PDF combinado con todas las constancias", value=True, key="generar_pdf_combinado")
    
    st.markdown("---")
    
    # Personalización de fuente para el nombre
    st.subheader("🎨 Personalización del Nombre")
    
    nombre_size = st.slider("Tamaño de fuente", 30, 150, 65, key='nombre_size')
    nombre_color = st.color_picker("Color", "#03193D", key='nombre_color')
    st.caption("💡 Tip: RGB (3, 25, 61) = #03193D")

# Tabs principales
tab1, tab2, tab3 = st.tabs(["📋 Datos CSV", "📍 Coordenadas", "🚀 Generar"])

# TAB 1: Datos CSV
with tab1:
    st.subheader("📋 Vista Previa de Datos")
    
    if csv_file is not None:
        try:
            df = pd.read_csv(csv_file)
            st.session_state.df = df
            st.dataframe(df, use_container_width=True)
            
            st.info(f"✅ {len(df)} constancias para generar")
            
            # Validar columnas
            required_cols = ['num_de_cuenta', 'nombre']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                st.error(f"❌ Faltan columnas: {', '.join(missing_cols)}")
            else:
                st.success("✅ Formato del CSV correcto")
                st.info("ℹ️ Los números de cuenta se formatearán automáticamente a 9 dígitos")
                
        except Exception as e:
            st.error(f"Error al leer CSV: {e}")
    else:
        st.info("👆 Sube un archivo CSV para comenzar")
        
        # Mostrar ejemplo de formato
        with st.expander("Ver formato del CSV requerido"):
            ejemplo_df = pd.DataFrame({
                'num_de_cuenta': ['12345', '67890', '987654321'],
                'nombre': ['Juan Pérez Rodríguez', 'María García López', 'Carlos López Martínez']
            })
            st.dataframe(ejemplo_df)
            st.caption("""
            **Nota:** Los números de cuenta se formatean automáticamente:
            - 12345 → 000012345.pdf
            - 67890 → 000067890.pdf
            - 987654321 → 987654321.pdf
            """)

# TAB 2: Coordenadas
with tab2:
    st.subheader("📍 Configurar Posición del Nombre")
    
    if template_file is not None:
        template_image = Image.open(template_file)
        img_width, img_height = template_image.size
        
        st.info(f"Dimensiones de la imagen: {img_width} x {img_height} píxeles")
        
        col1, col2 = st.columns([2, 1])
        
        with col2:
            st.markdown("### 🎯 Coordenada Vertical")
            
            st.markdown("**Posición Y del Nombre:**")
            nombre_y = st.number_input(
                "Y (vertical)", 
                value=img_height//2 - 230, 
                min_value=0, 
                max_value=img_height, 
                key='nombre_y',
                help="El nombre se centrará automáticamente en horizontal"
            )
            
            st.caption("ℹ️ El nombre se centrará automáticamente en el eje horizontal")
            st.caption("💡 Valores más pequeños = más arriba")
            st.caption("💡 Valores más grandes = más abajo")
            
            st.markdown("---")
            
            # Atajos útiles
            st.markdown("**⚡ Atajos Rápidos:**")
            if st.button("📐 Centro", use_container_width=True):
                st.session_state.nombre_y = img_height // 2
                st.rerun()
            
            if st.button("⬆️ Arriba (1/3)", use_container_width=True):
                st.session_state.nombre_y = img_height // 3
                st.rerun()
            
            if st.button("⬇️ Abajo (2/3)", use_container_width=True):
                st.session_state.nombre_y = (img_height * 2) // 3
                st.rerun()
            
            st.markdown("---")
            
            if st.button("🔄 Actualizar Vista Previa", key='update_preview', type="primary", use_container_width=True):
                st.session_state.show_coordinates = True
        
        with col1:
            st.markdown("### 👁️ Vista Previa")
            
            if st.session_state.show_coordinates:
                preview_img = draw_preview_with_coords(template_image, nombre_y, "Nombre del Participante")
                st.image(preview_img, use_column_width=True)
                st.caption("🔴 La línea roja indica dónde se colocará el nombre (centrado horizontalmente)")
                st.caption(f"📏 Posición Y: {nombre_y} píxeles desde arriba")
            else:
                st.image(template_image, use_column_width=True)
                st.caption("👆 Haz clic en 'Actualizar Vista Previa' para ver la posición")
    else:
        st.warning("⚠️ Primero carga la plantilla en el panel lateral")

# TAB 3: Generar
with tab3:
    st.subheader("🚀 Generar Constancias")
    
    # Verificar que todo esté listo
    ready_checks = {
        "Plantilla cargada": template_file is not None,
        "CSV cargado": csv_file is not None
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ✅ Checklist:")
        for check, status in ready_checks.items():
            if status:
                st.success(f"✅ {check}")
            else:
                st.error(f"❌ {check}")
    
    with col2:
        st.markdown("### 📊 Resumen:")
        if csv_file and st.session_state.df is not None:
            st.info(f"📄 {len(st.session_state.df)} constancias para generar")
        st.info(f"📁 Guardar en: `{output_dir}/`")
        st.info(f"📄 Formato: {page_format}")

        # Resumen de formatos de salida
        formatos = []
        if generar_png:
            formatos.append("PNG")
        if generar_pdf_individual:
            formatos.append("PDFs individuales")
        if generar_pdf_combinado:
            formatos.append("PDF combinado")
        if formatos:
            st.info("🧾 Salida: " + ", ".join(formatos))
        else:
            st.warning("⚠️ No has seleccionado ningún formato de salida")
        
        # Mostrar qué fuente se usará
        if font_file is not None:
            st.info(f"🔤 Fuente: {font_file.name}")
        else:
            st.info("🔤 Fuente: Parisienne-Regular.ttf (por defecto)")
    
    st.markdown("---")
    
    if all(ready_checks.values()):
        generate_btn = st.button("📜 Generar Todas las Constancias", type="primary", use_container_width=True)
        
        if generate_btn:
            try:
                # Limpiar constancias anteriores
                with st.spinner('🗑️ Limpiando constancias anteriores...'):
                    if not limpiar_directorio_salida(output_dir):
                        st.error("No se pudo limpiar el directorio. Abortando generación.")
                        st.stop()
                    st.success("✅ Directorio limpiado correctamente")
                
                # Guardar archivos temporalmente
                os.makedirs("temp", exist_ok=True)
                
                template_path = "temp/template_temp.png"
                csv_path = "temp/data_temp.csv"
                
                with open(template_path, "wb") as f:
                    f.write(template_file.getbuffer())
                
                with open(csv_path, "wb") as f:
                    f.write(csv_file.getbuffer())
                
                # Guardar fuente personalizada si fue cargada
                font_path = None
                if font_file is not None:
                    font_path = "temp/custom_font.ttf"
                    with open(font_path, "wb") as f:
                        f.write(font_file.getbuffer())
                    st.info(f"🔤 Usando fuente personalizada: {font_file.name}")
                else:
                    # Usar la fuente por defecto
                    font_path = "Parisienne-Regular.ttf"
                    st.info("🔤 Usando fuente por defecto: Parisienne-Regular.ttf")
                
                # Crear generador
                generator = ConstanciaGenerator(template_path, output_dir, page_format)
                
                # Aplicar personalización de fuente
                generator.set_font_config(
                    size=nombre_size, 
                    color=hex_to_rgb(nombre_color),
                    font_name=font_path
                )
                
                # Actualizar la posición del nombre si se cambió
                # Necesitamos modificar el generador para que use nombre_y
                # Por ahora, modificaremos directamente antes de generar
                original_create = generator.create_constancia
                
                def create_with_custom_y(nombre, output_path):
                    img = Image.open(generator.template_path)
                    draw = ImageDraw.Draw(img)
                    width, height = img.size
                    
                    # Usar la coordenada Y personalizada
                    custom_nombre_y = nombre_y
                    
                    # Dibujar nombre centrado
                    nombre_bbox = draw.textbbox((0, 0), nombre, font=generator.fonts['nombre'])
                    nombre_width = nombre_bbox[2] - nombre_bbox[0]
                    nombre_x = (width - nombre_width) // 2
                    draw.text((nombre_x, custom_nombre_y), nombre, 
                             fill=generator.nombre_config['color'], 
                             font=generator.fonts['nombre'])
                    
                    img.save(output_path)
                    print(f"Constancia creada: {output_path}")
                
                generator.create_constancia = create_with_custom_y
                
                # Generar constancias con barra de progreso
                with st.spinner('Generando constancias...'):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    df = pd.read_csv(csv_path)
                    total = len(df)
                    
                    png_paths = []
                    
                    for index, row in df.iterrows():
                        try:
                            num_de_cuenta_raw = str(row['num_de_cuenta']).strip()
                            num_de_cuenta = num_de_cuenta_raw.zfill(9)
                            nombre = row['nombre']
                            
                            constancia_png = f"{output_dir}/png/{num_de_cuenta}.png"
                            constancia_pdf = f"{output_dir}/pdf/{num_de_cuenta}.pdf"

                            # Generar constancia PNG (si se selecciona)
                            if generar_png or generar_pdf_individual or generar_pdf_combinado:
                                generator.create_constancia(nombre, constancia_png)
                                if generar_png or generar_pdf_combinado:
                                    png_paths.append(constancia_png)

                            # Generar PDF individual (si se selecciona)
                            if generar_pdf_individual:
                                # Si no se generó antes el PNG, se asegura generarlo
                                if not os.path.exists(constancia_png):
                                    generator.create_constancia(nombre, constancia_png)
                                    if generar_png or generar_pdf_combinado:
                                        png_paths.append(constancia_png)
                                generator.create_pdf_from_png(constancia_png, constancia_pdf)
                            
                            progress = (index + 1) / total
                            progress_bar.progress(progress)
                            status_text.text(f"Procesando: {nombre} ({index + 1}/{total})")
                            
                        except Exception as e:
                            st.error(f"Error procesando {row.get('nombre', 'desconocido')}: {e}")
                    
                    # Generar PDF combinado
                    if generar_pdf_combinado and png_paths:
                        pdf_filename = f"TODAS_LAS_CONSTANCIAS_{page_format}.pdf"
                        combined_pdf_path = f"{output_dir}/{pdf_filename}"
                        generator.create_combined_pdf(png_paths, combined_pdf_path)
                    
                    progress_bar.progress(1.0)
                    status_text.text("¡Completado!")
                
                st.success(f"✅ ¡{total} constancias generadas exitosamente!")
                
                # Crear archivo ZIP con todas las constancias
                with st.spinner('📦 Creando archivo ZIP para descarga...'):
                    zip_path = crear_zip_constancias(output_dir)
                    
                    if zip_path and os.path.exists(zip_path):
                        st.success("✅ Archivo ZIP creado correctamente")
                        
                        # Botón de descarga del ZIP
                        with open(zip_path, 'rb') as f:
                            st.download_button(
                                label="📥 Descargar todas las constancias (ZIP)",
                                data=f,
                                file_name=os.path.basename(zip_path),
                                mime="application/zip",
                                type="primary",
                                use_container_width=True
                            )
                    else:
                        st.error("❌ No se pudo crear el archivo ZIP")
                
                st.balloons()
                
                # Mostrar ubicación de archivos
                st.info(f"📁 Las constancias se guardaron en: `{output_dir}/`")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if generar_pdf_individual:
                        st.metric("📄 PDFs Individuales", f"{total}", delta=None)
                    else:
                        st.metric("📄 PDFs Individuales", "0", delta=None)
                with col2:
                    if generar_png:
                        st.metric("🖼️ Imágenes PNG", f"{total}", delta=None)
                    else:
                        st.metric("🖼️ Imágenes PNG", "0", delta=None)
                with col3:
                    if generar_pdf_combinado:
                        st.metric("📚 PDF Combinado", "1", delta=None)
                    else:
                        st.metric("📚 PDF Combinado", "0", delta=None)
                
                # Mostrar preview de la primera constancia
                if generar_png and os.path.exists(f"{output_dir}/png"):
                    png_files = sorted([f for f in os.listdir(f"{output_dir}/png") if f.endswith('.png')])
                    if png_files:
                        st.markdown("---")
                        st.subheader("👁️ Vista previa de la primera constancia generada:")
                        preview_img = Image.open(f"{output_dir}/png/{png_files[0]}")
                        st.image(preview_img, caption=f"Constancia: {png_files[0]}", use_column_width=True)
                
            except Exception as e:
                st.error(f"❌ Error durante la generación: {e}")
                st.exception(e)
    else:
        st.warning("⚠️ Completa todos los pasos anteriores antes de generar")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>💡 <strong>Pasos:</strong> 1) Cargar archivos 2) Configurar posición 3) Personalizar colores 4) Generar</p>
    <p>📝 Los números de cuenta se formatean automáticamente a 9 dígitos</p>
</div>
""", unsafe_allow_html=True)