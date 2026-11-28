# Sistema de Monitoreo, Administración y Auditoría de SGBD

Proyecto integrador del curso EIF402 – Administración de Bases de Datos
(Universidad Nacional, Escuela de Informática, II Ciclo 2026).
Caso de estudio: **DataSolutions Costa Rica S.A.**

## Descripción

Aplicación web que apoya al administrador de bases de datos (DBA) en el
monitoreo, la administración y el mantenimiento preventivo de una
instancia **Oracle Database**. Toda la información se obtiene mediante
consultas administrativas reales ejecutadas sobre el SGBD (sin datos
simulados) y se presenta con tablas, indicadores y gráficos.

### Módulos

| # | Módulo | Qué permite | Fuentes principales |
|---|---|---|---|
| 1 | Estado de la instancia | Servidor, instancia, versión, estado, uptime, memoria SGA/PGA, bases de datos | `V$INSTANCE`, `V$DATABASE`, `V$VERSION`, `V$SGAINFO`, `V$PGASTAT`, `V$PDBS` |
| 2 | Monitoreo de rendimiento | Consultas de mayor consumo, tiempo promedio, sesiones activas y bloqueadas, CPU/memoria | `V$SQLAREA`, `V$SESSION`, `V$PROCESS`, `V$SESSTAT` |
| 3 | Gestión del almacenamiento | Tablespaces, tamaño de la BD, archivos de datos, objetos más grandes, crecimiento | `DBA_DATA_FILES`, `DBA_FREE_SPACE`, `DBA_SEGMENTS`, tabla propia `crecimiento_bd` |
| 4 | Respaldo y recuperación | Último respaldo exitoso, tipo, estado, historial e interpretación de riesgo | `V$RMAN_BACKUP_JOB_DETAILS`, `V$BACKUP_SET` |
| 5 | Auditoría | Usuarios, roles, privilegios y objetos inválidos con sus errores | `DBA_USERS`, `DBA_ROLE_PRIVS`, `DBA_SYS_PRIVS`, `DBA_OBJECTS`, `DBA_ERRORS` |
| 6 | Mantenimiento preventivo | Detección de objetos inválidos, recálculo de estadísticas y recompilación | `DBA_OBJECTS`, `DBMS_STATS`, `ALTER ... COMPILE` |

### Tecnologías

- **Python** y **Streamlit** (interfaz web: páginas, tablas, gráficos).
- **python-oracledb** (`oracledb`) en **modo thin**: no requiere Oracle Instant Client.
- **Oracle Database XE** en configuración multitenant: CDB root `XE` y PDB `XEPDB1`.
- **pandas** y **plotly** para procesar y graficar los resultados.

### Integrantes

Según el historial de Git y la bitácora del proyecto:

| Integrante | Usuario Git | Aporte principal |
|---|---|---|
| Keilor Vargas Segura | `KeylorAGS` | Estructura base, Módulos 3 y 4, conexión al CDB root |
| Dorian Vásquez Solís | `Dorian` | `connection.py` y avance inicial del Módulo 1 |
| Dave Navarro Madrigal | `DaveNavarro20` | Módulo 2 (rendimiento) |
| Ezequiel Ulloa | `Ezequiel Ulloa` | Módulo 5 (auditoría) y script de creación de usuarios |
| Keneth Jara Herrera | `keneth023` | Módulo 6 (mantenimiento preventivo) |

## Arquitectura

Tres capas con responsabilidades separadas:

```
pages/N_Modulo.py → business/modulo_service.py → data/repository/modulo_repository.py → data/connection.py → Oracle
 (interfaz, gráficos)   (procesa e interpreta)        (SQL de consulta)                   (conexiones)
```

