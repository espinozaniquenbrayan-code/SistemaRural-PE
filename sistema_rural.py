MAX = 100
ARCHIVO_DATOS = "citas.txt"


# ==========================================
# CLASE CITA MEDICA (ENCAPSULAMIENTO)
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

    # Mostrar datos de la cita

    def mostrar_datos(self):
        print("------------------------------------------")
        print("Paciente       :", self.obtener_paciente())
        print("DNI            :", self.obtener_dni())
        print("Telefono       :", self.obtener_telefono())
        print("Especialidad   :", self.__especialidad)
        print("Fecha de cita  :", self.__fecha)
        print("Codigo de cita :", self.__codigo)
        print("Estado actual  :", self.__estado)
        print("------------------------------------------")


# ==========================================
# CLASE SISTEMA DE CITAS MEDICAS
# ==========================================

class SistemaCitas:

    def __init__(self):
        self.__citas = []
        self.cargar_desde_archivo()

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

        if len(dni) != 8 or not dni.isdigit():
            print("Error: El DNI debe tener exactamente 8 digitos.")
            return

        # Validar codigo repetido

        if self.buscar_indice(codigo) != -1:
            print("Error: Ya existe una cita con ese codigo.")
            return

        # Crear objeto

        nueva_cita = CitaMedica(
            paciente, dni, telefono,
            especialidad, fecha, codigo
        )

        self.__citas.append(nueva_cita)

        self.guardar_en_archivo()

        print("¡Cita registrada exitosamente!")

    # BUSCAR CITA

    def buscar_cita(self):

        print("\n--- BUSCAR CITA POR CODIGO ---")

        codigo = input("Ingrese el codigo de la cita: ").strip()

        i = self.buscar_indice(codigo)

        if i == -1:
            print("No se encontro ninguna cita.")
            return

        print("\n¡Cita encontrada!")

        self.__citas[i].mostrar_datos()

    # LISTAR CITAS (OPCION 3)

    def listar_citas(self):

        print("\n--- LISTADO DE CITAS MEDICAS ---")

        if len(self.__citas) == 0:
            print("No hay citas registradas.")
            return

        print("Total de citas:", len(self.__citas))

        for i in range(len(self.__citas)):

            print(f"\nCITA NUMERO {i + 1}")

            self.__citas[i].mostrar_datos()

    # ORDENAR CITAS (OPCION 4)

    def ordenar_citas(self):

        print("\n--- ORDENAR CITAS (METODO BURBUJA) ---")

        total = len(self.__citas)

        if total == 0:
            print("No hay citas registradas para ordenar.")
            return

        if total == 1:
            print("Solo existe una cita. No es necesario ordenar.")
            return

        # Metodo burbuja

        for i in range(total - 1):

            for j in range(total - i - 1):

                codigo1 = self.__citas[j].obtener_codigo().lower()
                codigo2 = self.__citas[j + 1].obtener_codigo().lower()

                if codigo1 > codigo2:

                    auxiliar = self.__citas[j]

                    self.__citas[j] = self.__citas[j + 1]

                    self.__citas[j + 1] = auxiliar

        self.guardar_en_archivo()

        print("¡Citas ordenadas correctamente por codigo!")

        # Mostrar citas ordenadas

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

        cita.cambiar_estado(nuevo)

        self.guardar_en_archivo()

        print("¡Estado actualizado correctamente!")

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

                nueva_cita = CitaMedica(
                    lineas[base],
                    lineas[base + 1],
                    lineas[base + 2],
                    lineas[base + 3],
                    lineas[base + 4],
                    lineas[base + 5],
                    lineas[base + 6]
                )

                citas_cargadas.append(nueva_cita)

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
        print("      CENTRO DE SALUD SANTA ROSA")
        print("==========================================")
        print("1. Registrar cita medica")
        print("2. Buscar cita por codigo")
        print("3. Listar citas")
        print("4. Ordenar citas")
        print("5. Actualizar estado de cita")
        print("0. Salir")
        print("==========================================")

        try:

            opcion = int(input("Seleccione una opcion: "))

        except ValueError:

            print("Ingrese un numero valido.")
            continue

        # OPCIONES DEL MENU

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

        elif opcion == 0:

            print("Saliendo del sistema...")

        else:

            print("Opcion no valida.")


# ==========================================
# EJECUTAR PROGRAMA
# ==========================================

if __name__ == "__main__":
    main()
