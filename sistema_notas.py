import os
import struct
from typing import Optional


class Nota:

    def __init__(self, titulo: str, contenido: str, fecha: str) -> None:
        self.titulo = titulo
        self.contenido = contenido
        self.fecha = fecha

    def __str__(self) -> str:
        return f"[{self.fecha}] {self.titulo}: {self.contenido}"

    def to_dict(self) -> dict[str, str]:
        return {
            "titulo": self.titulo,
            "contenido": self.contenido,
            "fecha": self.fecha,
        }

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Nota":
        return cls(
            titulo=str(data.get("titulo", "")),
            contenido=str(data.get("contenido", "")),
            fecha=str(data.get("fecha", "")),
        )

class GestorNotas:

    _HEADER_STRUCT = struct.Struct("!I")
    _LENGTHS_STRUCT = struct.Struct("!III")

    def __init__(self) -> None:
        self._notas: list[Nota] = []

    def agregar_nota(self, titulo: str, contenido: str, fecha: str) -> Nota:
        nota = Nota(titulo=titulo.strip(), contenido=contenido.strip(), fecha=fecha.strip())
        self._notas.append(nota)
        return nota

    def listar_notas(self) -> None:
        if not self._notas:
            print("\nNo hay notas registradas en memoria.")
            return

        print("\n--- NOTAS REGISTRADAS ---")
        for indice, nota in enumerate(self._notas, start=1):
            print(f"{indice}. {nota}")

    def buscar_por_titulo(self, titulo: str) -> Optional[Nota]:
        busqueda = titulo.strip().lower()
        for nota in self._notas:
            if nota.titulo.lower() == busqueda:
                return nota
        return None

    def guardar_texto(self, ruta: str) -> None:
        try:
            with open(ruta, mode="w", encoding="utf-8") as archivo:
                for nota in self._notas:
                    titulo_seguro = nota.titulo.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n")
                    contenido_seguro = nota.contenido.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n")
                    fecha_segura = nota.fecha.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n")
                    archivo.write(f"{fecha_segura} | {titulo_seguro} | {contenido_seguro}\n")
            print(f"\nNotas guardadas correctamente en archivo de texto: '{ruta}'")
        except OSError as exc:
            print(f"\nError al escribir el archivo de texto '{ruta}': {exc}")

    @staticmethod
    def _desescapar_campo(texto: str) -> str:
        resultado: list[str] = []
        i = 0
        while i < len(texto):
            if texto[i] == "\\" and i + 1 < len(texto):
                siguiente = texto[i + 1]
                if siguiente == "n":
                    resultado.append("\n")
                else:
                    resultado.append(siguiente)
                i += 2
            else:
                resultado.append(texto[i])
                i += 1
        return "".join(resultado)

    def cargar_texto(self, ruta: str) -> None:
        try:
            notas_cargadas: list[Nota] = []
            with open(ruta, mode="r", encoding="utf-8") as archivo:
                for num_linea, linea in enumerate(archivo, start=1):
                    linea_limpia = linea.rstrip("\r\n")
                    if not linea_limpia.strip():
                        continue
                    partes = [p.strip() for p in linea_limpia.split(" | ")]
                    if len(partes) != 3:
                        print(f"Advertencia: línea {num_linea} omitida por formato inválido.")
                        continue
                    fecha = self._desescapar_campo(partes[0])
                    titulo = self._desescapar_campo(partes[1])
                    contenido = self._desescapar_campo(partes[2])
                    notas_cargadas.append(Nota.from_dict({"titulo": titulo, "contenido": contenido, "fecha": fecha}))

            self._notas = notas_cargadas
            print(f"\nSe cargaron {len(self._notas)} nota(s) desde '{ruta}'.")
        except FileNotFoundError:
            print(f"\nError: no se encontró el archivo de texto '{ruta}'.")
        except UnicodeDecodeError as exc:
            print(f"\nError de codificación UTF-8 al leer '{ruta}': {exc}")
        except OSError as exc:
            print(f"\nError de entrada/salida al leer '{ruta}': {exc}")

    def guardar_binario(self, ruta: str) -> None:
        try:
            with open(ruta, mode="wb") as archivo:
                archivo.write(self._HEADER_STRUCT.pack(len(self._notas)))
                for nota in self._notas:
                    titulo_bytes = nota.titulo.encode("utf-8")
                    contenido_bytes = nota.contenido.encode("utf-8")
                    fecha_bytes = nota.fecha.encode("utf-8")

                    longitudes = self._LENGTHS_STRUCT.pack(
                        len(titulo_bytes),
                        len(contenido_bytes),
                        len(fecha_bytes),
                    )
                    archivo.write(longitudes)
                    archivo.write(titulo_bytes)
                    archivo.write(contenido_bytes)
                    archivo.write(fecha_bytes)
            print(f"\nNotas guardadas correctamente en archivo binario: '{ruta}'")
        except OSError as exc:
            print(f"\nError al escribir el archivo binario '{ruta}': {exc}")

    def cargar_binario(self, ruta: str) -> None:
        try:
            with open(ruta, mode="rb") as archivo:
                header_data = archivo.read(self._HEADER_STRUCT.size)
                if len(header_data) != self._HEADER_STRUCT.size:
                    raise struct.error("Cabecera binaria incompleta o corrupta.")

                (total_notas,) = self._HEADER_STRUCT.unpack(header_data)
                notas_cargadas: list[Nota] = []

                for _ in range(total_notas):
                    long_data = archivo.read(self._LENGTHS_STRUCT.size)
                    if len(long_data) != self._LENGTHS_STRUCT.size:
                        raise struct.error("Bloque de longitudes de nota incompleto.")

                    len_titulo, len_contenido, len_fecha = self._LENGTHS_STRUCT.unpack(long_data)

                    titulo_bytes = archivo.read(len_titulo)
                    contenido_bytes = archivo.read(len_contenido)
                    fecha_bytes = archivo.read(len_fecha)

                    if (
                        len(titulo_bytes) != len_titulo
                        or len(contenido_bytes) != len_contenido
                        or len(fecha_bytes) != len_fecha
                    ):
                        raise struct.error("Datos de texto truncados en el archivo binario.")

                    notas_cargadas.append(
                        Nota(
                            titulo=titulo_bytes.decode("utf-8"),
                            contenido=contenido_bytes.decode("utf-8"),
                            fecha=fecha_bytes.decode("utf-8"),
                        )
                    )

                # Si quedan bytes extra inesperados, el archivo está alterado/corrupto.
                if archivo.read(1):
                    raise struct.error("Datos residuales inesperados al final del archivo.")

            self._notas = notas_cargadas
            print(f"\nSe cargaron {len(self._notas)} nota(s) desde el binario '{ruta}'.")
        except FileNotFoundError:
            print(f"\nError: no se encontró el archivo binario '{ruta}'.")
        except (struct.error, UnicodeDecodeError) as exc:
            print(f"\nError: el archivo binario '{ruta}' está corrupto o no es válido ({exc}).")
        except OSError as exc:
            print(f"\nError de entrada/salida al leer '{ruta}': {exc}")


