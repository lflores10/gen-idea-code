# Descripción de la herramienta Python

Este directorio proporciona dos formas de uso:

- Versión GUI (PySide6): Con interfaz gráfica, adecuada para operaciones manuales
- Versión CLI (línea de comandos): Adecuada para scripting y uso por lotes

## Estructura de directorios

```text
gen-idea-code/
└─ python-code/
   ├─ app_gui.py              # Entrada GUI
   ├─ cli_app.py              # Entrada CLI
   ├─ genCa.py                # Generación de certificados
   ├─ geniCode.py             # Lógica de generación de códigos de activación y paquetes comprimidos
   ├─ license_part.py         # Construcción de JSON de License
   ├─ run.sh                  # Script de un clic para macOS/Linux
   ├─ run.bat                 # Script de un clic para Windows
   ├─ ja-netfilter/           # Directorio de plantilla de empaquetado
   ├─ requirements.txt        # Dependencias de ejecución
   └─ requirements-build.txt  # Dependencias de empaquetado
```

## Preparación del entorno

macOS / Linux:

```bash
cd /path/to/gen-idea-code/python-code
python3 -m pip install -r requirements.txt
```

Windows:

```bat
cd C:\path\to\gen-idea-code\python-code
py -m pip install -r requirements.txt
```

## Uso de GUI

macOS / Linux:

```bash
cd /path/to/gen-idea-code/python-code
python3 app_gui.py
```

Windows:

```bat
cd C:\path\to\gen-idea-code\python-code
py app_gui.py
```

Explicación:

- La GUI mostrará los parámetros de VM y admitirá copia de un clic
- La GUI generará códigos de activación y admitirá copia de un clic
- El directorio de salida predeterminado de la GUI es el directorio actual `python-code`, se recomienda cambiarlo manualmente a un directorio independiente, por ejemplo `/tmp/gen-idea-output` o `C:\temp\gen-idea-output`

## Uso de CLI

macOS / Linux:

```bash
cd /path/to/gen-idea-code/python-code
python3 cli_app.py \
  --user-name "NoBody" \
  --day "2036-04-02" \
  --out "/tmp/gen-idea-output"
```

Windows:

```bat
cd C:\path\to\gen-idea-code\python-code
py cli_app.py ^
  --user-name "NoBody" ^
  --day "2036-04-02" ^
  --out "C:\temp\gen-idea-output"
```

Deshabilitar la generación de paquetes comprimidos:

```bash
python3 cli_app.py \
  --user-name "NoBody" \
  --day "2036-04-02" \
  --out "/tmp/gen-idea-output" \
  --no-zip
```

## Script de un clic

macOS / Linux:

```bash
cd /path/to/gen-idea-code/python-code
chmod +x run.sh
./run.sh
```

Windows:

```bat
cd C:\path\to\gen-idea-code\python-code
run.bat
```

Explicación:

- `run.sh` y `run.bat` llamarán a `cli_app.py`
- El directorio de salida predeterminado es `output/` en el directorio actual
- Preguntará si generar `ja-netfilter.zip`

## Estructura de salida

Cuando el directorio de salida es `/tmp/gen-idea-output`, la salida típica es la siguiente:

```text
/tmp/gen-idea-output/
├─ ja-netfilter/
│  ├─ README.pdf
│  ├─ activeCode.txt
│  ├─ ca.crt
│  ├─ ca.key
│  ├─ ja-netfilter.jar
│  ├─ sha1sum.txt
│  ├─ config/
│  │  ├─ dns.conf
│  │  ├─ env.conf
│  │  ├─ native.conf
│  │  ├─ power.conf
│  │  └─ url.conf
│  ├─ plugins/
│  └─ temp/
│     └─ license_part.json
└─ ja-netfilter.zip          # Opcional
```

Notas adicionales:

- `ja-netfilter/` es el directorio final a usar
- `ja-netfilter.zip` está al mismo nivel que `ja-netfilter/`, no se empaquetará dentro de sí mismo
- CLI escribirá `license_part.json` en `ja-netfilter/temp/`
- Actualmente, GUI escribirá `license_part.json` en el directorio raíz de `ja-netfilter/`, lo cual difiere ligeramente de CLI, pero no afecta el uso del código de activación

## Empaquetado de ejecutables

### macOS

```bash
cd /path/to/gen-idea-code/python-code
python3 -m pip install -r requirements.txt -r requirements-build.txt
PYINSTALLER_CONFIG_DIR=.pyinstaller \
pyinstaller --noconfirm --clean --windowed --onedir \
  --distpath dist \
  --workpath build \
  --add-data "ja-netfilter:ja-netfilter" \
  app_gui.py
```

Archivo de salida:

```text
/path/to/gen-idea-code/python-code/dist/app_gui.app
```

### Windows

```bat
cd C:\path\to\gen-idea-code\python-code
py -m pip install -r requirements.txt -r requirements-build.txt
pyinstaller --noconfirm --clean --windowed --onedir ^
  --distpath dist ^
  --workpath build ^
  --add-data "ja-netfilter;ja-netfilter" ^
  app_gui.py
```

Directorio de salida:

```text
C:\path\to\gen-idea-code\python-code\dist\app_gui
```
