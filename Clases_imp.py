#Clases
import json
class Cliente():
    def __init__(self,apellido,nombre,direccion,telefono,dni,categoria,id_del_cliente=None):
        self.id_del_cliente=id_del_cliente
        self.apellido=apellido
        self.nombre=nombre
        self.direccion=direccion
        self.telefono=telefono
        self.dni=dni
        self.categoria=categoria 
    def to_dict(self):
        return  {
                    "ID":self.id_del_cliente,
                    "Apellido":self.apellido,
                    "Nombre":self.nombre,
                    "Direccion":self.direccion,
                    "Telefono":self.telefono,
                    "Dni":self.dni,
                    "Categoria":self.categoria
        }
    @staticmethod
    def from_dict(data):
        return Cliente(data["Apellido"],data["Nombre"],data["Direccion"],data["Telefono"],data["Dni"],data["Categoria"])
        
class Proveedores():
    def __init__(self,nombre,cuit,tipo,telefono,categoria,ID=None):
        self.ID=ID
        self.nombre=nombre
        self.cuit=cuit
        self.tipo=tipo
        self.telefono=telefono
        self.categoria=categoria
    def to_dict(self):
        return  {
                    "ID":self.ID,
                    "Nombre":self.nombre,
                    "CUIT":self.cuit,
                    "Tipo":self.tipo,
                    "Telefono":self.telefono,
                    "Categoria":self.categoria
        }
    @staticmethod
    def from_dict(data):
        return Proveedores(data["ID"],data["Nombre"],data["CUIT"],data["Tipo"],data["Telefono"],data["Categoria"])
        
class Producto():
    def __init__(self,nombre_producto,tipo,cantidad,precio_unitario,precio_mayorista):
        self.nombre_producto=nombre_producto
        self.tipo=tipo
        self.cantidad=cantidad
        self.precio_unitario=precio_unitario
        self.precio_mayorista=precio_mayorista
    def to_dict(self):
        return {
                "nombre":self.nombre_producto,
                "tipo":self.tipo,
                "cantidad":self.cantidad,
                "precio Unitario":self.precio_unitario,
                "precio Mayorista":self.precio_mayorista  
        }
    @staticmethod
    def from_dict(data):
        return Producto(data["nombre"],data["tipo"],data["cantidad"],data["precio Unitario"],data["precio Mayorista"])
    
    
class Ventas():
    def __init__(self,ID,producto,monto,cantidad,metodo_de_pago,cliente,descuento,fecha):
        self.ID=ID
        self.producto=producto
        self.monto=monto
        self.cantidad=cantidad
        self.metodo_de_pago=metodo_de_pago
        self.cliente=cliente
        self.descuento=descuento
        self.fecha=fecha
    def to_dict(self):
        return  {
                    "ID":self.ID,
                    "Producto":self.producto,
                    "Monto":self.monto,
                    "Cantidad":self.cantidad,
                    "Metodo de pago":self.metodo_de_pago,
                    "Cliente":self.cliente,
                    "Descuento":self.descuento,
                    "Fecha":self.fecha
        }
    @staticmethod
    def from_dict(data):
        return Ventas(data["ID"],data["Producto"],data["Monto"],data["Cantidad"],data["Metodo de pago"],data["Cliente"],data["Descuento"],data["Fecha"])

class Caja():
    def __init__(self,efectivo,transferencia,fecha,id_venta,idcaja=None):
        self.efectivo=efectivo
        self.transferencia=transferencia
        self.fecha=fecha
        self.id_venta=id_venta
        self.idcaja=idcaja
    def __str__(self):
        return f'ID_Caja: {self.idcaja},Efectivo: {self.efectivo}, Transferencia: {self.transferencia},Fecha: {self.fecha},ID_venta: {self.id_venta}'

class Recibo(Ventas):
    def __init__(self,id_recibo,producto,detalle,fecha,tipo,descuento,metodo_de_pago,):
        super().__init__(None, producto, None, None, metodo_de_pago, None, descuento, fecha)
        self.id_recibo=id_recibo
        self.detalle=detalle
        self.fecha=fecha
        self.tipo=tipo
        self.descuento=descuento
    def to_dict(self):
        return  {
                    "ID":self.id_recibo,
                    "Producto":self.producto,
                    "Detalle":self.detalle,
                    "Fecha":self.fecha,
                    "Tipo":self.tipo,
                    "Descuento":self.descuento,
                    "Metodo de pago":self.metodo_de_pago
        }
    @staticmethod
    def from_dict(data):
        return Recibo(data["ID"],data["Producto"],data["Detalle"],data["Fecha"],data["Tipo"],data["Descuento"],data["Metodo de pago"])

class Compras():
    def __init__(self, id_compra, producto, cantidad, monto, metodo_de_pago, fecha):
        self.id_compra = id_compra
        self.producto = producto
        self.cantidad = cantidad
        self.monto = monto
        self.metodo_de_pago = metodo_de_pago
        self.fecha = fecha

    def __str__(self):
        return f"ID_Compra: {self.id_compra}, Producto: {self.producto}, Cantidad: {self.cantidad}, Monto: {self.monto}, Metodo: {self.metodo_de_pago}, Fecha: {self.fecha}"


