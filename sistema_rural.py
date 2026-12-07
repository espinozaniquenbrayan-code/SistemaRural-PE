import os
import re
import html
from datetime import datetime
from functools import reduce
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

MAX = 100
ARCHIVO_DATOS = "citas.txt"
ESTADOS_VALIDOS = ("Pendiente", "Atendida", "Cancelada", "No asistio", "Reprogramada")


# =========================================================
# FUNCIONES DE VALIDACION
# =========================================================
def dni_valido(dni):
    return len(dni) == 8 and dni.isdigit()


def telefono_valido(telefono):
    return telefono.isdigit()


def fecha_valida(fecha):
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def buscar_estado_valido(texto):
    for estado in ESTADOS_VALIDOS:
        if estado.lower() == texto.lower():
            return estado
    return None


def enmascarar_dni(dni):
    return "****" + dni[-4:]


def clave_codigo(cita):
    numeros = re.findall(r"\d+", cita.obtener_codigo())
    numero = int(numeros[-1]) if numeros else 0
    return numero, cita.obtener_codigo().lower()


# =========================================================
# CLASES DEL MODELO ORIGINAL
# =========================================================
class Persona:
    def __init__(self, nombre, dni):
        self.__nombre = nombre
        self.__dni = dni

    def obtener_nombre(self):
        return self.__nombre

    def obtener_dni(self):
        return self.__dni


class Paciente(Persona):
    def __init__(self, nombre, dni, telefono):
        super().__init__(nombre, dni)
        self.__telefono = telefono

    def obtener_telefono(self):
        return self.__telefono


class Medico(Persona):
    def __init__(self, nombre, dni, especialidad, colegiatura):
        super().__init__(nombre, dni)
        self.__especialidad = especialidad
        self.__colegiatura = colegiatura

    def obtener_especialidad(self):
        return self.__especialidad

    def obtener_colegiatura(self):
        return self.__colegiatura


class Medicamento:
    def __init__(self, nombre, stock, precio):
        self.__nombre = nombre
        self.__stock = stock
        self.__precio = precio

    def obtener_nombre(self):
        return self.__nombre

    def obtener_stock(self):
        return self.__stock

    def obtener_precio(self):
        return self.__precio

    def controlar_stock(self, cantidad):
        if cantidad <= 0 or cantidad > self.__stock:
            raise ValueError("Cantidad invalida para el stock actual.")
        self.__stock -= cantidad

    def alertar_stock_bajo(self):
        return self.__stock < 5


class CitaMedica:
    def __init__(self, paciente, dni, telefono, especialidad, fecha, codigo,
                 estado="Pendiente"):
        self.__paciente = Paciente(paciente, dni, telefono)
        self.__especialidad = especialidad
        self.__fecha = fecha
        self.__codigo = codigo
        self.__estado = estado

    def obtener_paciente(self):
        return self.__paciente.obtener_nombre()

    def obtener_dni(self):
        return self.__paciente.obtener_dni()

    def obtener_telefono(self):
        return self.__paciente.obtener_telefono()

    def obtener_especialidad(self):
        return self.__especialidad

    def obtener_fecha(self):
        return self.__fecha

    def obtener_codigo(self):
        return self.__codigo

    def obtener_estado(self):
        return self.__estado

    def cambiar_estado(self, nuevo_estado):
        self.__estado = nuevo_estado


# =========================================================
# FUNCIONES DE REPORTES (filter, map, reduce)
# =========================================================
def filtrar_por_estado(citas, estado):
    return list(filter(
        lambda cita: cita.obtener_estado().lower() == estado.lower(), citas
    ))


def filtrar_por_dni(citas, dni):
    return list(filter(lambda cita: cita.obtener_dni() == dni, citas))


def contar_por_estado(citas):
    estados = map(lambda cita: cita.obtener_estado(), citas)
    return reduce(
        lambda acumulado, estado: {
            **acumulado, estado: acumulado.get(estado, 0) + 1
        },
        estados,
        {}
    )


