# Autenticación

La **Autenticación** es el proceso mediante el cual usted se identifica ante un servidor de Git (como GitHub, GitLab o Bitbucket). PyGitMerge soporta varios métodos de autenticación.

## ¿Cuándo necesito autenticación?

Necesita autenticación para:
- **Push**: Subir cambios a un servidor
- **Pull/Fetch de Repositories privados**: Obtener cambios de repos privados
- **Clone de Repositories privados**: Descargar repos privados

**No** necesita autenticación para:
- Clone/Pull/Fetch de Repositories públicos (solo lectura)

## Métodos de autenticación

### 1. Clave SSH (Recomendado)

SSH es el método más seguro y conveniente. Una vez configurado, nunca necesita ingresar una contraseña.

PyGitMerge soporta SSH nativamente a través de la biblioteca pygit2. Esto significa:
- **Sin herramienta SSH externa requerida** - SSH funciona directamente
- **Detección automática de claves** - Encuentra claves en `~/.ssh/`
- **Soporte de SSH-Agent** - Usa sesiones de SSH-Agent existentes
- **Diálogo de Passphrase** - Para claves protegidas aparece un diálogo

#### Tipos de claves soportados

- **Ed25519** (recomendado, moderno y seguro)
- **RSA** (4096-bit recomendado)
- **ECDSA**
- **DSA** (obsoleto, no recomendado)

#### Requisitos

1. Un par de claves SSH en su computadora
2. La clave pública debe estar registrada en el servidor de Git

#### Crear clave SSH

**Linux/macOS (Terminal):**
```bash
ssh-keygen -t ed25519 -C "su@email.com"
```

**Windows (PowerShell o Git Bash):**
```bash
ssh-keygen -t ed25519 -C "su@email.com"
```

La clave se guarda por defecto en `~/.ssh/id_ed25519`.

#### Registrar clave pública

1. Copie el contenido de `~/.ssh/id_ed25519.pub`
2. Agréguela en su proveedor de Git:
   - **GitHub**: Settings -> SSH and GPG keys -> New SSH key
   - **GitLab**: Preferences -> SSH Keys
   - **Bitbucket**: Personal settings -> SSH keys

#### Usar URL SSH

Use URLs SSH al clonar:
```
git@github.com:username/repository.git
git@gitlab.com:username/repository.git
```

En lugar de URLs HTTPS:
```
https://github.com/username/repository.git
```

#### SSH-Agent

El SSH-Agent guarda sus claves descifradas en memoria, así solo necesita ingresar la passphrase una vez.

**Linux:**
```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

**Windows (OpenSSH):**
El OpenSSH Authentication Agent debe ejecutarse como servicio.

**macOS:**
El Keychain gestiona las claves SSH automáticamente.

### 2. Personal Access Token (HTTPS)

Para URLs HTTPS necesita un Personal Access Token (PAT) en lugar de su contraseña.

#### Crear Token

**GitHub:**
1. Vaya a [github.com/settings/tokens](https://github.com/settings/tokens)
2. "Generate new token (classic)"
3. Seleccione scopes: mínimo `repo`
4. Copie el token (¡solo se muestra una vez!)

**GitLab:**
1. Vaya a User Settings -> Access Tokens
2. Cree un token con `read_repository` y `write_repository`
3. Copie el token

**Bitbucket:**
1. Vaya a Personal settings -> App passwords
2. Cree un App password con permisos de Repository

#### Usar Token

Cuando PyGitMerge solicite credenciales:
- **Nombre de usuario**: Su nombre de usuario de Git
- **Contraseña**: El token (¡NO su contraseña real!)

#### Guardar Token

PyGitMerge puede guardar tokens:
1. Active "Guardar credenciales" en el diálogo
2. El token se guarda de forma segura en el keyring del sistema:
   - **Windows**: Windows Credential Manager
   - **macOS**: Keychain
   - **Linux**: GNOME Keyring o KWallet

### 3. Git Credential Manager

Si tiene instalado Git for Windows, el Git Credential Manager (GCM) viene incluido. Guarda credenciales automáticamente.

PyGitMerge usa el GCM si está instalado:
1. En el primer Push/Pull se abre una ventana del navegador
2. Inicie sesión
3. Las credenciales se guardan automáticamente

## Escenarios comunes

### Escenario 1: Primer Push a GitHub (HTTPS)

1. Clonó un repo con `https://github.com/...`
2. Hace cambios y quiere hacer Push
3. PyGitMerge solicita credenciales
4. Ingrese su nombre de usuario de GitHub
5. Ingrese un Personal Access Token como contraseña
6. Active "Guardar credenciales"

