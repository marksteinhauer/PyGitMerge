# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Constants for the Merge Editor."""

from PyQt6.Qsci import (
    QsciLexerBash,
    QsciLexerBatch,
    QsciLexerCMake,
    QsciLexerCoffeeScript,
    QsciLexerCPP,
    QsciLexerCSharp,
    QsciLexerCSS,
    QsciLexerD,
    QsciLexerDiff,
    QsciLexerFortran,
    QsciLexerHTML,
    QsciLexerJava,
    QsciLexerJavaScript,
    QsciLexerJSON,
    QsciLexerLua,
    QsciLexerMakefile,
    QsciLexerMarkdown,
    QsciLexerMatlab,
    QsciLexerPascal,
    QsciLexerPerl,
    QsciLexerProperties,
    QsciLexerPython,
    QsciLexerRuby,
    QsciLexerSQL,
    QsciLexerTCL,
    QsciLexerTeX,
    QsciLexerVerilog,
    QsciLexerVHDL,
    QsciLexerXML,
    QsciLexerYAML,
)

# Map file extensions to QScintilla lexer classes
LEXER_MAP = {
    # Python
    ".py": QsciLexerPython,
    ".pyw": QsciLexerPython,
    ".pyi": QsciLexerPython,
    ".pyx": QsciLexerPython,  # Cython
    ".pxd": QsciLexerPython,  # Cython
    # JavaScript / TypeScript / CoffeeScript
    ".js": QsciLexerJavaScript,
    ".jsx": QsciLexerJavaScript,
    ".ts": QsciLexerJavaScript,
    ".tsx": QsciLexerJavaScript,
    ".mjs": QsciLexerJavaScript,
    ".cjs": QsciLexerJavaScript,
    ".coffee": QsciLexerCoffeeScript,
    # Web
    ".json": QsciLexerJSON,
    ".jsonc": QsciLexerJSON,  # JSON with comments
    ".json5": QsciLexerJSON,
    ".html": QsciLexerHTML,
    ".htm": QsciLexerHTML,
    ".xhtml": QsciLexerHTML,
    ".vue": QsciLexerHTML,  # Vue single-file components
    ".svelte": QsciLexerHTML,  # Svelte components
    ".css": QsciLexerCSS,
    ".scss": QsciLexerCSS,
    ".sass": QsciLexerCSS,
    ".less": QsciLexerCSS,
    ".xml": QsciLexerXML,
    ".svg": QsciLexerXML,
    ".xsl": QsciLexerXML,
    ".xslt": QsciLexerXML,
    ".plist": QsciLexerXML,  # Apple property list
    ".config": QsciLexerXML,  # .NET config files
    ".csproj": QsciLexerXML,  # C# project
    ".fsproj": QsciLexerXML,  # F# project
    ".vbproj": QsciLexerXML,  # VB.NET project
    ".vcxproj": QsciLexerXML,  # Visual C++ project
    ".sln": QsciLexerProperties,  # Visual Studio solution
    # Data formats
    ".yaml": QsciLexerYAML,
    ".yml": QsciLexerYAML,
    ".sql": QsciLexerSQL,
    ".properties": QsciLexerProperties,
    ".ini": QsciLexerProperties,
    ".cfg": QsciLexerProperties,
    ".conf": QsciLexerProperties,
    ".toml": QsciLexerProperties,  # Close enough
    ".env": QsciLexerProperties,
    # Shell / Batch
    ".sh": QsciLexerBash,
    ".bash": QsciLexerBash,
    ".zsh": QsciLexerBash,
    ".fish": QsciLexerBash,
    ".ksh": QsciLexerBash,
    ".bat": QsciLexerBatch,
    ".cmd": QsciLexerBatch,
    ".ps1": QsciLexerBatch,  # PowerShell (approximation)
    # C family
    ".c": QsciLexerCPP,
    ".h": QsciLexerCPP,
    ".cpp": QsciLexerCPP,
    ".hpp": QsciLexerCPP,
    ".cc": QsciLexerCPP,
    ".cxx": QsciLexerCPP,
    ".hh": QsciLexerCPP,
    ".hxx": QsciLexerCPP,
    ".ino": QsciLexerCPP,  # Arduino
    ".pde": QsciLexerCPP,  # Processing
    ".mm": QsciLexerCPP,  # Objective-C++
    ".go": QsciLexerCPP,  # Go (close enough)
    ".rs": QsciLexerCPP,  # Rust (close enough)
    ".swift": QsciLexerCPP,  # Swift (close enough)
    ".zig": QsciLexerCPP,  # Zig (close enough)
    ".d": QsciLexerD,  # D language
    # C# / F#
    ".cs": QsciLexerCSharp,
    ".csx": QsciLexerCSharp,  # C# script
    ".fs": QsciLexerCSharp,  # F# (approximation)
    ".fsx": QsciLexerCSharp,  # F# script
    # Java / JVM
    ".java": QsciLexerJava,
    ".kt": QsciLexerJava,  # Kotlin
    ".kts": QsciLexerJava,  # Kotlin script
    ".scala": QsciLexerJava,
    ".groovy": QsciLexerJava,
    ".gradle": QsciLexerJava,
    ".clj": QsciLexerJava,  # Clojure (approximation)
    ".cljs": QsciLexerJava,  # ClojureScript
    # Ruby
    ".rb": QsciLexerRuby,
    ".rake": QsciLexerRuby,
    ".gemspec": QsciLexerRuby,
    ".podspec": QsciLexerRuby,  # CocoaPods
    ".erb": QsciLexerRuby,  # Embedded Ruby
    ".ru": QsciLexerRuby,  # Rack config
    # Other scripting
    ".lua": QsciLexerLua,
    ".pl": QsciLexerPerl,
    ".pm": QsciLexerPerl,
    ".tcl": QsciLexerTCL,
    ".tk": QsciLexerTCL,
    ".mat": QsciLexerMatlab,
    ".m": QsciLexerMatlab,  # MATLAB (conflicts with Obj-C, last wins)
    # Pascal / Delphi
    ".pas": QsciLexerPascal,
    ".dpr": QsciLexerPascal,
    ".pp": QsciLexerPascal,
    # HDL (Hardware Description)
    ".vhd": QsciLexerVHDL,
    ".vhdl": QsciLexerVHDL,
    ".v": QsciLexerVerilog,
    ".sv": QsciLexerVerilog,  # SystemVerilog
    # Build systems
    "Makefile": QsciLexerMakefile,
    ".mk": QsciLexerMakefile,
    "CMakeLists.txt": QsciLexerCMake,
    ".cmake": QsciLexerCMake,
    # Documentation / TeX
    ".md": QsciLexerMarkdown,
    ".markdown": QsciLexerMarkdown,
    ".rst": QsciLexerMarkdown,  # reStructuredText (approximation)
    ".tex": QsciLexerTeX,
    ".latex": QsciLexerTeX,
    ".sty": QsciLexerTeX,
    ".cls": QsciLexerTeX,
    ".bib": QsciLexerTeX,
    # Diff / Patch
    ".diff": QsciLexerDiff,
    ".patch": QsciLexerDiff,
    # Fortran
    ".f": QsciLexerFortran,
    ".for": QsciLexerFortran,
    ".f90": QsciLexerFortran,
    ".f95": QsciLexerFortran,
}

