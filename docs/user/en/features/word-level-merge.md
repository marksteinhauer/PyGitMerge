# Word-Level Merge

**Available since**: v1.0.35

Word-Level Merge allows you to merge long lines by splitting them into individual "words" based on a delimiter. This makes it much easier to resolve conflicts in structured data like CSV lists, XML attributes, or path lists.

## When to Use

Word-Level Merge is especially useful for:

- **CSV/TSV data**: Long comma or tab-separated lists
- **XML attributes**: Process lists or configuration values
- **JSON arrays**: Arrays written on a single line
- **Path variables**: `PATH`, `PYTHONPATH`, import lists
- **Any structured data** where differences are hard to spot in long lines

### Example Problem

Without Word-Level Merge, this conflict is hard to resolve:

```xml
OURS:   <processProperty>/Services/A.proc,/Services/B.proc,/Services/C.proc,/Services/D.proc</processProperty>
THEIRS: <processProperty>/Services/A.proc,/Services/C.proc,/Services/D.proc,/Services/E.proc</processProperty>
```

**Question**: Which service was added? Which was removed? Were any reordered?

### With Word-Level Merge

The same line split by comma becomes:

```
1. /Services/A.proc     ✓ Same
2. /Services/B.proc     - Deleted in THEIRS
3. /Services/C.proc     ✓ Same
4. /Services/D.proc     ✓ Same
5. /Services/E.proc     + New in THEIRS
```

Now it's obvious: `B.proc` was removed, `E.proc` was added.

---

## How to Use

### Step 1: Open Word-Level Merge

In the Merge Editor, right-click on a line with a conflict:

1. Right-click on the line you want to merge
2. Select **"Open Word-Level Merge..."**
3. Or use keyboard shortcut: `Ctrl+Shift+W`

### Step 2: Choose Delimiter

A dialog appears asking you to choose how to split the line:

**Common Delimiters**:
- **Comma** (`,`) - for CSV, XML attribute lists
- **Semicolon** (`;`) - for Windows PATH
- **Slash** (`/`) - for Unix paths
- **Space** - for simple word lists
- **Tab** - for TSV data
- **Pipe** (`|`) - for some config files
- **Custom** - enter any delimiter or regex

**Auto-Detection**: PyGitMerge automatically detects the most likely delimiter and highlights it.

**Preview**: The dialog shows a preview of the first 10 items after splitting, so you can verify the delimiter is correct.

**Options**:
- **Preserve whitespace**: Keep spaces around delimiter (e.g., `a, b` vs `a,b`)
- **Treat consecutive as one**: Ignore empty items between consecutive delimiters

### Step 3: Merge Words

The Word-Merge Editor opens with a familiar 3-panel layout:

```
┌─────────────────────────────────────────────────────┐
│ Word-Level Merge Editor                      [X]   │
│ File: config.xml > Line 42 > Delimiter: ','        │
├─────────────────────────────────────────────────────┤
│ OURS (5 items)    │ RESULT          │ THEIRS (6 it.)│
│                   │                 │               │
│ item1             │ item1           │ item1         │ ✓ Same
│ item2             │ item2           │ item2         │ ✓ Same
│ item3             │ [CONFLICT]      │ [DELETED]     │ - Deleted
│ item4             │ item4           │ item4         │ ✓ Same
│ (phantom)         │ (phantom)       │ item5         │ + New
│                   │                 │               │
├─────────────────────────────────────────────────────┤
│ [< Prev] [Next >] [Take Ours] [Take Theirs]        │
│                                      [Cancel] [Save]│
└─────────────────────────────────────────────────────┘
```

Use all the familiar merge features:
- Navigate between changes with `Ctrl+[` / `Ctrl+]`
- **Take Ours** / **Take Theirs** for individual items
- **Take Both** to keep both versions
- **Delete** to remove an item
- Manual editing in the Result panel

### Step 4: Save

When you're done merging:

1. Click **Save** or press `Ctrl+S`
2. The words are joined back into a single line with the original delimiter
3. The result is inserted back into the main Merge Editor

---

## Use Cases & Examples

### CSV Data

**Original Line**:
```
name,email,phone,address,city,zip,country,status
```

**Delimiter**: `,`

