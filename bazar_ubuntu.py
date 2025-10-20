#!/usr/bin/env python3
import os
import tkinter as tk
import customtkinter
from tkinter import messagebox, filedialog
from datetime import date, datetime 
from Funciones_de_mysql import conexion
from Funciones_de_mysql import *
from qr_mercadopago import generar_qr_pago


# intentar importar crear_backup_json si existe
try:
    from Backup_ import crear_backup_json
except Exception:
    def crear_backup_json(origen, destino):
        messagebox.showerror("Backup", "Función crear_backup_json no encontrada en Backup_.py")

# Apariencia
customtkinter.set_appearance_mode("Dark")
customtkinter.set_default_color_theme("blue")


toplevels_abiertos = []

# -------------------------
#  DB
# -------------------------
def fetchall_query(query, params=()):
    cur = conexion.cursor()
    try:
        cur.execute(query, params)
        rows = cur.fetchall()
        return rows
    finally:
        cur.close()

def execute_commit(query, params=()):
    cur = conexion.cursor()
    try:
        cur.execute(query, params)
        conexion.commit()
        lastid = getattr(cur, "lastrowid", None)
        return lastid
    except Exception:
        conexion.rollback()
        raise
    finally:
        cur.close()

# -------------------------
# Mostrar salida en panel principal (el output_box)
# -------------------------
def mostrar_salida(output_box, texto):
    output_box.configure(state="normal")
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, texto)
    output_box.configure(state="disabled")

# -------------------------
#Crear Toplevel
# -------------------------
def crear_toplevel(parent, titulo, w=520, h=420):
    
    #fuerza minsize y update para asegurar renderizado en Linux.
    
    win = customtkinter.CTkToplevel(master=parent)
    toplevels_abiertos.append(win)
    win.title(titulo)
    win.geometry(f"{w}x{h}")
    try:
        win.minsize(320, 200)
    except Exception:
        pass
    win.update_idletasks()
    return win

# ===========================
# CLIENTES
# ===========================
def ui_mostrar_clientes(output_box):
    rows = fetchall_query("SELECT id_del_cliente, apellido, nombre, direccion, telefono, dni, categoria FROM clientes")
    if not rows:
        mostrar_salida(output_box, "No hay clientes registrados.")
        return
    s = "=== CLIENTES ===\n"
    for r in rows:
        s += f"ID:{r[0]} | {r[1]}, {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]}\n"
    mostrar_salida(output_box, s)

def form_agregar_cliente(parent, output_box):
    win = crear_toplevel(parent, "Agregar Cliente", 520, 420)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=14, pady=12)
    frame.columnconfigure(1, weight=1)

    labels = ["Apellido","Nombre","Direccion","Telefono","Dni","Categoria"]
    entries = {}
    for i, l in enumerate(labels):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, sticky="ew", padx=8, pady=6)
        entries[l] = e

    def guardar():
        try:
            execute_commit(
                "INSERT INTO clientes (apellido, nombre, direccion, telefono, dni, categoria) VALUES (%s,%s,%s,%s,%s,%s)",
                (entries["Apellido"].get().strip(), entries["Nombre"].get().strip(), entries["Direccion"].get().strip(),
                 entries["Telefono"].get().strip(), entries["Dni"].get().strip(), entries["Categoria"].get().strip())
            )
            messagebox.showinfo("OK","Cliente agregado")
            win.destroy()
            ui_mostrar_clientes(output_box)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Guardar", command=guardar).grid(row=len(labels), column=0, columnspan=2, pady=12)

def form_eliminar_cliente(parent, output_box):
    win = crear_toplevel(parent, "Eliminar Cliente", 420, 140)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="ID cliente:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def eliminar():
        idc = e.get().strip()
        if not idc:
            return
        if messagebox.askyesno("Confirmar","Eliminar cliente?"):
            try:
                execute_commit("DELETE FROM clientes WHERE id_del_cliente=%s",(idc,))
                messagebox.showinfo("OK","Eliminado")
                win.destroy()
                ui_mostrar_clientes(output_box)
            except Exception as ex:
                messagebox.showerror("Error",str(ex))

    customtkinter.CTkButton(frame, text="Eliminar", command=eliminar).grid(row=1, column=0, columnspan=2, pady=8)

def form_buscar_cliente(parent, output_box):
    win = crear_toplevel(parent, "Buscar Cliente", 460, 150)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(0, weight=1)

    customtkinter.CTkLabel(frame, text="Ingrese ID, Nombre o DNI:").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    e = customtkinter.CTkEntry(frame, width=300)
    e.grid(row=1, column=0, padx=8, pady=6, sticky="ew")

    def buscar():
        valor = e.get().strip()
        if not valor:
            return
        try:
            if valor.isdigit():
                rows = fetchall_query(
                    "SELECT id_del_cliente, nombre, apellido, dni FROM clientes WHERE id_del_cliente=%s OR dni=%s",
                    (valor, valor)
                )
            else:
                rows = fetchall_query(
                    "SELECT id_del_cliente, nombre, apellido, dni FROM clientes WHERE UPPER(nombre)=%s",
                    (valor.upper(),)
                )
            if not rows:
                messagebox.showinfo("Resultado", "❌ Cliente no encontrado")
            elif len(rows) > 1:
                s = "⚠️ Existen múltiples clientes:\n"
                for r in rows:
                    s += f"ID:{r[0]} | {r[1]} {r[2]} | DNI:{r[3]}\n"
                mostrar_salida(output_box, s)
            else:
                r = rows[0]
                mostrar_salida(output_box, f"✅ Cliente encontrado → ID:{r[0]} | {r[1]} {r[2]} | DNI:{r[3]}")
            win.destroy()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    customtkinter.CTkButton(frame, text="Buscar", command=buscar).grid(row=2, column=0, pady=8)

