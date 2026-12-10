import math
import os
import sys
import numpy as np

# Tolerancias globales
TOL = 0.001
TOL_DET = 1e-12


class ErrorCercha(Exception):
    """Excepción personalizada para detener el análisis ante errores de validación o estabilidad."""
    pass


def leer_cercha(ruta):
    """
    Lee el archivo de texto de la cercha y extrae las matrices NODOS y BARRAS.
    Ignora líneas vacías y salta la cabecera inmediatamente posterior a cada etiqueta.
    """
    if not os.path.exists(ruta):
        raise ErrorCercha(f"No se encontró el archivo '{ruta}'.")

    with open(ruta, "r", encoding="utf-8") as f:
        lineas = [linea.strip() for linea in f if linea.strip()]

    idx_nudos = -1
    idx_barras = -1

    for i, linea in enumerate(lineas):
        if linea == "*NUDOS":
            idx_nudos = i
        elif linea == "*BARRAS":
            idx_barras = i

    if idx_nudos == -1 or idx_barras == -1:
        raise ErrorCercha("Falta una o ambas etiquetas obligatorias (*NUDOS, *BARRAS).")

    # Determinar rangos de lectura según el orden en que aparezcan las etiquetas
    if idx_nudos < idx_barras:
        raw_nudos = lineas[idx_nudos + 2 : idx_barras]
        raw_barras = lineas[idx_barras + 2 :]
    else:
        raw_barras = lineas[idx_barras + 2 : idx_nudos]
        raw_nudos = lineas[idx_nudos + 2 :]

    if not raw_nudos or not raw_barras:
        raise ErrorCercha("Las secciones *NUDOS o *BARRAS están vacías o sin cabecera.")

    try:
        nodos_lista = []
        for fila in raw_nudos:
            partes = fila.split()
            nodos_lista.append([float(val) for val in partes])
        NODOS = np.array(nodos_lista, dtype=float)

        barras_lista = []
        for fila in raw_barras:
            partes = fila.split()
            barras_lista.append([float(val) for val in partes])
        BARRAS = np.array(barras_lista, dtype=float)
    except ValueError:
        raise ErrorCercha("Formato numérico inválido en los datos de nudos o barras.")

    return NODOS, BARRAS


def validar(NODOS, BARRAS, tol=TOL):
    """
    Valida dimensiones, consecutividad de IDs, condiciones de apoyo,
    conectividad, superposición de nudos, longitud mínima y duplicidad de barras.
    """
    # 1. Dimensiones
    if NODOS.ndim != 2 or NODOS.shape[1] != 7:
        raise ErrorCercha("La matriz NODOS debe tener exactamente 7 columnas.")
    if BARRAS.ndim != 2 or BARRAS.shape[1] != 3:
        raise ErrorCercha("La matriz BARRAS debe tener exactamente 3 columnas.")

    j = NODOS.shape[0]
    m = BARRAS.shape[0]

    if j < 2 or m < 1:
        raise ErrorCercha(f"Dimensiones insuficientes (j={j}, m={m}). Se requiere j>=2 y m>=1.")

    # 2. IDs de nudos consecutivos 1..j
    ids_nudos = NODOS[:, 0]
    if not np.all(ids_nudos == np.floor(ids_nudos)) or not np.array_equal(ids_nudos.astype(int), np.arange(1, j + 1)):
        raise ErrorCercha("Los IDs de los nudos deben ser enteros consecutivos de 1 a j.")

    # 3. IDs de barras consecutivos 1..m
    ids_barras = BARRAS[:, 0]
    if not np.all(ids_barras == np.floor(ids_barras)) or not np.array_equal(ids_barras.astype(int), np.arange(1, m + 1)):
        raise ErrorCercha("Los IDs de las barras deben ser enteros consecutivos de 1 a m.")

    # 4. ApoyoX y ApoyoY solo 0 o 1
    apoyos = NODOS[:, 5:7]
    if not np.all(np.isin(apoyos, [0.0, 1.0])):
        raise ErrorCercha("Los valores de ApoyoX y ApoyoY deben ser estrictamente 0 o 1.")

    # 5. N1 y N2 enteros, entre 1 y j, y N1 distinto de N2
    n1_col = BARRAS[:, 1]
    n2_col = BARRAS[:, 2]
    if not (np.all(n1_col == np.floor(n1_col)) and np.all(n2_col == np.floor(n2_col))):
        raise ErrorCercha("Los nudos extremos N1 y N2 de las barras deben ser números enteros.")

    n1_int = n1_col.astype(int)
    n2_int = n2_col.astype(int)

    if np.any(n1_int < 1) or np.any(n1_int > j) or np.any(n2_int < 1) or np.any(n2_int > j):
        raise ErrorCercha("Los nudos N1 o N2 están fuera del rango válido [1..j].")

    if np.any(n1_int == n2_int):
        raise ErrorCercha("Existen barras conectadas al mismo nudo en ambos extremos (N1 == N2).")

    # 6. Sin nudos con la misma coordenada (distancia <= tol)
    coords = NODOS[:, 1:3]
    for a in range(j):
        for b in range(a + 1, j):
            dist = math.hypot(coords[b, 0] - coords[a, 0], coords[b, 1] - coords[a, 1])
            if dist <= tol:
                raise ErrorCercha(f"Nudos superpuestos detectados entre nudo {a+1} y nudo {b+1} (distancia <= {tol}).")

    # 7. Sin barras de longitud <= tol y 8. Sin barras duplicadas
    pares_vistos = set()
    for k in range(m):
        u = n1_int[k]
        v = n2_int[k]
        x1, y1 = coords[u - 1]
        x2, y2 = coords[v - 1]
        L = math.hypot(x2 - x1, y2 - y1)

        if L <= tol:
            raise ErrorCercha(f"La barra {k+1} tiene longitud nula o menor a la tolerancia (L={L:.6f} <= {tol}).")

        par = (min(u, v), max(u, v))
        if par in pares_vistos:
            raise ErrorCercha(f"Barra duplicada detectada entre los nudos {u} y {v} (barra {k+1}).")
        pares_vistos.add(par)


