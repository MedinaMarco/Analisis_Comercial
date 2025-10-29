# mis_csv.py
from lectura_csv import (
    cargar_carpeta, guardar_archivo, modificar_registro, 
    convertir_formato, agregar_registro, borrar_por_id, mostrar_datos_actuales
)
import os

if __name__ == "__main__":
    # Cargar carpeta
    while True:
        nombre_carpeta = input("📁 Ingrese el nombre de la carpeta (ej: baseDatos): ").strip()
        carpeta = nombre_carpeta
        
        if os.path.exists(carpeta):
            archivos = [a for a in os.listdir(carpeta) if a.endswith(('.csv', '.json'))]
            if archivos:
                print(f" Carpeta encontrada. Archivos: {', '.join(archivos)}")
                break
            else:
                print(" La carpeta no contiene archivos CSV o JSON.")
        else:
            print(f" La carpeta '{nombre_carpeta}' no existe.")

    # Cargar archivos
    print("\n Cargando archivos...")
    tablas = cargar_carpeta(carpeta)

    while True:
        print("\n" + "="*50)
        print("     SISTEMA DE GESTIÓN (CSV & JSON)")
        print("="*50)
        print("1.  Ver datos de archivo")
        print("2.  Agregar registro")
        print("3.   Modificar registro")
        print("4.   Borrar registro")
        print("5.  Convertir archivo (CSV↔JSON)")
        print("6.  Guardar y Salir")
        
        opcion = input("\n Elige una opción (1-6): ").strip()

        if opcion == "6":
            print("\n Guardando todos los cambios...")
            for nombre_archivo, datos in tablas.items():
                guardar_archivo(datos, nombre_archivo, carpeta)
            print(" ¡Hasta luego! Todos los cambios guardados.")
            break

        if opcion not in ["1", "2", "3", "4", "5"]:
            print(" Opción no válida.")
            input("Presiona Enter para continuar...")
            continue

        if opcion == "5":
            while True:
                print("\n" + "="*50)
                print("      MENÚ DE CONVERSIÓN DE ARCHIVOS")
                print("="*50)
                print("1.  Convertir archivo individual")
                print("2.  Convertir TODOS los archivos a JSON")
                print("3.  Convertir TODOS los archivos a CSV")
                print("4. ↩  Volver al menú principal")
                
                sub_opcion = input("\n Elige una opción (1-4): ").strip()
                
                if sub_opcion == "4":
                    break
                    
                elif sub_opcion == "1":
                    print(f"\n CONVERSIÓN INDIVIDUAL")
                    todos_archivos = [a for a in os.listdir(carpeta) if a.endswith(('.csv', '.json'))]
                    
                    if not todos_archivos:
                        print(" No hay archivos CSV o JSON en la carpeta.")
                        input("Presiona Enter para continuar...")
                        continue
                    
                    for i, archivo in enumerate(todos_archivos, 1):
                        formato = "CSV" if archivo.endswith('.csv') else "JSON"
                        print(f"  {i}. {archivo} [{formato}]")
                    
                    nombre_archivo = input("\nNombre del archivo a convertir (ej: datos.csv): ").strip()
                    
                    if convertir_formato(nombre_archivo, carpeta):
                        print(" Conversión exitosa. Recargando archivos...")
                        tablas = cargar_carpeta(carpeta)
                    else:
                        print(" La conversión falló.")
                    
                    input("Presiona Enter para continuar...")
                    
                elif sub_opcion in ["2", "3"]:
                    formato_origen = '.csv' if sub_opcion == "2" else '.json'
                    formato_destino = 'JSON' if sub_opcion == "2" else 'CSV'
                    
                    archivos_convertir = [a for a in os.listdir(carpeta) if a.endswith(formato_origen)]
                    
                    if not archivos_convertir:
                        print(f" No hay archivos {formato_destino} para convertir.")
                        input("Presiona Enter para continuar...")
                        continue
                    
                    print(f" Se convertirán {len(archivos_convertir)} archivos a {formato_destino}:")
                    for archivo in archivos_convertir:
                        nuevo_nombre = archivo.replace(formato_origen, '.json' if sub_opcion == "2" else '.csv')
                        print(f"    {archivo} → {nuevo_nombre}")
                    
                    confirmacion = input(f"\n¿Estás seguro? (s/n): ").strip().lower()
                    
                    if confirmacion == 's':
                        archivos_convertidos = 0
                        for archivo in archivos_convertir:
                            if convertir_formato(archivo, carpeta):
                                archivos_convertidos += 1
                                print(f"    {archivo} convertido exitosamente")
                        
                        print(f"\n Conversión completada: {archivos_convertidos}/{len(archivos_convertir)} archivos")
                        print(" Recargando archivos...")
                        tablas = cargar_carpeta(carpeta)
                    else:
                        print(" Conversión cancelada.")
                    
                    input("Presiona Enter para continuar...")
                    
                else:
                    print(" Opción no válida.")
                    input("Presiona Enter para continuar...")
            
            continue

        # OPCIONES QUE REQUIEREN SELECCIÓN DE ARCHIVO (1-4)
        print(f"\n Archivos disponibles: {', '.join(tablas.keys())}")
        nombre_archivo = input("Nombre del archivo (ej: datos.csv o datos.json): ").strip()

        if nombre_archivo not in tablas:
            print(f" Error: El archivo '{nombre_archivo}' no existe.")
            input("Presiona Enter para continuar...")
            continue

        if opcion == "1":
            mostrar_datos_actuales(tablas, nombre_archivo)
            input("Presiona Enter para continuar...")

        elif opcion == "2":
            print(f"\n AGREGAR REGISTRO A {nombre_archivo}")
            datos_archivo = tablas[nombre_archivo]
            
            if isinstance(datos_archivo, list) and datos_archivo:
                campos = list(datos_archivo[0].keys())
            elif datos_archivo:
                campos = list(datos_archivo.keys())
            else:
                print(" No se pueden determinar los campos.")
                input("Presiona Enter para continuar...")
                continue
            
            nuevo_registro = {}
            print(" Complete los datos del nuevo registro:")
            
            # Identificar el primer campo con "id" para marcarlo como automático
            primer_campo_id = None
            for campo in campos:
                if 'id' in campo.lower():
                    primer_campo_id = campo
                    break
            
            for campo in campos:
                if campo == primer_campo_id:
                    nuevo_registro[campo] = ""  # Se generará automáticamente
                    print(f"🔹 {campo}: [GENERADO AUTOMÁTICAMENTE]")
                else:
                    valor = input(f"🔹 {campo}: ")
                    nuevo_registro[campo] = valor
            
            # Solo una vez llamamos a agregar_registro y guardar_archivo
            agregar_registro(tablas, nombre_archivo, nuevo_registro)
            guardar_archivo(tablas[nombre_archivo], nombre_archivo, carpeta)
            print(" Registro agregado y guardado.")
            input("Presiona Enter para continuar...")

        elif opcion == "3":
            print(f"\n MODIFICAR REGISTRO EN {nombre_archivo}")
            datos_archivo = tablas[nombre_archivo]
            
            if isinstance(datos_archivo, list) and datos_archivo:
                campos = datos_archivo[0].keys()
            elif datos_archivo:
                campos = datos_archivo.keys()
            else:
                print("❌ No hay datos en el archivo.")
                input("Presiona Enter para continuar...")
                continue
                
            print(f" Campos: {', '.join(campos)}")
            campo_id = input("Campo ID para buscar (ej: id): ").strip()
            
            if campo_id not in campos:
                print(f" El campo '{campo_id}' no existe.")
                input("Presiona Enter para continuar...")
                continue
            
            id_buscar = input(f"Valor del {campo_id} a modificar: ")
            nuevos_datos = {}
            
            print(" Nuevos valores (vacío = no modificar):")
            for campo in campos:
                if campo.lower() != campo_id.lower():
                    valor = input(f"🔹 {campo}: ")
                    if valor:
                        nuevos_datos[campo] = valor
            
            if modificar_registro(tablas[nombre_archivo], campo_id, id_buscar, nuevos_datos):
                guardar_archivo(tablas[nombre_archivo], nombre_archivo, carpeta)
                print(" Registro modificado y guardado.")
            else:
                print(" No se encontró el registro.")
            input("Presiona Enter para continuar...")

        elif opcion == "4":
            print(f"\n BORRAR REGISTRO DE {nombre_archivo}")
            # Función borrar_por_id necesita ser adaptada
            if 'borrar_por_id' in globals():
                id_buscar = input("ID del registro a borrar: ")
                if borrar_por_id(tablas, nombre_archivo, id_buscar):
                    guardar_archivo(tablas[nombre_archivo], nombre_archivo, carpeta)
                    print(" Registro borrado y guardado.")
                else:
                    print(" No se pudo borrar el registro.")
            else:
                print(" Función de borrado no disponible.")
            input("Presiona Enter para continuar...")