def form_editar_cliente(parent, output_box):
    win = crear_toplevel(parent, "Editar Cliente (busca por nombre)", 600, 460)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="Nombre actual (exacto):").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    nombre_busq = customtkinter.CTkEntry(frame, width=320)
    nombre_busq.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

    fields = {}
    labels = ["Nuevo apellido","Nuevo nombre","Nueva direccion","Nuevo telefono","Nuevo dni","Nueva categoria"]
    for i,l in enumerate(labels, start=1):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, padx=8, pady=6, sticky="w")
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, padx=8, pady=6, sticky="ew")
        fields[l] = e

    def cargar():
        try:
            nombre = nombre_busq.get().strip().upper()
            cursor = conexion.cursor()
            cursor.execute("SELECT id_del_cliente, apellido, nombre, direccion, telefono, dni, categoria FROM clientes WHERE nombre=%s",(nombre,))
            row = cursor.fetchone()
            cursor.close()
            if not row:
                messagebox.showinfo("Info","No encontrado")
                return
            fields["Nuevo apellido"].delete(0,tk.END); fields["Nuevo apellido"].insert(0,row[1])
            fields["Nuevo nombre"].delete(0,tk.END); fields["Nuevo nombre"].insert(0,row[2])
            fields["Nueva direccion"].delete(0,tk.END); fields["Nueva direccion"].insert(0,row[3])
            fields["Nuevo telefono"].delete(0,tk.END); fields["Nuevo telefono"].insert(0,row[4])
            fields["Nuevo dni"].delete(0,tk.END); fields["Nuevo dni"].insert(0,row[5])
            fields["Nueva categoria"].delete(0,tk.END); fields["Nueva categoria"].insert(0,row[6])
        except Exception as e:
            messagebox.showerror("Error",str(e))

    def guardar():
        try:
            nombre_actual = nombre_busq.get().strip().upper()
            nuevo_apellido = fields["Nuevo apellido"].get().strip()
            nuevo_nombre = fields["Nuevo nombre"].get().strip()
            nueva_direccion = fields["Nueva direccion"].get().strip()
            nuevo_telefono = fields["Nuevo telefono"].get().strip()
            nuevo_dni = fields["Nuevo dni"].get().strip()
            nueva_categoria = fields["Nueva categoria"].get().strip()
            execute_commit("""
                UPDATE clientes SET apellido=%s, nombre=%s, direccion=%s, telefono=%s, dni=%s, categoria=%s
                WHERE nombre=%s
            """,(nuevo_apellido, nuevo_nombre, nueva_direccion, nuevo_telefono, nuevo_dni, nueva_categoria, nombre_actual))
            messagebox.showinfo("OK","Cliente actualizado")
            win.destroy()
            ui_mostrar_clientes(output_box)
        except Exception as e:
            messagebox.showerror("Error",str(e))

    customtkinter.CTkButton(frame, text="Cargar", command=cargar).grid(row=7, column=0, pady=12)
    customtkinter.CTkButton(frame, text="Guardar cambios", command=guardar).grid(row=7, column=1, pady=12)


    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Cliente")
    ventana.geometry("600x150")

    tk.Label(ventana, text="Escriba apellido, nombre o DNI:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    def mostrar_cliente(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Apellido: {row[1]}\n"
            f"Nombre: {row[2]}\n"
            f"Dirección: {row[3]}\n"
            f"Teléfono: {row[4]}\n"
            f"DNI: {row[5]}\n"
            f"Categoría: {row[6]}"
        )
        output_box.configure(state="normal")
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, texto)
        output_box.configure(state="disabled")

    def busqueda_aproximada(event):
        texto = entry.get().strip()
        resultados = busqueda_todos_los_clientes_dic(texto) if texto else buscar_todos_los_clientes()
        mostrar_resultados_en_ventana(ventana, "Resultados", resultados,
                                      ["ID", "Apellido", "Nombre", "Dirección", "Teléfono", "DNI", "Categoría"],
                                      on_select=mostrar_cliente)

    def busqueda_exacta(event):
        texto = entry.get().strip()
        if texto.isdigit():
            query = "SELECT * FROM clientes WHERE id_del_cliente = %s OR dni = %s"
            resultados = fetchall_query(query, (texto, texto))
        else:
            query = "SELECT * FROM clientes WHERE apellido = %s OR nombre = %s"
            resultados = fetchall_query(query, (texto, texto))
        if resultados:
            mostrar_resultados_en_ventana(ventana, "Resultados exactos", resultados,
                                          ["ID", "Apellido", "Nombre", "Dirección", "Teléfono", "DNI", "Categoría"],
                                          on_select=mostrar_cliente)

    entry.bind("<KeyRelease>", busqueda_aproximada)
    entry.bind("<Return>", busqueda_exacta)

def buscar_cliente_en_tiempo_real(parent, output_box):
    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Cliente")
    ventana.geometry("750x400")

    tk.Label(ventana, text="Escriba apellido, nombre o DNI:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    frame = tk.Frame(ventana)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=100, height=15)
    listbox.pack(fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    def mostrar_cliente(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Apellido: {row[1]}\n"
            f"Nombre: {row[2]}\n"
            f"Dirección: {row[3]}\n"
            f"Teléfono: {row[4]}\n"
            f"DNI: {row[5]}\n"
            f"Categoría: {row[6]}"
        )
        mostrar_salida(output_box, texto)

    def busqueda_aproximada(event=None):
        texto = entry.get().strip()
        resultados = busqueda_todos_los_clientes_dic(texto) if texto else buscar_todos_los_clientes()
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} {row[2]} | DNI:{row[5]}")
        listbox.resultados = resultados

    def busqueda_exacta(event=None):
        texto = entry.get().strip()
        if not texto: return
        if texto.isdigit():
            query = """SELECT * FROM clientes
            WHERE id_del_cliente LIKE %s 
            OR dni LIKE %s"""
            resultados = fetchall_query(query, (texto, texto))
        else:
            query = """SELECT * FROM clientes 
            WHERE apellido LIKE %s 
            OR nombre LIKE %s"""
            resultados = fetchall_query(query, (texto, texto))
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} {row[2]} | DNI:{row[5]}")
        listbox.resultados = resultados

    def on_double_click(event):
        if listbox.curselection():
            idx = listbox.curselection()[0]
            mostrar_cliente(listbox.resultados[idx])

    listbox.bind("<Double-1>", on_double_click)
    entry.bind("<KeyRelease>", busqueda_aproximada)
    entry.bind("<Return>", busqueda_exacta)

    busqueda_aproximada()

# ===========================
# PRODUCTOS
# ===========================
def ui_mostrar_productos(output_box):
    rows = fetchall_query(
        "SELECT id_productos, nombre_producto, tipo, cantidad, precio_unitario, precio_mayorista FROM productos"
    )
    if not rows:
        mostrar_salida(output_box, "No hay productos registrados.")
        return
    s = "=== PRODUCTOS ===\n"
    for r in rows:
        s += f"ID:{r[0]} | {r[1]} | {r[2]} | Stock:{r[3]} | PU:{r[4]} | PM:{r[5]}\n"
    mostrar_salida(output_box, s)

def form_agregar_producto(parent, output_box):
    win = crear_toplevel(parent, "Agregar Producto", 480, 380)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    labels = ["Nombre", "Tipo", "Cantidad", "Precio unitario", "Precio mayorista"]
    entries = {}
    for i, l in enumerate(labels):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, sticky="ew", padx=8, pady=6)
        entries[l] = e

    def guardar():
        try:
            nombre = entries["Nombre"].get().strip().upper()
            tipo = entries["Tipo"].get().strip()
            cant = float(entries["Cantidad"].get())
            pu = float(entries["Precio unitario"].get())
            pm = float(entries["Precio mayorista"].get())
            execute_commit(
                "INSERT INTO productos (nombre_producto,tipo,cantidad,precio_unitario,precio_mayorista) VALUES (%s,%s,%s,%s,%s)",
                (nombre, tipo, cant, pu, pm)
            )
            messagebox.showinfo("OK", "Producto agregado")
            win.destroy()
            ui_mostrar_productos(output_box)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Guardar", command=guardar).grid(row=len(labels), column=0, columnspan=2, pady=12)

def form_editar_producto(parent, output_box):
    win = crear_toplevel(parent, "Editar Producto (busca por nombre)", 640, 460)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="Nombre actual (exacto):").grid(row=0, column=0, sticky="w", padx=8, pady=6)
    nombre_busq = customtkinter.CTkEntry(frame, width=320)
    nombre_busq.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

    labels = ["Nuevo nombre", "Tipo", "Cantidad", "Precio unitario", "Precio mayorista"]
    fields = {}
    for i,l in enumerate(labels, start=1):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, padx=8, pady=6, sticky="ew")
        fields[l] = e

    def cargar():
        try:
            nombre = nombre_busq.get().strip().upper()
            row = fetchall_query("SELECT id_productos,nombre_producto,tipo,cantidad,precio_unitario,precio_mayorista FROM productos WHERE nombre_producto = %s",(nombre,))
            if not row:
                messagebox.showinfo("Info","No encontrado")
                return
            r = row[0]
            fields["Nuevo nombre"].delete(0,tk.END); fields["Nuevo nombre"].insert(0,r[1])
            fields["Tipo"].delete(0,tk.END); fields["Tipo"].insert(0,r[2])
            fields["Cantidad"].delete(0,tk.END); fields["Cantidad"].insert(0,str(r[3]))
            fields["Precio unitario"].delete(0,tk.END); fields["Precio unitario"].insert(0,str(r[4]))
            fields["Precio mayorista"].delete(0,tk.END); fields["Precio mayorista"].insert(0,str(r[5]))
        except Exception as e:
            messagebox.showerror("Error",str(e))

    def guardar():
        try:
            nombre_actual = nombre_busq.get().strip().upper()
            nue = fields["Nuevo nombre"].get().strip().upper()
            tipo = fields["Tipo"].get().strip()
            cant = float(fields["Cantidad"].get())
            pu = float(fields["Precio unitario"].get())
            pm = float(fields["Precio mayorista"].get())
            execute_commit("""
                UPDATE productos SET nombre_producto=%s, tipo=%s, cantidad=%s, precio_unitario=%s, precio_mayorista=%s
                WHERE nombre_producto=%s
            """, (nue, tipo, cant, pu, pm, nombre_actual))
            messagebox.showinfo("OK","Producto actualizado")
            win.destroy()
            ui_mostrar_productos(output_box)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Cargar", command=cargar).grid(row=6, column=0, pady=12)
    customtkinter.CTkButton(frame, text="Guardar cambios", command=guardar).grid(row=6, column=1, pady=12)