def generar_reporte(citas):
    return {
        "total": len(citas),
        "por_estado": contar_por_estado(citas),
        "pacientes_unicos": len(set(map(
            lambda cita: cita.obtener_dni(), citas
        )))
    }


# =========================================================
# SISTEMA DE CITAS
# =========================================================
class SistemaCitas:
    def __init__(self):
        self.__citas = []
        self.cargar_desde_archivo()

    def obtener_citas(self):
        return tuple(self.__citas)

    def buscar_indice(self, codigo):
        for indice, cita in enumerate(self.__citas):
            if cita.obtener_codigo().lower() == codigo.lower():
                return indice
        return -1

    def registrar_cita(self, paciente, dni, telefono, especialidad,
                       fecha, codigo):
        if len(self.__citas) >= MAX:
            raise ValueError("Capacidad maxima alcanzada.")
        campos = (paciente, dni, telefono, especialidad, fecha, codigo)
        if any(not campo.strip() for campo in campos):
            raise ValueError("Ningun campo puede estar vacio.")
        if not dni_valido(dni):
            raise ValueError("El DNI debe tener exactamente 8 digitos.")
        if not telefono_valido(telefono):
            raise ValueError("El telefono debe contener solo digitos.")
        if not fecha_valida(fecha):
            raise ValueError("Use el formato de fecha DD/MM/AAAA.")
        if self.buscar_indice(codigo) != -1:
            raise ValueError("Ya existe una cita con ese codigo.")

        self.__citas.append(CitaMedica(
            paciente.strip(), dni.strip(), telefono.strip(),
            especialidad.strip(), fecha.strip(), codigo.strip()
        ))
        self.guardar_en_archivo()

    def buscar_codigo(self, codigo):
        indice = self.buscar_indice(codigo)
        return None if indice == -1 else self.__citas[indice]

    def buscar_dni(self, dni):
        if not dni_valido(dni):
            raise ValueError("El DNI debe tener exactamente 8 digitos.")
        return filtrar_por_dni(self.__citas, dni)

    def ordenar_citas(self):
        self.__citas.sort(key=clave_codigo)
        self.guardar_en_archivo()

    def actualizar_estado(self, codigo, nuevo_estado):
        indice = self.buscar_indice(codigo)
        if indice == -1:
            raise ValueError("No se encontro la cita.")
        estado = buscar_estado_valido(nuevo_estado)
        if estado is None:
            raise ValueError("Estado no valido.")
        self.__citas[indice].cambiar_estado(estado)
        self.guardar_en_archivo()

    def reporte(self):
        return generar_reporte(self.obtener_citas())

    def guardar_en_archivo(self):
        with open(ARCHIVO_DATOS, "w", encoding="utf-8") as archivo:
            archivo.write(str(len(self.__citas)) + "\n")
            for cita in self.__citas:
                datos = (
                    cita.obtener_paciente(), cita.obtener_dni(),
                    cita.obtener_telefono(), cita.obtener_especialidad(),
                    cita.obtener_fecha(), cita.obtener_codigo(),
                    cita.obtener_estado()
                )
                archivo.write("\n".join(datos) + "\n")

    def cargar_desde_archivo(self):
        try:
            with open(ARCHIVO_DATOS, "r", encoding="utf-8") as archivo:
                lineas = [linea.rstrip("\r\n") for linea in archivo]
            total = int(lineas[0])
            if total < 0 or total > MAX or len(lineas) != 1 + total * 7:
                raise ValueError("Archivo de datos con formato incorrecto.")
            citas = []
            for indice in range(total):
                base = 1 + indice * 7
                citas.append(CitaMedica(
                    lineas[base], lineas[base + 1], lineas[base + 2],
                    lineas[base + 3], lineas[base + 4], lineas[base + 5],
                    lineas[base + 6]
                ))
            self.__citas = citas
        except FileNotFoundError:
            pass
        except (OSError, ValueError, IndexError):
            self.__citas = []


