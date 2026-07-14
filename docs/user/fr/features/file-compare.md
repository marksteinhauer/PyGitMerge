# Compare Fichiers

Le **Compare Fichiers** feature lets vous view side-by-side differences entre any two fichiers, avec powerful preprocessing options à focus sur what matters. Perfect pour reviewing modifications, comparing versions, ou finding differences across branches.

## When à Use Compare Fichiers

Use ce feature when vous need à:
- **Compare two versions** de le same fichier from different branches ou commits
- **Review modifications** before committing ou merging
- **Find differences** entre configuration fichiers
- **Compare backups** avec actuel versions
- **Remove noise** like whitespace, case modifications, ou comments before comparison
- **Quickly spot** what actually changed entre fichier versions

**Note:** Ce est pour viewing differences only. To merge fichiers ou resolve conflicts, use le [Merge Fichiers](merge-files.md) feature.

## Opening le Compare Fichiers Dialog

There sont three ways à compare fichiers:

### From le Tools Menu
1. Go à **Tools → Compare Fichiers...** (ou appuyez `Ctrl+Shift+D`)
2. Sélectionnez votre fichiers dans le dialog
3. Choose preprocessing options if needed
4. Cliquez **Compare**

### From le Fichier Tree (Single Fichier)
1. Right-click any fichier dans le fichier tree
2. Sélectionnez **Compare avec Another Fichier...**
3. Choose le second fichier à compare avec
4. Cliquez **Compare**

### From le Fichier Tree (Two Fichiers)
1. Sélectionnez two fichiers using `Ctrl+Click`
2. Right-click sur le selection
3. Sélectionnez **Compare Selected Fichiers...**
4. Cliquez **Compare** (fichiers sont pre-filled)

### From Recent Comparisons
1. Open le Compare Fichiers dialog
2. Cliquez un item dans le **Recent Comparisons** list à charger fichiers
3. Or double-click à charger et compare immediately

## Le Compare Fichiers Dialog

### Fichier Selection

**Left Fichier** et **Right Fichier**:
- Cliquez le dossier icon 📁 à parcourir pour fichiers
- Or type/paste fichier paths directly
- Fichiers can be anywhere sur votre system (not just dans le dépôt)
- Dépôt fichiers can use relative paths (e.g., `src/main.py`)

**Swap Button** (⇄):
- Cliquez à swap left et right fichiers
- Useful if vous picked them dans le wrong order

### Preprocessing Options

Fine-tune what vous voir by preprocessing fichiers before comparison:

#### Normalize Whitespace
Removes whitespace differences by stripping leading/trailing whitespace et collapsing multiple spaces à single spaces before comparison.

**Use when:**
- Fichiers have different indentation styles
- Reformatting changed spacing only
- You care about code modifications, not formatting

**Technical note:** Fichiers sont preprocessed à normalize whitespace, then compared.

**Example:** `  print("hello")` et `    print("hello")` sont treated as identical.

#### Normalize Case
Removes case differences by converting all text à lowercase before comparison.

**Use when:**
- Comparing case-insensitive languages (SQL, HTML attributes)
- Fichiers have inconsistent capitalization
- Case modifications sont not meaningful

**Technical note:** Fichiers sont converted à lowercase before comparison.

**Example:** `MyFunction` et `myfunction` sont treated as identical.

#### Remove Comments
Removes comment-only lines from fichiers before comparison.

**Use when:**
- Documentation modifications don't matter pour votre review
- You want à focus sur code logic modifications only
- Comment formatting est noisy

**Supported languages:** Python, JavaScript, TypeScript, C++, C, Java, Go, Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R

**Auto-detection:** Language est detected from fichier extension automatically.

### Syntax Highlighting

Choose how à display le fichiers:
- **Auto-detect** (default): Detects language from fichier extension
- **Specific language**: Override auto-detection if needed
- **Plain Text**: No syntax highlighting

### Recent Comparisons

Le dialog remembers votre last 10 fichier comparisons:
- **Cliquez** un item à charger those fichiers into le pickers
- **Double-click** à charger et compare immediately
- **Clear Historique** removes all recent comparisons

Recent comparisons persist across PyGitMerge sessions.

## Le Comparison View

After clicking **Compare**, le **Unified Diff Dialog** opens affichant side-by-side differences.

### Understanding le Diff View

**Left Panneau**: Your "left" fichier (often le older ou incoming version)
**Right Panneau**: Your "right" fichier (often le newer ou actuel version)

**Color coding:**
- 🔴 **Red** highlighting: Content ce was removed ou changed
- 🟢 **Green** highlighting: Content ce was added ou changed
- ⚪ **White/neutral**: Unchanged content shown pour context

**Line numbers**: Shown sur both sides pour easy reference

### Navigation Controls

| Control | Action |
|---------|--------|
| **Next Change** (`Ctrl+]`) | Jump à next difference |
| **Previous Change** (`Ctrl+[`) | Jump à previous difference |
| **Scroll** | Both panels scroll together |

## Common Workflows

### Comparing Fichier Across Branches

**Scenario**: You made modifications à `config.py` dans un feature branche et want à compare avec le main branche version before merging.

1. Check out votre feature branche
2. **Tools → Compare Fichiers...** (`Ctrl+Shift+D`)
3. For left fichier: Sélectionnez `config.py` from main branche (use Git → Show Fichier at Revision)
4. For right fichier: Sélectionnez `config.py` from working directory
5. Enable **Normalize Whitespace** if vous reformatted code
6. Cliquez **Compare**
7. Review differences à ensure only intended modifications exist

