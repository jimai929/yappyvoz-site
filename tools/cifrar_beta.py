"""
Cifra el instalador de Windows de una versión de prueba para la página de descarga con código de acceso
(beta/windows/). Este sitio es público (GitHub Pages): aquí no va nunca el instalador tal cual, solo el archivo
cifrado. Sin el código de acceso no se puede abrir.

  python tools/cifrar_beta.py --instalador RUTA.exe --version 0.2.2-beta --commit e2bf09e
                              --bytes 32136037 --sha256 5219... --codigo-en RUTA.txt [--nuevo-codigo]

  --instalador    el instalador ya publicado como candidato; no se modifica ni se copia al sitio
  --bytes, --sha256  los del registro de instaladores: si el archivo no coincide, no se cifra nada
  --codigo-en     archivo de texto, FUERA de este repositorio, con el código de acceso en la primera línea
  --nuevo-codigo  crea un código nuevo y lo escribe en --codigo-en (que no debe existir)

El código de acceso no se escribe en la pantalla, ni en beta.json, ni en las páginas.

Formato del archivo cifrado (YPB1), el mismo que lee la página (tools/generar_beta.py):
  bytes 0-3    "YPB1"
  bytes 4-19   sal (16 bytes al azar)
  bytes 20-31  nonce (12 bytes al azar)
  bytes 32-    AES-256-GCM del instalador (texto cifrado + etiqueta de 16 bytes); dato asociado: los 32 bytes de cabecera
  llave        PBKDF2-HMAC-SHA256(código normalizado, sal, ITERACIONES) -> 32 bytes
  código       20 caracteres de ALFABETO (100 bits al azar); normalizado: en mayúsculas y solo letras y cifras

beta.json lleva además un «verificador»: nonce (12 bytes) + AES-256-GCM de TEXTO_VERIFICADOR con la misma llave
(dato asociado: MAGIA + "v"). Con él la página sabe si el código es correcto antes de descargar el archivo.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

RAIZ = Path(__file__).resolve().parent.parent
MAGIA = b"YPB1"
ITERACIONES = 600_000
ALFABETO = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # 32 caracteres; sin 0, 1, I ni O, que se confunden al copiar a mano
LARGO_CODIGO = 20                               # 20 x 5 bits = 100 bits
TEXTO_VERIFICADOR = b"YPB1 verificador"
DATO_VERIFICADOR = MAGIA + b"v"


def normalizar(codigo: str) -> str:
    """Igual que la página: en mayúsculas y solo letras y cifras (se quitan guiones y espacios)."""
    return re.sub(r"[^0-9A-Z]", "", codigo.upper())


def codigo_nuevo() -> str:
    c = "".join(secrets.choice(ALFABETO) for _ in range(LARGO_CODIGO))
    return "-".join(c[i:i + 5] for i in range(0, LARGO_CODIGO, 5))


def codigo_valido(codigo: str) -> bool:
    n = normalizar(codigo)
    return len(n) == LARGO_CODIGO and all(c in ALFABETO for c in n)


def llave(codigo: str, sal: bytes, iteraciones: int = ITERACIONES) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", normalizar(codigo).encode("ascii"), sal, iteraciones, 32)


def cifrar(claro: bytes, codigo: str, sal: bytes, nonce: bytes, iteraciones: int = ITERACIONES) -> bytes:
    cabecera = MAGIA + sal + nonce
    return cabecera + AESGCM(llave(codigo, sal, iteraciones)).encrypt(nonce, claro, cabecera)


def descifrar(cifrado: bytes, codigo: str, iteraciones: int = ITERACIONES) -> bytes:
    """El instalador; InvalidTag si el código no es el suyo o el archivo está cambiado."""
    cabecera = cifrado[:32]
    if len(cifrado) < 48 or cabecera[:4] != MAGIA:
        raise ValueError("no es un archivo YPB1")
    return AESGCM(llave(codigo, cabecera[4:20], iteraciones)).decrypt(cabecera[20:32], cifrado[32:], cabecera)


def verificador(codigo: str, sal: bytes, nonce: bytes, iteraciones: int = ITERACIONES) -> bytes:
    return nonce + AESGCM(llave(codigo, sal, iteraciones)).encrypt(nonce, TEXTO_VERIFICADOR, DATO_VERIFICADOR)


def verificador_vale(v: bytes, codigo: str, sal: bytes, iteraciones: int = ITERACIONES) -> bool:
    try:
        return AESGCM(llave(codigo, sal, iteraciones)).decrypt(v[:12], v[12:], DATO_VERIFICADOR) == TEXTO_VERIFICADOR
    except InvalidTag:
        return False


def leer_codigo(ruta: Path) -> str:
    lineas = ruta.read_text("utf-8-sig").splitlines()
    codigo = lineas[0].strip() if lineas else ""
    if not codigo_valido(codigo):
        raise SystemExit(f"{ruta}: la primera línea no es un código de acceso válido")
    return codigo


def main() -> int:
    p = argparse.ArgumentParser(description="Cifra el instalador de Windows para la página beta/windows/")
    p.add_argument("--instalador", required=True, type=Path)
    p.add_argument("--version", required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--bytes", required=True, type=int)
    p.add_argument("--sha256", required=True)
    p.add_argument("--codigo-en", required=True, type=Path)
    p.add_argument("--nuevo-codigo", action="store_true")
    a = p.parse_args()

    ruta_codigo = a.codigo_en.resolve()
    if ruta_codigo.is_relative_to(RAIZ):
        raise SystemExit("--codigo-en tiene que estar fuera de este repositorio (el sitio es público)")
    claro = a.instalador.read_bytes()
    sha = hashlib.sha256(claro).hexdigest().upper()
    if len(claro) != a.bytes or sha != a.sha256.upper():
        raise SystemExit(f"{a.instalador.name}: {len(claro)} bytes, SHA-256 {sha}: no es el instalador indicado; no se cifra nada")
    if claro[:2] != b"MZ":
        raise SystemExit(f"{a.instalador.name}: no parece un programa de Windows")

    if a.nuevo_codigo:
        if ruta_codigo.exists():
            raise SystemExit(f"{ruta_codigo} ya existe: no se sobrescribe un código de acceso")
        ruta_codigo.parent.mkdir(parents=True, exist_ok=True)
        with open(ruta_codigo, "x", encoding="utf-8", newline="\n") as f:
            f.write(codigo_nuevo() + "\n")
    codigo = leer_codigo(ruta_codigo)

    sal = os.urandom(16)
    cifrado = cifrar(claro, codigo, sal, os.urandom(12))
    v = verificador(codigo, sal, os.urandom(12))

    # Comprobación antes de escribir nada: con el código sale el mismo instalador; con otro código, nada
    if hashlib.sha256(descifrar(cifrado, codigo)).hexdigest().upper() != sha or not verificador_vale(v, codigo, sal):
        raise SystemExit("el archivo cifrado no devuelve el instalador: no se escribe nada")
    otro = codigo_nuevo()
    try:
        descifrar(cifrado, otro)
        raise SystemExit("el archivo cifrado se abre con otro código: no se escribe nada")
    except InvalidTag:
        pass
    if verificador_vale(v, otro, sal):
        raise SystemExit("el verificador acepta otro código: no se escribe nada")

    nombre = Path(a.instalador.name).with_suffix(".bin").name
    carpeta = RAIZ / "beta" / "windows"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / nombre).write_bytes(cifrado)
    datos = {"windows": {
        "archivo": a.instalador.name, "version": a.version, "commit": a.commit, "bytes": len(claro), "sha256": sha,
        "cifrado": {"archivo": nombre, "formato": MAGIA.decode("ascii"), "bytes": len(cifrado),
                    "sha256": hashlib.sha256(cifrado).hexdigest().upper(), "iteraciones": ITERACIONES,
                    "sal": sal.hex(), "verificador": v.hex()},
    }}
    (RAIZ / "beta.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", "utf-8", newline="\n")
    print(f"beta/windows/{nombre}: {len(cifrado)} bytes; beta.json escrito. El código de acceso está en {ruta_codigo} (no se muestra).")
    print("Ahora: python tools/generar_beta.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
