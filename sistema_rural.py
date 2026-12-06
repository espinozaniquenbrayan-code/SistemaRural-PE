import re
from datetime import datetime
from functools import reduce

MAX = 100
ARCHIVO_DATOS = "citas.txt"
STOCK_MINIMO = 5
ESTADOS_VALIDOS = ("Pendiente", "Atendida", "Cancelada",
                   "No asistio", "Reprogramada")


# ==========================================
# FUNCIONES DE VALIDACION (ESTRUCTURADO)
# ==========================================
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
    # Devuelve el estado oficial sin importar mayusculas, o None
    for estado in ESTADOS_VALIDOS:
        if estado.lower() == texto.lower():
            return estado
    return None


def enmascarar_dni(dni):
    # Protege el dato personal al mostrarlo (Ley N.° 29733)
    return "****" + dni[-4:]


def clave_codigo(cita):
    # Ordena por la parte numerica: CIT-2 antes que CIT-10
    codigo = cita.obtener_codigo()
    numeros = re.findall(r"\d+", codigo)
    numero = int(numeros[-1]) if numeros else 0
    return (numero, codigo.lower())


# ==========================================
# CLASES DEL MODELO (ENCAPSULAMIENTO)
# ==========================================
class Persona:
    def __init__(self, nombre, dni):
        self.__nombre = nombre
        self.__dni = dni

    def obtener_nombre(self):
        return self.__nombre

    def obtener_dni(self):
        return self.__dni


class Paciente(Persona):  # Paciente hereda de Persona
    def __init__(self, nombre, dni, telefono):
        super().__init__(nombre, dni)
        self.__telefono = telefono

    def obtener_telefono(self):
        return self.__telefono


class Medico(Persona):  # Medico hereda de Persona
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

    # Descontar unidades del stock (valida la cantidad)
    def controlar_stock(self, cantidad):
        if cantidad <= 0 or cantidad > self.__stock:
            raise ValueError("Cantidad invalida para el stock actual.")
        self.__stock -= cantidad

    # Avisar si el stock baja del minimo establecido
    def alertar_stock_bajo(self):
        if self.__stock < STOCK_MINIMO:
            print("ALERTA: Stock bajo de", self.__nombre,
                  "(", self.__stock, "unidades )")
            return True
        return False


class CitaMedica:
    def __init__(self, paciente, dni, telefono, especialidad,
                 fecha, codigo, estado="Pendiente"):
        # Atributos privados
        self.__paciente = Paciente(paciente, dni, telefono)
        self.__especialidad = especialidad
        self.__fecha = fecha
        self.__codigo = codigo
        self.__estado = estado

    # Metodos para consultar atributos privados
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

    # Modificar estado de la cita
    def cambiar_estado(self, nuevo_estado):
        self.__estado = nuevo_estado

    # Mostrar datos de la cita (DNI enmascarado)
    def mostrar_datos(self):
        print("------------------------------------------")
        print("Paciente :", self.obtener_paciente())
        print("DNI :", enmascarar_dni(self.obtener_dni()))
        print("Telefono :", self.obtener_telefono())
        print("Especialidad :", self.__especialidad)
        print("Fecha de cita :", self.__fecha)
        print("Codigo de cita:", self.__codigo)
        print("Estado actual :", self.__estado)
        print("------------------------------------------")


# ==========================================
# MODULO FUNCIONAL: REPORTES (filter, map, reduce)
# No modifica la lista original de citas
# ==========================================
def filtrar_por_estado(citas, estado):
    return list(filter(
        lambda c: c.obtener_estado().lower() == estado.lower(), citas))


def filtrar_por_dni(citas, dni):
    return list(filter(lambda c: c.obtener_dni() == dni, citas))


def contar_por_estado(citas):
    # map extrae los estados; reduce los acumula en un diccionario
    estados = map(lambda c: c.obtener_estado(), citas)
    return reduce(
        lambda acc, e: {**acc, e: acc.get(e, 0) + 1}, estados, {})


def generar_reporte(citas):
    return {
        "total": len(citas),
        "por_estado": contar_por_estado(citas),
        "pacientes_unicos": len(set(map(lambda c: c.obtener_dni(), citas))),
    }