**Result**: You voir exactly what changed, ignoring formatting noise.

### Reviewing Changed Fichier Before Commit

**Scenario**: You've edited `database.sql` et want à review votre modifications before committing.

1. Right-click `database.sql` dans le Modifications view
2. Sélectionnez **Compare avec HEAD**
3. Le dialog opens avec HEAD version (left) et working directory version (right)
4. Enable **Normalize Case** (SQL est case-insensitive)
5. Enable **Remove Comments** à focus sur actual schema modifications
6. Cliquez **Compare**
7. Verify votre modifications sont correct

**Result**: Confident commit avec no surprises.

### Finding Differences dans Config Fichiers

**Scenario**: You have `config.prod.json` et `config.dev.json` et want à voir what's different.

1. **Tools → Compare Fichiers...**
2. Sélectionnez `config.prod.json` (left) et `config.dev.json` (right)
3. Enable **Normalize Whitespace** (JSON formatting might differ)
4. Cliquez **Compare**
5. Review differences dans paramètres
6. Note which paramètres differ entre environments

**Result**: Clear understanding de environment-specific configuration.

### Comparing avec Recent Fichier

**Scenario**: You frequently compare `schema.sql` avec `schema_backup.sql` during development.

1. **Tools → Compare Fichiers...**
2. Look at **Recent Comparisons** section
3. Double-click le `schema.sql ↔ schema_backup.sql` entry
4. Comparison opens immediately avec votre previous paramètres

**Result**: Instant comparison de frequently-compared fichiers.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+D` | Open Compare Fichiers dialog |
| `Ctrl+[` | Previous change dans diff view |
| `Ctrl+]` | Next change dans diff view |
| `Escape` | Close actuel dialog |

## Tips et Best Practices

### Use Preprocessing Options Liberally
Don't be afraid à enable preprocessing options. They help vous focus sur meaningful modifications by removing noise from le comparison.

### Compare avec Recent Makes Repeated Comparisons Fast
If vous're iterating sur modifications et comparing repeatedly, use Recent Comparisons instead de selecting fichiers each time.

### Auto-detect Works pour Most Fichiers
Le syntax highlighting auto-detection works pour 25+ languages. You rarely need à manually select le language.

### Dépôt Fichiers Use Relative Paths
For fichiers dans votre dépôt, vous can use relative paths like `src/main.py` instead de full absolute paths.

### Fichier Selection est Flexible
You can compare:
- Two fichiers dans le dépôt
- Dépôt fichier avec external fichier
- Two external fichiers
- Same fichier at different revisions (use Git commandes à export)

### Clear Recent Historique Periodically
If votre Recent Comparisons list gets cluttered, click **Clear Historique** à start fresh.

## Troubleshooting

### "Fichier not found" Error

**Problem**: PyGitMerge can't find le fichier vous selected.

**Solutions**:
- Check le fichier chemin est correct (watch pour typos)
- Ensure le fichier hasn't been moved ou deleted
- For relative paths, make sure they're relative à le dépôt root
- Use absolute paths if vous're comparing fichiers outside le dépôt

### Binary Fichier Warning

**Problem**: "Cannot compare binary fichier" error appears.

**Explanation**: Text comparison only works pour text fichiers. Binary fichiers (images, executables, archives) can't be compared ce way.

**Solutions**:
- Verify le fichier est actually un text fichier
- Check le fichier encoding est UTF-8 ou ASCII
- Use specialized tools pour binary comparison if needed

### No Differences Shown

**Problem**: Comparison view affiche fichiers sont identical, but vous expected differences.

**Solutions**:
- Check if preprocessing options sont hiding le differences
  - Disable **Normalize Whitespace** if differences sont only dans spacing
  - Disable **Normalize Case** if differences sont only dans capitalization
  - Disable **Remove Comments** if modifications sont only dans comments
- Verify vous selected le correct fichiers (check fichier names carefully)
- Ensure vous're comparing different versions (not le same fichier twice)

### Comparison est Slow

**Problem**: Comparing large fichiers takes un long time.

**Explanation**: Very large fichiers (>10MB) can be slow à compare et display.

**Solutions**:
- Consider comparing smaller sections de le fichier
- Use command-line diff tools pour huge fichiers
- Check if le fichier est actually binary (large binary fichiers va error)

### Recent Comparisons Not Saving

**Problem**: Recent comparisons list est vide after restarting PyGitMerge.

**Solutions**:
- Ensure vous have écrire permissions pour le paramètres directory
- Check available disk space
- Try **Clear Historique** et then make un nouveau comparison

### Wrong Language pour Comment Removal

**Problem**: Comments aren't being removed, ou wrong syntax est used.

**Solutions**:
- Check le fichier extension matches le content (`.js` pour JavaScript, `.py` pour Python)
- Manually select le correct language from le **Syntax highlighting** dropdown
- Note: Some fichiers like `.h` sont ambiguous (could be C ou C++), override if needed

## Related Features

- [Directory Compare](directory-compare.md) - Compare entire directories at once
- [Merge Fichiers](merge-files.md) - Merge two fichiers together
- [Merge Editor](merge-editor.md) - Resolve merge conflicts visually
- [Modifications View](changes-view.md) - Voir what changed dans votre working directory
- [Historique](history.md) - Parcourir fichier historique et compare revisions

## Additional Resources

- Voir [Paramètres](settings.md) pour configuring compare behavior
- Learn about [Commandes Git](git-commands.md) pour working avec fichier revisions
- Explore [Word-Level Diff](word-level-merge.md) pour fine-grained differences