def form_eliminar_producto(parent, output_box):
    win = crear_toplevel(parent, "Eliminar Producto", 460, 140)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="Nombre producto (exacto):").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def eliminar():
        nombre = e.get().strip().upper()
        if not nombre:
            return
        if messagebox.askyesno("Confirmar","Eliminar producto?"):
            try:
                execute_commit("DELETE FROM productos WHERE nombre_producto=%s",(nombre,))
                messagebox.showinfo("OK","Eliminado")
                win.destroy()
                ui_mostrar_productos(output_box)
            except Exception as ex:
                messagebox.showerror("Error",str(ex))

    customtkinter.CTkButton(frame, text="Eliminar", command=eliminar).grid(row=1, column=0, columnspan=2, pady=8)

def form_buscar_producto(parent, output_box):
    win = crear_toplevel(parent, "Buscar Producto", 460, 150)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(0, weight=1)

    customtkinter.CTkLabel(frame, text="Ingrese ID o Nombre del producto:").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=1, column=0, padx=8, pady=6, sticky="ew")

    def buscar():
        valor = e.get().strip()
        if not valor:
            return
        try:
            if valor.isdigit():
                rows = fetchall_query(
                    "SELECT id_productos, nombre_producto, cantidad FROM productos WHERE id_productos=%s",
                    (valor,)
                )
            else:
                rows = fetchall_query(
                    "SELECT id_productos, nombre_producto, cantidad FROM productos WHERE UPPER(nombre_producto)=%s",
                    (valor.upper(),)
                )
            if not rows:
                messagebox.showinfo("Resultado", "❌ Producto no encontrado")
            elif len(rows) > 1:
                s = "⚠️ Existen múltiples productos:\n"
                for r in rows:
                    s += f"ID:{r[0]} | {r[1]} | Stock:{r[2]}\n"
                mostrar_salida(output_box, s)
            else:
                r = rows[0]
                mostrar_salida(output_box, f"✅ Producto encontrado → ID:{r[0]} | {r[1]} | Stock:{r[2]}")
            win.destroy()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    customtkinter.CTkButton(frame, text="Buscar", command=buscar).grid(row=2, column=0, pady=8)

def buscar_producto_en_tiempo_real(parent, output_box):
    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Producto")
    ventana.geometry("750x400")

    tk.Label(ventana, text="Escriba nombre o ID:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    frame = tk.Frame(ventana)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=100, height=15)
    listbox.pack(fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    def mostrar_producto(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Nombre: {row[1]}\n"
            f"Precio Unitario: {row[2]}\n"
            f"Precio Mayorista: {row[3]}"
        )
        mostrar_salida(output_box, texto)

    def busqueda_aproximada(event=None):
        texto = entry.get().strip()
        resultados = buscar_productos_por_nombre_parcial(texto) if texto else obtener_todos_los_productos()
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | ${row[2]}")
        listbox.resultados = resultados

    def busqueda_exacta(event=None):
        texto = entry.get().strip()
        if not texto: return
        if texto.isdigit():
            query = "SELECT * FROM productos WHERE id_productos LIKE %s"
            resultados = fetchall_query(query, (texto,))
        else:
            query = "SELECT * FROM productos WHERE nombre_producto LIKE %s"
            resultados = fetchall_query(query, (texto,))
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | ${row[2]}")
        listbox.resultados = resultados

    def on_double_click(event):
        if listbox.curselection():
            idx = listbox.curselection()[0]
            mostrar_producto(listbox.resultados[idx])

    listbox.bind("<Double-1>", on_double_click)
    entry.bind("<KeyRelease>", busqueda_aproximada)
    entry.bind("<Return>", busqueda_exacta)

    busqueda_aproximada()

# ===========================
# PROVEEDORES
# ===========================
def ui_mostrar_proveedores(output_box):
    rows = fetchall_query("SELECT idproveedores, nombre, cuit, tipo, telefono, categoria FROM proveedores")
    if not rows:
        mostrar_salida(output_box, "No hay proveedores registrados.")
        return
    s = "=== PROVEEDORES ===\n"
    for r in rows:
        s += f"ID:{r[0]} | {r[1]} | CUIT: {r[2]} | {r[3]} | {r[4]} | {r[5]}\n"
    mostrar_salida(output_box, s)

def form_agregar_proveedor(parent, output_box):
    win = crear_toplevel(parent, "Agregar Proveedor", 520, 380)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    labels = ["Nombre","CUIT","Tipo","Telefono","Categoria"]
    entries = {}
    for i,l in enumerate(labels):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, padx=8, pady=6, sticky="ew")
        entries[l] = e

    def guardar():
        try:
            execute_commit("INSERT INTO proveedores (nombre,cuit,tipo,telefono,categoria) VALUES (%s,%s,%s,%s,%s)",
                           (entries["Nombre"].get(), entries["CUIT"].get(), entries["Tipo"].get(), entries["Telefono"].get(), entries["Categoria"].get()))
            messagebox.showinfo("OK","Proveedor agregado")
            win.destroy()
            ui_mostrar_proveedores(output_box)
        except Exception as e:
            messagebox.showerror("Error",str(e))

    customtkinter.CTkButton(frame, text="Guardar", command=guardar).grid(row=len(labels), column=0, columnspan=2, pady=12)

def form_eliminar_proveedor(parent, output_box):
    win = crear_toplevel(parent, "Eliminar Proveedor", 420, 140)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="ID proveedor:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def eliminar():
        if messagebox.askyesno("Confirmar","Eliminar proveedor?"):
            try:
                execute_commit("DELETE FROM proveedores WHERE idproveedores=%s",(e.get(),))
                messagebox.showinfo("OK","Eliminado")
                win.destroy()
                ui_mostrar_proveedores(output_box)
            except Exception as ex:
                messagebox.showerror("Error",str(ex))

    customtkinter.CTkButton(frame, text="Eliminar", command=eliminar).grid(row=1, column=0, columnspan=2, pady=8)

def form_buscar_proveedor(parent, output_box):
    win = crear_toplevel(parent, "Buscar Proveedor", 460, 150)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(0, weight=1)

    customtkinter.CTkLabel(frame, text="Ingrese ID, Nombre o CUIT:").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=1, column=0, padx=8, pady=6, sticky="ew")

    def buscar():
        valor = e.get().strip()
        if not valor:
            return
        try:
            if valor.isdigit():
                rows = fetchall_query(
                    "SELECT idproveedores, nombre, cuit FROM proveedores WHERE idproveedores=%s OR cuit=%s",
                    (valor, valor)
                )
            else:
                rows = fetchall_query(
                    "SELECT idproveedores, nombre, cuit FROM proveedores WHERE UPPER(nombre)=%s",
                    (valor.upper(),)
                )
            if not rows:
                messagebox.showinfo("Resultado", "❌ Proveedor no encontrado")
            elif len(rows) > 1:
                s = "⚠️ Existen múltiples proveedores:\n"
                for r in rows:
                    s += f"ID:{r[0]} | {r[1]} | CUIT:{r[2]}\n"
                mostrar_salida(output_box, s)
            else:
                r = rows[0]
                mostrar_salida(output_box, f"✅ Proveedor encontrado → ID:{r[0]} | {r[1]} | CUIT:{r[2]}")
            win.destroy()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    customtkinter.CTkButton(frame, text="Buscar", command=buscar).grid(row=2, column=0, pady=8)


    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Proveedor")
    ventana.geometry("600x150")

    tk.Label(ventana, text="Escriba nombre, CUIT o ID:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    def mostrar_proveedor(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Nombre: {row[1]}\n"
            f"CUIT: {row[2]}\n"
            f"Tipo: {row[3]}\n"
            f"Teléfono: {row[4]}\n"
            f"Categoría: {row[5]}"
        )
        output_box.configure(state="normal")
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, texto)
        output_box.configure(state="disabled")

    def busqueda_aproximada(event):
        texto = entry.get().strip()
        resultados = busqueda_todos_los_proveedores_dic(texto) if texto else buscar_todos_los_proveedores()
        mostrar_resultados_en_ventana(ventana, "Resultados", resultados,
                                      ["ID", "Nombre", "CUIT", "Tipo", "Teléfono", "Categoría"],
                                      on_select=mostrar_proveedor)

    def busqueda_exacta(event):
        texto = entry.get().strip()
        if texto.isdigit():
            query = "SELECT * FROM proveedores WHERE idproveedores = %s OR cuit = %s"
            resultados = fetchall_query(query, (texto, texto))
        else:
            query = "SELECT * FROM proveedores WHERE nombre = %s"
            resultados = fetchall_query(query, (texto,))
        if resultados:
            mostrar_resultados_en_ventana(ventana, "Resultados exactos", resultados,
                                          ["ID", "Nombre", "CUIT", "Tipo", "Teléfono", "Categoría"],
                                          on_select=mostrar_proveedor)

    entry.bind("<KeyRelease>", busqueda_aproximada)
    entry.bind("<Return>", busqueda_exacta)