# Marker numbers for QScintilla (0-31 available)
MARKER_ADDED = 0
MARKER_DELETED = 1
MARKER_CHANGED = 2
MARKER_PHANTOM = 3  # Phantom/padding line for alignment

# Origin markers for tracking line source in result editor
MARKER_FROM_LEFT = 10  # Blue - content came from left (incoming)
MARKER_FROM_RIGHT = 11  # Violet - content came from right (current)
MARKER_MANUAL = 12  # Green - content was manually edited

# Origin types for line tracking
ORIGIN_LEFT = "left"  # Line came from left/incoming
ORIGIN_RIGHT = "right"  # Line came from right/current
ORIGIN_BOTH = "both"  # Line from both (non-conflict area)
ORIGIN_MANUAL = "manual"  # Line was manually edited

# Indicator numbers for inline character highlighting
# Use 8+ to avoid conflicts with built-in Scintilla indicators (0-7 are reserved)
INDICATOR_CHAR_ADDED = 8
INDICATOR_CHAR_DELETED = 9
INDICATOR_CHAR_CHANGED = 10

# QSettings keys for persistence
SETTINGS_SHOW_WORD_DIFF = "MergeEditor/ShowWordDiff"
SETTINGS_STAGE_AFTER_SAVE = "MergeEditor/StageAfterSave"
