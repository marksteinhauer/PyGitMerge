# Configuration SSH

Lorsque vous transférez du code avec `git push` ou `git pull` via SSH, Git
a besoin de deux choses : un *programme SSH* qui établit la connexion sécurisée,
et une *clé SSH* qui vous identifie auprès du serveur — similaire à une clé
numérique.

## Le problème le plus courant sur Windows

Sous Windows, il existe deux programmes SSH différents :

- **Git Bash SSH** (`Git\usr\bin\ssh.exe`) : Livré avec l'installation de Git.
  S'exécute dans Git Bash avec son propre agent SSH qui a votre clé chargée.
- **SSH système Windows** (`C:\Windows\System32\OpenSSH\ssh.exe`) : Intégré
  à Windows. Utilise le service OpenSSH de Windows, qui est souvent désactivé
  ou ne connaît pas votre clé.

Si vous pouvez faire un push dans **Git Bash** mais recevez
`Permission denied (publickey)` dans PyGitMerge ou la fenêtre CMD, c'est parce
que Git utilise le mauvais programme SSH.

---

## Programme SSH {#ssh-programm}

Ici vous spécifiez quel programme SSH Git doit utiliser.

**Comment trouver le bon chemin ?**

Cliquez sur **Auto-Détecter** — PyGitMerge cherchera automatiquement le
meilleur programme SSH sur votre ordinateur.

Si cela ne fonctionne pas : Ouvrez Git Bash et tapez :
```bash
which ssh
```
Le chemin affiché (p.ex. `/usr/bin/ssh` ou
`C:/Program Files/Git/usr/bin/ssh`) est le bon.

---

## Fichier de clé SSH {#ssh-key}