def buscar_proveedor_en_tiempo_real(parent, output_box):
    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Proveedor")
    ventana.geometry("750x400")

    tk.Label(ventana, text="Escriba nombre, CUIT o ID:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    frame = tk.Frame(ventana)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=100, height=15)
    listbox.pack(fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    def mostrar_proveedor(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Nombre: {row[1]}\n"
            f"CUIT: {row[2]}\n"
            f"Tipo: {row[3]}\n"
            f"Teléfono: {row[4]}\n"
            f"Categoría: {row[5]}"
        )
        mostrar_salida(output_box, texto)

    def busqueda_aproximada(event=None):
        texto = entry.get().strip()
        resultados = busqueda_todos_los_proveedores_dic(texto) if texto else buscar_todos_los_proveedores()
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | CUIT:{row[2]}")
        listbox.resultados = resultados

    def busqueda_exacta(event=None):
        texto = entry.get().strip()
        if not texto: return
        if texto.isdigit():
            query = """SELECT * FROM proveedores 
            WHERE idproveedores LIKE %s 
            OR cuit LIKE %s"""
            resultados = fetchall_query(query, (texto, texto))
        else:
            query = "SELECT * FROM proveedores WHERE nombre LIKE %s"
            resultados = fetchall_query(query, (texto,))
        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | CUIT:{row[2]}")
        listbox.resultados = resultados

    def on_double_click(event):
        if listbox.curselection():
            idx = listbox.curselection()[0]
            mostrar_proveedor(listbox.resultados[idx])

    listbox.bind("<Double-1>", on_double_click)
    entry.bind("<KeyRelease>", busqueda_aproximada)
    entry.bind("<Return>", busqueda_exacta)

    busqueda_aproximada()

def form_compra_proveedor(parent, output_box):
    win = crear_toplevel(parent, "Registrar Compra a Proveedor", 620, 420)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=14, pady=12)
    frame.columnconfigure(1, weight=1)

    labels = ["ID Producto", "Cantidad", "Monto total", "Método de Pago (Efectivo/Transferencia)", "ID Proveedor"]
    entries = {}
    for i, l in enumerate(labels):
        customtkinter.CTkLabel(frame, text=l).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        e = customtkinter.CTkEntry(frame, width=320)
        e.grid(row=i, column=1, sticky="ew", padx=8, pady=6)
        entries[l] = e

    def guardar():
        try:
            id_producto = int(entries["ID Producto"].get().strip())
            cantidad = float(entries["Cantidad"].get().strip())
            monto = float(entries["Monto total"].get().strip())
            metodo = entries["Método de Pago (Efectivo/Transferencia)"].get().strip().capitalize()
            id_proveedor = int(entries["ID Proveedor"].get().strip())

            # Insertar compra
            id_compra = execute_commit(
                "INSERT INTO compras (id_producto, id_proveedor, cantidad, monto, metodo_de_pago, fecha) VALUES (%s,%s,%s,%s,%s,NOW())",
                (id_producto, id_proveedor, cantidad, monto, metodo)
            )

            # Actualizar stock en productos
            row = fetchall_query("SELECT cantidad FROM productos WHERE id_productos=%s", (id_producto,))
            if not row:
                raise Exception("❌ Producto no encontrado")
            stock_actual = row[0][0]
            execute_commit("UPDATE productos SET cantidad=%s WHERE id_productos=%s", (stock_actual + cantidad, id_producto))

            # Impactar en caja (como gasto)
            if metodo == "Efectivo":
                execute_commit("INSERT INTO caja (efectivo, transferencia, id_compra, fecha) VALUES (%s,%s,%s,NOW())", (-monto, 0, id_compra))
            elif metodo == "Transferencia":
                execute_commit("INSERT INTO caja (efectivo, transferencia, id_compra, fecha) VALUES (%s,%s,%s,NOW())", (0, -monto, id_compra))
            else:
                raise Exception("Método de pago inválido")

            messagebox.showinfo("OK", f"✅ Compra registrada con ID {id_compra}")
            win.destroy()
            ui_mostrar_productos(output_box)  # refrescar productos
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Registrar Compra", command=guardar).grid(row=len(labels), column=0, columnspan=2, pady=12)

# ===========================
# VENTAS (multi-producto)
# ===========================
def form_venta(parent, output_box, minorista=True):
    title = "Venta Minorista" if minorista else "Venta Mayorista"
    win = crear_toplevel(parent, title, 820, 560)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(0, weight=0)
    frame.columnconfigure(1, weight=1)
    frame.columnconfigure(2, weight=1)

    customtkinter.CTkLabel(frame, text="Producto (nombre exacto):").grid(row=0, column=0, sticky="w", padx=8, pady=6)
    e_prod = customtkinter.CTkEntry(frame, width=300); e_prod.grid(row=0, column=1, sticky="ew", padx=8, pady=6)
    customtkinter.CTkLabel(frame, text="Cantidad:").grid(row=1, column=0, sticky="w", padx=8, pady=6)
    e_cant = customtkinter.CTkEntry(frame, width=120); e_cant.grid(row=1, column=1, sticky="w", padx=8, pady=6)

    lista_box = customtkinter.CTkTextbox(frame, width=760, height=220)
    lista_box.grid(row=2, column=0, columnspan=3, padx=8, pady=8, sticky="nsew")
    lista_box.configure(state="disabled")
    frame.rowconfigure(2, weight=1)

    productos_seleccionados = []

    def agregar_producto():
        prod = e_prod.get().strip().upper()
        try:
            cant = float(e_cant.get())
        except:
            messagebox.showerror("❌ Error", "Cantidad inválida")
            return
        if not prod or cant <= 0:
            return

        if minorista:
            row = fetchall_query("SELECT cantidad, precio_unitario FROM productos WHERE nombre_producto=%s", (prod,))
        else:
            row = fetchall_query("SELECT cantidad, precio_mayorista FROM productos WHERE nombre_producto=%s", (prod,))

        if not row:
            messagebox.showerror("Error", f"Producto '{prod}' no encontrado")
            return
        stock, precio = row[0]
        if cant > stock:
            messagebox.showerror("Error", f"Stock insuficiente para {prod} (stock {stock})")
            return

        productos_seleccionados.append((prod, cant, precio))
        lista_box.configure(state="normal")
        lista_box.insert(tk.END, f"{prod} | Cant:{cant} | PU:{precio}\n")
        lista_box.configure(state="disabled")
        e_prod.delete(0, tk.END)
        e_cant.delete(0, tk.END)

    customtkinter.CTkButton(frame, text="➕ Agregar producto", command=agregar_producto).grid(row=1, column=2, padx=6, pady=6)

    customtkinter.CTkLabel(frame, text="Descuento %:").grid(row=3, column=0, sticky="w", padx=8, pady=6)
    e_desc = customtkinter.CTkEntry(frame, width=120); e_desc.grid(row=3, column=1, sticky="w", padx=8, pady=6)
    customtkinter.CTkLabel(frame, text="Cliente (DNI o nombre):").grid(row=4, column=0, sticky="w", padx=8, pady=6)
    e_cliente = customtkinter.CTkEntry(frame, width=220); e_cliente.grid(row=4, column=1, sticky="w", padx=8, pady=6)

    #  calcular totales (INCLUYE IVA) 
    def calcular_total():
        try:
            desc = float(e_desc.get() or 0)
        except:
            desc = 0.0
        subtotal = sum(cant * precio for _, cant, precio in productos_seleccionados)
        subtotal_desc = round(subtotal * (1 - desc/100), 2)     
        iva = round(subtotal_desc * 0.21, 2)                    #IVA
        total = round(subtotal_desc + iva, 2)                   # total final (incluye IVA)
        return subtotal, subtotal_desc, iva, total, desc

    # Registrar venta en EFECTIVO 
    def registrar_efectivo():
        if not productos_seleccionados:
            messagebox.showerror("Error", "No se agregaron productos")
            return
        subtotal, subtotal_desc, iva, total, desc = calcular_total()


        from tkinter import simpledialog
        monto = simpledialog.askfloat("Efectivo - Ingresar monto", "Monto a recibir:", initialvalue=total, minvalue=0, parent=win)
        if monto is None:
            return

        cliente = e_cliente.get().strip().capitalize()
        try:
            if len(productos_seleccionados) == 1:
                prod, cant, precio = productos_seleccionados[0]
                producto_registro = prod
                cantidad_registro = cant
            else:
                producto_registro = "VARIOS"
                cantidad_registro = 0

            # Guardamos el monto REAL 
            idventa = execute_commit(
                "INSERT INTO ventas (producto,cantidad,monto,metodo_de_pago,cliente,descuento,fecha) VALUES (%s,%s,%s,%s,%s,%s,NOW())",
                (producto_registro, cantidad_registro, monto, "Efectivo", cliente, desc)
            )

            detalle = ""
            for prod, cant, precio in productos_seleccionados:
                row = fetchall_query("SELECT cantidad FROM productos WHERE nombre_producto=%s", (prod,))
                stock = row[0][0]
                execute_commit("UPDATE productos SET cantidad=%s WHERE nombre_producto=%s", (stock - cant, prod))
                detalle += f"{prod} x{cant} | "

            detalle += f"Total: {monto:.2f}"
            # registrar en caja como efectivo
            from datetime import datetime as _dt
            fecha_now = _dt.now()
            execute_commit("INSERT INTO caja (efectivo, transferencia, idventa, fecha) VALUES (%s,%s,%s,%s)", (monto, 0, idventa, fecha_now))

            # recibo
            execute_commit("INSERT INTO recibos (id_recibos, producto, detalle, fecha, Tipo, Descuento, metodo_de_pago) VALUES (%s,%s,%s,NOW(),%s,%s,%s)",
                           (idventa, producto_registro, detalle, "Recibo de Venta", desc, "Efectivo"))

            messagebox.showinfo("OK", f"Venta registrada en EFECTIVO.\nTotal cobrado: {monto:.2f}")
            win.destroy()
            ui_mostrar_ventas(output_box)

            # generamos ticket (PDF) — ticket simple
            generar_recibo_pdf(idventa)

        except Exception as e:
            messagebox.showerror("Error al registrar efectivo", str(e))

    #Generar QR para TRANSFERENCIA (NO registra la venta automáticamente)
    def generar_transferencia():
        if not productos_seleccionados:
            messagebox.showerror("Error", "No se agregaron productos")
            return

        subtotal, subtotal_desc, iva, total, desc = calcular_total()

        from tkinter import simpledialog
        monto = simpledialog.askfloat("Transferencia - Monto para generar QR", "Monto a pagar :", initialvalue=total, minvalue=0, parent=win)
        if monto is None:
            return

        # Generar QR 
        try:
            link = generar_qr_pago(monto, win)
            if not link:
                messagebox.showerror("QR Error", "No se pudo generar el QR.")
                return
        except Exception as e:
            messagebox.showerror("QR Error", str(e))
            return

        # Si el QR se generó, preguntamos si desean registrar la venta ahora
        if messagebox.askyesno("Registrar venta?", "Se generó el QR. ¿Desea registrar la venta ahora en modo Transferencia? (Sólo si ya cobraste)"):
            try:
                cliente = e_cliente.get().strip().capitalize()
                if len(productos_seleccionados) == 1:
                    prod, cant, precio = productos_seleccionados[0]
                    producto_registro = prod
                    cantidad_registro = cant
                else:
                    producto_registro = "VARIOS"
                    cantidad_registro = 0

                # GUARDA el monto
                idventa = execute_commit(
                    "INSERT INTO ventas (producto,cantidad,monto,metodo_de_pago,cliente,descuento,fecha) VALUES (%s,%s,%s,%s,%s,%s,NOW())",
                    (producto_registro, cantidad_registro, monto, "Transferencia", cliente, desc)
                )

                detalle = ""
                for prod, cant, precio in productos_seleccionados:
                    row = fetchall_query("SELECT cantidad FROM productos WHERE nombre_producto=%s", (prod,))
                    stock = row[0][0]
                    execute_commit("UPDATE productos SET cantidad=%s WHERE nombre_producto=%s", (stock - cant, prod))
                    detalle += f"{prod} x{cant} | "
                detalle += f"Total: {monto:.2f}"
                from datetime import datetime as _dt
                fecha_now = _dt.now()
                execute_commit("INSERT INTO caja (efectivo, transferencia, idventa, fecha) VALUES (%s,%s,%s,%s)", (0, monto, idventa, fecha_now))
                execute_commit("INSERT INTO recibos (id_recibos, producto, detalle, fecha, Tipo, Descuento, metodo_de_pago) VALUES (%s,%s,%s,NOW(),%s,%s,%s)",
                               (idventa, producto_registro, detalle, "Factura/Recibo", desc, "Transferencia"))
                messagebox.showinfo("OK", f"Venta registrada en TRANSFERENCIA.\nTotal: {monto:.2f}")
                win.destroy()
                ui_mostrar_ventas(output_box)

                # Genera FACTURA B en PDF 
                generar_factura_b_pdf(idventa)

            except Exception as e:
                messagebox.showerror("Error al registrar transferencia", str(e))
        else:
            messagebox.showinfo("Info", "QR mostrado. Si cobras luego, podés registrar la venta manualmente desde la app.")

   
    boton_frame = customtkinter.CTkFrame(frame)
    boton_frame.grid(row=6, column=0, columnspan=3, pady=12)

    customtkinter.CTkButton(boton_frame, text="💾 Registrar Venta (Efectivo)", fg_color="#2ECC71", command=registrar_efectivo).pack(side="left", padx=8)
    customtkinter.CTkButton(boton_frame, text="📲 Generar QR (Transferencia)", fg_color="#3498DB", command=generar_transferencia).pack(side="left", padx=8)

    # Botón compatibilidad 
    def procesar_venta_antiguo():
        if not productos_seleccionados:
            messagebox.showerror("Error", "No se agregaron productos")
            return
        try:
            subtotal, subtotal_desc, iva, total, desc = calcular_total()
            cliente = e_cliente.get().strip().capitalize()

            if len(productos_seleccionados) == 1:
                prod, cant, precio = productos_seleccionados[0]
                producto_registro = prod
                cantidad_registro = cant
            else:
                producto_registro = "VARIOS"
                cantidad_registro = 0

            idventa = execute_commit(
                "INSERT INTO ventas (producto,cantidad,monto,metodo_de_pago,cliente,descuento,fecha) VALUES (%s,%s,%s,%s,%s,%s,NOW())",
                (producto_registro, cantidad_registro, total, "Efectivo", cliente, desc)
            )

            detalle = ""
            for prod, cant, precio in productos_seleccionados:
                row = fetchall_query("SELECT cantidad FROM productos WHERE nombre_producto=%s", (prod,))
                stock = row[0][0]
                execute_commit("UPDATE productos SET cantidad=%s WHERE nombre_producto=%s", (stock - cant, prod))
                detalle += f"{prod} x{cant} | "
            from datetime import datetime as _dt
            fecha_now = _dt.now()
            execute_commit("INSERT INTO caja (efectivo, transferencia, idventa, fecha) VALUES (%s,%s,%s,%s)", (total, 0, idventa, fecha_now))
            detalle += f"Total: {total:.2f}"
            execute_commit("INSERT INTO recibos (id_recibos, producto, detalle, fecha, Tipo, Descuento, metodo_de_pago) VALUES (%s,%s,%s,NOW(),%s,%s,%s)",
                           (idventa, producto_registro, detalle, "Recibo de Venta", desc, "Efectivo"))
            messagebox.showinfo("OK", f"Venta registrada correctamente.\nTotal: {total:.2f}")
            win.destroy()
            ui_mostrar_ventas(output_box)

            generar_recibo_pdf(idventa)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(boton_frame, text="Registrar (antiguo)", command=procesar_venta_antiguo).pack(side="left", padx=8)



def form_mostrar_recibo(parent, output_box):
    win = crear_toplevel(parent, "Mostrar Recibo", 540, 180)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="ID recibo:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    e = customtkinter.CTkEntry(frame)
    e.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def mostrar():
        rid = e.get().strip()
        row = fetchall_query(
            "SELECT id_recibos, producto, detalle, fecha, Tipo, COALESCE(Descuento,0.00), metodo_de_pago FROM recibos WHERE id_recibos=%s",
            (rid,)
        )
        if not row:
            messagebox.showinfo("Info", "Recibo no encontrado")
            return
        r = row[0]
        texto = (f"===== RECIBO =====\n"
                 f"ID:{r[0]}\nProducto:{r[1]}\nDetalle:{r[2]}\nFecha:{r[3]}\nTipo:{r[4]}\nDescuento:{r[5]}\nPago:{r[6]}")
        mostrar_salida(output_box, texto)
        win.destroy()

    customtkinter.CTkButton(frame, text="Mostrar", command=mostrar).grid(row=1, column=0, columnspan=2, pady=8)

def buscar_venta_en_tiempo_real(parent, output_box):
    ventana = tk.Toplevel(parent)
    ventana.title("Buscar Venta")
    ventana.geometry("750x400")

    tk.Label(ventana, text="Escriba producto, cliente, método o ID:").pack(pady=5)
    entry = tk.Entry(ventana, width=50)
    entry.pack(pady=5)

    # Frame con Listbox + Scrollbar
    frame = tk.Frame(ventana)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=100, height=15)
    listbox.pack(fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    # --- Función para mostrar un resultado seleccionado ---
    def mostrar_venta(row):
        texto = (
            f"ID: {row[0]}\n"
            f"Producto: {row[1]}\n"
            f"Monto: {row[2]}\n"
            f"Cantidad: {row[3]}\n"
            f"Método de pago: {row[4]}\n"
            f"Cliente: {row[5]}\n"
            f"Descuento: {row[6]}\n"
            f"Fecha: {row[7]}"
        )
        mostrar_salida(output_box, texto)

    # --- Función de búsqueda aproximada en tiempo real ---
    def busqueda_aproximada(event=None):
        texto = entry.get().strip()
        resultados = busqueda_todas_las_ventas_dic(texto) if texto else buscar_todos_las_ventas()

        listbox.delete(0, tk.END)  # limpiar resultados anteriores
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | {row[4]} | {row[5]} | {row[7]}")

        # Guardamos las filas en atributo del listbox para acceder después
        listbox.resultados = resultados

    # --- Función búsqueda exacta con Enter ---
    def busqueda_exacta(event=None):
        texto = entry.get().strip()
        if not texto:
            return
        if texto.isdigit():
            query = "SELECT * FROM ventas WHERE idventa LIKE %s"
            resultados = fetchall_query(query, (texto,))
        else:
            query = """SELECT * FROM ventas 
            WHERE producto LIKE %s 
            OR cliente LIKE %s 
            OR metodo_de_pago LIKE %s"""
            resultados = fetchall_query(query, (texto, texto, texto))

        listbox.delete(0, tk.END)
        for row in resultados:
            listbox.insert(tk.END, f"{row[0]} | {row[1]} | {row[4]} | {row[5]} | {row[7]}")
        listbox.resultados = resultados

    # --- Doble click en la lista para mostrar detalle en output_box ---
    def on_double_click(event):
        seleccion = listbox.curselection()
        if seleccion:
            idx = seleccion[0]
            row = listbox.resultados[idx]
            mostrar_venta(row)

    listbox.bind("<Double-1>", on_double_click)
    entry.bind("<KeyRelease>", busqueda_aproximada)  
    entry.bind("<Return>", busqueda_exacta)           

    # Cargar todos al inicio
    busqueda_aproximada()


# ===========================
# MOSTRAR VENTAS / RECIBOS / CAJA / BACKUP
# ===========================
def ui_mostrar_ventas(output_box):
    rows = fetchall_query("SELECT idventa, producto, monto, cantidad, metodo_de_pago, cliente, COALESCE(descuento,0.00), fecha FROM ventas")
    if not rows:
        mostrar_salida(output_box, "No hay ventas.")
        return
    s = "=== VENTAS ===\n"
    for r in rows:
        monto = r[2] or 0
        s += f"ID:{r[0]} | {r[1]} | Monto: {monto:.2f} | Cant: {r[3]} | Pago: {r[4]} | Cliente: {r[5]} | Desc: {r[6]} | Fecha: {r[7]}\n"
    mostrar_salida(output_box, s)

def ui_mostrar_recibos(output_box):
    rows = fetchall_query("SELECT id_recibos, producto, detalle, fecha, Tipo, COALESCE(Descuento,0.00), metodo_de_pago FROM recibos")
    if not rows:
        mostrar_salida(output_box, "No hay recibos.")
        return
    s = "=== RECIBOS ===\n"
    for r in rows:
        s += f"ID:{r[0]} | {r[1]} | {r[2]} | Fecha: {r[3]} | {r[4]} | Desc: {r[5]} | Pago: {r[6]}\n"
    mostrar_salida(output_box, s)

def ui_mostrar_caja(output_box):
    try:
        hoy = date.today()
        row = fetchall_query("SELECT SUM(efectivo), SUM(transferencia) FROM caja WHERE DATE(fecha)=%s", (hoy,))
        efectivo = row[0][0] or 0
        transferencia = row[0][1] or 0
        s = f"=== CAJA DEL DÍA {hoy} ===\n   Efectivo: ${efectivo:.2f}\n   Transferencia: ${transferencia:.2f}\n   Total: ${efectivo+transferencia:.2f}\n"
        mostrar_salida(output_box, s)
    except Exception as e:
        messagebox.showerror("Error", str(e))

def cerrar_caja(parent, output_box):
    win = crear_toplevel(parent, "Cerrar Caja", 480, 200)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)

    try:
        hoy = date.today()
        row = fetchall_query("SELECT SUM(efectivo), SUM(transferencia) FROM caja WHERE DATE(fecha)=%s",(hoy,))
        efectivo = row[0][0] or 0
        transferencia = row[0][1] or 0
        total = efectivo + transferencia
        customtkinter.CTkLabel(frame, text=f"Caja del día {hoy}").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        customtkinter.CTkLabel(frame, text=f"Efectivo: ${efectivo:.2f}").grid(row=1, column=0, padx=8, pady=4, sticky="w")
        customtkinter.CTkLabel(frame, text=f"Transferencia: ${transferencia:.2f}").grid(row=2, column=0, padx=8, pady=4, sticky="w")
        customtkinter.CTkLabel(frame, text=f"Total: ${total:.2f}").grid(row=3, column=0, padx=8, pady=8, sticky="w")
    except Exception as e:
        messagebox.showerror("Error", str(e))
        win.destroy()
        return

    def confirmar():
        try:
            execute_commit("INSERT INTO cierres_caja (fecha, total_efectivo, total_transferencia, total_general) VALUES (%s, %s, %s, %s)",
                           (hoy, efectivo, transferencia, total))
            execute_commit("DELETE FROM caja WHERE DATE(fecha)=%s", (hoy,))
            messagebox.showinfo("Cierre de Caja", f"Caja del {hoy} cerrada.\nTotal: ${total:.2f}")
            mostrar_salida(output_box, f"Caja cerrada para {hoy}. Total: ${total:.2f}")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Confirmar Cierre", command=confirmar).grid(row=4, column=0, pady=12)