**Result**: Each field becomes a separate line for easy comparison and merging.

### XML Process List

**Original Line**:
```xml
<processProperty>/Services/OMS/QueueListener.process,/Services/OMS/MockServer.process,/Services/Library/OnError.process</processProperty>
```

**Delimiter**: `,`

**Result**: Each process path on its own line, making additions/removals obvious.

### PATH Variable

**Original Line**:
```bash
PATH=/usr/bin:/usr/local/bin:/opt/bin:/home/user/bin
```

**Delimiter**: `:`

**Result**: Each directory on its own line.

### JSON Array (Single Line)

**Original Line**:
```json
{"items": ["item1", "item2", "item3", "item4"]}
```

**Delimiter**: `, ` (comma + space)

**Result**: Each item separated for comparison.

### Import Statements

**Original Line**:
```python
from module import ClassA, ClassB, ClassC, ClassD
```

**Delimiter**: `, `

**Result**: Each imported class on its own line.

---

## Advanced Features

### Change Delimiter

If you picked the wrong delimiter:

1. Click **Change Delimiter** in the toolbar
2. The delimiter dialog reopens
3. Select a new delimiter
4. The editor re-splits with the new delimiter

### Custom Delimiters

For non-standard delimiters:

1. Select **Custom** in the delimiter dialog
2. Enter your delimiter (can be multiple characters)
3. Check **Regex** if you want to use a regular expression
4. Preview updates to show the result

**Example Custom Delimiters**:
- `::` - double colon separator
- ` :: ` - double colon with spaces
- `\s+` (regex) - any whitespace

### Whitespace Options

**Preserve Whitespace**:
- ON: `a, b, c` splits to `["a", " b", " c"]` (spaces preserved)
- OFF: `a, b, c` splits to `["a", "b", "c"]` (spaces trimmed)

**Treat Consecutive as One**:
- ON: `a,,b` becomes `["a", "b"]` (empty item ignored)
- OFF: `a,,b` becomes `["a", "", "b"]` (empty item kept)

---

## Tips & Best Practices

### When to Use Word-Level Merge

✅ **Good for**:
- Lines with 10+ structured items
- Lines where differences are hard to spot
- Repeated merge conflicts in the same file type
- Data that's logically separate but formatted as one line

❌ **Not necessary for**:
- Short lines (<5 items)
- Lines with obvious visual differences
- Code where line breaks are natural

### Performance Considerations

- **< 100 items**: Fast and responsive
- **100-1000 items**: Slight delay when opening
- **1000+ items**: Performance warning shown, consider splitting file instead

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+W` | Open Word-Level Merge for current line |
| `Ctrl+D` | Change delimiter (inside Word-Merge Editor) |
| `Ctrl+[` | Previous change |
| `Ctrl+]` | Next change |
| `Ctrl+S` | Save and close |
| `Esc` | Cancel and close |

---

## Troubleshooting

### Delimiter Not Detected

**Problem**: Auto-detection selects the wrong delimiter.

**Solution**:
1. Manually select the correct delimiter from the radio buttons
2. Or enter a custom delimiter
3. Check the preview to verify it's correct

### Empty Items After Split

**Problem**: Split results in many empty items.

**Solution**:
1. Enable **"Treat consecutive delimiters as one"**
2. Or choose a different delimiter
3. Check if whitespace preservation is causing issues

### Very Long Line Warning

**Problem**: "Line is very long, word-merge may be slow".

**Solution**:
- Proceed if line has <5000 items (should be fine)
- For larger lines, consider:
  - Splitting the file first
  - Using an external tool
  - Merging in smaller chunks

### Result Looks Wrong After Save

**Problem**: Joined line doesn't match expectation.

**Solution**:
- Check **Preserve Whitespace** setting
- Verify the delimiter used for joining
- For regex delimiters, the join delimiter might differ from split pattern

---

## Related Features

- [Merge Editor](merge-editor.md) - Main 3-way merge interface
- [Keyboard Shortcuts](../keyboard-shortcuts.md) - All available shortcuts
- [Conflicts](../concepts/conflicts.md) - Understanding merge conflicts

---

**Word-Level Merge is a unique PyGitMerge feature** that makes complex line merges simple. No other Git client offers this capability!
