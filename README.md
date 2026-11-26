# Sistema de Notas Persistente (Texto y Binario)

Aplicación de consola en Python para crear, listar, buscar y guardar notas de clase entre ejecuciones mediante archivos de texto (`UTF-8`) y archivos binarios (`struct`).

## Funcionalidades

- **Clases `Nota` y `GestorNotas`:** Modelado orientado a objetos con serialización (`to_dict` y `from_dict`), listado de notas y búsqueda por título.
- **Persistencia en archivo de texto:** Guardado y carga con `encoding="utf-8"`, manejo de separadores y captura de `FileNotFoundError`.
- **Persistencia en archivo binario:** Empaquetado y desempaquetado con `struct.pack()` y `struct.unpack()`, manejo de `FileNotFoundError` y `struct.error` ante archivos corruptos.
- **Uso seguro de flujos:** Apertura de archivos mediante bloques `with open(...)`.
- **Comparación de tamaños:** Lectura del tamaño en bytes con `os.path.getsize()` y explicación de diferencias entre ambos formatos.
- **Menú interactivo:** Navegación por consola con validación de entradas.

## Archivos del repositorio

- `sistema_notas.py`: Código fuente principal con la lógica y el menú interactivo.
- `mis_notas.txt`: Archivo de ejemplo generado en formato de texto legible (`UTF-8`).
- `mis_notas.bin`: Archivo de ejemplo generado en formato binario empaquetado con `struct`.
- `README.md`: Documentación del proyecto.

## Cómo ejecutarlo

1. Clona o descarga el repositorio:
   ```bash
   git clone [https://github.com/ae-21/sistema_notas.git](https://github.com/ae-21/sistema_notas.git)