**Decisión de diseño – dos conexiones.** Los Módulos 1, 2, 3, 5 y 6 se
conectan al PDB (`XEPDB1`) con el usuario local `app_dbmonitor`. El
Módulo 4 usa una segunda conexión al CDB root (`XE`) con el usuario común
`C##APP_BACKUP`, porque los respaldos con RMAN se registran a nivel de todo
el contenedor y `V$RMAN_BACKUP_JOB_DETAILS` no es visible desde una sesión
dentro del PDB.

## Requisitos previos

- **Python 3.10 o superior.**
- **Oracle Database XE** instalado y en ejecución, con el listener activo y
  el PDB `XEPDB1` abierto en modo `READ WRITE`. Se verifica con:

  ```sql
  SELECT name, open_mode FROM v$pdbs;
  ```

  Si aparece `MOUNTED`, abrirlo con `ALTER PLUGGABLE DATABASE XEPDB1 OPEN;`.

- No se necesita Oracle Instant Client (el driver corre en modo thin).

## Instalación paso a paso

Los comandos de SQL*Plus se ejecutan **desde la carpeta raíz del proyecto**
(para que funcionen las rutas `database/scripts/...`).

### 1. Crear los usuarios de Oracle

Antes de ejecutarlo, **editar `00_crear_usuarios.sql` y cambiar las dos
contraseñas de ejemplo** (`CambiarEstaClave_1` y `CambiarEstaClave_2`).

```
sqlplus / as sysdba "@database/scripts/00_crear_usuarios.sql"
```

Crea `C##APP_BACKUP` en el CDB root (Módulo 4) y `app_dbmonitor` en el PDB
(resto de módulos). Al terminar, escribir `EXIT;`.

### 2. Otorgar los permisos de cada módulo

```
sqlplus / as sysdba
```

Ya dentro de SQL*Plus:

```sql
ALTER SESSION SET CONTAINER = XEPDB1;
@database/scripts/01_permisos_dba.sql
@database/scripts/permisos_modulo3_modulo4.sql
EXIT;
```

Los scripts de los Módulos 5 y 6 cambian de contenedor por sí mismos y
terminan con `EXIT`, así que se ejecutan cada uno en su propia llamada:

```
sqlplus / as sysdba "@database/scripts/03_permisos_modulo5.sql"
sqlplus / as sysdba "@database/scripts/04_permisos_modulo6.sql"
```

### 3. Crear la tabla de historial de crecimiento (Módulo 3)

Conectado al PDB como `app_dbmonitor` (la tabla debe quedar en su esquema):

```
sqlplus app_dbmonitor@localhost:1521/XEPDB1 "@database/scripts/02_historial_crecimiento_tabla.sql"
```

### 4. Crear el entorno virtual e instalar dependencias (PowerShell)

```powershell
py -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 5. Configurar las variables de entorno

```powershell
copy .env.example .env
```

Editar `.env` con los valores reales: usuario y clave de `app_dbmonitor` con
el DSN del PDB (`ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`), y usuario y
clave de `C##APP_BACKUP` con el DSN del CDB root (`ORACLE_BACKUP_USER`,
`ORACLE_BACKUP_PASSWORD`, `ORACLE_DSN_ROOT`). `.env.example` indica cuáles
variables lee realmente la aplicación.

### 6. Ejecutar la aplicación

```powershell
streamlit run app.py
```

Se abre en **http://localhost:8501**. La página de inicio muestra el estado
de ambas conexiones (PDB y CDB root); si alguna falla, indica qué revisar.

## Seguridad de credenciales

- El archivo `.env` está en `.gitignore` y **nunca** debe subirse al repositorio.
- Las contraseñas que aparecen en `.env.example` y en `00_crear_usuarios.sql`
  son solo marcadores de posición.
- Si una contraseña real llega a subirse, debe **cambiarse en Oracle**
  (`ALTER USER ... IDENTIFIED BY ...`) y actualizarse en el `.env` de cada
  integrante.

## Respaldos con RMAN (Módulo 4)

El Módulo 4 necesita al menos un respaldo registrado por RMAN; si no hay
ninguno, muestra mensajes informativos en lugar de datos.