### Escenario 2: SSH con Passphrase

1. Su clave SSH está protegida con passphrase
2. PyGitMerge solicita la passphrase
3. Ingrese la passphrase
4. Opcional: "Recordar para esta sesión"

### Escenario 3: Repository corporativo detrás de Proxy

1. Vaya a **Editar -> Preferencias -> Red**
2. Configure el proxy:
   - Dirección del proxy
   - Puerto
   - Opcional: Usuario/Contraseña
3. PyGitMerge usa el proxy para todas las operaciones remotas

### Escenario 4: Azure DevOps

Azure DevOps soporta:
- Personal Access Tokens (como GitHub)
- Autenticación Azure AD (a través de Git Credential Manager)

Recomendación: Instale el [Git Credential Manager](https://github.com/git-ecosystem/git-credential-manager) para la mejor experiencia.

## Solución de problemas

### "Authentication failed"

**Posibles causas:**
- Token expirado -> Crear nuevo token
- Permisos incorrectos -> El token necesita scope `repo`
- Usuario incorrecto -> Verifique mayúsculas/minúsculas

**Solución:**
1. Cree un nuevo token
2. Elimine credenciales guardadas antiguas
3. Intente de nuevo

### "Permission denied (publickey)"

**Causa:** Clave SSH no reconocida

**Soluciones:**
1. Verifique si el SSH-Agent está ejecutándose: `ssh-add -l`
2. Agregue la clave: `ssh-add ~/.ssh/id_ed25519`
3. Verifique si la clave pública está registrada
4. Pruebe la conexión: `ssh -T git@github.com`

### "Could not read from remote repository"

**Posibles causas:**
- El Repository no existe
- Sin acceso al Repository privado
- URL incorrecta

**Solución:**
1. Verifique la URL del Repository
2. Asegúrese de tener acceso
3. Verifique su autenticación

### Eliminar credenciales guardadas

**Windows:**
1. Abra "Administrador de credenciales"
2. Busque `git:https://github.com`
3. Elimine la entrada

**macOS:**
1. Abra "Acceso a Llaveros"
2. Busque `github.com`
3. Elimine la entrada

**Linux (GNOME):**
1. Abra "Contraseñas y claves" (Seahorse)
2. Busque la entrada
3. Elimínela

## Mejores prácticas

### Seguridad

1. **Use SSH en lugar de HTTPS** cuando sea posible
2. **Proteja las claves SSH con passphrase**
3. **Use tokens en lugar de contraseñas** para HTTPS
4. **Limite los permisos del token** a lo necesario
5. **Establezca fecha de expiración para tokens**
6. **Nunca comparta claves SSH privadas ni tokens**

### Conveniencia

1. **Use el SSH-Agent** para cachear passphrases
2. **Guarde credenciales** en el keyring del sistema
3. **Use Git Credential Manager** en Windows
4. **Configure SSH-Config** para múltiples claves

### Ejemplo de SSH-Config

Para múltiples cuentas (ej. personal + trabajo):

```
# ~/.ssh/config

# Cuenta GitHub personal
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_personal

# Cuenta GitHub de trabajo
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_work
```

Luego clone con:
```
git clone git@github-work:empresa/repo.git
```

## Atajos de teclado

| Acción | Atajo |
|--------|-------|
| Push | `Ctrl+Shift+P` |
| Pull | `Ctrl+Shift+L` |
| Fetch | `Ctrl+Shift+F` |

## Próximos pasos

- Aprenda más sobre [Operaciones remotas](remote-operations.md)
- Entienda [Remotes](../concepts/remotes.md) conceptualmente
- Vea [Solución de problemas](../troubleshooting/common-issues.md) para más ayuda