# ===========================
# BACKUP
# ===========================
def ui_crear_backup(parent):
    win = crear_toplevel(parent, "Backup", 520, 220)
    frame = customtkinter.CTkFrame(win)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="Carpeta origen (ruta):").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    o = customtkinter.CTkEntry(frame, width=360); o.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
    customtkinter.CTkLabel(frame, text="Carpeta destino (ruta):").grid(row=1, column=0, padx=8, pady=8, sticky="w")
    d = customtkinter.CTkEntry(frame, width=360); d.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

    def hacer():
        try:
            ruta = crear_backup_json(o.get(), d.get())
            if ruta:
                messagebox.showinfo("OK", f"Backup creado: {ruta}")
            else:
                messagebox.showerror("Error","No se pudo crear backup")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    customtkinter.CTkButton(frame, text="Crear backup", command=hacer).grid(row=2, column=0, columnspan=2, pady=10)

#Búsqueda (si se necesitan en otros lugares)
def buscar_cliente_ui(parent, output_box): form_buscar_cliente(parent, output_box)
def buscar_producto_ui(parent, output_box): form_buscar_producto(parent, output_box)
def buscar_proveedor_ui(parent, output_box): form_buscar_proveedor(parent, output_box)

# ===========================
# SIDEBAR 
# ===========================
class SidebarMenu:
    def __init__(self, master, width=260):
        self.master = master
        self.container = customtkinter.CTkFrame(master, width=width, corner_radius=0)
        self.container.pack(side="left", fill="y")
        self.sections = {}
        self._widgets_order = []

    def add_section(self, title, items):
        # Botón principal
        header = customtkinter.CTkButton(self.container, text=title + " ▸", anchor="w", width=220)
        header.pack(pady=(8, 2), padx=12, fill="x")
        self._widgets_order.append(header)

        # Submenú (oculto al inicio)
        submenu = customtkinter.CTkFrame(self.container, fg_color="gray12")
        botones = []
        for texto, cmd in items:
            b = customtkinter.CTkButton(submenu, text="  " + texto, anchor="w", width=200, command=cmd)
            b.pack_forget()  # inicialmente oculto
            botones.append(b)

        self.sections[title] = {
            'header': header,
            'submenu': submenu,
            'visible': False,
            'botones': botones
        }

        def toggle():
            visible = self.sections[title]['visible']

            if visible:
                # Cerrar submenú
                self._cerrar_todos(botones)
                header.configure(text=title + " ▸")
                self.sections[title]['visible'] = False
            else:
                # Cerrar otros antes de abrir este
                for key, info in self.sections.items():
                    if info['visible']:
                        self._cerrar_todos(info['botones'])
                        info['header'].configure(text=key + " ▸")
                        info['visible'] = False

                # Insertar submenú justo debajo
                next_widget = self._next_widget_after(header)
                if next_widget:
                    submenu.pack(before=next_widget, padx=8, pady=(0, 8), fill="x")
                else:
                    submenu.pack(padx=8, pady=(0, 8), fill="x")

                # Mostrar con animación suave
                self._animar_mostrar(botones)
                header.configure(text=title + " ▾")
                self.sections[title]['visible'] = True

        header.configure(command=toggle)

    def _next_widget_after(self, widget):
        if widget in self._widgets_order:
            idx = self._widgets_order.index(widget)
            if idx + 1 < len(self._widgets_order):
                return self._widgets_order[idx + 1]
        return None

    def _animar_mostrar(self, botones, delay=50):
        """Muestra los botones uno por uno (animación limpia)."""
        for i, b in enumerate(botones):
            self.master.after(i * delay, lambda btn=b: btn.pack(pady=3, padx=10))

    def _cerrar_todos(self, botones):
        """Oculta todos los botones instantáneamente."""
        for b in botones:
            b.pack_forget()
        # también eliminar el frame si no quedan botones visibles
        parent = botones[0].master if botones else None
        if parent:
            parent.pack_forget()



