# MyPetsFriends - ERP Veterinario

## Descripción del proyecto

MyPetsFriends es un sistema ERP desarrollado para gestionar las principales operaciones administrativas y comerciales de una clínica veterinaria.

El proyecto utiliza Odoo Community 20.0, PostgreSQL y Docker para proporcionar un entorno centralizado de gestión de clientes, proveedores, productos, servicios, inventario, ventas y facturación.

Además, se desarrolló un módulo personalizado de **Cuentas por Cobrar (CxC)** que permite consultar las facturas pendientes, realizar seguimiento de las deudas de los clientes, visualizar indicadores financieros y exportar reportes a Excel.

## Tecnologías utilizadas

- **Odoo Community 20.0:** plataforma ERP.
- **PostgreSQL 16:** sistema de gestión de bases de datos.
- **Docker:** ejecución de los servicios mediante contenedores.
- **Docker Compose:** administración de los contenedores.
- **Python:** desarrollo de la lógica del módulo personalizado.
- **XML:** configuración de vistas, menús y seguridad.
- **JavaScript:** funcionamiento interactivo del dashboard.
- **Git y GitHub:** control de versiones y almacenamiento del código.

## Módulos instalados

- Contactos.
- Ventas.
- Inventario.
- Facturación.
- Calendario.
- MyPetsFriends - Cuentas por Cobrar (módulo personalizado).

## Información registrada

Se realizó la carga inicial de información mediante archivos CSV:

| Archivo | Registros |
|---|---:|
| propietarios.csv | 15 |
| proveedores.csv | 5 |
| productos.csv | 30 |
| **Total** | **50** |

También se configuraron cinco servicios veterinarios:

- Consulta veterinaria.
- Vacunación.
- Baño para mascotas.
- Desparasitación.
- Cirugía veterinaria.

## Funcionalidades principales del ERP

### Gestión de contactos

Permite registrar y consultar la información de los propietarios de las mascotas y de los proveedores de la veterinaria.

### Gestión de productos y servicios

Permite administrar los productos comercializados por la clínica, así como los servicios veterinarios disponibles.

### Control de inventario

Permite consultar las existencias de productos y registrar los movimientos de inventario relacionados con las operaciones comerciales.

### Ventas y facturación

Permite registrar ventas, generar facturas y consultar el estado de pago de las operaciones realizadas.

## Módulo personalizado: Cuentas por Cobrar

Se desarrolló el módulo **MyPetsFriends - Cuentas por Cobrar**, orientado al seguimiento y control de las facturas pendientes de pago.

### Indicadores financieros

El dashboard presenta seis indicadores:

1. **Total por cobrar:** importe total de los saldos pendientes.
2. **Total vencido:** importe de las facturas que superaron su fecha de vencimiento.
3. **Por vencer:** importe de las facturas pendientes que todavía no han vencido.
4. **Facturas pendientes:** cantidad de facturas que mantienen un saldo.
5. **Clientes con saldo:** cantidad de clientes que mantienen deudas pendientes.
6. **Días promedio de mora:** promedio de días de retraso de las facturas vencidas.

Los indicadores se actualizan de acuerdo con los filtros aplicados.

### Vistas de consulta

El módulo dispone de tres vistas:

- **Detalle por factura:** muestra información individual de cada factura, cliente, vendedor, fechas, total, saldo pendiente y estado.
- **Agrupación por cliente:** organiza las facturas y los saldos pendientes de acuerdo con cada cliente.
- **Agrupación por vendedor:** permite consultar las facturas y los importes pendientes asociados a cada vendedor.

### Filtros disponibles

El reporte permite filtrar información por:

- Cliente o documento.
- Vendedor.
- Estado de la factura.
- Fecha de emisión desde y hasta.
- Fecha de vencimiento desde y hasta.
- Moneda.

También incluye opciones para aplicar filtros, limpiarlos y actualizar el reporte.

### Exportación a Excel

El módulo permite exportar la información a un archivo Excel, respetando la vista seleccionada y los filtros aplicados.

### Seguridad y perfiles de usuario

Se configuraron perfiles de acceso para controlar la información financiera:

| Perfil | Acceso |
|---|---|
| Administrador | Acceso administrativo al módulo. |
| Gerente de Cuentas por Cobrar | Consulta y gestión del reporte financiero. |
| Vendedor de Cuentas por Cobrar | Consulta únicamente sus propias facturas. |
| Facturación y Caja | Acceso a las funcionalidades financieras correspondientes. |
| Veterinario | Sin acceso al módulo de Cuentas por Cobrar. |