Votre clé SSH privée se trouve généralement dans
`C:\Users\VOTRENOM\.ssh\` (Windows) ou `~/.ssh/` (Linux/macOS).

Noms de fichiers typiques :
- `id_ed25519` — recommandé (moderne, plus sûr)
- `id_rsa` — format plus ancien, mais largement utilisé
- `id_ecdsa`

Sélectionnez toujours le fichier **sans** l'extension `.pub`. Le fichier `.pub`
est votre clé publique, stockée sur votre serveur Git. Le fichier sans `.pub`
est votre clé privée, qui ne doit jamais être partagée.

Ce champ est **optionnel** — si vide, SSH cherchera automatiquement une
clé correspondante.

---

## Permissions {#permissions}

SSH est délibérément strict : si d'autres utilisateurs sur votre ordinateur
pouvaient accéder à votre clé privée, SSH refusera d'utiliser la clé — même
si tout le reste est correct.

Si PyGitMerge signale « permissions trop ouvertes », cliquez sur
**Corriger les permissions**. PyGitMerge définira automatiquement les
droits d'accès corrects (vous seul pouvez lire la clé).

---

## Tester la connexion {#connection-test}

Cliquez sur **Tester la connexion** pour vérifier si l'authentification SSH
fonctionne avec les paramètres sélectionnés. PyGitMerge vous montrera
directement si la connexion réussit ou ce qui a échoué.

---

## Auto-Détecter {#auto-detect}

Le bouton **Auto-Détecter** cherche automatiquement :

1. L'installation SSH de votre installation Git (préférée)
2. D'autres programmes SSH sur votre système
3. Des clés SSH dans `~/.ssh/` (Ed25519 est préféré)

Les deux champs sont ensuite remplis automatiquement. Vous pouvez toujours
ajuster les valeurs manuellement.

---

## Hôte de test {#test-host}

Le champ « Hôte de test » dans le test de connexion indique contre quel
serveur la connexion SSH est vérifiée.

PyGitMerge remplit ce champ automatiquement à partir du dépôt actuellement
ouvert — si vous avez un projet de `git.example.com` ouvert,
`git.example.com` est automatiquement utilisé comme hôte de test.

**Quand ajuster manuellement ?**

- Aucun dépôt ouvert : PyGitMerge utilise `github.com` par défaut. Si
  votre serveur est différent, saisissez-le manuellement.
- Vous voulez tester un serveur spécifique indépendamment du projet ouvert.

**Format :** Saisissez uniquement le nom d'hôte, sans `git@` ni chemin —
p.ex. `git.example.com` au lieu de `git@git.example.com:team/project`.

---

## Erreur d'authentification SSH {#ssh-fehler-dialog}

Lorsque vous faites un push ou un fetch et que PyGitMerge affiche le
dialogue « Échec de l'authentification SSH », Git n'a pas pu établir de
connexion SSH au serveur. La raison la plus courante sous Windows : Git
utilise le mauvais programme SSH.

**Que faire ?**

Cliquez sur « Ouvrir les paramètres SSH » — PyGitMerge saute directement
à l'onglet SSH dans la Configuration Git. Cliquez sur **Auto-Détecter**
puis sur **Tester la connexion**.

Si le test réussit, réessayez le push.

**Si le test échoue :**

- Vérifiez que votre clé SSH est enregistrée sur votre serveur Git
  (GitHub → Settings → SSH Keys, GitLab → User Settings → SSH Keys)
- Vérifiez que les permissions de votre clé sont correctes (PyGitMerge
  affiche un avertissement sinon — cliquez sur « Corriger les permissions »)
- Lisez la section [Port 22 bloqué](#port-blocked) si vous travaillez
  dans un environnement d'entreprise

---

## PuTTY et Pageant (Environnements d'entreprise) {#putty-pageant}

Dans certaines organisations — typiquement les banques, assurances et
administrations — **PuTTY** est installé comme client SSH standard au
lieu d'OpenSSH. Git communique alors via `plink.exe` (PuTTY Link) au
lieu de `ssh.exe`.

**Comment le savoir ?**

Si « Auto-Détecter » de PyGitMerge trouve un chemin contenant `plink`
(p.ex. `C:\Program Files\PuTTY\plink.exe`), vous êtes dans un
environnement PuTTY. PyGitMerge l'affiche directement sous le champ
de l'exécutable.

**Qu'est-ce que Pageant ?**

Pageant est l'agent SSH de PuTTY — il stocke votre clé privée déchiffrée
en mémoire pour que vous n'ayez pas à entrer votre mot de passe à chaque
push. Il s'exécute comme une icône dans la barre système de Windows.

**Charger une clé dans Pageant :**

1. Lancez **Pageant** — il apparaît comme une icône dans la barre système
   de Windows (un petit ordinateur avec un chapeau)
2. Clic droit sur l'icône Pageant → **Add Key**
3. Sélectionnez votre fichier de clé privée `.ppk` et entrez la phrase
   secrète si demandée
4. La clé reste chargée jusqu'à ce que vous fermiez Pageant ou vous déconnectiez

> **Note :** Pageant n'accepte que les clés au format `.ppk` de PuTTY. Si
> vous avez une clé OpenSSH (p.ex. `id_ed25519` ou `id_rsa`), vous devez
> d'abord la convertir avec **PuTTYgen** :
>
> 1. Ouvrez PuTTYgen → **Conversions** → **Import key**
> 2. Sélectionnez votre fichier de clé privée OpenSSH
> 3. Cliquez sur **Save private key** → enregistrez en `.ppk`

**Important avec PuTTY/plink :**

- Pageant doit être en cours d'exécution et avoir votre clé chargée
  avant de faire un push
- Le champ « Fichier de clé SSH » dans PyGitMerge n'est pas pertinent
  avec PuTTY — la gestion des clés est assurée par Pageant
- PyGitMerge détecte automatiquement `plink.exe` et utilise la bonne
  variable d'environnement (`GIT_SSH` au lieu de `GIT_SSH_COMMAND`)

---

## Port 22 bloqué {#port-blocked}

Si le test de connexion échoue avec « Connection refused » ou un timeout,
le port 22 est peut-être bloqué par un pare-feu. C'est courant dans les
environnements d'entreprise.

**GitHub et GitLab** permettent SSH alternativement sur le port 443 :

```
# Ajouter à ~/.ssh/config :
Host github.com
    Hostname ssh.github.com
    Port 443
    User git

Host gitlab.com
    Hostname altssh.gitlab.com
    Port 443
    User git
```

Après ce changement, `git push` fonctionne sur le port 443 — même quand
le port 22 est bloqué.

**Serveurs Git internes :** Demandez à votre administrateur si SSH est
proposé sur un autre port, ou si un VPN est nécessaire.

---

## Aperçu de ~/.ssh/config {#ssh-config-viewer}

L'onglet SSH dans la Configuration Git affiche le contenu actuel de votre
fichier `~/.ssh/config`. Ce fichier est l'outil approprié pour les
paramètres SSH permanents par serveur.

**Que peut faire ~/.ssh/config ?**

Vous pouvez spécifier par serveur Git :
- Quelle clé SSH utiliser
- Sur quel port se connecter
- Quel nom d'utilisateur utiliser

Exemple pour deux serveurs différents avec des clés différentes :

```
Host github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github

Host git.example.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    Port 22
```

Les entrées dans `~/.ssh/config` s'appliquent à **tous les outils SSH
simultanément** — Git Bash, CMD, PyGitMerge, etc.

**Modifier le fichier :**

Cliquez sur « Ouvrir dans l'éditeur de texte » — PyGitMerge ouvre le
fichier dans l'éditeur de texte par défaut de votre système. Si le
fichier n'existe pas encore, PyGitMerge le crée automatiquement.