def calcular_GH(NODOS, BARRAS):
    """
    Calcula j, m, r y el Grado de Hiperestaticidad (GH).
    Verifica que la estructura sea externamente e internamente isostática (GH == 0).
    """
    j = NODOS.shape[0]
    m = BARRAS.shape[0]
    r = int(np.sum(NODOS[:, 5:7]))

    if r < 3:
        raise ErrorCercha(f"Apoyos insuficientes (r={r} < 3).")

    GH = m + r - 2 * j

    if GH > 0:
        raise ErrorCercha(f"Estructura hiperestática (GH={GH} > 0).")
    if GH < 0:
        raise ErrorCercha(f"Estructura hipostática o mecanismo (GH={GH} < 0).")

    return j, m, r, GH


def armar_A_b(NODOS, BARRAS):
    """
    Calcula la geometría de las barras (L, cos, sen) y ensambla
    la matriz de equilibrio global A (2j x 2j) y el vector de cargas b (2j).
    """
    j = NODOS.shape[0]
    m = BARRAS.shape[0]

    geom = []
    A = np.zeros((2 * j, 2 * j), dtype=float)
    b = np.zeros(2 * j, dtype=float)

    # Ensamblaje de coeficientes de barras (columnas 0 a m-1)
    for k in range(m):
        id_barra = int(BARRAS[k, 0])
        n1 = int(BARRAS[k, 1])
        n2 = int(BARRAS[k, 2])

        x1, y1 = NODOS[n1 - 1, 1], NODOS[n1 - 1, 2]
        x2, y2 = NODOS[n2 - 1, 1], NODOS[n2 - 1, 2]

        dx = x2 - x1
        dy = y2 - y1
        L = math.hypot(dx, dy)
        cos_theta = dx / L
        sen_theta = dy / L

        geom.append({
            "barra": id_barra,
            "n1": n1,
            "n2": n2,
            "L": L,
            "cos": cos_theta,
            "sen": sen_theta
        })

        # Conversión de índices base-1 a base-0
        A[2 * n1 - 2, k] = cos_theta
        A[2 * n1 - 1, k] = sen_theta
        A[2 * n2 - 2, k] = -cos_theta
        A[2 * n2 - 1, k] = -sen_theta

    # Ensamblaje de reacciones en apoyos (columnas m a 2j-1) y vector b
    col_reaccion = m
    mapa_reacciones = []

    for i in range(1, j + 1):
        cx = NODOS[i - 1, 3]
        cy = NODOS[i - 1, 4]
        apoyo_x = int(NODOS[i - 1, 5])
        apoyo_y = int(NODOS[i - 1, 6])

        b[2 * i - 2] = -cx
        b[2 * i - 1] = -cy

        if apoyo_x == 1:
            A[2 * i - 2, col_reaccion] = 1.0
            mapa_reacciones.append({"nudo": i, "direccion": "X", "col": col_reaccion})
            col_reaccion += 1

        if apoyo_y == 1:
            A[2 * i - 1, col_reaccion] = 1.0
            mapa_reacciones.append({"nudo": i, "direccion": "Y", "col": col_reaccion})
            col_reaccion += 1

    return geom, A, b, mapa_reacciones


