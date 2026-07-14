# Configuración SSH

Cuando transfieres código con `git push` o `git pull` a través de SSH, Git
necesita dos cosas: un *programa SSH* que establezca la conexión segura, y una
*clave SSH* que te identifique ante el servidor — similar a una llave digital.

## El problema más común en Windows

En Windows hay dos programas SSH diferentes:

- **Git Bash SSH** (`Git\usr\bin\ssh.exe`): Viene con la instalación de Git.
  Se ejecuta en Git Bash con su propio agente SSH que tiene tu clave cargada.
- **SSH del sistema Windows** (`C:\Windows\System32\OpenSSH\ssh.exe`): Integrado
  en Windows. Usa el servicio OpenSSH de Windows, que a menudo está desactivado
  o no conoce tu clave.

Si puedes hacer push en **Git Bash** pero recibes `Permission denied (publickey)`
en PyGitMerge o en la ventana CMD, es porque Git está usando el programa SSH
incorrecto.

---

## Programa SSH {#ssh-programm}

Aquí especificas qué programa SSH debe usar Git.

**¿Cómo encuentro la ruta correcta?**

Haz clic en **Auto-Detectar** — PyGitMerge buscará automáticamente el mejor
programa SSH en tu computadora.

Si eso no funciona: Abre Git Bash y escribe:
```bash
which ssh
```
La ruta mostrada (p.ej. `/usr/bin/ssh` o
`C:/Program Files/Git/usr/bin/ssh`) es la correcta.

---

## Archivo de clave SSH {#ssh-key}

