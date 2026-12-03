# SistemaRural-PE

Prototipo de consola en Python para la gestión de citas médicas del Centro de Salud Rural "Santa Rosa", Chugur, Cajamarca.

Proyecto del curso Lenguajes de Programación (UAIN1288P) – Universidad Privada del Norte.

## Objetivo
Digitalizar el registro de citas médicas, que hoy se lleva en cuadernos.

## Funcionalidades
- Registrar citas, validando campos vacíos, DNI de 8 dígitos y códigos repetidos.
- Buscar citas por código.
- Listar y ordenar citas (método burbuja).
- Actualizar el estado de una cita.
- Guardar y recuperar los datos en `citas.txt`.

## Clases
- `Persona`: nombre y DNI.
- `Paciente`: hereda de `Persona` y añade el teléfono.
- `CitaMedica`: contiene un `Paciente` y los datos de la cita.
- `SistemaCitas`: administra las citas.

## Cómo ejecutarlo
1. Instalar Python 3.
2. Descargar el repositorio.
3. En la carpeta del proyecto, ejecutar: `python sistema_rural.py`

## Menú
1. Registrar cita médica
2. Buscar cita por código
3. Listar citas
4. Ordenar citas
5. Actualizar estado de cita
0. Salir

## Pruebas
Ejecutar: `python -m pytest -v` (requiere pytest).
Resultado actual: 12 aprobadas y 4 fallidas.

## Pendiente
- Validar fecha, teléfono y estado.
- Ordenar los códigos por su parte numérica.
- Proteger el DNI y el archivo de datos.
- Agregar Médico, Historia Clínica, Medicamento y reportes.

Usar solo datos ficticios.

## Equipo – Grupo 2
- Brayan Jeremy Espinoza Ñiquen
- Ernst Atkinson Buitrón Rondón
- Farid Alfredo Romero Martínez
- Adriano Félix Zamudio Poma
- Jair Lincon Mamani Vásquez

Docente: Alejandro Salazar Yabar
