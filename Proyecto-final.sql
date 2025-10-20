SELECT * FROM bazar;


DROP TABLE IF EXISTS compras;

CREATE TABLE compras (
    id_compra INT AUTO_INCREMENT PRIMARY KEY,
    id_producto INT NOT NULL,
    id_proveedor INT NOT NULL,
    cantidad DECIMAL(10,2) NOT NULL,
    monto DECIMAL(10,2) NOT NULL,
    metodo_de_pago ENUM('Efectivo','Transferencia') NOT NULL,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_compras_productos
        FOREIGN KEY (id_producto) REFERENCES productos(id_productos)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_compras_proveedores
        FOREIGN KEY (id_proveedor) REFERENCES proveedores(idproveedores)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

DROP TABLE IF EXISTS caja;



CREATE TABLE caja (
    id_caja INT AUTO_INCREMENT PRIMARY KEY,
    efectivo DECIMAL(10,2) DEFAULT 0,
    transferencia DECIMAL(10,2) DEFAULT 0,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    idventa INT NULL,
    id_compra INT NULL,

    CONSTRAINT fk_caja_ventas
        FOREIGN KEY (idventa) REFERENCES ventas(idventa)
        ON UPDATE CASCADE
        ON DELETE SET NULL,

    CONSTRAINT fk_caja_compras
        FOREIGN KEY (id_compra) REFERENCES compras(id_compra)
        ON UPDATE CASCADE
        ON DELETE SET NULL
);



CREATE TABLE IF NOT EXISTS login_historial (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(50) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
