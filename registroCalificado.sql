USE `autoevaluacion 7`;

CREATE TABLE IF NOT EXISTS `registro_calificado` (
  `idRegistro` int(11) NOT NULL AUTO_INCREMENT,
  `codigoRegistro` varchar(50) NOT NULL,
  `idPrograma_FK` int(11) NOT NULL,
  `fechaInicio` date NOT NULL,
  `fechaFin` date NOT NULL,
  `fechaRenovacion` date DEFAULT NULL,
  `fechaPrimeraAutoevaluacion` date DEFAULT NULL,
  `fechaSegundaAutoevaluacion` date DEFAULT NULL,
  PRIMARY KEY (`idRegistro`),
  KEY `FK_registro_calificado_programas_formacion` (`idPrograma_FK`),
  CONSTRAINT `FK_registro_calificado_programas_formacion` FOREIGN KEY (`idPrograma_FK`) REFERENCES `programas_formacion` (`idPrograma`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;