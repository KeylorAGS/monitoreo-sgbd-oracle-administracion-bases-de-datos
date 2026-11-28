from data.connection import ejecutar_consulta

SQL_USUARIOS = """
    SELECT
        username            AS usuario,
        account_status       AS estado_cuenta,
        created              AS fecha_creacion,
        last_login           AS ultimo_login,
        default_tablespace   AS tablespace_por_defecto,
        profile              AS perfil,
        oracle_maintained    AS mantenido_por_oracle
    FROM dba_users
    ORDER BY username
"""

SQL_NOMBRES_USUARIO = """
    SELECT username AS usuario
    FROM dba_users
    ORDER BY username
"""

SQL_ROLES_DISPONIBLES = """
    SELECT
        role                    AS rol,
        password_required        AS requiere_password,
        authentication_type      AS tipo_autenticacion
    FROM dba_roles
    ORDER BY role
"""

SQL_ROLES_DE_USUARIO = """
    SELECT
        grantee        AS usuario,
        granted_role    AS rol_otorgado,
        admin_option    AS con_admin_option,
        default_role    AS rol_por_defecto
    FROM dba_role_privs
    WHERE grantee = :usuario
    ORDER BY granted_role
"""

SQL_OTORGADOS_DISPONIBLES = """
    SELECT username AS nombre, 'USUARIO' AS tipo
    FROM dba_users
    UNION ALL
    SELECT role AS nombre, 'ROL' AS tipo
    FROM dba_roles
    ORDER BY tipo, nombre
"""

SQL_PRIVILEGIOS_SISTEMA = """
    SELECT
        grantee        AS otorgado_a,
        privilege       AS privilegio,
        admin_option    AS con_admin_option
    FROM dba_sys_privs
    WHERE grantee = :grantee
    ORDER BY privilege
"""

SQL_PRIVILEGIOS_OBJETOS = """
    SELECT
        grantee      AS otorgado_a,
        owner         AS esquema,
        table_name    AS objeto,
        privilege     AS privilegio,
        grantable     AS puede_otorgar
    FROM dba_tab_privs
    WHERE grantee = :grantee
    ORDER BY privilege
"""

SQL_OBJETOS_INVALIDOS = """
    SELECT
        owner              AS esquema,
        object_name         AS nombre_objeto,
        object_type         AS tipo_objeto,
        last_ddl_time       AS fecha_ultimo_ddl
    FROM dba_objects
    WHERE status = 'INVALID'
      AND owner NOT IN ('SYS', 'SYSTEM')
    ORDER BY last_ddl_time DESC
"""

SQL_ERRORES_OBJETO = """
    SELECT
        line        AS linea,
        position     AS posicion,
        text         AS texto_error
    FROM dba_errors
    WHERE owner = :esquema
      AND name = :nombre_objeto
    ORDER BY sequence
"""


def obtener_usuarios():
    return ejecutar_consulta(SQL_USUARIOS)


def obtener_nombres_usuario():
    return ejecutar_consulta(SQL_NOMBRES_USUARIO)


def obtener_roles_disponibles():
    return ejecutar_consulta(SQL_ROLES_DISPONIBLES)


def obtener_roles_de_usuario(usuario: str):
    return ejecutar_consulta(SQL_ROLES_DE_USUARIO, {"usuario": usuario})


def obtener_otorgados_disponibles():
    return ejecutar_consulta(SQL_OTORGADOS_DISPONIBLES)


def obtener_privilegios_sistema(grantee: str):
    return ejecutar_consulta(SQL_PRIVILEGIOS_SISTEMA, {"grantee": grantee})


def obtener_privilegios_objetos(grantee: str):
    return ejecutar_consulta(SQL_PRIVILEGIOS_OBJETOS, {"grantee": grantee})


def obtener_objetos_invalidos():
    return ejecutar_consulta(SQL_OBJETOS_INVALIDOS)


def obtener_errores_objeto(esquema: str, nombre_objeto: str):
    return ejecutar_consulta(SQL_ERRORES_OBJETO, {"esquema": esquema, "nombre_objeto": nombre_objeto})
