import os, csv, json, pandas as pd

def cargar_archivo(ruta):
    """Carga CSV o JSON y retorna datos con DataFrame"""
    with open(ruta, 'r', encoding='utf-8') as archivo:
        if ruta.endswith('.csv'):
            datos = list(csv.DictReader(archivo))
            df = pd.read_csv(ruta)
        else:
            datos = json.load(archivo)
            df = pd.DataFrame(datos) if isinstance(datos, list) else pd.DataFrame([datos])
    
    # Mostrar sin el índice
    print(f"📊 {os.path.basename(ruta)}:\n{df.to_string(index=False)}\n" + "="*50)
    return datos

def cargar_carpeta(carpeta):
    """Carga todos los CSV y JSON de una carpeta"""
    return {archivo: cargar_archivo(os.path.join(carpeta, archivo)) 
            for archivo in os.listdir(carpeta) 
            if archivo.endswith(('.csv', '.json'))}

def guardar_archivo(datos, nombre, carpeta="."):
    """Guarda datos en CSV o JSON según extensión"""
    ruta = os.path.join(carpeta, nombre)
    
    with open(ruta, 'w', encoding='utf-8') as archivo:
        if nombre.endswith('.csv'):
            writer = csv.DictWriter(archivo, fieldnames=datos[0].keys())
            writer.writeheader()
            writer.writerows(datos)
        else:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)
    
    df = pd.DataFrame(datos)
    # Mostrar sin el índice al guardar también
    print(f"💾 {nombre} guardado:\n{df.to_string(index=False)}\n" + "="*50)

def modificar_registro(datos, campo_id, id_buscar, nuevos_datos):
    """Modifica registro por ID en datos (lista o dict)"""
    if isinstance(datos, list):
        for registro in datos:
            if str(registro.get(campo_id)) == str(id_buscar):
                registro.update(nuevos_datos)
                return True
    elif str(datos.get(campo_id)) == str(id_buscar):
        datos.update(nuevos_datos)
        return True
    return False

def convertir_formato(nombre, carpeta="."):
    """Convierte entre CSV y JSON automáticamente"""
    ruta = os.path.join(carpeta, nombre)
    nuevo_nombre = nombre.replace('.csv', '.json').replace('.json', '.csv')
    
    with open(ruta, 'r', encoding='utf-8') as f:
        datos = list(csv.DictReader(f)) if nombre.endswith('.csv') else json.load(f)
    
    with open(os.path.join(carpeta, nuevo_nombre), 'w', encoding='utf-8') as f:
        if nuevo_nombre.endswith('.csv'):
            writer = csv.DictWriter(f, fieldnames=datos[0].keys())
            writer.writeheader()
            writer.writerows(datos)
        else:
            json.dump(datos, f, indent=4, ensure_ascii=False)
    
    print(f"✅ Convertido: {nombre} → {nuevo_nombre}")
    return True

def agregar_registro(diccionario, nombre_archivo, nuevo_registro):
    """Agrega un nuevo registro - compatible con CSV y JSON"""
    if nombre_archivo not in diccionario:
        diccionario[nombre_archivo] = []
    
    datos = diccionario[nombre_archivo]
    
    # Buscar SOLO el PRIMER campo con "id" que esté vacío para generarlo automáticamente
    campo_id_generado = None
    for campo, valor in nuevo_registro.items():
        if 'id' in campo.lower() and not valor:
            campo_id_generado = campo
            break  # Solo procesamos el primer campo con "id" vacío
    
    # Generar ID automáticamente solo para el primer campo con "id" encontrado
    if campo_id_generado:
        if isinstance(datos, list) and datos:
            # Encontrar el máximo ID actual
            ids_existentes = []
            for registro in datos:
                if campo_id_generado in registro and registro[campo_id_generado]:
                    try:
                        ids_existentes.append(int(registro[campo_id_generado]))
                    except ValueError:
                        pass
            
            nuevo_id = max(ids_existentes) + 1 if ids_existentes else 1
            nuevo_registro[campo_id_generado] = str(nuevo_id)
        else:
            nuevo_registro[campo_id_generado] = "1"
    
    # Agregar el registro a los datos
    if isinstance(datos, list):
        datos.append(nuevo_registro)
    else:
        # Si es un objeto JSON, convertirlo a lista
        diccionario[nombre_archivo] = [datos, nuevo_registro]
    
    print(f"✅ Nuevo registro agregado a {nombre_archivo}")

# Borrar un registro por id (compatible con CSV y JSON)
def borrar_por_id(diccionario, nombre_archivo, id_buscar):
    """Borra un registro por ID - compatible con CSV y JSON"""
    datos = diccionario.get(nombre_archivo, [])
    
    if not datos:
        print("❌ No hay registros en este archivo.")
        return False
    
    if isinstance(datos, list) and datos:
        # Buscar automáticamente cualquier campo que contenga "id"
        campo_id = None
        for campo in datos[0].keys():
            if 'id' in campo.lower():
                campo_id = campo
                break
        
        # Si no encuentra ningún campo con "id", usar el primer campo
        if campo_id is None:
            campo_id = list(datos[0].keys())[0]
        
        print(f"🔍 Buscando por campo: {campo_id}")
        
        # Filtrar los registros
        registros_originales = len(datos)
        diccionario[nombre_archivo] = [fila for fila in datos if str(fila.get(campo_id, "")) != str(id_buscar)]
        registros_nuevos = len(diccionario[nombre_archivo])
        
        if registros_nuevos < registros_originales:
            print(f"✅ Registro con {campo_id} = {id_buscar} borrado correctamente.")
            return True
        else:
            print(f"❌ No se encontró registro con {campo_id} = {id_buscar}.")
            return False
    else:
        # Para JSON objects individuales
        campo_id = None
        for campo in datos.keys():
            if 'id' in campo.lower():
                campo_id = campo
                break
        
        if campo_id and str(datos.get(campo_id, "")) == str(id_buscar):
            diccionario[nombre_archivo] = []
            print(f"✅ Registro con {campo_id} = {id_buscar} borrado correctamente.")
            return True
        else:
            print(f"❌ No se encontró registro con ID = {id_buscar}.")
            return False

def mostrar_datos_actuales(tablas, nombre_archivo):
    """Muestra los datos actuales de un archivo sin el índice"""
    if nombre_archivo in tablas:
        datos = tablas[nombre_archivo]
        df = pd.DataFrame(datos) if isinstance(datos, list) else pd.DataFrame([datos])
        
        print(f"📊 Datos actuales de {nombre_archivo}:")
        # Mostrar el DataFrame sin el índice
        print(df.to_string(index=False))
        print("\n" + "="*50)
    else:
        print(f"❌ El archivo {nombre_archivo} no está cargado.")