def resolver(A, b, m, geom, mapa_reacciones, tol=TOL, tol_det=TOL_DET):
    """
    Verifica la estabilidad numérica mediante el determinante de A,
    resuelve el sistema X = A^-1 * b y clasifica los esfuerzos internos.
    """
    det_A = float(np.linalg.det(A))
    if abs(det_A) <= tol_det:
        raise ErrorCercha(f"Estructura geométricamente inestable (|det(A)| = {abs(det_A):.2e} <= {tol_det}).")

    # Resolución mediante matriz inversa explícita según especificación
    A_inv = np.linalg.inv(A)
    X = A_inv @ b

    fuerzas_barras = []
    for k in range(m):
        f_val = float(X[k])
        if abs(f_val) <= tol:
            estado = "FUERZA CERO"
        elif f_val > 0:
            estado = "TRACCIÓN"
        else:
            estado = "COMPRESIÓN"

        fuerzas_barras.append({
            "barra": geom[k]["barra"],
            "n1": geom[k]["n1"],
            "n2": geom[k]["n2"],
            "fuerza_kN": f_val,
            "estado": estado
        })

    reacciones = []
    for item in mapa_reacciones:
        r_val = float(X[item["col"]])
        reacciones.append({
            "nudo": item["nudo"],
            "direccion": item["direccion"],
            "valor_kN": r_val
        })

    return X, det_A, fuerzas_barras, reacciones


def equilibrio(A, X, b, NODOS, reacciones, tol=TOL):
    """
    Evalúa el residuo de equilibrio nodal (|A*X - b|) y las ecuaciones
    de equilibrio estático global (SFx, SFy, SMo respecto al origen).
    """
    # 1. Equilibrio nodal
    residuo_vec = np.abs(A @ X - b)
    max_residuo_nodal = float(np.max(residuo_vec))
    pasa_nodal = max_residuo_nodal <= tol

    # 2. Equilibrio global
    suma_Cx = float(np.sum(NODOS[:, 3]))
    suma_Cy = float(np.sum(NODOS[:, 4]))

    suma_Rx = sum(r["valor_kN"] for r in reacciones if r["direccion"] == "X")
    suma_Ry = sum(r["valor_kN"] for r in reacciones if r["direccion"] == "Y")

    SFx = suma_Cx + suma_Rx
    SFy = suma_Cy + suma_Ry

    # Momentos respecto al origen (0,0)
    momento_cargas = float(np.sum(NODOS[:, 1] * NODOS[:, 4] - NODOS[:, 2] * NODOS[:, 3]))

    momento_Rx = 0.0
    momento_Ry = 0.0
    for r in reacciones:
        idx_nudo = r["nudo"] - 1
        x_nudo = float(NODOS[idx_nudo, 1])
        y_nudo = float(NODOS[idx_nudo, 2])
        if r["direccion"] == "X":
            momento_Rx += y_nudo * r["valor_kN"]
        else:
            momento_Ry += x_nudo * r["valor_kN"]

    SMo = momento_cargas + momento_Ry - momento_Rx

    pasa_global = (abs(SFx) <= tol) and (abs(SFy) <= tol) and (abs(SMo) <= tol)

    return {
        "max_residuo_nodal": max_residuo_nodal,
        "SFx": SFx,
        "SFy": SFy,
        "SMo": SMo,
        "pasa_nodal": pasa_nodal,
        "pasa_global": pasa_global,
        "aprobado": pasa_nodal and pasa_global
    }


