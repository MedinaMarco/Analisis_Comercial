# app_streamlit.py
import streamlit as st
import os
import pandas as pd

from lectura_csv import (
    cargar_carpeta, guardar_archivo, modificar_registro,
    convertir_formato, agregar_registro, borrar_por_id
)

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Gestión CSV/JSON",
    page_icon="📊",
    layout="wide"
)

# Título principal
st.title("📊 Sistema de Gestión de Archivos (CSV & JSON)")
st.markdown("---")

# Inicializar estado de la sesión
if 'tablas' not in st.session_state:
    st.session_state.tablas = {}
if 'carpeta' not in st.session_state:
    st.session_state.carpeta = ""
if 'archivos_cargados' not in st.session_state:
    st.session_state.archivos_cargados = False

# Funciones auxiliares
def mostrar_datos_streamlit(tablas, nombre_archivo):
    """Muestra los datos actuales de un archivo en Streamlit sin índice"""
    if nombre_archivo in tablas:
        datos = tablas[nombre_archivo]
        df = pd.DataFrame(datos) if isinstance(datos, list) else pd.DataFrame([datos])
        
        st.write(f"📊 **Datos actuales de {nombre_archivo}:**")
        # Mostrar sin el índice de la izquierda
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.info(f"📈 **Total de registros:** {len(df)}")
        return True
    else:
        st.error(f"❌ El archivo {nombre_archivo} no está cargado.")
        return False

def guardar_todos_los_archivos(tablas, carpeta="."):
    """Guarda todos los archivos modificados"""
    for nombre_archivo, datos in tablas.items():
        guardar_archivo(datos, nombre_archivo, carpeta)
    return True

# Sidebar para configuración
with st.sidebar:
    st.header("⚙️ Configuración")
    
    # Selección de carpeta
    carpeta = st.text_input(
        "📁 Nombre de la carpeta (ej: baseDatos)",
        value=st.session_state.carpeta,
        help="Ingresa el nombre de la carpeta donde están los archivos"
    )
    
    if st.button("🔄 Cargar Archivos", type="primary"):
        if carpeta and os.path.exists(carpeta):
            archivos_csv = [archivo for archivo in os.listdir(carpeta) if archivo.endswith('.csv')]
            archivos_json = [archivo for archivo in os.listdir(carpeta) if archivo.endswith('.json')]
            
            if archivos_csv or archivos_json:
                try:
                    st.session_state.carpeta = carpeta
                    st.session_state.tablas = cargar_carpeta(carpeta)
                    st.session_state.archivos_cargados = True
                    st.success(f"✅ {len(archivos_csv) + len(archivos_json)} archivos cargados")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error al cargar archivos: {str(e)}")
            else:
                st.error("❌ La carpeta no contiene archivos CSV o JSON")
        else:
            st.error("❌ La carpeta no existe")

