#import de clases
from Clases_imp import *
#Conexion al backup
from Backup_ import *
#Conexion a la base de datos
import mysql.connector
from mysql.connector import Error

try:
    conexion = mysql.connector.connect(
        host="localhost",      
        user="root",
        password="davidmartelotto",
        database="bazar",
        port=3306
    )
    if conexion.is_connected():
        print("✅ Conexión exitosa a la base de datos")
except Error as err:
    print(f"❌ Error al conectar a la base de datos: {err}")
    conexion = None   

def execute_commit(query, params=()):
    """Ejecuta una consulta SQL con COMMIT y ROLLBACK en caso de error."""
    if conexion is None:
        raise Exception("Conexión a la base de datos no disponible.")
    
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

def fetchall_query(query, params=()):
    """Ejecuta una consulta SQL y devuelve todos los resultados."""
    if conexion is None:
        return []
    
    cur = conexion.cursor()
    try:
        cur.execute(query, params)
        rows = cur.fetchall()
        return rows
    finally:
        cur.close()

 

#======================
#FUNCIONES DE PRODUCTOS
#======================

def agregar_producto():
    nombre_producto=input("Ingrese el nombre del producto: ")    #agrega cada elemento del producto
    tipo=input("Ingrese el tipo de producto: ")
    cantidad=float(input("Ingrese la cantidad de stock: ")) 
    precio_unitario=float(input("Ingrese el precio unitario del producto: "))
    precio_mayorista=float(input("Ingrese el precio mayorista del producto: ")) 
   
    #Creamos el objeto para conectarlo a la base de datos
    producto=Producto(nombre_producto,tipo,cantidad,precio_unitario,precio_mayorista)
    cursor=conexion.cursor() #Siempre para hacer una nueva funcion, generamos una conexion
    query="""
            INSERT INTO productos (nombre_producto, tipo, cantidad, precio_unitario, precio_mayorista)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (
        producto.nombre_producto,
        producto.tipo,
        producto.cantidad,
        producto.precio_unitario,
        producto.precio_mayorista
    )
    #Cerramos la conexion
    cursor.execute(query, values)
    conexion.commit() #Llamamos al método commit() del objeto de conexión para guardar los cambios.
    print("Producto agregado correctamente con ID:" ,cursor.lastrowid )
    cursor.close() #Cerramos la conexion

def eliminar_producto():
    cursor=conexion.cursor()
    nombre_producto=input("Eliminar producto por nombre: ")
    #Usamos un manejo de error primero verificando la existencia del producto buscado si esta se elimina y sino devuelve que no existe.
    try:
        consulta_verificacion="SELECT * FROM productos WHERE nombre_producto=%s"
        cursor.execute(consulta_verificacion,(nombre_producto,))
        resultado=cursor.fetchone()     #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.

        if resultado:
            #Ejecutamos la consulta
                consulta_sql="DELETE FROM productos WHERE nombre_producto=%s"
                cursor.execute(consulta_sql,(nombre_producto,))
                conexion.commit()     # Llamamos al método commit() del objeto de conexión para guardar los cambios.
                print(f'{nombre_producto} eliminado exitosamente.')
        else:
            print(f"El producto {nombre_producto}, no existe en la base de datos.")
    except mysql.connector.Error as err:
        print("Error de MySQL",err)
    except Exception as e:
        print("Error inesperado",e)
    finally:
        #cerramos la conexion 
        cursor.close()
        conexion.close()


def editar_producto():
    cursor = conexion.cursor()

    try:
        # Pedir el nombre del producto a modificar
        nombre_producto = input("Ingrese el nombre del producto a editar: ")

        # Verificar si el producto existe
        cursor.execute("SELECT id_productos,nombre_producto,tipo,cantidad,precio_unitario,precio_mayorista FROM productos WHERE nombre_producto = %s", (nombre_producto,))
        producto = cursor.fetchone()    #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.


        if not producto:
            print(f" No existe el producto {nombre_producto}")
            return
        id_productos= producto[0] #ID unico
        print("Producto actual:", producto[1])

        # Pedir nuevos valores (si deja vacío, conserva el valor actual)
        nuevo_nombre = input(f"Nuevo nombre ({producto[1]}): ") or producto[1]
        nuevo_tipo = input(f"Nuevo tipo ({producto[2]}): ") or producto[2]
        nueva_cantidad = input(f"Nueva cantidad ({producto[3]}): ") or producto[3]
        nuevo_precio_unitario = input(f"Nuevo precio unitario ({producto[4]}): ") or producto[4]
        nuevo_precio_mayorista = input(f"Nuevo precio mayorista ({producto[5]}): ") or producto[5]
        # Actualizar la base de datos
        query = """
            UPDATE productos
            SET nombre_producto=%s,
                tipo = %s,
                cantidad = %s,
                precio_unitario = %s,
                precio_mayorista = %s
            WHERE id_productos=%s
        """
        values = (nuevo_nombre, nuevo_tipo, nueva_cantidad, nuevo_precio_unitario, nuevo_precio_mayorista,id_productos)

        cursor.execute(query, values)
        conexion.commit()
        print("Producto actualizado correctamente.")

    except Exception as e:
        print("Error al editar el producto:", e)

    finally:
        cursor.close()


def mostrar_productos():
    cursor = conexion.cursor()
    cursor.execute("SELECT id_productos, nombre_producto, tipo , cantidad, precio_unitario , precio_mayorista FROM productos")
    productos = cursor.fetchall()

    if not productos:
        print("No hay productos registrados.")
        return
    #Utilizamos un for para mostrar todos los productos
    for producto in productos:
        id_producto, nombre, tipo, cantidad, precio_unitario, precio_mayorista= producto
        print(f"""ID:{id_producto}    
                NOMBRE: {nombre.upper()}    
                TIPO: {tipo.upper()}    
                CANTIDAD: {cantidad:.2f}    
                PRECIO UNITARIO: {precio_unitario:.2f}    
                PRECIO MAYORISTA: {precio_mayorista:.2f}""")
    cursor.close()

def obtener_todos_los_productos():
    """Obtiene una lista de todos los productos (id, nombre, precio) para la UI."""
    query = "SELECT id_productos, nombre_producto, precio_unitario FROM productos ORDER BY nombre_producto ASC"
    return fetchall_query(query)


def buscar_productos_por_nombre_parcial(query_text):
    """
    Función CLAVE para la Búsqueda Ampliada.
    Busca productos cuyo nombre comienza o contiene el texto de búsqueda.
    Devuelve (id_productos, nombre_producto, precio_unitario).
    """
    if not query_text:
        return obtener_todos_los_productos()
        
    query = """
        SELECT id_productos, nombre_producto, precio_unitario 
        FROM productos 
        WHERE nombre_producto LIKE %s 
        ORDER BY nombre_producto ASC
    """
    # Usamos CONCAT para buscar nombres que EMPIEZAN con el texto, lo cual es más eficiente
    return fetchall_query(query, (f"%{query_text.strip()}%",)) 

#==================
#FUNCIONES DE VENTA
#==================

def agregar_venta_minorista():
    cursor = conexion.cursor()
    try:
        id_producto = int(input("Ingrese el ID del producto vendido: "))
        cursor.execute("SELECT cantidad, precio_unitario FROM productos WHERE id_productos = %s", (id_producto,))
        producto = cursor.fetchone()
        #Verificamos si el producto existe
        if not producto:
            print(f"El producto '{id_producto}' no existe.")
            return

        stock_actual, precio_unitario = producto
        cantidad_vendida = float(input("Ingrese la cantidad vendida: "))
        #Verificamos si hay stock disponible del producto
        if cantidad_vendida > stock_actual:
            print("No hay suficiente stock disponible.")
            return

        descuento = float(input("Ingrese el porcentaje de descuento (0 si no hay): "))
        metodo_de_pago = input("Ingrese el método de pago 💵 (Efectivo/Transferencia): ").strip().capitalize()
        cliente = int(input("Ingrese el DNI del cliente: "))
        
        monto_total = cantidad_vendida * precio_unitario * (1 - descuento / 100)

        # Insertar venta
        query_venta = (
        "INSERT INTO ventas (producto, cantidad, monto, metodo_de_pago, cliente, descuento, fecha) "
        "VALUES (%s, %s, %s, %s, %s, %s, NOW())"
        )
        values_venta = (id_producto, cantidad_vendida, monto_total, metodo_de_pago, cliente, descuento)
        cursor.execute(query_venta, values_venta)
        conexion.commit()

        idventa = cursor.lastrowid  #  ID de la venta recién creada

        # Actualizar stock
        nuevo_stock = stock_actual - cantidad_vendida
        cursor.execute("UPDATE productos SET cantidad = %s WHERE id_productos = %s", (nuevo_stock, id_producto))

        #Registrar movimiento en la caja
        if metodo_de_pago == "Efectivo":
            cursor.execute("INSERT INTO caja (efectivo, transferencia, idventa) VALUES (%s, %s, %s)", (monto_total, 0, idventa))
        elif metodo_de_pago == "Transferencia":
            cursor.execute("INSERT INTO caja (efectivo, transferencia, idventa) VALUES (%s, %s, %s)", (0, monto_total, idventa))
        else:
            print("❌ Método de pago inválido.")
            conexion.rollback()
            return

        conexion.commit()
        print("✅ Venta registrada correctamente.")
        print(f"💰 Monto total: ${monto_total:.2f}")
        print(f"📦 Stock restante de {id_producto:.2f}: {nuevo_stock:.2f}")

        # 👇 Generar recibo automáticamente
        generar_recibo(idventa)

    except Exception as e:
        print("❌Error al registrar la venta:", e)
        conexion.rollback()

    finally:
        cursor.close()


def agregar_venta_mayorista():
    cursor = conexion.cursor()

    try:
        id_producto = int(input("Ingrese el ID del producto vendido: ")) 
        cursor.execute("SELECT cantidad, precio_mayorista FROM productos WHERE id_productos = %s", (id_producto,))
        producto = cursor.fetchone()

        if not producto:
            print(f"El producto '{id_producto}' no existe.")
            return

        stock_actual, precio_mayorista = producto
        cantidad_vendida = float(input("Ingrese la cantidad vendida: "))

        if cantidad_vendida > stock_actual:
            print("No hay suficiente stock disponible.")
            return

        descuento = float(input("Ingrese el porcentaje de descuento (0 si no hay): "))
        metodo_de_pago = input("Ingrese el método de pago 💵 (Efectivo/Transferencia): ").strip().capitalize() #.strip se usa para eliminar los espacios en blanco
        cliente = int(input("Ingrese el DNI del cliente: "))

        monto_total = cantidad_vendida * precio_mayorista * (1 - descuento / 100)

        # Insertar venta
        query_venta = (
        "INSERT INTO ventas (producto, cantidad, monto, metodo_de_pago, cliente, descuento, fecha) "
        "VALUES (%s, %s, %s, %s, %s, %s, NOW())"
        )
        values_venta = (id_producto, cantidad_vendida, monto_total, metodo_de_pago, cliente, descuento)
        cursor.execute(query_venta, values_venta)
        
        idventa = cursor.lastrowid  #ID de la venta
        
        # Actualizar stock
        
        nuevo_stock = stock_actual - cantidad_vendida
        cursor.execute("UPDATE productos SET cantidad = %s WHERE id_productos = %s", (nuevo_stock, id_producto))
        
        #registrar metodo de pago
        if metodo_de_pago == "Efectivo":
            cursor.execute("INSERT INTO caja (efectivo, transferencia, idventa) VALUES (%s, %s,%s)", (monto_total, 0,idventa))
        elif metodo_de_pago == "Transferencia":
            cursor.execute("INSERT INTO caja (efectivo, transferencia, idventa) VALUES (%s, %s, %s)", (0, monto_total,idventa))
        else:
            print("❌ Método de pago inválido.")
            conexion.rollback()
            return
        if metodo_de_pago not in ["Efectivo", "Transferencia"]:
            print("❌ Método de pago inválido.")
            return
        #Registrar movimiento en la caja
        conexion.commit()
        print("✅ Venta registrada correctamente.")
        print(f"💰 Monto total: ${monto_total:.2f}")
        print(f"📦 Stock restante de {id_producto:.2f}: {nuevo_stock:.2f}")

    
        # 👇 Generar recibo automáticamente
        generar_recibo(idventa)
    except Exception as e:
        print("❌ Error al registrar la venta:", e)

    finally:
        cursor.close()


def mostrar_ventas():
    cursor = conexion.cursor()
    cursor.execute("SELECT idventa, producto, monto , cantidad, metodo_de_pago , cliente, COALESCE(descuento, 0.00)  FROM ventas")   #COALESCE(descuento, 0.00) - para reemplazar NULL por 0.00


    ventas = cursor.fetchall()

    if not ventas :
        print("No hay ventas registradas.")
        return

    for ventas in ventas:
        idventa, producto,monto , cantidad, metodo_de_pago ,cliente, descuento = ventas
        print(f"""ID:{idventa}    
                PRODUCTO: {producto.upper()}    
                MONTO: {monto:.2f}    
                CANTIDAD: {cantidad:.2f}    
                METODO DE PAGO: {metodo_de_pago.upper()}    
                CLIENTE: {cliente.upper()}
                DESCUENTO:{descuento:.2f}""")
    cursor.close()

#=====================
#FUNCIONES DE CLIENTES
#=====================

def agregar_cliente():
    apellido=input("Ingrese su apellido: ")
    nombre=input("Ingrese su nombre: ")
    direccion=input("Ingrese su direccion: ")
    telefono=input("Ingrese su telefono: ")
    dni=input("Ingrese su dni: ")
    categoria=input("Ingrese su categoria: ")


    #Creamos el objeto 
    cliente = Cliente(apellido,nombre,direccion,telefono,dni,categoria)
    cursor=conexion.cursor()
    
    query="""
            INSERT INTO clientes (apellido, nombre, direccion, telefono, dni, categoria)
        VALUES (%s, %s, %s, %s, %s,%s)
    """
    values=(
        cliente.apellido,
        cliente.nombre,
        cliente.direccion,
        cliente.telefono,
        cliente.dni,
        cliente.categoria
    )
    cursor.execute(query,values)
    conexion.commit()
    print("Clientes añadidos correctamente." ,cursor.lastrowid)  #cursor.lastrowid es una propiedad que te devuelve el ID autogenerado de la última fila que fue insertada usando ese cursor.
    cursor.close()    
    
def mostrar_clientes():
    cursor = conexion.cursor()
    cursor.execute("SELECT id_del_cliente,apellido, nombre, direccion, telefono, dni, categoria FROM clientes")
    clientes = cursor.fetchall()

    if not clientes:
        print("No hay productos registrados.")
        return

    for cliente in clientes:
        id_del_cliente, apellido, nombre, direccion, telefono, dni, categoria = cliente
        print(f"""ID:{id_del_cliente}    
                APELLIDO: {apellido.upper()}
                NOMBRE: {nombre.upper()}    
                DIRECCION: {direccion.upper()}    
                TELEFONO: {telefono.upper()}    
                DNI: {dni:.2f}    
                CATEGORIA: {categoria.upper()}""")
    cursor.close()

def eliminar_clientes():
    cursor=conexion.cursor()
    id_del_cliente=input("Eliminar cliente por ID: ")
    #Usamos un manejo de error primero verificando la existencia del proveedor buscado si esta se elimina y sino devuelve que no existe.

    try:
        consulta_verificacion="SELECT * FROM clientes WHERE id_del_cliente=%s"
        cursor.execute(consulta_verificacion,(id_del_cliente,))
        resultado=cursor.fetchone()     #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.

        if resultado:
            #Ejecutamos la consulta
                consulta_sql="DELETE FROM clientes WHERE id_del_cliente=%s"
                cursor.execute(consulta_sql,(id_del_cliente,))
                conexion.commit()     # Llamamos al método commit() del objeto de conexión para guardar los cambios.
                print(f'{id_del_cliente} eliminado exitosamente.')
        else:
            print(f"El cliente {id_del_cliente}, no existe en la base de datos.")
    except mysql.connector.Error as err:
        print("Error de MySQL",err)
    except Exception as e:
        print("Error inesperado",e)
    finally:
        #cerramos la conexion 
        cursor.close()
        conexion.close()

def editar_cliente():
    cursor = conexion.cursor()

    try:
        # Pedir el nombre del producto a modificar
        nombre = input("Ingrese el nombre del cliente a editar: ")

        # Verificar si el producto existe
        cursor.execute("SELECT id_del_cliente,apellido,nombre,direccion,telefono,dni,categoria FROM clientes WHERE nombre = %s" ,(nombre,))
        cliente = cursor.fetchone()    #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.


        if not cliente:
            print(f" No existe el cliente {nombre}")
            return
        id_del_cliente = cliente[0] #ID unico
        print("Cliente actual:", cliente[1])

        # Pedir nuevos valores (si deja vacío, conserva el valor actual)
        nuevo_apellido = input(f"Nuevo apellido ({cliente[1]}): ") or cliente[1]
        nuevo_nombre = input(f"Nuevo nombre ({cliente[2]}): ") or cliente[2]
        nueva_direccion = input(f"Nueva direccion ({cliente[3]}): ") or cliente[3]
        nuevo_telefono = input(f"Nuevo telefono ({cliente[4]}): ") or cliente[4]
        nuevo_dni = input(f"Nuevo dni ({cliente[5]}): ") or cliente[5]
        nueva_categoria = input(f"Nueva categoria ({cliente[6]}): ") or cliente[6]
        # Actualizar la base de datos
        query = """
            UPDATE clientes
            SET nombre=%s,
                apellido=%s,
                direccion = %s,
                telefono= %s,
                dni = %s,
                categoria= %s
            WHERE id_del_cliente=%s
        """
        values = (nuevo_nombre, nuevo_apellido, nueva_direccion, nuevo_telefono, nuevo_dni, nueva_categoria,id_del_cliente)
    
        cursor.execute(query, values)
        conexion.commit()
        print("Cliente actualizado correctamente.")

    except Exception as e:
        print("Error al editar el cliente:", e)

    finally:
        cursor.close()


#=======================
#FUCIONES DE PROVEEDORES
#=======================

def agregar_proveedor():
    #Pedimos al usuario que ingrese los datos correspondientes para agregarlo a la BD
    nombre=input("Ingrese su nombre: ")
    cuit=input("Ingrese su CUIT: ")
    tipo=input("Ingrese el tipo de proveedor: ")
    telefono=input("Ingrese su telefono: ")
    categoria=input("Ingrese su categoria: ")


    #Creamos el objeto 
    proveedores = Proveedores(nombre,cuit ,tipo, telefono, categoria)
    cursor=conexion.cursor()
    
    query="""
            INSERT INTO proveedores (nombre, cuit ,tipo , telefono,categoria)
        VALUES (%s, %s, %s, %s, %s)
    """
    values=(
        proveedores.nombre,
        proveedores.cuit,
        proveedores.tipo,
        proveedores.telefono,
        proveedores.categoria
    )
    cursor.execute(query,values)
    conexion.commit()
    print("Proveedores añadidos correctamente." ,cursor.lastrowid)  #cursor.lastrowid es una propiedad que te devuelve el ID autogenerado de la última fila que fue insertada usando ese cursor.
    cursor.close()
    
    #10

def mostrar_proveedores():
    cursor = conexion.cursor()
    cursor.execute("SELECT idproveedores,nombre, cuit, tipo , telefono, categoria FROM proveedores")
    proveedores = cursor.fetchall()

    if not proveedores:
        print("No hay proveedores registrados.")
        return

    for proveedor in proveedores:
        idproveedores, nombre, cuit,tipo, telefono,categoria = proveedor
        print(f"""ID:{idproveedores}    
                NOMBRE: {nombre.upper()}    
                CUIT: {cuit.upper()}    
                TIPO: {tipo.upper()}
                TELEFONO: {telefono.upper()}        
                CATEGORIA: {categoria.upper()}""")
    cursor.close()

def eliminar_proveedores():
    cursor=conexion.cursor()
    idproveedores=input("Eliminar proveedor por ID: ")
    #Usamos un manejo de error primero verificando la existencia del proveedor buscado si esta se elimina y sino devuelve que no existe.

    try:
        consulta_verificacion="SELECT * FROM proveedores WHERE idproveedores=%s"
        cursor.execute(consulta_verificacion,(idproveedores,))
        resultado=cursor.fetchone()     #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.

        if resultado:
            #Ejecutamos la consulta
                consulta_sql="DELETE FROM proveedores WHERE idproveedores=%s"
                cursor.execute(consulta_sql,(idproveedores,))
                conexion.commit()     # Llamamos al método commit() del objeto de conexión para guardar los cambios.
                print(f'{idproveedores} eliminado exitosamente.')
        else:
            print(f"El proveedor {idproveedores}, no existe en la base de datos.")
    except mysql.connector.Error as err:
        print("Error de MySQL",err)
    except Exception as e:
        print("Error inesperado",e)
    finally:
        #cerramos la conexion 
        cursor.close()
        conexion.close()

def editar_proveedores():
    cursor = conexion.cursor()

    try:
        # Pedir el nombre del producto a modificar
        cuit = int(input("Ingrese el cuit del proveedor a editar: "))

        # Verificar si el producto existe
        cursor.execute("SELECT idproveedores,nombre,cuit,tipo,telefono,categoria FROM proveedores WHERE cuit = %s" ,(cuit,))
        proveedor = cursor.fetchone()    #se usa para obtener el resultado de una fila en la consulta, te devuelve la primera fila del resultado como una tupla. Si no hay más filas, devuelve None.


        if not proveedor:
            print(f" No existe el proveedor {cuit,}")
            return
        idproveedores = proveedor[0] #ID unico
        print("Proveedor actual:", proveedor[1])

        # Pedir nuevos valores (si deja vacío, conserva el valor actual)
        nuevo_nombre = input(f"Nuevo nombre ({proveedor[1]}): ") or proveedor[1]
        nuevo_cuit = input(f"Nuevo cuit ({proveedor[2]}): ") or proveedor[2]
        nuevo_tipo = input(f"Nuevo tipo ({proveedor[3]}): ") or proveedor[3]
        nuevo_telefono = input(f"Nueva telefono({proveedor[4]}): ") or proveedor[4]
        nueva_categoria = input(f"Nueva categoria ({proveedor[5]}): ") or proveedor[5]
        # Actualizar la base de datos
        query = """
            UPDATE proveedores
            SET nombre = %s,
                cuit = %s,
                tipo = %s,
                telefono= %s,
                categoria= %s
            WHERE idproveedores=%s
        """
        values = (nuevo_nombre, nuevo_cuit, nuevo_tipo, nuevo_telefono,nueva_categoria,idproveedores)
    
        cursor.execute(query, values)
        conexion.commit()
        print("Proveedor actualizado correctamente.")

    except Exception as e:
        print("Error al editar el proveedor:", e)

    finally:
        cursor.close()

def comprar_a_proveedor():
    cursor = conexion.cursor()
    try:
        # --- Pedir datos ---
        id_producto = int(input("Ingrese el ID del producto: "))
        cantidad = float(input("Ingrese la cantidad comprada: "))
        monto = float(input("Ingrese el monto total de la compra: "))
        metodo_de_pago = input("Ingrese el método de pago (Efectivo / Transferencia): ").strip().capitalize()
        id_proveedor = int(input("Ingrese el ID del proveedor: "))

        # --- Verificar existencia del producto ---
        cursor.execute("SELECT cantidad, nombre_producto FROM productos WHERE id_productos = %s", (id_producto,))
        producto = cursor.fetchone()
        if not producto:
            print("❌ El producto no existe en la base de datos.")
            return

        stock_actual, nombre_producto = producto

        # --- Insertar compra ---
        query_compra = """
            INSERT INTO compras (id_producto, cantidad, monto, metodo_de_pago, fecha, id_proveedor)
            VALUES (%s, %s, %s, %s, NOW(), %s)
        """
        values_compra = (id_producto, cantidad, monto, metodo_de_pago, id_proveedor)
        cursor.execute(query_compra, values_compra)
        id_compra = cursor.lastrowid

        # --- Actualizar stock ---
        nuevo_stock = stock_actual + cantidad
        cursor.execute("UPDATE productos SET cantidad = %s WHERE id_productos = %s", (nuevo_stock, id_producto))

        # --- Impactar en caja ---
        if metodo_de_pago == "Efectivo":
            query_caja = """
                INSERT INTO caja (efectivo, transferencia, fecha, id_compra)
                VALUES (%s, 0, NOW(), %s)
            """
            values_caja = (-monto, id_compra)  # monto negativo = egreso
        else:
            query_caja = """
                INSERT INTO caja (efectivo, transferencia, fecha, id_compra)
                VALUES (0, %s, NOW(), %s)
            """
            values_caja = (-monto, id_compra)

        cursor.execute(query_caja, values_caja)

        # --- Confirmar todo ---
        conexion.commit()

        print("✅ Compra registrada correctamente con ID:", id_compra)
        print(f"📦 Producto '{nombre_producto}' actualizado. Nuevo stock: {nuevo_stock}")
        print(f"💰 Caja impactada con egreso de {monto} ({metodo_de_pago})")

    except Exception as e:
        conexion.rollback()
        print("❌ Error al registrar la compra:", e)
    finally:
        cursor.close()

  
#=============
#FUNCION SALIR
#=============
def salir():
    
    print("Saliendo del programa...")
    exit()

#============
#MOSTRAR CAJA
#============
def mostrar_saldo_y_vincular_venta():
    try:
        cursor = conexion.cursor()

        #  Obtener último ID de venta
        cursor.execute("SELECT MAX(idventa) FROM ventas")
        idventa = cursor.fetchone()[0]

        if not idventa:
            print("❌ No hay ventas registradas.")
            return

        #  Vincular movimiento de caja con la venta
        cursor.execute("""
            UPDATE caja SET idventa = %s
            WHERE idventa IS NOT NULL ORDER BY idcaja DESC LIMIT 1
        """, (idventa,))

        #  Calcular saldo actual
        cursor.execute("SELECT SUM(efectivo), SUM(transferencia) FROM caja")
        efectivo_total, transferencia_total = cursor.fetchone()
        #Evitar error de formato
        efectivo_total = efectivo_total or 0
        transferencia_total = transferencia_total or 0

        saldo_total = (efectivo_total or 0) + (transferencia_total or 0)

        print(" Saldo actual de caja:")
        print(f"   💵 Efectivo: ${efectivo_total:.2f}")
        print(f"   💳 Transferencia: ${transferencia_total:.2f}")
        print(f" Total: ${saldo_total:.2f}")
        print(f" Última venta vinculada al movimiento de caja: ID {idventa}")

        conexion.commit()

    except Exception as e:
        conexion.rollback()
        print("❌ Error al consultar o vincular:", e)

    finally:
        cursor.close()


def generar_recibo(idventa):
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            SELECT idventa, producto, cantidad, monto, metodo_de_pago, cliente, 
                   COALESCE(descuento,0.00), fecha
            FROM ventas
            WHERE idventa = %s
        """, (idventa,))
        venta = cursor.fetchone()

        if not venta:
            print("❌ No se encontró la venta.")
            return

        # Desempaquetar datos de la venta
        idventa, producto, cantidad, monto, metodo_de_pago, cliente, descuento, fecha = venta

        # Crear detalle
        detalle = f"""Cliente: {cliente} 
          Cantidad: {cantidad} 
          Total: {monto:.2f}"""

        # Insertar recibo en tabla
        query = """
        INSERT INTO recibos (id_recibos, producto, detalle, fecha, Tipo, Descuento, metodo_de_pago)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (idventa, producto, detalle, fecha, "Recibo de Venta", descuento, metodo_de_pago)
        cursor.execute(query, values)

        conexion.commit()
        print(f"🧾 Recibo generado automáticamente con ID {idventa}")

    except Exception as e:
        print("❌ Error al generar el recibo:", e)
        conexion.rollback()

    finally:
        cursor.close()

def mostrar_recibo():
    cursor = conexion.cursor()
    try:
        idrecibo = input("Ingrese el ID del recibo a mostrar: ")
        cursor.execute("""
            SELECT id_recibos, producto, detalle, fecha, Tipo, COALESCE(Descuento,0.00), metodo_de_pago
            FROM recibos
            WHERE id_recibos = %s
        """, (idrecibo,))
        recibo = cursor.fetchone()

        if not recibo:
            print("❌ No se encontró el recibo.")
            return

        # Desempaquetar
        idrecibo, producto, detalle, fecha, tipo, descuento, metodo_de_pago = recibo

        print("\n===== RECIBO DE COMPRA =====")
        print(f"ID Recibo: {idrecibo}")
        print(f"Producto: {producto}")
        print(f"Detalle: {detalle}")
        print(f"Fecha: {fecha}")
        print(f"Tipo: {tipo}")
        print(f"Descuento: {descuento:.2f}%")
        print(f"Método de Pago: {metodo_de_pago}")
        print("============================\n")

    except Exception as e:
        print("❌ Error al mostrar el recibo:", e)

    finally:
        cursor.close()

#=====================
#FUNCIONES DE BÚSQUEDA 
#=====================

def buscar_cliente():

    valor = input(" Ingrese ID, Nombre o DNI del cliente a buscar: ").strip()
    cursor = conexion.cursor()
    try:
        if valor.isdigit():
            cursor.execute(
                "SELECT id_del_cliente, nombre, apellido, dni FROM clientes WHERE id_del_cliente=%s OR dni=%s",
                (valor, valor)
            )
        else:
            cursor.execute(
                "SELECT id_del_cliente, nombre, apellido, dni FROM clientes WHERE UPPER(nombre)=%s",
                (valor.upper(),)
            )
        resultados = cursor.fetchall()
        if not resultados:
            print("❌ Cliente no encontrado.")
        elif len(resultados) > 1:
            print("⚠️ Existen múltiples clientes con ese criterio:")
            for r in resultados:
                print(f"ID:{r[0]} | {r[1]} {r[2]} | DNI:{r[3]}")
        else:
            r = resultados[0]
            print(f"✅ Cliente encontrado → ID:{r[0]} | {r[1]} {r[2]} | DNI:{r[3]}")
        return resultados
    finally:
        cursor.close()


def buscar_proveedor():
    """
    Pido al usuario un dato (ID, nombre o CUIT) y busca el proveedor.
    """
    valor = input(" Ingrese ID, Nombre o CUIT del proveedor a buscar: ").strip()
    cursor = conexion.cursor()
    try:
        if valor.isdigit():
            cursor.execute(
                "SELECT idproveedores, nombre, cuit FROM proveedores WHERE idproveedores=%s OR cuit=%s",
                (valor, valor)
            )
        else:
            cursor.execute(
                "SELECT idproveedores, nombre, cuit FROM proveedores WHERE UPPER(nombre)=%s",
                (valor.upper(),)
            )
        resultados = cursor.fetchall()
        if not resultados:
            print("❌ Proveedor no encontrado.")
        elif len(resultados) > 1:
            print("⚠️ Existen múltiples proveedores con ese criterio:")
            for r in resultados:
                print(f"ID:{r[0]} | {r[1]} | CUIT:{r[2]}")
        else:
            r = resultados[0]
            print(f"✅ Proveedor encontrado → ID:{r[0]} | {r[1]} | CUIT:{r[2]}")
        return resultados
    finally:
        cursor.close()


def buscar_producto():
    
    valor = input(" Ingrese ID o Nombre del producto a buscar: ").strip()
    cursor = conexion.cursor()
    try:
        if valor.isdigit():
            cursor.execute(
                "SELECT id_productos, nombre_producto, tipo, cantidad, precio_unitario, precio_mayorista FROM productos WHERE id_productos=%s",
                (valor,)
            )
        else:
            cursor.execute(
                "SELECT id_productos, nombre_producto, tipo, cantidad, precio_unitario, precio_mayorista FROM productos WHERE UPPER(nombre_producto)=%s",
                (valor.upper(),)
            )
        resultados = cursor.fetchall()
        if not resultados:
            print("❌ Producto no encontrado.")
        elif len(resultados) > 1:
            print("⚠️ Existen múltiples productos con ese criterio:")
            for r in resultados:
                print(f"ID:{r[0]} | {r[1]} | Stock:{r[3]}")
        else:
            r = resultados[0]
            print(f"✅ Producto encontrado → ID:{r[0]} | {r[1]} | Stock:{r[3]}")
        return resultados
    finally:
        cursor.close()

def obtener_todos_los_productos():
    query = "SELECT id_productos, nombre_producto, precio_unitario, precio_mayorista FROM productos ORDER BY nombre_producto ASC"
    return fetchall_query(query)



def buscar_productos_por_nombre_parcial(query_text):
    if not query_text:
        return obtener_todos_los_productos()
        
    query = """
        SELECT id_productos, nombre_producto, precio_unitario, precio_mayorista 
        FROM productos 
        WHERE nombre_producto LIKE %s 
        ORDER BY nombre_producto ASC
    """
    return fetchall_query(query, (f"%{query_text.strip()}%",)) 

def buscar_todos_los_clientes():
    
    query="SELECT id_del_cliente, apellido, nombre, direccion, telefono, dni, categoria FROM clientes ORDER BY apellido ASC"
    return fetchall_query(query)

def busqueda_todos_los_clientes_dic(texto):
    if not texto:
        return buscar_todos_los_clientes()
    
    query= """  
        SELECT id_del_cliente, apellido, nombre, direccion, telefono, dni, categoria
        FROM clientes
        WHERE apellido LIKE %s 
        OR nombre LIKE %s
        OR DNI LIKE %s
    """
    like_text=f"%{texto}%"
    return fetchall_query(query, (like_text, like_text, like_text ))

def buscar_todos_los_proveedores():
    query="SELECT idproveedores, nombre, cuit, tipo, telefono, categoria FROM proveedores ORDER BY nombre ASC"
    return fetchall_query(query)

def busqueda_todos_los_proveedores_dic(query_text):
    if not query_text:
        return buscar_todos_los_proveedores()
    
    query="""
        SELECT idproveedores, nombre, cuit, tipo, telefono, categoria 
        FROM proveedores 
        WHERE nombre LIKE %s
        ORDER BY nombre ASC 
    """
    return fetchall_query(query, (f"%{query_text.strip()}%", ))

def buscar_todos_las_ventas():
    query="SELECT idventa, producto, monto, cantidad, metodo_de_pago, cliente, descuento,fecha FROM ventas ORDER BY idventa ASC"
    return fetchall_query(query)

def busqueda_todas_las_ventas_dic(texto):
    query = """
        SELECT * FROM ventas
        WHERE producto LIKE %s
           OR cliente LIKE %s
           OR metodo_de_pago LIKE %s
           OR idventa LIKE %s
    """
    like_text = f"%{texto}%"
    return fetchall_query(query, (like_text, like_text, like_text, like_text))

#=========
#TICKET
#=========
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from datetime import datetime


def generar_recibo_pdf(idventa):
    # === Ruta base ===
    base_dir = os.path.dirname(os.path.abspath(__file__))
    carpeta = os.path.join(base_dir, "recibos_pdf")
    os.makedirs(carpeta, exist_ok=True)
    archivo = os.path.join(carpeta, f"recibo_{idventa}.pdf")

    # === Consultar datos de la venta ===
    venta = fetchall_query("""
        SELECT producto, cantidad, monto, metodo_de_pago, cliente, descuento, fecha
        FROM ventas WHERE idventa=%s
    """, (idventa,))
    if not venta:
        print("❌ No se encontró la venta.")
        return
    producto, cantidad, monto, metodo, cliente, descuento, fecha = venta[0]

    # === Buscar el detalle de productos del recibo ===
    recibo = fetchall_query("SELECT detalle FROM recibos WHERE id_recibos=%s", (idventa,))
    detalle = recibo[0][0] if recibo else ""

    # === Intentar desglosar el detalle en productos ===
    productos_detalle = []
    for parte in detalle.split("|"):
        parte = parte.strip()
        if not parte or parte.lower().startswith("total"):  # ignora el total
            continue
        # Ejemplo de texto: "ProductoA x2"
        if "x" in parte:
            nombre, cantidad_txt = parte.split("x", 1)
            nombre = nombre.strip()
            try:
                cantidad = float(cantidad_txt.strip())
            except:
                cantidad = 0
            productos_detalle.append((nombre, cantidad))
        else:
            productos_detalle.append((parte, 1))

    # === Crear PDF ===
    c = canvas.Canvas(archivo, pagesize=A4)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(30*mm, 280*mm, "=== BAZAR WHUANG ===")
    c.setFont("Helvetica", 11)
    c.drawString(30*mm, 273*mm, f"Fecha: {fecha.strftime('%d/%m/%Y %H:%M')}")
    c.drawString(30*mm, 268*mm, f"Cliente: {cliente}")
    c.drawString(30*mm, 263*mm, f"Método de pago: {metodo}")
    c.drawString(30*mm, 258*mm, f"Descuento: {descuento}%")

    # === Tabla de productos ===
    y = 245 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(30*mm, y, "Productos")
    y -= 6 * mm
    c.setFont("Helvetica", 10)
    c.drawString(35*mm, y, "Nombre")
    c.drawString(110*mm, y, "Cantidad")
    y -= 4 * mm
    c.line(30*mm, y, 180*mm, y)
    y -= 6 * mm

    for nombre, cant in productos_detalle:
        if y < 50*mm:  # salto de página si no entra más
            c.showPage()
            y = 270 * mm
        c.drawString(35*mm, y, nombre)
        c.drawRightString(140*mm, y, str(cant))
        y -= 6 * mm

    # === Total final ===
    y -= 4 * mm
    c.line(30*mm, y, 180*mm, y)
    y -= 8 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(170*mm, y, f"TOTAL: ${monto:.2f}")

    y -= 10 * mm
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(30*mm, y, "Gracias por su compra!")

    c.showPage()
    c.save()
    print(f"✅ Recibo PDF generado en {archivo}")



def generar_factura_b_pdf(idventa):
    # === Directorio de salida ===
    base_dir = os.path.dirname(os.path.abspath(__file__))
    carpeta = os.path.join(base_dir, "facturas_pdf")
    os.makedirs(carpeta, exist_ok=True)
    archivo = os.path.join(carpeta, f"facturaB_{idventa}.pdf")

    # === Consultar datos principales de la venta ===
    venta = fetchall_query("""
        SELECT producto, cantidad, monto, metodo_de_pago, cliente, descuento, fecha
        FROM ventas WHERE idventa=%s
    """, (idventa,))
    if not venta:
        print("❌ No se encontró la venta.")
        return
    producto, cantidad, monto, metodo, cliente, descuento, fecha = venta[0]

    # === Consultar detalle de productos ===
    recibo = fetchall_query("SELECT detalle FROM recibos WHERE id_recibos=%s", (idventa,))
    detalle = recibo[0][0] if recibo else ""

    productos_detalle = []
    for parte in detalle.split("|"):
        parte = parte.strip()
        if not parte or parte.lower().startswith("total"):
            continue
        if "x" in parte:
            nombre, cantidad_txt = parte.split("x", 1)
            nombre = nombre.strip()
            try:
                cant = float(cantidad_txt.strip())
            except:
                cant = 0
            productos_detalle.append((nombre, cant))
        else:
            productos_detalle.append((parte, 1))

    # === Crear PDF ===
    c = canvas.Canvas(archivo, pagesize=A4)
    width, height = A4

    # --- Encabezado ---
    c.setFont("Helvetica-Bold", 18)
    c.drawString(30*mm, 280*mm, "B")
    c.setFont("Helvetica", 12)
    c.drawString(40*mm, 280*mm, "Factura B")
    c.setFont("Helvetica", 10)
    c.drawString(30*mm, 272*mm, "Razón Social: BAZAR WHUANG")
    c.drawString(30*mm, 267*mm, "CUIT: 20-46132248-5")
    c.drawString(30*mm, 262*mm, "I.V.A: Responsable Inscripto")
    c.drawString(30*mm, 257*mm, "Domicilio: Rosario, Argentina")
    c.drawString(140*mm, 272*mm, f"Fecha: {fecha.strftime('%d/%m/%Y')}")
    c.drawString(140*mm, 267*mm, f"Punto de venta: 0001")
    c.drawString(140*mm, 262*mm, f"Comp. N°: {idventa:08d}")

    # --- Datos del cliente ---
    y = 245 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(30*mm, y, "Datos del Cliente")
    y -= 6 * mm
    c.setFont("Helvetica", 10)
    c.drawString(30*mm, y, f"Nombre / DNI: {cliente}")
    y -= 5 * mm
    c.drawString(30*mm, y, f"Condición IVA: Consumidor Final")
    y -= 5 * mm
    c.drawString(30*mm, y, f"Método de pago: {metodo}")

    # --- Encabezado de tabla ---
    y -= 12 * mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(30*mm, y, "Descripción")
    c.drawRightString(125*mm, y, "Cantidad")
    c.drawRightString(150*mm, y, "P.Unit.")
    c.drawRightString(180*mm, y, "Subtotal")
    y -= 4 * mm
    c.line(30*mm, y, 180*mm, y)
    y -= 6 * mm

    subtotal_general = 0
    for nombre, cant in productos_detalle:
        row = fetchall_query("SELECT precio_unitario FROM productos WHERE nombre_producto=%s", (nombre,))
        precio_unitario = row[0][0] if row else 0
        subtotal = cant * precio_unitario
        subtotal_general += subtotal

        if y < 50*mm:  # salto de página si no entra más
            c.showPage()
            y = 270 * mm
        c.setFont("Helvetica", 10)
        c.drawString(30*mm, y, nombre[:35])
        c.drawRightString(125*mm, y, f"{cant:.0f}")
        c.drawRightString(150*mm, y, f"${precio_unitario:,.2f}")
        c.drawRightString(180*mm, y, f"${subtotal:,.2f}")
        y -= 6 * mm

    # --- Cálculos de totales ---
    desc = float(descuento or 0)
    subtotal_desc = round(subtotal_general * (1 - desc/100), 2)
    iva = round(subtotal_desc * 0.21, 2)
    total_calculado = round(subtotal_desc + iva, 2)

    y -= 4 * mm
    c.line(120*mm, y, 180*mm, y)
    y -= 6 * mm
    c.setFont("Helvetica", 10)
    c.drawRightString(170*mm, y, f"Subtotal: ${subtotal_general:,.2f}")
    y -= 6 * mm
    c.drawRightString(170*mm, y, f"Descuento: {desc:.1f}%")
    y -= 6 * mm
    c.drawRightString(170*mm, y, f"IVA (21%): ${iva:,.2f}")
    y -= 8 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(180*mm, y, f"TOTAL: ${total_calculado:,.2f}")

    # --- Pie de página ---
    y -= 20 * mm
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(30*mm, y, f"CAE: 50834871 | Vto CAE: {datetime.now().strftime('%d/%m/%Y')}")
    y -= 6 * mm
    c.drawString(30*mm, y, "Gracias por su compra ")

    # --- Guardar PDF ---
    c.showPage()
    c.save()
    print(f"✅ Factura B generada en {archivo}")