def comparar_tamanos(ruta_texto: str, ruta_binario: str) -> None:
    existe_texto = os.path.isfile(ruta_texto)
    existe_binario = os.path.isfile(ruta_binario)

    if not existe_texto or not existe_binario:
        print("\nPara comparar tamaños, ambos archivos deben existir previamente:")
        print(f"  - Texto ('{ruta_texto}'): {'Existe' if existe_texto else 'No encontrado'}")
        print(f"  - Binario ('{ruta_binario}'): {'Existe' if existe_binario else 'No encontrado'}")
        return

    tam_texto = os.path.getsize(ruta_texto)
    tam_binario = os.path.getsize(ruta_binario)

    print("\n--- COMPARACIÓN DE TAMAÑOS ---")
    print(f"Archivo de texto  ('{ruta_texto}'):  {tam_texto} bytes")
    print(f"Archivo binario ('{ruta_binario}'): {tam_binario} bytes")

    if tam_texto > tam_binario:
        diferencia = tam_texto - tam_binario
        print(
            f"Resultado: El archivo de texto es más grande por {diferencia} byte(s), "
            "principalmente por los separadores visuales (' | ') y caracteres de formato legibles."
        )
    elif tam_binario > tam_texto:
        diferencia = tam_binario - tam_texto
        print(
            f"Resultado: El archivo binario es más grande por {diferencia} byte(s), "
            "debido a la cabecera y los campos de longitud fijos (12 bytes por nota) en notas cortas."
        )
    else:
        print("Resultado: Ambos archivos tienen exactamente el mismo tamaño en bytes.")