Las restricciones se aplican también en el servidor, no solamente mediante la visibilidad de los menús.

## Pruebas realizadas

Se preparó un conjunto de datos para comprobar el funcionamiento del módulo:

- 12 facturas de prueba.
- Facturas pagadas.
- Facturas con pagos parciales.
- Facturas pendientes de pago.
- Facturas vencidas.
- Facturas por vencer.
- Diferentes clientes y vendedores.

Se verificaron los indicadores, las tres vistas, los filtros, la exportación a Excel y las restricciones de acceso de los distintos perfiles.

El archivo `csv/facturas_cxc_9_para_importar.csv` contiene datos de prueba para facilitar la carga de facturas.

## Flujo de venta comprobado

Se realizó una prueba de venta utilizando los siguientes datos:

- Cliente: Carlos Mendoza.
- Producto: Alimento para perro adulto 3 kg.
- Cantidad: 2 unidades.
- Precio unitario: S/45.00.
- Subtotal: S/90.00.
- IGV: S/16.20.
- Total: S/106.20.

Se comprobó la entrega del producto, la actualización del inventario, la generación de la factura y el registro del pago de prueba.

## Inventario

Se registraron cantidades iniciales para cinco productos.

Después de validar la entrega de dos unidades de alimento para perro adulto de 3 kg, el inventario pasó de 20 a 18 unidades.

## Instalación y ejecución

### Requisitos

- Windows.
- Docker Desktop.
- Docker Compose.
- Git.
- Visual Studio Code (recomendado).

### Clonar el repositorio

```bash
git clone https://github.com/nikoTM02/MyPetsFriends.git
```

Ingresar a la carpeta:

```bash
cd MyPetsFriends
```

### Configurar las variables de entorno

Crear el archivo `.env` en la raíz del proyecto y configurar las variables requeridas por `docker-compose.yml`.

Este archivo contiene información de configuración y credenciales, por lo que no debe publicarse en GitHub.

### Descargar las imágenes

```bash
docker compose pull
```

### Iniciar los servicios

```bash
docker compose up -d
```

### Comprobar los contenedores

```bash
docker compose ps
```

### Acceder a Odoo

Abrir el siguiente enlace en el navegador:

```text
http://localhost:8069
```

Para utilizar la información de prueba y el módulo personalizado, se debe contar con la base de datos del proyecto y tener instalado el módulo MyPetsFriends - Cuentas por Cobrar.

## Copias de seguridad

Se realizó una copia de seguridad de PostgreSQL utilizando `pg_dump` en formato personalizado.

El respaldo actualizado de la base de datos se almacena localmente en:

```text
backups/mypetsfriends_cxc_backup.dump
```

Los respaldos se mantienen fuera del repositorio de GitHub para evitar publicar archivos de gran tamaño y datos de la base de datos.

## Estructura del proyecto

```text
MyPetsFriends/
│
├── addons/
│   └── mypetsfriends_cxc/
│       ├── models/
│       ├── security/
│       ├── static/
│       │   └── src/
│       │       ├── js/
│       │       └── xml/
│       ├── views/
│       ├── wizard/
│       ├── __init__.py
│       └── __manifest__.py
│
├── backups/
├── config/
├── csv/
├── screenshots/
│
├── .env
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Evidencias

La carpeta `screenshots/` contiene capturas de las funcionalidades principales del ERP:

- Contactos.
- Productos.
- Servicios veterinarios.
- Inventario.
- Orden de venta.
- Entrega de productos.
- Facturación.
- Pagos.
- Reportes.

## Consideraciones

Este proyecto utiliza los módulos estándar de Odoo Community adaptados al contexto de una clínica veterinaria.

Las funcionalidades veterinarias especializadas, como historias clínicas de mascotas y registros de vacunación, pueden requerir módulos adicionales o desarrollo personalizado.

El módulo de Cuentas por Cobrar complementa las funcionalidades estándar mediante un dashboard personalizado para el seguimiento de las facturas y los saldos pendientes.

## Repositorio

Código fuente del proyecto:

https://github.com/nikoTM02/MyPetsFriends

## Autor

Proyecto académico: **MyPetsFriends - ERP Veterinario**.