Tu clave SSH privada normalmente se encuentra en
`C:\Users\TUNOMBRE\.ssh\` (Windows) o `~/.ssh/` (Linux/macOS).

Nombres de archivo típicos:
- `id_ed25519` — recomendado (moderno, más seguro)
- `id_rsa` — formato más antiguo, pero ampliamente usado
- `id_ecdsa`

Siempre selecciona el archivo **sin** la extensión `.pub`. El archivo `.pub`
es tu clave pública, que está almacenada en tu servidor Git. El archivo sin
`.pub` es tu clave privada, que nunca debe compartirse.

Este campo es **opcional** — si se deja vacío, SSH buscará automáticamente
una clave adecuada.

---

## Permisos {#permissions}

SSH es deliberadamente estricto: si otros usuarios en tu computadora pudieran
acceder a tu clave privada, SSH se negará a usarla — incluso si todo lo demás
es correcto.

Si PyGitMerge informa "permisos demasiado abiertos", haz clic en
**Corregir permisos**. PyGitMerge establecerá automáticamente los derechos
de acceso correctos (solo tú puedes leer la clave).

---

## Probar conexión {#connection-test}

Haz clic en **Probar conexión** para verificar si la autenticación SSH
funciona con la configuración seleccionada. PyGitMerge te mostrará
directamente si la conexión fue exitosa o qué salió mal.

---

## Auto-Detectar {#auto-detect}

El botón **Auto-Detectar** busca automáticamente:

1. La instalación SSH de tu instalación de Git (preferida)
2. Otros programas SSH en tu sistema
3. Claves SSH en `~/.ssh/` (se prefiere Ed25519)

Ambos campos se rellenan automáticamente. Siempre puedes ajustar los
valores manualmente.

---

## Host de prueba {#test-host}

El campo "Host de prueba" en la prueba de conexión indica contra qué
servidor se verifica la conexión SSH.

PyGitMerge llena este campo automáticamente desde el repositorio abierto
actualmente — si tienes un proyecto de `git.example.com` abierto, se usa
automáticamente `git.example.com` como host de prueba.

**¿Cuándo ajustar manualmente?**

- Sin repositorio abierto: PyGitMerge usa `github.com` como respaldo. Si
  tu servidor es diferente, ingrésalo manualmente.
- Quieres probar un servidor específico independientemente del proyecto
  abierto.

**Formato:** Ingresa solo el nombre del host, sin `git@` ni rutas — p.ej.
`git.example.com` en vez de `git@git.example.com:team/project`.

---

## Error de autenticación SSH {#ssh-fehler-dialog}

Cuando haces push o fetch y PyGitMerge muestra el diálogo "Autenticación
SSH fallida", Git no pudo establecer una conexión SSH al servidor. La
razón más común en Windows: Git está usando el programa SSH incorrecto.

**¿Qué hacer?**

Haz clic en "Abrir configuración SSH" — PyGitMerge salta directamente a
la pestaña SSH en la Configuración Git. Haz clic en **Auto-Detectar** y
luego en **Probar conexión**.

Si la prueba es exitosa, intenta el push de nuevo.

**Si la prueba falla:**

- Verifica que tu clave SSH esté registrada en tu servidor Git
  (GitHub → Settings → SSH Keys, GitLab → User Settings → SSH Keys)
- Verifica que los permisos de tu clave sean correctos (PyGitMerge muestra
  una advertencia si no — haz clic en "Corregir permisos")
- Lee la sección [Puerto 22 bloqueado](#port-blocked) si trabajas en un
  entorno empresarial

---

## PuTTY y Pageant (Entornos empresariales) {#putty-pageant}

En algunas organizaciones — típicamente bancos, aseguradoras y agencias
gubernamentales — **PuTTY** está instalado como cliente SSH estándar en
vez de OpenSSH. Git se comunica entonces a través de `plink.exe`
(PuTTY Link) en vez de `ssh.exe`.

**¿Cómo lo sé?**

Si "Auto-Detectar" de PyGitMerge encuentra una ruta que contiene `plink`
(p.ej. `C:\Program Files\PuTTY\plink.exe`), estás en un entorno PuTTY.
PyGitMerge lo muestra directamente debajo del campo del ejecutable.

**¿Qué es Pageant?**

Pageant es el agente SSH de PuTTY — almacena tu clave privada
descifrada en memoria para que no tengas que ingresar tu contraseña en
cada push. Se ejecuta como un icono en la bandeja del sistema de Windows.

**Cargar una clave en Pageant:**

1. Inicia **Pageant** — aparece como un icono en la bandeja del sistema
   de Windows (un pequeño ordenador con sombrero)
2. Haz clic derecho en el icono de Pageant → **Add Key**
3. Selecciona tu archivo de clave privada `.ppk` e introduce la contraseña
   si se solicita
4. La clave permanece cargada hasta que cierres Pageant o cierres sesión

> **Nota:** Pageant solo acepta claves en formato `.ppk` de PuTTY. Si
> tienes una clave OpenSSH (p.ej. `id_ed25519` o `id_rsa`), necesitas
> convertirla primero con **PuTTYgen**:
>
> 1. Abre PuTTYgen → **Conversions** → **Import key**
> 2. Selecciona tu archivo de clave privada OpenSSH
> 3. Haz clic en **Save private key** → guárdalo como `.ppk`

**Importante con PuTTY/plink:**

- Pageant debe estar ejecutándose y tener tu clave cargada antes de
  hacer push
- El campo "Archivo de clave SSH" en PyGitMerge no es relevante con
  PuTTY — la gestión de claves la maneja Pageant
- PyGitMerge detecta automáticamente `plink.exe` y usa la variable de
  entorno correcta (`GIT_SSH` en vez de `GIT_SSH_COMMAND`)

---

## Puerto 22 bloqueado {#port-blocked}

Si la prueba de conexión falla con "Connection refused" o un timeout,
el puerto 22 podría estar bloqueado por un firewall. Esto es común en
entornos empresariales.

**GitHub y GitLab** permiten SSH alternativamente por el puerto 443:

```
# Agregar a ~/.ssh/config:
Host github.com
    Hostname ssh.github.com
    Port 443
    User git

Host gitlab.com
    Hostname altssh.gitlab.com
    Port 443
    User git
```

Después de este cambio, `git push` funciona por el puerto 443 — incluso
cuando el puerto 22 está bloqueado.

**Servidores Git internos:** Pregunta a tu administrador si SSH se ofrece
en un puerto diferente, o si se requiere VPN.

---

## Vista previa de ~/.ssh/config {#ssh-config-viewer}

La pestaña SSH en la Configuración Git muestra el contenido actual de tu
archivo `~/.ssh/config`. Este archivo es la herramienta apropiada para
configuraciones SSH permanentes por servidor.

**¿Qué puede hacer ~/.ssh/config?**

Puedes especificar por servidor Git:
- Qué clave SSH usar
- Por qué puerto conectar
- Qué nombre de usuario usar

Ejemplo para dos servidores diferentes con claves diferentes:

```
Host github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github

Host git.example.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    Port 22
```

Las entradas en `~/.ssh/config` aplican a **todas las herramientas SSH
simultáneamente** — Git Bash, CMD, PyGitMerge, etc.

**Editar el archivo:**

Haz clic en "Abrir en editor de texto" — PyGitMerge abre el archivo en
el editor de texto predeterminado de tu sistema. Si el archivo no existe
aún, PyGitMerge lo crea automáticamente.
