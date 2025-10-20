CREATE DATABASE  IF NOT EXISTS `bazar` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `bazar`;
-- MySQL dump 10.13  Distrib 8.0.36, for Linux (x86_64)
--
-- Host: localhost    Database: bazar
-- ------------------------------------------------------
-- Server version	8.0.43-0ubuntu0.24.04.2

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `caja`
--

DROP TABLE IF EXISTS `caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `caja` (
  `id_caja` int NOT NULL AUTO_INCREMENT,
  `efectivo` decimal(10,2) DEFAULT '0.00',
  `transferencia` decimal(10,2) DEFAULT '0.00',
  `fecha` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `idventa` int DEFAULT NULL,
  `id_compra` int DEFAULT NULL,
  PRIMARY KEY (`id_caja`),
  KEY `fk_caja_ventas` (`idventa`),
  KEY `fk_caja_compras` (`id_compra`),
  CONSTRAINT `fk_caja_compras` FOREIGN KEY (`id_compra`) REFERENCES `compras` (`id_compra`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_caja_ventas` FOREIGN KEY (`idventa`) REFERENCES `ventas` (`idventa`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `caja`
--

LOCK TABLES `caja` WRITE;
/*!40000 ALTER TABLE `caja` DISABLE KEYS */;
INSERT INTO `caja` VALUES (1,245000.00,0.00,'2025-10-01 12:41:24',45,NULL),(2,-20000.00,0.00,'2025-10-01 13:15:21',NULL,4),(3,0.00,-300000.00,'2025-10-01 13:16:57',NULL,5),(8,0.00,18000.00,'2025-10-03 17:23:16',52,NULL),(9,0.00,18000.00,'2025-10-04 12:09:01',53,NULL),(10,0.00,-20000.00,'2025-10-04 12:10:09',NULL,6),(12,18000.00,0.00,'2025-10-06 13:49:35',55,NULL),(13,9000.00,0.00,'2025-10-06 14:40:56',56,NULL),(14,45000.00,0.00,'2025-10-06 14:46:35',57,NULL),(15,90000.00,0.00,'2025-10-06 14:50:11',58,NULL),(16,91960.00,0.00,'2025-10-06 14:53:42',59,NULL),(17,137250.00,0.00,'2025-10-06 14:58:55',60,NULL),(18,0.00,85500.00,'2025-10-06 15:07:24',61,NULL),(19,0.00,128250.00,'2025-10-06 15:20:44',62,NULL),(20,0.00,100000.00,'2025-10-06 15:28:29',63,NULL),(21,0.00,98010.00,'2025-10-06 15:29:38',64,NULL),(22,0.00,108900.00,'2025-10-06 15:41:58',65,NULL),(23,360580.00,0.00,'2025-10-06 16:34:39',66,NULL),(24,0.00,762905.00,'2025-10-06 16:35:25',67,NULL);
/*!40000 ALTER TABLE `caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cierres_caja`
--

DROP TABLE IF EXISTS `cierres_caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cierres_caja` (
  `id` int NOT NULL AUTO_INCREMENT,
  `fecha` date NOT NULL,
  `total_efectivo` decimal(10,2) NOT NULL,
  `total_transferencia` decimal(10,2) NOT NULL,
  `total_general` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cierres_caja`
--

LOCK TABLES `cierres_caja` WRITE;
/*!40000 ALTER TABLE `cierres_caja` DISABLE KEYS */;
INSERT INTO `cierres_caja` VALUES (1,'2025-09-23',55000.00,0.00,55000.00),(2,'2025-09-23',0.00,50000.00,50000.00),(3,'2025-09-24',2500.00,0.00,2500.00),(4,'2025-09-30',6000.00,0.00,6000.00),(5,'2025-10-03',0.00,111200.00,111200.00),(6,'2025-10-05',0.00,18000.00,18000.00),(7,'2025-10-13',0.00,30250.00,30250.00);
/*!40000 ALTER TABLE `cierres_caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `clientes`
--

DROP TABLE IF EXISTS `clientes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `clientes` (
  `id_del_cliente` int NOT NULL AUTO_INCREMENT,
  `apellido` varchar(100) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `direccion` varchar(150) NOT NULL,
  `telefono` varchar(150) NOT NULL,
  `dni` int NOT NULL,
  `categoria` varchar(150) NOT NULL,
  PRIMARY KEY (`id_del_cliente`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Esta base de datos es excluisva para los clientes del negocio.';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `clientes`
--

LOCK TABLES `clientes` WRITE;
/*!40000 ALTER TABLE `clientes` DISABLE KEYS */;
INSERT INTO `clientes` VALUES (1,'Martelotto','David','Gaboto 5985','3413160559',46132234,'Monotributista'),(2,'Arisi','Juan','Mendoza 1856','3413627038',45638405,'Monotributista'),(3,'Santa Cruz','Lautaro','San Martin 5632','3415091324',46760740,'Responsable Insc.'),(6,'Martelotto','David','Catamarca','3413245783',44678213,'Monotributista');
/*!40000 ALTER TABLE `clientes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `compras`
--

DROP TABLE IF EXISTS `compras`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `compras` (
  `id_compra` int NOT NULL AUTO_INCREMENT,
  `id_producto` int NOT NULL,
  `id_proveedor` int NOT NULL,
  `cantidad` decimal(10,2) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `metodo_de_pago` enum('Efectivo','Transferencia') NOT NULL,
  `fecha` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_compra`),
  KEY `fk_compras_productos` (`id_producto`),
  KEY `fk_compras_proveedores` (`id_proveedor`),
  CONSTRAINT `fk_compras_productos` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_productos`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_compras_proveedores` FOREIGN KEY (`id_proveedor`) REFERENCES `proveedores` (`idproveedores`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `compras`
--

LOCK TABLES `compras` WRITE;
/*!40000 ALTER TABLE `compras` DISABLE KEYS */;
INSERT INTO `compras` VALUES (2,10,1,10.00,20000.00,'Efectivo','2025-10-01 12:25:46'),(3,10,1,2.00,2500.00,'Transferencia','2025-10-01 12:32:12'),(4,10,1,30.00,20000.00,'Efectivo','2025-10-01 13:15:21'),(5,7,1,7.00,300000.00,'Transferencia','2025-10-01 13:16:57'),(6,10,2,6.00,20000.00,'Transferencia','2025-10-04 12:10:09');
/*!40000 ALTER TABLE `compras` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `login_historial`
--

DROP TABLE IF EXISTS `login_historial`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `login_historial` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario` varchar(50) NOT NULL,
  `fecha` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=64 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `login_historial`
--

LOCK TABLES `login_historial` WRITE;
/*!40000 ALTER TABLE `login_historial` DISABLE KEYS */;
INSERT INTO `login_historial` VALUES (1,'DAVID','2025-10-01 15:59:42'),(2,'DAVID','2025-10-01 16:07:52'),(3,'LAUTARO','2025-10-01 16:10:36'),(4,'DAVID','2025-10-01 16:12:59'),(5,'DAVID','2025-10-01 19:59:08'),(6,'DAVID','2025-10-01 20:15:46'),(7,'DAVID','2025-10-01 20:41:00'),(8,'DAVID','2025-10-02 16:01:17'),(9,'DAVID','2025-10-02 16:06:22'),(10,'DAVID','2025-10-02 16:47:23'),(11,'JUAN','2025-10-02 16:49:43'),(12,'DAVID','2025-10-02 16:54:51'),(13,'DAVID','2025-10-03 11:45:38'),(14,'DAVID','2025-10-03 11:46:37'),(15,'DAVID','2025-10-03 11:51:06'),(16,'DAVID','2025-10-03 11:52:26'),(17,'DAVID','2025-10-03 12:40:41'),(18,'DAVID','2025-10-03 14:00:34'),(19,'DAVID','2025-10-03 14:01:49'),(20,'DAVID','2025-10-03 14:05:09'),(21,'DAVID','2025-10-03 14:13:50'),(22,'LAUTARO','2025-10-03 18:12:59'),(23,'DAVID','2025-10-03 18:14:47'),(24,'DAVID','2025-10-03 18:18:23'),(25,'DAVID','2025-10-03 18:27:17'),(26,'DAVID','2025-10-03 18:31:43'),(27,'DAVID','2025-10-03 18:33:20'),(28,'DAVID','2025-10-03 18:36:37'),(29,'DAVID','2025-10-03 18:40:32'),(30,'DAVID','2025-10-03 18:42:37'),(31,'DAVID','2025-10-03 19:35:10'),(32,'DAVID','2025-10-03 19:42:36'),(33,'DAVID','2025-10-03 19:54:15'),(34,'DAVID','2025-10-03 20:02:17'),(35,'DAVID','2025-10-03 20:03:48'),(36,'DAVID','2025-10-03 20:22:31'),(37,'DAVID','2025-10-04 01:26:55'),(38,'DAVID','2025-10-04 01:27:27'),(39,'DAVID','2025-10-04 14:10:30'),(40,'DAVID','2025-10-04 15:06:12'),(41,'DAVID','2025-10-05 03:51:29'),(42,'DAVID','2025-10-06 16:41:50'),(43,'DAVID','2025-10-06 16:49:14'),(44,'DAVID','2025-10-06 17:18:57'),(45,'DAVID','2025-10-06 17:20:11'),(46,'DAVID','2025-10-06 17:21:08'),(47,'DAVID','2025-10-06 17:22:42'),(48,'DAVID','2025-10-06 17:23:53'),(49,'DAVID','2025-10-06 17:40:29'),(50,'DAVID','2025-10-06 17:46:19'),(51,'DAVID','2025-10-06 17:49:55'),(52,'DAVID','2025-10-06 17:53:02'),(53,'DAVID','2025-10-06 17:58:07'),(54,'DAVID','2025-10-06 18:06:30'),(55,'LAUTARO','2025-10-06 18:19:51'),(56,'DAVID','2025-10-06 18:27:08'),(57,'DAVID','2025-10-06 18:41:29'),(58,'DAVID','2025-10-06 19:33:37'),(59,'DAVID','2025-10-06 19:54:38'),(60,'DAVID','2025-10-06 20:08:15'),(61,'DAVID','2025-10-10 18:25:43'),(62,'DAVID','2025-10-10 18:27:57'),(63,'DAVID','2025-10-13 22:19:11');
/*!40000 ALTER TABLE `login_historial` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `productos`
--

DROP TABLE IF EXISTS `productos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `productos` (
  `id_productos` int NOT NULL AUTO_INCREMENT,
  `nombre_producto` varchar(150) NOT NULL,
  `cantidad` float NOT NULL,
  `precio_unitario` float NOT NULL,
  `precio_mayorista` float NOT NULL,
  `tipo` varchar(100) NOT NULL,
  PRIMARY KEY (`id_productos`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `productos`
--

LOCK TABLES `productos` WRITE;
/*!40000 ALTER TABLE `productos` DISABLE KEYS */;
INSERT INTO `productos` VALUES (6,'lapiz',100,1000,700,'libreria'),(7,'teclado',10,50000,45000,'tecnologia'),(9,'LAPICERA',2000,500,450,'libreria'),(10,'VASOS',390,2500,1800,'vajilla');
/*!40000 ALTER TABLE `productos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `proveedores`
--

DROP TABLE IF EXISTS `proveedores`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `proveedores` (
  `idproveedores` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `cuit` varchar(100) NOT NULL,
  `tipo` varchar(100) NOT NULL,
  `telefono` varchar(100) NOT NULL,
  `categoria` varchar(100) NOT NULL,
  PRIMARY KEY (`idproveedores`)
) ENGINE=InnoDB AUTO_INCREMENT=428 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `proveedores`
--

LOCK TABLES `proveedores` WRITE;
/*!40000 ALTER TABLE `proveedores` DISABLE KEYS */;
INSERT INTO `proveedores` VALUES (1,'Ricki Blanco','20135674389','bostero','3412654907','mono'),(2,'Alberto Samid','2025467925','libreria','3412579008','Responsable Inscripto');
/*!40000 ALTER TABLE `proveedores` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recibos`
--

DROP TABLE IF EXISTS `recibos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recibos` (
  `id_recibos` int NOT NULL AUTO_INCREMENT,
  `producto` varchar(150) NOT NULL,
  `detalle` varchar(150) NOT NULL,
  `metodo_de_pago` varchar(100) NOT NULL,
  `fecha` datetime NOT NULL,
  `Tipo` varchar(150) NOT NULL,
  `Descuento` float DEFAULT NULL,
  PRIMARY KEY (`id_recibos`)
) ENGINE=InnoDB AUTO_INCREMENT=69 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recibos`
--

LOCK TABLES `recibos` WRITE;
/*!40000 ALTER TABLE `recibos` DISABLE KEYS */;
INSERT INTO `recibos` VALUES (21,'PAPA','Cliente: Juan | Cantidad: 100.0 | Total: 19000.00','Efectivo','2025-09-16 10:35:55','Recibo de Venta',5),(22,'PAPA','Cliente: Lautaro \n        Cantidad: 2.0 \n        Total: 400.00','Transferencia','2025-09-16 10:38:02','Recibo de Venta',0),(23,'ZANAHORIA','Cliente: Juan | Cantidad: 2000.0 | Total: 380000.00','Efectivo','2025-09-16 10:57:11','Recibo de Venta',5),(24,'LAPIZ','Cliente: Juan | Cantidad: 1.0 | Total: 1000.00','Efectivo','2025-09-17 09:32:01','Recibo de Venta',0),(25,'LAPIZ','Cliente: Juan | Cantidad: 10.0 | Total: 10000.00','Transferencia','2025-09-17 10:59:16','Recibo de Venta',0),(26,'TECLADO','Cliente: Peter | Cantidad: 10.0 | Total: 500000.00','Efectivo','2025-09-17 11:03:09','Recibo de Venta',0),(30,'6','Cliente: 46132234 \n          Cantidad: 9.0 \n          Total: 9000.00','Efectivo','2025-09-17 11:53:21','Recibo de Venta',0),(34,'6','Cliente: 46132234 \n          Cantidad: 9.0 \n          Total: 6300.00','Efectivo','2025-09-17 11:59:08','Recibo de Venta',0),(35,'VARIOS','LAPIZ x31.0 | TECLADO x2.0 | LAPICERA x200.0 | VASOS x100.0 | Total: 456950.00','Efectivo','2025-09-22 13:05:39','Recibo de Venta',5),(36,'VARIOS','LAPICERA x10.0 | VASOS x10.0 | TECLADO x1.0 | LAPIZ x10.0 | Total: 81000.00','Efectivo','2025-09-22 14:03:10','Recibo de Venta',10),(37,'VARIOS','LAPIZ x10.0 | VASOS x1.0 | TECLADO x1.0 | Total: 62500.00','Efecitvo','2025-09-23 08:50:31','Recibo de Venta',0),(38,'VARIOS','VASOS x1.0 | TECLADO x1.0 | Total: 52500.00','Efectivo','2025-09-23 17:22:26','Recibo de Venta',0),(39,'VARIOS','VASOS x1.0 | Total: 2500.00','Efectivo','2025-09-23 17:49:31','Recibo de Venta',0),(40,'VARIOS','TECLADO x1.0 | Total: 50000.00','Transferencia','2025-09-23 18:45:43','Recibo de Venta',0),(41,'VARIOS','VASOS x1.0 | Total: 2500.00','Efectivo','2025-09-24 11:40:24','Recibo de Venta',0),(42,'VARIOS','LAPIZ x8.0 | TECLADO x1.0 | Total: 58000.00','Efectivo','2025-09-29 16:44:22','Recibo de Venta',0),(43,'VARIOS','LAPIZ x2.0 | LAPICERA x8.0 | Total: 6000.00','Efectivo','2025-09-30 09:23:43','Recibo de Venta',0),(45,'VARIOS','VASOS x98.0 | Total: 245000.00','Efectivo','2025-10-01 12:41:24','Recibo de Venta',0),(48,'VARIOS','VASOS x32.0 | Total: 57600.00','Transferencia','2025-10-03 16:43:09','Recibo de Venta',0),(49,'VARIOS','VASOS x2.0 | Total: 3600.00','Transferencia','2025-10-03 16:54:38','Recibo de Venta',0),(50,'VARIOS','VASOS x10.0 | Total: 25000.00','Transferencia','2025-10-03 17:02:59','Recibo de Venta',0),(51,'VARIOS','VASOS x10.0 | Total: 25000.00','Transferencia','2025-10-03 17:04:36','Recibo de Venta',0),(52,'VARIOS','VASOS x10.0 | Total: 18000.00','Transferencia','2025-10-03 17:23:16','Recibo de Venta',0),(53,'VARIOS','VASOS x10.0 | Total: 18000.00','Transferencia','2025-10-04 12:09:01','Recibo de Venta',0),(54,'VARIOS','VASOS x10.0 | Total: 18000.00','Transferencia','2025-10-05 00:53:28','Recibo de Venta',0),(55,'VARIOS','VASOS x10.0 | Total: 18000.00','Efectivo','2025-10-06 13:49:34','Recibo de Venta',0),(56,'VARIOS','VASOS x5.0 | Total: 9000.00','Efectivo','2025-10-06 14:40:56','Recibo de Venta',0),(57,'VARIOS','TECLADO x1.0 | Total: 45000.00','Efectivo','2025-10-06 14:46:34','Recibo de Venta',0),(58,'VARIOS','TECLADO x2.0 | Total: 90000.00','Efectivo','2025-10-06 14:50:10','Recibo de Venta',0),(59,'VARIOS','VASOS x3.0 | TECLADO x2.0 | LAPIZ x2.0 | Total: 91960.00','Efectivo','2025-10-06 14:53:42','Recibo de Venta',5),(60,'VARIOS','TECLADO x2.0 | VASOS x1.0 | LAPICERA x1.0 | TECLADO x1.0 | Total: 137250.00','Efectivo','2025-10-06 14:58:55','Recibo de Venta',0),(61,'VARIOS','TECLADO x1.0 | VASOS x20.0 | LAPICERA x20.0 | Total: 85500.00','Transferencia','2025-10-06 15:07:23','Recibo de Venta',5),(62,'VARIOS','TECLADO x1.0 | VASOS x50.0 | Total: 128250.00','Transferencia','2025-10-06 15:20:43','Recibo de Venta',5),(63,'VARIOS','TECLADO x1.0 | VASOS x5.0 | LAPIZ x10.0 | Total: 100000.00','Transferencia','2025-10-06 15:28:29','Factura/Recibo',10),(64,'TECLADO','TECLADO x2.0 | Total: 98010.00','Transferencia','2025-10-06 15:29:38','Factura/Recibo',10),(65,'TECLADO','TECLADO x2.0 | Total: 108900.00','Transferencia','2025-10-06 15:41:57','Factura/Recibo',10),(66,'VARIOS','VASOS x96.0 | LAPIZ x58.0 | Total: 360580.00','Efectivo','2025-10-06 16:34:38','Recibo de Venta',0),(67,'VARIOS','TECLADO x5.0 | LAPICERA x761.0 | Total: 762905.00','Transferencia','2025-10-06 16:35:24','Factura/Recibo',0),(68,'VASOS','VASOS x10.0 | Total: 30250.00','Transferencia','2025-10-13 19:21:47','Factura/Recibo',0);
/*!40000 ALTER TABLE `recibos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuarios`
--

DROP TABLE IF EXISTS `usuarios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuarios` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario` varchar(100) NOT NULL,
  `contrasena` varchar(100) NOT NULL,
  `fecha` date NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios`
--

LOCK TABLES `usuarios` WRITE;
/*!40000 ALTER TABLE `usuarios` DISABLE KEYS */;
INSERT INTO `usuarios` VALUES (1,'JUAN','123','2025-09-24');
/*!40000 ALTER TABLE `usuarios` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ventas`
--

DROP TABLE IF EXISTS `ventas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ventas` (
  `idventa` int NOT NULL AUTO_INCREMENT,
  `producto` varchar(100) NOT NULL,
  `monto` float NOT NULL,
  `cantidad` float NOT NULL,
  `metodo_de_pago` varchar(100) NOT NULL,
  `cliente` varchar(100) NOT NULL,
  `descuento` float DEFAULT NULL,
  `fecha` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`idventa`)
) ENGINE=InnoDB AUTO_INCREMENT=69 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ventas`
--

LOCK TABLES `ventas` WRITE;
/*!40000 ALTER TABLE `ventas` DISABLE KEYS */;
INSERT INTO `ventas` VALUES (1,'coca',1800,3,'efectivo','Juan',0,'2025-09-15 14:06:56'),(2,'tela',4500.5,5.1,'credito','Juan',0,'2025-09-15 14:06:56'),(3,'PAPA',40000,200,'Efectivo','Lautaro',0,'2025-09-15 14:06:56'),(4,'LAPIZ',100000,100,'Transferencia','David',0,'2025-09-15 14:06:56'),(5,'LAPIZ',7000,10,'Efectivo','Juan',0,'2025-09-15 14:06:56'),(6,'PAPA',1800,10,'Efectivo','Lautaro',10,'2025-09-15 14:06:56'),(7,'PAPA',2000,20,'Efectivo','Lautaro',0,'2025-09-15 14:06:56'),(8,'PAPA',60000,300,'Efectivo','Lautaro',0,'2025-09-15 14:06:56'),(9,'PAPA',40000,200,'Efectivo','Lautaro',0,'2025-09-15 14:06:56'),(10,'PAPA',54000,270,'Efectivo','Lautaro',0,'2025-09-15 14:06:56'),(11,'LAPIZ',10000,10,'Transferencia','David',0,'2025-09-15 14:14:26'),(13,'PAPA',20000,100,'Efectivo','Lautaro',0,'2025-09-15 18:42:11'),(14,'LAPIZ',20000,20,'Efectivo','Lautaro',0,'2025-09-15 18:43:24'),(15,'PAPA',20000,100,'Efectivo','David',0,'2025-09-15 18:47:59'),(16,'PAPA',20000,100,'Efectivo','David',0,'2025-09-15 18:53:46'),(17,'PAPA',2000,10,'Efectivo','David',0,'2025-09-15 18:57:27'),(18,'PAPA',134000,670,'Efectivo','Juan',0,'2025-09-15 19:02:19'),(19,'PAPA',2000,10,'Efectivo','David',0,'2025-09-15 19:06:33'),(20,'PAPA',45000,500,'Transferencia','Juan',10,'2025-09-15 19:16:10'),(21,'PAPA',19000,100,'Efectivo','Juan',5,'2025-09-16 10:35:55'),(22,'PAPA',400,2,'Transferencia','Lautaro',0,'2025-09-16 10:38:02'),(23,'ZANAHORIA',380000,2000,'Efectivo','Juan',5,'2025-09-16 10:57:11'),(24,'LAPIZ',1000,1,'Efectivo','Juan',0,'2025-09-17 09:32:01'),(25,'LAPIZ',10000,10,'Transferencia','Juan',0,'2025-09-17 10:59:16'),(26,'TECLADO',500000,10,'Efectivo','Peter',0,'2025-09-17 11:03:09'),(30,'6',9000,9,'Efectivo','46132234',0,'2025-09-17 11:53:21'),(34,'6',6300,9,'Efectivo','46132234',0,'2025-09-17 11:59:08'),(35,'VARIOS',456950,0,'Efectivo','Juan',5,'2025-09-22 13:05:39'),(36,'VARIOS',81000,0,'Efectivo','Lautaro',10,'2025-09-22 14:03:10'),(37,'VARIOS',62500,0,'Efecitvo','Juan',0,'2025-09-23 08:50:31'),(38,'VARIOS',52500,0,'Efectivo','Juan',0,'2025-09-23 17:22:26'),(39,'VARIOS',2500,0,'Efectivo','46132234',0,'2025-09-23 17:49:30'),(40,'VARIOS',50000,0,'Transferencia','46132234',0,'2025-09-23 18:45:43'),(41,'VARIOS',2500,0,'Efectivo','Juan',0,'2025-09-24 11:40:24'),(42,'VARIOS',58000,0,'Efectivo','46132234',0,'2025-09-29 16:44:22'),(43,'VARIOS',6000,0,'Efectivo','46132234',0,'2025-09-30 09:23:43'),(44,'VARIOS',245000,0,'Efectivo','45638405',0,'2025-10-01 12:33:29'),(45,'VARIOS',245000,0,'Efectivo','46132234',0,'2025-10-01 12:41:24'),(46,'VARIOS',57600,0,'Transferencia','46132234',0,'2025-10-03 16:35:42'),(47,'VARIOS',57600,0,'Transferencia','46132234',0,'2025-10-03 16:35:50'),(48,'VARIOS',57600,0,'Transferencia','46132234',0,'2025-10-03 16:43:09'),(49,'VARIOS',3600,0,'Transferencia','46132234',0,'2025-10-03 16:54:38'),(50,'VARIOS',25000,0,'Transferencia','46132234',0,'2025-10-03 17:02:59'),(51,'VARIOS',25000,0,'Transferencia','46132234',0,'2025-10-03 17:04:36'),(52,'VASOS',18000,10,'Efectivo','46132234',0,'2025-10-03 17:23:16'),(53,'VASOS',18000,10,'Efectivo','46132234',0,'2025-10-04 12:09:01'),(54,'VASOS',18000,10,'Efectivo','46132234',0,'2025-10-05 00:53:28'),(55,'VASOS',18000,10,'Efectivo','46132234',0,'2025-10-06 13:49:34'),(56,'VASOS',9000,5,'Efectivo','Lautaro',0,'2025-10-06 14:40:56'),(57,'TECLADO',45000,1,'Efectivo','Lautaro',0,'2025-10-06 14:46:34'),(58,'TECLADO',90000,2,'Efectivo','David',0,'2025-10-06 14:50:10'),(59,'VARIOS',91960,0,'Efectivo','Lautaro',5,'2025-10-06 14:53:42'),(60,'VARIOS',137250,0,'Efectivo','Lautaro',0,'2025-10-06 14:58:55'),(61,'VARIOS',85500,0,'Efectivo','Lautaro',5,'2025-10-06 15:07:23'),(62,'VARIOS',128250,0,'Transferencia','46132234',5,'2025-10-06 15:20:43'),(63,'VARIOS',100000,0,'Transferencia','46132234',10,'2025-10-06 15:28:29'),(64,'TECLADO',98010,2,'Transferencia','46132234',10,'2025-10-06 15:29:38'),(65,'TECLADO',108900,2,'Transferencia','Lautaro',10,'2025-10-06 15:41:57'),(66,'VARIOS',360580,0,'Efectivo','Lautaro',0,'2025-10-06 16:34:38'),(67,'VARIOS',762905,0,'Transferencia','46132234',0,'2025-10-06 16:35:24'),(68,'VASOS',30250,10,'Transferencia','46132234',0,'2025-10-13 19:21:47');
/*!40000 ALTER TABLE `ventas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'bazar'
--

--
-- Dumping routines for database 'bazar'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-10-20 13:41:56