# Mostrar estado actual
if st.session_state.archivos_cargados and st.session_state.tablas:
    st.success(f"📁 **Carpeta activa:** {st.session_state.carpeta}")
    st.info(f"📊 **Archivos cargados:** {len(st.session_state.tablas)}")
    
    # Mostrar lista de archivos cargados
    with st.expander("📋 Ver archivos cargados"):
        for archivo in st.session_state.tablas.keys():
            datos = st.session_state.tablas[archivo]
            num_registros = len(datos) if isinstance(datos, list) else 1
            st.write(f"- **{archivo}** ({num_registros} registros)")
    
    # Menú principal
    st.markdown("---")
    menu_option = st.selectbox(
        "🎯 Selecciona una operación:",
        [
            "👀 Ver datos de archivo",
            "➕ Agregar registro", 
            "✏️ Modificar registro",
            "🗑️ Borrar registro",
            "🔄 Conversión de archivos",
            "💾 Guardar cambios"
        ]
    )
    
    # Opción 1: Ver datos de archivo
    if menu_option == "👀 Ver datos de archivo":
        st.header("👀 Visualización de Datos")
        
        archivo_seleccionado = st.selectbox(
            "Selecciona un archivo:",
            list(st.session_state.tablas.keys()),
            key="ver_archivo"
        )
        
        if archivo_seleccionado:
            mostrar_datos_streamlit(st.session_state.tablas, archivo_seleccionado)
    
    # Opción 2: Agregar registro
    elif menu_option == "➕ Agregar registro":
        st.header("➕ Agregar Nuevo Registro")
        
        archivo_seleccionado = st.selectbox(
            "Selecciona un archivo:",
            list(st.session_state.tablas.keys()),
            key="agregar_archivo"
        )
        
        if archivo_seleccionado:
            datos_archivo = st.session_state.tablas[archivo_seleccionado]
            
            if datos_archivo:
                # Determinar campos
                if isinstance(datos_archivo, list) and datos_archivo:
                    campos = list(datos_archivo[0].keys())
                elif datos_archivo:
                    campos = list(datos_archivo.keys())
                else:
                    campos = []
                
                if campos:
                    st.subheader("📝 Complete los datos del nuevo registro:")
                    
                    # Identificar el primer campo con "id" para marcarlo como automático
                    primer_campo_id = None
                    for campo in campos:
                        if 'id' in campo.lower():
                            primer_campo_id = campo
                            break
                    
                    nuevo_registro = {}
                    cols = st.columns(2)
                    
                    for i, campo in enumerate(campos):
                        col = cols[i % 2]
                        if campo == primer_campo_id:
                            nuevo_registro[campo] = ""  # Se generará automáticamente
                            col.text_input(f"🔹 {campo}", value="[GENERADO AUTOMÁTICAMENTE]", disabled=True, key=f"id_{campo}")
                        else:
                            valor = col.text_input(f"🔹 {campo}", key=f"agregar_{campo}")
                            nuevo_registro[campo] = valor
                    
                    if st.button("💾 Guardar Registro", type="primary", key="guardar_nuevo"):
                        try:
                            agregar_registro(st.session_state.tablas, archivo_seleccionado, nuevo_registro)
                            guardar_archivo(st.session_state.tablas[archivo_seleccionado], archivo_seleccionado, st.session_state.carpeta)
                            st.success("✅ Registro agregado y guardado correctamente")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error al agregar registro: {str(e)}")
                else:
                    st.warning("No se pueden determinar los campos del archivo")
            else:
                st.warning("El archivo seleccionado no contiene datos")
    
    # Opción 3: Modificar registro
    elif menu_option == "✏️ Modificar registro":
        st.header("✏️ Modificar Registro")
        
        archivo_seleccionado = st.selectbox(
            "Selecciona un archivo:",
            list(st.session_state.tablas.keys()),
            key="modificar_archivo"
        )
        
        if archivo_seleccionado:
            datos_archivo = st.session_state.tablas[archivo_seleccionado]
            
            if datos_archivo and isinstance(datos_archivo, list) and datos_archivo:
                campos = list(datos_archivo[0].keys())
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Buscar campos que contengan 'id'
                    campos_id = [campo for campo in campos if 'id' in campo.lower()]
                    campo_id = st.selectbox(
                        "Campo ID para buscar:",
                        campos_id if campos_id else campos,
                        key="campo_id"
                    )
                
                with col2:
                    # Obtener valores únicos del campo ID
                    valores_id = list(set(str(fila.get(campo_id, "")) for fila in datos_archivo if fila.get(campo_id)))
                    if valores_id:
                        id_buscar = st.selectbox("Valor del ID:", valores_id, key="id_buscar")
                    else:
                        st.warning("No hay valores de ID disponibles")
                        id_buscar = None
                
                if id_buscar:
                    # Encontrar el registro actual
                    registro_actual = None
                    for fila in datos_archivo:
                        if str(fila.get(campo_id, "")) == id_buscar:
                            registro_actual = fila
                            break
                    
                    if registro_actual:
                        st.subheader("📝 Modificar valores:")
                        nuevos_datos = {}
                        
                        for campo in campos:
                            if campo != campo_id:
                                valor_actual = registro_actual.get(campo, "")
                                nuevo_valor = st.text_input(f"🔹 {campo}", value=valor_actual, key=f"mod_{campo}")
                                nuevos_datos[campo] = nuevo_valor
                        
                        if st.button("💾 Guardar Cambios", type="primary", key="guardar_modificacion"):
                            try:
                                if modificar_registro(st.session_state.tablas[archivo_seleccionado], campo_id, id_buscar, nuevos_datos):
                                    guardar_archivo(st.session_state.tablas[archivo_seleccionado], archivo_seleccionado, st.session_state.carpeta)
                                    st.success("✅ Registro modificado y guardado correctamente")
                                    st.rerun()
                                else:
                                    st.error("❌ No se pudo modificar el registro")
                            except Exception as e:
                                st.error(f"❌ Error al modificar registro: {str(e)}")
                    else:
                        st.error("❌ No se encontró el registro")
            else:
                st.warning("El archivo no contiene datos válidos para modificar")
    
    # Opción 4: Borrar registro
    elif menu_option == "🗑️ Borrar registro":
        st.header("🗑️ Borrar Registro")
        
        archivo_seleccionado = st.selectbox(
            "Selecciona un archivo:",
            list(st.session_state.tablas.keys()),
            key="borrar_archivo"
        )
        
        if archivo_seleccionado:
            datos_archivo = st.session_state.tablas[archivo_seleccionado]
            
            if datos_archivo and isinstance(datos_archivo, list) and datos_archivo:
                # Mostrar tabla actual SIN ÍNDICE
                df = pd.DataFrame(datos_archivo)
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Buscar campos ID automáticamente
                campos = list(datos_archivo[0].keys())
                campos_id = [campo for campo in campos if 'id' in campo.lower()]
                
                if campos_id:
                    campo_id_default = campos_id[0]
                    id_buscar = st.text_input(f"ID del registro a borrar (campo: {campo_id_default}):", key="id_borrar")
                    
                    if st.button("🗑️ Borrar Registro", type="secondary", key="borrar_registro"):
                        if id_buscar:
                            try:
                                if borrar_por_id(st.session_state.tablas, archivo_seleccionado, id_buscar):
                                    guardar_archivo(st.session_state.tablas[archivo_seleccionado], archivo_seleccionado, st.session_state.carpeta)
                                    st.success("✅ Registro borrado y guardado correctamente")
                                    st.rerun()
                                else:
                                    st.error("❌ No se pudo borrar el registro")
                            except Exception as e:
                                st.error(f"❌ Error al borrar registro: {str(e)}")
                        else:
                            st.warning("⚠️ Ingresa un ID para borrar")
                else:
                    st.warning("No se encontraron campos ID en el archivo")
            else:
                st.warning("El archivo no contiene datos válidos")
    
    # Opción 5: Conversión de archivos
    elif menu_option == "🔄 Conversión de archivos":
        st.header("🔄 Conversión de Archivos")
        
        # Submenú de conversión
        sub_opcion = st.radio(
            "Tipo de conversión:",
            ["🔁 Convertir archivo individual", "📁 Convertir TODOS a JSON", "📁 Convertir TODOS a CSV"],
            horizontal=True,
            key="subopcion_conversion"
        )
        
        if sub_opcion == "🔁 Convertir archivo individual":
            st.subheader("Conversión Individual")
            
            archivos_disponibles = [archivo for archivo in os.listdir(st.session_state.carpeta) 
                                  if archivo.endswith(('.csv', '.json'))]
            
            if archivos_disponibles:
                archivo_convertir = st.selectbox("Selecciona archivo:", archivos_disponibles, key="convertir_individual")
                
                if st.button("🔄 Convertir Archivo", type="primary", key="convertir_archivo"):
                    try:
                        with st.spinner("Convirtiendo archivo..."):
                            if convertir_formato(archivo_convertir, st.session_state.carpeta):
                                st.success("✅ Conversión exitosa")
                                # Recargar archivos
                                st.session_state.tablas = cargar_carpeta(st.session_state.carpeta)
                                st.rerun()
                            else:
                                st.error("❌ La conversión falló")
                    except Exception as e:
                        st.error(f"❌ Error en conversión: {str(e)}")
            else:
                st.warning("No hay archivos para convertir")
        
        elif sub_opcion == "📁 Convertir TODOS a JSON":
            st.subheader("Conversión Masiva a JSON")
            
            archivos_csv = [archivo for archivo in os.listdir(st.session_state.carpeta) 
                          if archivo.endswith('.csv')]
            
            if archivos_csv:
                st.write(f"📊 Se convertirán {len(archivos_csv)} archivos CSV a JSON:")
                for archivo in archivos_csv:
                    st.write(f"   📄 {archivo} → {archivo.replace('.csv', '.json')}")
                
                if st.button("🚀 Ejecutar Conversión Masiva", type="primary", key="convertir_todos_json"):
                    try:
                        with st.spinner("Realizando conversión masiva..."):
                            archivos_convertidos = 0
                            for archivo in archivos_csv:
                                if convertir_formato(archivo, st.session_state.carpeta):
                                    archivos_convertidos += 1
                            
                            st.success(f"🎉 Conversión completada: {archivos_convertidos}/{len(archivos_csv)} archivos")
                            # Recargar archivos
                            st.session_state.tablas = cargar_carpeta(st.session_state.carpeta)
                            st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error en conversión masiva: {str(e)}")
            else:
                st.warning("No hay archivos CSV para convertir")
        
        elif sub_opcion == "📁 Convertir TODOS a CSV":
            st.subheader("Conversión Masiva a CSV")
            
            archivos_json = [archivo for archivo in os.listdir(st.session_state.carpeta) 
                           if archivo.endswith('.json')]
            
            if archivos_json:
                st.write(f"📋 Se convertirán {len(archivos_json)} archivos JSON a CSV:")
                for archivo in archivos_json:
                    st.write(f"   📄 {archivo} → {archivo.replace('.json', '.csv')}")
                
                if st.button("🚀 Ejecutar Conversión Masiva", type="primary", key="convertir_todos_csv"):
                    try:
                        with st.spinner("Realizando conversión masiva..."):
                            archivos_convertidos = 0
                            for archivo in archivos_json:
                                if convertir_formato(archivo, st.session_state.carpeta):
                                    archivos_convertidos += 1
                            
                            st.success(f"🎉 Conversión completada: {archivos_convertidos}/{len(archivos_json)} archivos")
                            # Recargar archivos
                            st.session_state.tablas = cargar_carpeta(st.session_state.carpeta)
                            st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error en conversión masiva: {str(e)}")
            else:
                st.warning("No hay archivos JSON para convertir")
    
    # Opción 6: Guardar cambios
    elif menu_option == "💾 Guardar cambios":
        st.header("💾 Guardar Cambios")
        
        st.warning("⚠️ Los cambios se guardarán en los archivos originales")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💾 Guardar Todos los Cambios", type="primary", key="guardar_todos"):
                try:
                    with st.spinner("Guardando cambios..."):
                        guardar_todos_los_archivos(st.session_state.tablas, st.session_state.carpeta)
                        st.success("✅ Todos los cambios guardados exitosamente")
                except Exception as e:
                    st.error(f"❌ Error al guardar: {str(e)}")
        
        with col2:
            archivo_guardar = st.selectbox(
                "Selecciona archivo a guardar:",
                list(st.session_state.tablas.keys()),
                key="guardar_individual"
            )
            
            if st.button("💾 Guardar Archivo Individual", key="guardar_archivo_individual"):
                try:
                    guardar_archivo(st.session_state.tablas[archivo_guardar], archivo_guardar, st.session_state.carpeta)
                    st.success(f"✅ Archivo {archivo_guardar} guardado exitosamente")
                except Exception as e:
                    st.error(f"❌ Error al guardar archivo: {str(e)}")

else:
    # Pantalla de bienvenida
    st.markdown("""
    ## 🚀 Bienvenido al Sistema de Gestión de Archivos
    
    ### 📋 Características:
    - **👀 Visualización** de datos en formato tabla
    - **➕ Agregar** nuevos registros
    - **✏️ Modificar** registros existentes  
    - **🗑️ Borrar** registros
    - **🔄 Conversión** entre formatos CSV y JSON
    - **💾 Guardado** automático de cambios
    
    ### 🎯 Instrucciones:
    1. Ingresa el nombre de la carpeta en el sidebar
    2. Haz clic en **🔄 Cargar Archivos**
    3. Selecciona la operación que deseas realizar
    """)

# Footer
st.markdown("---")
st.markdown("📊 **Sistema de Gestión de Archivos** | Desarrollado con Streamlit")