sistema = SistemaCitas()


# =========================================================
# INTERFAZ WEB GENERADA DESDE ESTE MISMO ARCHIVO PYTHON
# =========================================================
def escapar(valor):
    return html.escape(str(valor), quote=True)


def pagina(mensaje="", tipo="ok", resultados=None, busqueda_realizada=False):
    citas = sistema.obtener_citas()
    reporte = sistema.reporte()

    filas = ""
    for cita in citas:
        codigo = escapar(cita.obtener_codigo())
        opciones = "".join(
            f'<option value="{escapar(estado)}" '
            f'{"selected" if estado == cita.obtener_estado() else ""}>'
            f'{escapar(estado)}</option>'
            for estado in ESTADOS_VALIDOS
        )
        filas += f"""
        <tr>
          <td><strong>{codigo}</strong></td>
          <td>{escapar(cita.obtener_paciente())}</td>
          <td>{escapar(enmascarar_dni(cita.obtener_dni()))}</td>
          <td>{escapar(cita.obtener_telefono())}</td>
          <td>{escapar(cita.obtener_especialidad())}</td>
          <td>{escapar(cita.obtener_fecha())}</td>
          <td><span class="estado">{escapar(cita.obtener_estado())}</span></td>
          <td>
            <form method="post" action="/actualizar" class="inline">
              <input type="hidden" name="codigo" value="{codigo}">
              <select name="estado">{opciones}</select>
              <button class="btn btn-mini" type="submit">Guardar</button>
            </form>
          </td>
        </tr>"""

    if not filas:
        filas = '<tr><td colspan="8" class="vacio">Todavía no hay citas registradas.</td></tr>'

    reporte_estados = "".join(
        f'<div class="dato"><span>{escapar(estado)}</span><b>{cantidad}</b></div>'
        for estado, cantidad in reporte["por_estado"].items()
    ) or '<p class="suave">No hay datos para mostrar.</p>'

    resultado_html = ""
    if busqueda_realizada:
        if resultados:
            resultado_filas = ""
            for cita in resultados:
                resultado_filas += (
                    "<tr>"
                    f"<td>{escapar(cita.obtener_codigo())}</td>"
                    f"<td>{escapar(cita.obtener_paciente())}</td>"
                    f"<td>{escapar(enmascarar_dni(cita.obtener_dni()))}</td>"
                    f"<td>{escapar(cita.obtener_especialidad())}</td>"
                    f"<td>{escapar(cita.obtener_fecha())}</td>"
                    f"<td>{escapar(cita.obtener_estado())}</td>"
                    "</tr>"
                )
            resultado_html = f"""
            <section class="panel">
              <h2>Resultados de búsqueda</h2>
              <div class="tabla"><table>
                <tr><th>Código</th><th>Paciente</th><th>DNI</th>
                <th>Especialidad</th><th>Fecha</th><th>Estado</th></tr>
                {resultado_filas}
              </table></div>
            </section>"""
        else:
            resultado_html = '<section class="panel"><p>No se encontraron citas.</p></section>'

    aviso = ""
    if mensaje:
        aviso = f'<div class="aviso {escapar(tipo)}">{escapar(mensaje)}</div>'

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Centro de Salud Santa Rosa</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f2f6f4;color:#20332d;font-family:Arial,sans-serif}}
header{{background:#174b3e;color:white;padding:28px max(5%,calc((100% - 1150px)/2))}}
header h1{{margin:0;font-size:27px}}header p{{margin:7px 0 0;color:#d4e9df}}
main{{max-width:1150px;margin:28px auto;padding:0 18px}}
.resumen{{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin-bottom:18px}}
.tarjeta,.panel{{background:white;border:1px solid #e2ebe6;border-radius:13px;padding:20px;margin-bottom:18px}}
.tarjeta span{{display:block;color:#65766e;font-size:13px}}.tarjeta b{{display:block;font-size:27px;color:#17614d;margin-top:8px}}
h2{{font-size:20px;margin:0 0 17px}}.formulario{{display:grid;grid-template-columns:repeat(3,1fr);gap:13px}}
label{{font-size:13px;font-weight:bold;color:#40564d}}input,select{{display:block;width:100%;padding:11px;margin-top:6px;border:1px solid #d5e1da;border-radius:8px;background:white;font-size:14px}}
.btn{{border:0;background:#17634f;color:white;padding:11px 16px;border-radius:8px;font-weight:bold;cursor:pointer}}
.btn-sec{{background:#e5f0ea;color:#205b48}}.acciones{{grid-column:1/-1}}
.buscar{{display:flex;gap:9px}}.buscar input{{flex:1;margin:0}}.buscar select{{width:160px;margin:0}}
.tabla{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;min-width:850px}}
th,td{{text-align:left;padding:11px;border-bottom:1px solid #eaf0ec;font-size:13px;white-space:nowrap}}
th{{background:#f5f8f6;color:#61746b;font-size:11px;text-transform:uppercase}}
.estado{{background:#e7f3ec;color:#236248;padding:5px 8px;border-radius:20px;font-size:11px}}
.inline{{display:flex;gap:5px;align-items:center}}.inline select{{margin:0;min-width:125px;padding:8px}}
.btn-mini{{padding:8px 9px;font-size:11px}}.datos{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}}
.dato{{background:#f3f7f4;padding:14px;border-radius:9px}}.dato span{{display:block;font-size:12px;color:#61746b}}.dato b{{display:block;font-size:23px;color:#17614d;margin-top:6px}}
.aviso{{padding:12px 15px;border-radius:8px;margin-bottom:15px}}.ok{{background:#e3f5e9;color:#17603f}}.error{{background:#ffeded;color:#a12e2e}}
.vacio,.suave{{color:#7b8982;text-align:center;padding:22px}}footer{{text-align:center;padding:20px;color:#718078;font-size:12px}}
@media(max-width:750px){{.resumen{{grid-template-columns:repeat(2,1fr)}}.formulario{{grid-template-columns:1fr 1fr}}}}
@media(max-width:500px){{.formulario{{grid-template-columns:1fr}}.buscar{{flex-wrap:wrap}}.buscar select,.buscar input{{width:100%;flex:auto}}header h1{{font-size:22px}}}}
</style>
</head>
<body>
<header><h1>Centro de Salud Santa Rosa</h1><p>Sistema de gestión de citas médicas</p></header>
<main>
{aviso}
<div class="resumen">
 <div class="tarjeta"><span>Total de citas</span><b>{reporte["total"]}</b></div>
 <div class="tarjeta"><span>Pacientes únicos</span><b>{reporte["pacientes_unicos"]}</b></div>
 <div class="tarjeta"><span>Pendientes</span><b>{reporte["por_estado"].get("Pendiente", 0)}</b></div>
 <div class="tarjeta"><span>Atendidas</span><b>{reporte["por_estado"].get("Atendida", 0)}</b></div>
</div>
<section class="panel">
<h2>Registrar cita médica</h2>
<form method="post" action="/registrar" class="formulario">
<label>Nombre y apellidos<input name="paciente" required maxlength="100"></label>
<label>DNI (8 dígitos)<input name="dni" required pattern="[0-9]{{8}}" maxlength="8"></label>
<label>Teléfono<input name="telefono" required pattern="[0-9]+"></label>
<label>Especialidad<input name="especialidad" required></label>
<label>Fecha (DD/MM/AAAA)<input name="fecha" required placeholder="25/11/2026"></label>
<label>Código de cita<input name="codigo" required placeholder="CIT-001"></label>
<div class="acciones"><button class="btn" type="submit">Registrar cita</button></div>
</form>
</section>
<section class="panel">
<h2>Buscar citas</h2>
<form method="post" action="/buscar" class="buscar">
<select name="tipo"><option value="codigo">Por código</option><option value="dni">Por DNI</option></select>
<input name="valor" required placeholder="Escribe el código o DNI">
<button class="btn" type="submit">Buscar</button>
</form>
</section>
{resultado_html}
<section class="panel">
<div style="display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap">
<h2>Listado de citas médicas</h2>
<form method="post" action="/ordenar"><button class="btn btn-sec" type="submit">Ordenar por código</button></form>
</div>
<div class="tabla"><table>
<tr><th>Código</th><th>Paciente</th><th>DNI</th><th>Teléfono</th><th>Especialidad</th><th>Fecha</th><th>Estado</th><th>Actualizar</th></tr>
{filas}
</table></div>
</section>
<section class="panel"><h2>Reporte de citas</h2><div class="datos">{reporte_estados}</div></section>
<p style="font-size:12px;color:#77857e;text-align:center">El DNI se muestra parcialmente oculto.</p>
</main>
<footer>Centro de Salud Santa Rosa · Sistema de citas médicas</footer>
</body></html>"""


class ManejadorWeb(BaseHTTPRequestHandler):
    def responder(self, contenido, estado=200):
        datos = contenido.encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(datos)

    def redirigir(self, mensaje="", tipo="ok"):
        contenido = pagina(mensaje, tipo)
        self.responder(contenido)

    def leer_formulario(self):
        longitud = int(self.headers.get("Content-Length", 0))
        cuerpo = self.rfile.read(longitud).decode("utf-8")
        datos = parse_qs(cuerpo, keep_blank_values=True)
        return {clave: valores[0] for clave, valores in datos.items()}

    def do_GET(self):
        ruta = urlparse(self.path).path
        if ruta == "/":
            self.responder(pagina())
        else:
            self.responder(pagina("Página no encontrada.", "error"), 404)

    def do_POST(self):
        ruta = urlparse(self.path).path
        datos = self.leer_formulario()
        try:
            if ruta == "/registrar":
                sistema.registrar_cita(
                    datos.get("paciente", ""), datos.get("dni", ""),
                    datos.get("telefono", ""), datos.get("especialidad", ""),
                    datos.get("fecha", ""), datos.get("codigo", "")
                )
                self.redirigir("Cita registrada correctamente.")
            elif ruta == "/buscar":
                tipo = datos.get("tipo", "codigo")
                valor = datos.get("valor", "").strip()
                if tipo == "dni":
                    resultados = sistema.buscar_dni(valor)
                else:
                    cita = sistema.buscar_codigo(valor)
                    resultados = [cita] if cita else []
                self.responder(pagina(
                    resultados=resultados, busqueda_realizada=True
                ))
            elif ruta == "/ordenar":
                sistema.ordenar_citas()
                self.redirigir("Citas ordenadas por código.")
            elif ruta == "/actualizar":
                sistema.actualizar_estado(
                    datos.get("codigo", ""), datos.get("estado", "")
                )
                self.redirigir("Estado actualizado correctamente.")
            else:
                self.responder(pagina("Acción no encontrada.", "error"), 404)
        except ValueError as error:
            self.redirigir(str(error), "error")
        except OSError:
            self.redirigir("No se pudieron guardar los datos.", "error")

    def log_message(self, formato, *args):
        print("[WEB]", formato % args)

def main():
    host = "0.0.0.0"
    puerto = int(os.environ.get("PORT", "8000"))
    servidor = HTTPServer((host, puerto), ManejadorWeb)
    print("=" * 55)
    print(" CENTRO DE SALUD SANTA ROSA")
    print(" Servidor iniciado correctamente")
    print(f" Abre en tu computadora: http://127.0.0.1:{puerto}")
    print(" Para detenerlo, presiona Ctrl + C")
    print("=" * 55)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