# ===========================
# APP principal
# ===========================

def mostrar_resultados_en_ventana(parent, title, rows, columns, on_select=None, w=700, h=400):
    
    #on_select: función(row) -> qué hacer al hacer doble click en un resultado
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry(f"{w}x{h}")

    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=100, height=20)
    listbox.pack(fill="both", expand=True)
    scrollbar.config(command=listbox.yview)

    for row in rows:
        listbox.insert(tk.END, " | ".join(str(x) for x in row))

    def on_double_click(event):
        selection = listbox.curselection()
        if selection:
            idx = selection[0]
            if on_select:
                on_select(rows[idx])
            win.destroy()

    listbox.bind("<Double-1>", on_double_click)
    return win


APP_WINDOW = None

def main_app():
    global APP_WINDOW
    app = customtkinter.CTk()
    APP_WINDOW = app
    app.title("📦 Bazar")

    # --- 💡 Funciones de ventana ---
    def toggle_fullscreen(event=None):
        current = app.attributes("-fullscreen")
        app.attributes("-fullscreen", not current)

    def minimize_app(event=None):
        app.iconify()

    sidebar = SidebarMenu(app, width=260)

    frame_main = customtkinter.CTkFrame(master=app, corner_radius=12)
    frame_main.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    customtkinter.CTkLabel(frame_main, text="Bazar - Menú Principal", font=("Arial", 26, "bold")).pack(pady=12)

    output_box = customtkinter.CTkTextbox(master=frame_main, width=1000, height=520)
    output_box.pack(fill="both", expand=True, padx=10, pady=6)
    mostrar_salida(output_box, "Bienvenido al sistema Bazar.\nSeleccione una opción del menú lateral.")

    footer = customtkinter.CTkFrame(frame_main)
    footer.pack(fill="x", pady=(8,0))
    customtkinter.CTkButton(footer, text="Limpiar salida", command=lambda: mostrar_salida(output_box, "")).pack(side="left", padx=6)
    customtkinter.CTkButton(footer, text="Actualizar Productos", command=lambda: ui_mostrar_productos(output_box)).pack(side="left", padx=6)
    customtkinter.CTkButton(footer, text="Actualizar Ventas", command=lambda: ui_mostrar_ventas(output_box)).pack(side="left", padx=6)
    topbar = customtkinter.CTkFrame(app, fg_color="gray15", height=40)
    topbar.pack(fill="x", side="top")

    btn_min = customtkinter.CTkButton(topbar, text="🗕", width=40, command=minimize_app)
    btn_min.pack(side="right", padx=4, pady=4)

    btn_full = customtkinter.CTkButton(topbar, text="⛶", width=40, command=toggle_fullscreen)
    btn_full.pack(side="right", padx=4, pady=4)

    # Construir secciones
    clientes_items = [
        ("Listar Clientes", lambda: ui_mostrar_clientes(output_box)),
        ("Agregar Cliente", lambda: form_agregar_cliente(app, output_box)),
        ("Eliminar Cliente", lambda: form_eliminar_cliente(app, output_box)),
        ("Editar Cliente", lambda: form_editar_cliente(app, output_box)),
        ("Buscar Cliente (Exacto)", lambda: form_buscar_cliente(app, output_box)),
        ("Buscar Cliente", lambda: buscar_cliente_en_tiempo_real(app, output_box))
    ]
    sidebar.add_section("Clientes", clientes_items)

    productos_items = [
        ("Listar Productos", lambda: ui_mostrar_productos(output_box)),
        ("Agregar Producto", lambda: form_agregar_producto(app, output_box)),
        ("Editar Producto", lambda: form_editar_producto(app, output_box)),
        ("Eliminar Producto", lambda: form_eliminar_producto(app, output_box)),
        ("Buscar Producto (Exacto)", lambda: form_buscar_producto(app, output_box)),
        ("Buscar Producto", lambda: buscar_producto_en_tiempo_real(app, output_box))
    ]
    sidebar.add_section("Productos", productos_items)

    proveedores_items = [
        ("Listar Proveedores", lambda: ui_mostrar_proveedores(output_box)),
        ("Agregar Proveedor", lambda: form_agregar_proveedor(app, output_box)),
        ("Eliminar Proveedor", lambda: form_eliminar_proveedor(app, output_box)),
        ("Registrar Compra", lambda: form_compra_proveedor(app, output_box)),
        ("Buscar Proveedor", lambda: buscar_proveedor_en_tiempo_real(app, output_box))

    ]
    sidebar.add_section("Proveedores", proveedores_items)

    ventas_items = [
        ("Mostrar Ventas", lambda: ui_mostrar_ventas(output_box)),
        ("Venta Minorista", lambda: form_venta(app, output_box, True)),
        ("Venta Mayorista", lambda: form_venta(app, output_box, False)),
        ("Buscar Venta", lambda: buscar_venta_en_tiempo_real(app, output_box))
    ]
    sidebar.add_section("Ventas", ventas_items)

    recibos_items = [
        ("Mostrar Recibos", lambda: ui_mostrar_recibos(output_box)),
        ("Mostrar Recibo por ID", lambda: form_mostrar_recibo(app, output_box))
    ]
    sidebar.add_section("Recibos", recibos_items)

    caja_items = [
        ("Mostrar Caja", lambda: ui_mostrar_caja(output_box)),
        ("Cerrar Caja", lambda: cerrar_caja(app, output_box))
    ]
    sidebar.add_section("Caja / Cierres", caja_items)

    backup_items = [
        ("Crear Backup", lambda: ui_crear_backup(app)),
        ("Ver Historial de Login", lambda:ver_historial_logins(conexion))
    ]
    sidebar.add_section("Backup y Login", backup_items)

    def salir():
        if messagebox.askyesno("Salir", "¿Desea salir de la aplicación?"):
            app.destroy()


    customtkinter.CTkButton(sidebar.container, text="Salir", fg_color="red", command=salir).pack(side="bottom", pady=20, padx=8, fill="x")

    def on_escape(event):
        try:
            app.attributes("-fullscreen", False)
        except:
            app.state("normal")

    app.bind("<Escape>", on_escape)
    app.mainloop()