def leer_no_vacio(mensaje: str) -> str:
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Entrada vacía. Intenta de nuevo.")


def mostrar_menu() -> None:
    print("\n========================================")
    print("  SISTEMA DE NOTAS")
    print("========================================")
    print("1. Crear nueva nota")
    print("2. Listar todas las notas")
    print("3. Buscar nota por título")
    print("4. Guardar en archivo de texto")
    print("5. Guardar en archivo binario")
    print("6. Cargar desde archivo de texto")
    print("7. Cargar desde archivo binario")
    print("8. Comparar tamaños de archivos")
    print("9. Salir")
    print("========================================")


def main() -> None:
    gestor = GestorNotas()
    ruta_texto_defecto = "notas.txt"
    ruta_binario_defecto = "notas.bin"

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            titulo = leer_no_vacio("Título de la nota: ")
            contenido = leer_no_vacio("Contenido de la nota: ")
            fecha = leer_no_vacio("Fecha (ej. 2026-11-26): ")
            nota = gestor.agregar_nota(titulo, contenido, fecha)
            print(f"\nNota agregada: {nota}")

        elif opcion == "2":
            gestor.listar_notas()

        elif opcion == "3":
            titulo_buscar = leer_no_vacio("Título a buscar: ")
            encontrada = gestor.buscar_por_titulo(titulo_buscar)
            if encontrada:
                print(f"\nNota encontrada:\n  {encontrada}")
            else:
                print(f"\nNo se encontró ninguna nota con el título '{titulo_buscar}'.")

        elif opcion == "4":
            ruta = input(f"Ruta del archivo de texto [{ruta_texto_defecto}]: ").strip() or ruta_texto_defecto
            gestor.guardar_texto(ruta)

        elif opcion == "5":
            ruta = input(f"Ruta del archivo binario [{ruta_binario_defecto}]: ").strip() or ruta_binario_defecto
            gestor.guardar_binario(ruta)

        elif opcion == "6":
            ruta = input(f"Ruta del archivo de texto a cargar [{ruta_texto_defecto}]: ").strip() or ruta_texto_defecto
            gestor.cargar_texto(ruta)

        elif opcion == "7":
            ruta = input(f"Ruta del archivo binario a cargar [{ruta_binario_defecto}]: ").strip() or ruta_binario_defecto
            gestor.cargar_binario(ruta)

        elif opcion == "8":
            r_txt = input(f"Archivo de texto [{ruta_texto_defecto}]: ").strip() or ruta_texto_defecto
            r_bin = input(f"Archivo binario [{ruta_binario_defecto}]: ").strip() or ruta_binario_defecto
            comparar_tamanos(r_txt, r_bin)

        elif opcion == "9":
            print("\nSaliendo del sistema de notas. ¡Hasta luego!")
            break

        else:
            print("\nOpción no válida. Elige un número del 1 al 9.")


if __name__ == "__main__":
    main()