# ==========================================
# CLASE SISTEMA DE CITAS MEDICAS
# ==========================================
class SistemaCitas:
    def __init__(self):
        self.__citas = []
        self.cargar_desde_archivo()

    # Copia de solo lectura para los reportes
    def obtener_citas(self):
        return tuple(self.__citas)

    # BUSCAR CITA POR CODIGO
    def buscar_indice(self, codigo):
        for i in range(len(self.__citas)):
            if self.__citas[i].obtener_codigo().lower() == codigo.lower():
                return i
        return -1

    # REGISTRAR CITA
    def registrar_cita(self):
        print("\n--- REGISTRAR CITA MEDICA ---")
        if len(self.__citas) >= MAX:
            print("Capacidad maxima alcanzada.")
            return

        paciente = input("Nombres y apellidos del paciente: ").strip()
        dni = input("DNI (8 digitos): ").strip()
        telefono = input("Telefono de contacto: ").strip()
        especialidad = input("Especialidad: ").strip()
        fecha = input("Fecha de cita (Ej. 25/11/2026): ").strip()
        codigo = input("Codigo de cita (Ej. CIT-001): ").strip()

        # Validar campos vacios
        if "" in (paciente, dni, telefono, especialidad, fecha, codigo):
            print("Error: Ningun campo puede estar vacio.")
            return
        # Validar DNI
        if not dni_valido(dni):
            print("Error: El DNI debe tener exactamente 8 digitos.")
            return
        # Validar telefono
        if not telefono_valido(telefono):
            print("Error: El telefono debe contener solo digitos.")
            return
        # Validar fecha
        if not fecha_valida(fecha):
            print("Error: Fecha invalida. Use el formato DD/MM/AAAA.")
            return
        # Validar codigo repetido
        if self.buscar_indice(codigo) != -1:
            print("Error: Ya existe una cita con ese codigo.")
            return

        nueva_cita = CitaMedica(
            paciente, dni, telefono, especialidad, fecha, codigo)
        self.__citas.append(nueva_cita)
        self.guardar_en_archivo()
        print("¡Cita registrada exitosamente!")

    # BUSCAR CITA POR CODIGO
    def buscar_cita(self):
        print("\n--- BUSCAR CITA POR CODIGO ---")
        codigo = input("Ingrese el codigo de la cita: ").strip()
        i = self.buscar_indice(codigo)
        if i == -1:
            print("No se encontro ninguna cita.")
            return
        print("\n¡Cita encontrada!")
        self.__citas[i].mostrar_datos()

    # BUSCAR CITAS POR DNI (RF02)
    def buscar_por_dni(self):
        print("\n--- BUSCAR CITAS POR DNI ---")
        dni = input("Ingrese el DNI (8 digitos): ").strip()
        if not dni_valido(dni):
            print("Error: El DNI debe tener exactamente 8 digitos.")
            return
        encontradas = filtrar_por_dni(self.__citas, dni)
        if len(encontradas) == 0:
            print("No se encontraron citas para ese DNI.")
            return
        print("Citas encontradas:", len(encontradas))
        for cita in encontradas:
            cita.mostrar_datos()

    # LISTAR CITAS
    def listar_citas(self):
        print("\n--- LISTADO DE CITAS MEDICAS ---")
        if len(self.__citas) == 0:
            print("No hay citas registradas.")
            return
        print("Total de citas:", len(self.__citas))
        for i in range(len(self.__citas)):
            print(f"\nCITA NUMERO {i + 1}")
            self.__citas[i].mostrar_datos()

    # ORDENAR CITAS (metodo burbuja por parte numerica del codigo)
    def ordenar_citas(self):
        print("\n--- ORDENAR CITAS (METODO BURBUJA) ---")
        total = len(self.__citas)
        if total == 0:
            print("No hay citas registradas para ordenar.")
            return
        if total == 1:
            print("Solo existe una cita. No es necesario ordenar.")
            return

        for i in range(total - 1):
            for j in range(total - i - 1):
                if clave_codigo(self.__citas[j]) > clave_codigo(self.__citas[j + 1]):
                    auxiliar = self.__citas[j]
                    self.__citas[j] = self.__citas[j + 1]
                    self.__citas[j + 1] = auxiliar

        self.guardar_en_archivo()
        print("¡Citas ordenadas correctamente por codigo!")
        self.listar_citas()

    # ACTUALIZAR ESTADO
    def actualizar_estado(self):
        print("\n--- ACTUALIZAR ESTADO DE CITA ---")
        codigo = input("Codigo de la cita: ").strip()
        i = self.buscar_indice(codigo)
        if i == -1:
            print("No se encontro la cita.")
            return

        cita = self.__citas[i]
        print("Estado actual:", cita.obtener_estado())
        nuevo = input(
            "Nuevo estado (Atendida / Cancelada / No asistio / Reprogramada): "
        ).strip()
        if nuevo == "":
            print("El estado no puede estar vacio.")
            return
        estado = buscar_estado_valido(nuevo)
        if estado is None:
            print("Error: Estado no valido.")
            return
        cita.cambiar_estado(estado)
        self.guardar_en_archivo()
        print("¡Estado actualizado correctamente!")

    # REPORTE DE CITAS (RF05)
    def mostrar_reporte(self):
        print("\n--- REPORTE DE CITAS ---")
        reporte = generar_reporte(self.obtener_citas())
        print("Total de citas    :", reporte["total"])
        print("Pacientes unicos  :", reporte["pacientes_unicos"])
        for estado, cantidad in reporte["por_estado"].items():
            print(f"  {estado}: {cantidad}")

    # GUARDAR DATOS EN ARCHIVO
    def guardar_en_archivo(self):
        try:
            with open(ARCHIVO_DATOS, "w", encoding="utf-8") as archivo:
                archivo.write(str(len(self.__citas)) + "\n")
                for cita in self.__citas:
                    archivo.write(
                        cita.obtener_paciente() + "\n" +
                        cita.obtener_dni() + "\n" +
                        cita.obtener_telefono() + "\n" +
                        cita.obtener_especialidad() + "\n" +
                        cita.obtener_fecha() + "\n" +
                        cita.obtener_codigo() + "\n" +
                        cita.obtener_estado() + "\n"
                    )
        except OSError:
            print("Error al guardar los datos.")

    # CARGAR DATOS DESDE ARCHIVO
    def cargar_desde_archivo(self):
        try:
            with open(ARCHIVO_DATOS, "r", encoding="utf-8") as archivo:
                lineas = [linea.rstrip("\r\n") for linea in archivo]
            total = int(lineas[0])
            if total < 0 or total > MAX:
                raise ValueError
            if len(lineas) != 1 + total * 7:
                raise ValueError

            citas_cargadas = []
            for i in range(total):
                base = 1 + i * 7
                citas_cargadas.append(CitaMedica(
                    lineas[base], lineas[base + 1], lineas[base + 2],
                    lineas[base + 3], lineas[base + 4], lineas[base + 5],
                    lineas[base + 6]
                ))
            self.__citas = citas_cargadas
            print("Datos cargados correctamente.")
        except FileNotFoundError:
            pass
        except (OSError, ValueError, IndexError):
            self.__citas = []
            print("No se pudieron cargar los datos del archivo.")


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================
def main():
    sistema = SistemaCitas()
    opcion = -1
    while opcion != 0:
        print("\n==========================================")
        print("       CENTRO DE SALUD SANTA ROSA")
        print("==========================================")
        print("1. Registrar cita medica")
        print("2. Buscar cita por codigo")
        print("3. Listar citas")
        print("4. Ordenar citas")
        print("5. Actualizar estado de cita")
        print("6. Buscar citas por DNI")
        print("7. Reporte de citas")
        print("0. Salir")
        print("==========================================")
        try:
            opcion = int(input("Seleccione una opcion: "))
        except ValueError:
            print("Ingrese un numero valido.")
            continue

        if opcion == 1:
            sistema.registrar_cita()
        elif opcion == 2:
            sistema.buscar_cita()
        elif opcion == 3:
            sistema.listar_citas()
        elif opcion == 4:
            sistema.ordenar_citas()
        elif opcion == 5:
            sistema.actualizar_estado()
        elif opcion == 6:
            sistema.buscar_por_dni()
        elif opcion == 7:
            sistema.mostrar_reporte()
        elif opcion == 0:
            print("Saliendo del sistema...")
        else:
            print("Opcion no valida.")


if __name__ == "__main__":
    main()
