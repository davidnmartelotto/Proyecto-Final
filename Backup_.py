import os
import datetime
import subprocess
import json
import tkinter as tk
from tkinter import filedialog, messagebox

def crear_backup_json(
    carpeta_origen,
    carpeta_destino,
    db_host="localhost",
    db_user="root",
    db_pass="davidmartelotto1",
    db_name="Bazar",
    mysqldump_path="mysqldump",
    db_port=3306,
    incluir_codigo=True
):


    os.makedirs(carpeta_destino, exist_ok=True)
    fecha = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"backup_{fecha}.json"
    backup_path = os.path.join(carpeta_destino, backup_name)

    # 1) Dump de la base de datos
    env = os.environ.copy()
    if db_pass:
        env["MYSQL_PWD"] = db_pass

    cmd = [
        mysqldump_path,
        "-h", str(db_host),
        "-P", str(db_port),
        "-u", str(db_user),
        db_name
    ]

    print("📦 Creando dump de la base de datos...")
    try:
        dump_result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, check=True)
        dump_content = dump_result.stdout.decode("utf-8", errors="ignore")
    except subprocess.CalledProcessError as e:
        print("❌ Error al ejecutar mysqldump:", e.stderr.decode("utf-8", errors="ignore"))
        return None
    except FileNotFoundError:
        print("❌ No se encontró mysqldump. Verifica la ruta o instálalo.")
        return None

    # 2) Guardar archivos del proyecto
    archivos = []
    if incluir_codigo and os.path.exists(carpeta_origen):
        for carpeta_actual, _, files in os.walk(carpeta_origen):
            for f in files:
                ruta_archivo = os.path.join(carpeta_actual, f)
                try:
                    with open(ruta_archivo, "r", encoding="utf-8", errors="ignore") as af:
                        contenido = af.read()
                except Exception:
                    contenido = "<No se pudo leer este archivo>"
                archivos.append({
                    "ruta": os.path.relpath(ruta_archivo, carpeta_origen),
                    "contenido": contenido
                })

    # 3) Crear estructura JSON
    backup_data = {
        "fecha": fecha,
        "base_datos": db_name,
        "host": db_host,
        "dump_sql": dump_content,
        "archivos": archivos
    }

    # 4) Guardar en archivo JSON
    with open(backup_path, "w", encoding="utf-8") as f:
        json.dump(backup_data, f, indent=4, ensure_ascii=False)

    print(f"✅ Backup guardado en: {backup_path}")
    return backup_path


def restaurar_backup_json(
    archivo_json,
    carpeta_destino,
    db_host="localhost",
    db_user="root",
    db_pass="davidmartelotto1",
    db_name="Bazar",
    mysql_path="mysql",
    db_port=3306,
    restaurar_codigo=True
):
    
    

    if not os.path.exists(archivo_json):
        messagebox.showerror("Error", "❌ No se encontró el archivo JSON de backup.")
        return False

    with open(archivo_json, "r", encoding="utf-8") as f:
        backup_data = json.load(f)

    # 1) Restaurar archivos
    if restaurar_codigo:
        os.makedirs(carpeta_destino, exist_ok=True)
        for archivo in backup_data.get("archivos", []):
            ruta_archivo = os.path.join(carpeta_destino, archivo["ruta"])
            os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)
            with open(ruta_archivo, "w", encoding="utf-8", errors="ignore") as af:
                af.write(archivo["contenido"])
        print(f"📂 Archivos restaurados en {carpeta_destino}")

    # 2) Restaurar base de datos
    dump_sql = backup_data.get("dump_sql", "")
    if dump_sql.strip():
        temp_sql = "temp_restore.sql"
        with open(temp_sql, "w", encoding="utf-8") as tf:
            tf.write(dump_sql)

        env = os.environ.copy()
        if db_pass:
            env["MYSQL_PWD"] = db_pass

        cmd = [
            mysql_path,
            "-h", str(db_host),
            "-P", str(db_port),
            "-u", str(db_user),
            db_name
        ]

        print("🛠 Restaurando base de datos...")
        try:
            with open(temp_sql, "rb") as fsql:
                subprocess.run(cmd, stdin=fsql, check=True, env=env)
            print("✅ Base de datos restaurada correctamente")
            messagebox.showinfo("Éxito", "✅ Base de datos restaurada correctamente")
        except subprocess.CalledProcessError as e:
            print("❌ Error al restaurar la base de datos:", e)
            messagebox.showerror("Error", f"❌ Error al restaurar la base de datos: {e}")
        finally:
            os.remove(temp_sql)
    else:
        print("⚠ No se encontró SQL en el backup JSON")

    return True


# === Funciones listas para usar desde la interfaz ===

def ui_crear_backup():
    carpeta_origen = filedialog.askdirectory(title="Seleccionar carpeta del proyecto")
    if not carpeta_origen:
        return
    carpeta_destino = filedialog.askdirectory(title="Seleccionar carpeta destino del backup")
    if not carpeta_destino:
        return

    backup_file = crear_backup_json(
        carpeta_origen=carpeta_origen,
        carpeta_destino=carpeta_destino,
        db_host="localhost",
        db_user="root",
        db_pass="davidmartelotto1",
        db_name="Bazar",
        mysqldump_path=r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe"
    )

    if backup_file:
        messagebox.showinfo("Backup", f"✅ Backup creado en:\n{backup_file}")


def ui_restaurar_backup():
    archivo_json = filedialog.askopenfilename(title="Seleccionar archivo de backup JSON", filetypes=[("JSON Files", "*.json")])
    if not archivo_json:
        return
    carpeta_destino = filedialog.askdirectory(title="Seleccionar carpeta para restaurar archivos")
    if not carpeta_destino:
        return

    restaurar_backup_json(
        archivo_json=archivo_json,
        carpeta_destino=carpeta_destino,
        db_host="localhost",
        db_user="root",
        db_pass="davidmartelotto1",
        db_name="Bazar",
        mysql_path=r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
    )