def analizar_cercha(ruta):
    """
    Función principal orquestadora para ser consumida por CLI o por una interfaz web.
    Retorna un diccionario estructurado con todos los resultados del análisis.
    """
    try:
        NODOS, BARRAS = leer_cercha(ruta)
        validar(NODOS, BARRAS, tol=TOL)
        j, m, r, GH = calcular_GH(NODOS, BARRAS)
        geom, A, b, mapa_reacciones = armar_A_b(NODOS, BARRAS)
        X, det_A, fuerzas_barras, reacciones = resolver(A, b, m, geom, mapa_reacciones, tol=TOL, tol_det=TOL_DET)
        eq = equilibrio(A, X, b, NODOS, reacciones, tol=TOL)

        if eq["aprobado"]:
            dictamen = "APROBADO: PATRÓN ORO VERIFICADO"
        else:
            dictamen = "DETENIDO / RECHAZADO"

        return {
            "exito": True,
            "error": None,
            "j": j,
            "m": m,
            "r": r,
            "GH": GH,
            "det_A": det_A,
            "nodos":NODOS.tolist(),
            "geom": geom,
            "fuerzas": fuerzas_barras,
            "reacciones": reacciones,
            "equilibrio": eq,
            "dictamen": dictamen
        }

    except ErrorCercha as e:
        return {
            "exito": False,
            "error": str(e),
            "dictamen": "DETENIDO / RECHAZADO"
        }
    except Exception as e:
        return {
            "exito": False,
            "error": f"Error inesperado durante el procesamiento: {str(e)}",
            "dictamen": "DETENIDO / RECHAZADO"
        }


def reportar(resultados):
    """
    Imprime en consola el reporte formateado o el mensaje de parada ante error.
    """
    if not resultados["exito"]:
        print(f"DETENIDO: {resultados['error']}")
        return

    print("=" * 68)
    print("ANÁLISIS ESTRUCTURAL DE CERCHA PLANA ISOSTÁTICA")
    print("=" * 68)
    print(f"Nudos (j) = {resultados['j']} | Barras (m) = {resultados['m']} | Reacciones (r) = {resultados['r']} | GH = {resultados['GH']}")
    print("-" * 68)

    print("\n1. GEOMETRÍA DE BARRAS (GEOM)")
    print(f"{'BARRA':<8} {'L (m)':<14} {'cos(θ)':<14} {'sen(θ)':<14}")
    print("-" * 52)
    for g in resultados["geom"]:
        print(f"{g['barra']:<8d} {g['L']:<14.4f} {g['cos']:<14.6f} {g['sen']:<14.6f}")

    print("\n2. FUERZAS AXIALES EN BARRAS")
    print(f"{'BARRA':<8} {'N1':<6} {'N2':<6} {'FUERZA (kN)':<16} {'ESTADO':<15}")
    print("-" * 55)
    for f in resultados["fuerzas"]:
        print(f"{f['barra']:<8d} {f['n1']:<6d} {f['n2']:<6d} {f['fuerza_kN']:<+16.4f} {f['estado']:<15}")

    print("\n3. REACCIONES EN APOYOS")
    print(f"{'NUDO':<8} {'DIRECCIÓN':<12} {'REACCIÓN (kN)':<16}")
    print("-" * 38)
    for r in resultados["reacciones"]:
        print(f"{r['nudo']:<8d} {r['direccion']:<12} {r['valor_kN']:<+16.4f}")

    eq = resultados["equilibrio"]
    print("\n4. VERIFICACIÓN DE EQUILIBRIO")
    print(f"Residuo máximo nodal |A·X - b| : {eq['max_residuo_nodal']:.6e} kN (tol = {TOL})")
    print(f"Suma fuerzas en X (SFx)        : {eq['SFx']:+.6e} kN")
    print(f"Suma fuerzas en Y (SFy)        : {eq['SFy']:+.6e} kN")
    print(f"Suma momentos origen (SMo)     : {eq['SMo']:+.6e} kN·m")
    print("-" * 68)
    print(f"DICTAMEN: {resultados['dictamen']}")
    print("=" * 68)


if __name__ == "__main__":
    archivo_entrada = sys.argv[1] if len(sys.argv) > 1 else "cercha.txt"
    resultado_analisis = analizar_cercha(archivo_entrada)
    reportar(resultado_analisis)