def registrar_login(usuario, conexion):
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO login_historial (usuario, fecha) VALUES (%s, NOW())",
            (usuario,)
        )
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("⚠️ Error al registrar login:", e)

def ver_historial_logins(conexion):
    top = customtkinter.CTkToplevel()
    top.title("📜 Historial de Logins 📜")
    top.geometry("500x400")

    frame = customtkinter.CTkFrame(top)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Cabecera
    header = customtkinter.CTkLabel(frame, text="Historial de inicios de sesión", font=("Arial", 16, "bold"))
    header.pack(pady=8)

    # Caja de texto para mostrar registros
    textbox = customtkinter.CTkTextbox(frame, width=460, height=300, corner_radius=10)
    textbox.pack(fill="both", expand=True, padx=5, pady=5)

    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT usuario, fecha FROM login_historial ORDER BY fecha DESC")
        registros = cursor.fetchall()
        

        for usuario, fecha in registros:
            textbox.insert("end", f"👤 {usuario} | 📅 {fecha}\n")  
    except Exception as e:
        textbox.insert("end", f"⚠️ Error al cargar historial: {e}")

    textbox.configure(state="disabled")

def login_screen():
    login = customtkinter.CTk()
    login.title("🔑 Login - Bazar")
    login.geometry("420x260")
    login.resizable(False, False)

    frame = customtkinter.CTkFrame(login)
    frame.pack(fill="both", expand=True, padx=12, pady=12)
    frame.columnconfigure(1, weight=1)

    customtkinter.CTkLabel(frame, text="Usuario:").grid(row=0, column=0, sticky="w", padx=8, pady=8)
    e_user = customtkinter.CTkEntry(frame, width=220)
    e_user.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
    customtkinter.CTkLabel(frame, text="Contraseña:").grid(row=1, column=0, sticky="w", padx=8, pady=8)
    e_pass = customtkinter.CTkEntry(frame, show="*", width=220)
    e_pass.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

    def intentar():
        u = e_user.get().strip()
        p = e_pass.get().strip()
        if (u == "JUAN" and p == "123") or (u == "DAVID" and p == "123") or (u == "LAUTARO" and p == "123"): 
            registrar_login(u, conexion)   # 👈 usamos la global
            login.destroy()
            main_app()  # 👈 sin pasar conexión
        else:
            messagebox.showerror("Login", "Usuario o contraseña incorrectos")

    customtkinter.CTkButton(frame, text="Iniciar Sesión", command=intentar).grid(row=2, column=0, columnspan=2, pady=15)

    login.mainloop()



if __name__ == "__main__":
    login_screen()