Oracle XE trabaja por defecto en modo **`NOARCHIVELOG`**. En ese modo
`BACKUP DATABASE` **falla con la base abierta** (`RMAN-06149`). Para generar
un respaldo de prueba hay dos opciones:

**Opción A – respaldo en frío** (montar la base, respaldar y volver a abrir):

```
rman target /
RMAN> SHUTDOWN IMMEDIATE;
RMAN> STARTUP MOUNT;
RMAN> BACKUP DATABASE;
RMAN> ALTER DATABASE OPEN;
```

**Opción B – activar ARCHIVELOG una vez** y respaldar con la base abierta:

```
RMAN> SHUTDOWN IMMEDIATE;
RMAN> STARTUP MOUNT;
RMAN> ALTER DATABASE ARCHIVELOG;
RMAN> ALTER DATABASE OPEN;
RMAN> BACKUP DATABASE;
```

## Demostración del Módulo 6 (opcional)

`database/scripts/05_demo_objetos_invalidos.sql` crea un procedimiento
inválido real para mostrar la detección y la recompilación. Requiere un
permiso adicional que no forma parte de los scripts de permisos, porque solo
se necesita para la demostración. Conectado como `SYS AS SYSDBA`:

```sql
ALTER SESSION SET CONTAINER = XEPDB1;
GRANT CREATE PROCEDURE TO app_dbmonitor;
```

Los pasos de la demostración están en el encabezado del propio script.

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| **ORA-12541** (no listener) | El listener no está activo o el puerto del DSN es incorrecto. | Verificar con `lsnrctl status` y que el puerto coincida con `ORACLE_DSN` / `ORACLE_DSN_ROOT`. |
| **ORA-12514** (service_name desconocido) | El service name no existe o el PDB está cerrado. | Revisar `SELECT name, open_mode FROM v$pdbs;` y corregir el DSN. |
| **ORA-01017** (usuario/clave inválidos) | Credenciales incorrectas en `.env` o usuario sin crear. | Revisar `.env` y confirmar que `00_crear_usuarios.sql` se ejecutó. |
| **ORA-00942** (tabla o vista no existe) | Faltan permisos sobre la vista. | Ejecutar los scripts de permisos del paso 2; para el Módulo 4 verificar los `GRANT` de `C##APP_BACKUP`. |
| **ORA-01031** al crear `crecimiento_bd` | Faltan `CREATE TABLE` o `CREATE SEQUENCE` (la columna `IDENTITY` crea una secuencia). | Ejecutar `permisos_modulo3_modulo4.sql` como DBA en `XEPDB1`. |
| **ORA-01031** al recompilar una vista (Módulo 6) | Las vistas de otros esquemas requieren `ALTER ANY TABLE`, que no se otorga a propósito. | Ver los comentarios de `04_permisos_modulo6.sql`. |
| **RMAN-06149** | `BACKUP DATABASE` con la base abierta en `NOARCHIVELOG`. | Ver la sección *Respaldos con RMAN*. |
| **ModuleNotFoundError** | El entorno virtual no está activado o faltan dependencias. | Confirmar que el prompt muestre `(venv)`; si no, activar y ejecutar `pip install -r requirements.txt`. |

## Estructura del repositorio

```
proyecto/
├── app.py                      # Página de inicio y estado de las conexiones
├── pages/                      # Capa de presentación (una página por módulo)
├── business/                   # Capa de lógica de negocio
├── data/                       # Capa de acceso a datos (conexión + repositorios)
├── database/
│   ├── scripts/                # Usuarios, permisos y objetos de apoyo
│   ├── procedures/             # PL/SQL propio del grupo
│   └── queries/                # Consultas SQL documentadas por módulo
├── docs/                       # Documentación técnica y manuales
├── tests/evidencias/           # Evidencias de las pruebas realizadas
├── presentacion/               # Presentación final
└── bitacora/                   # Registro de avances
```
