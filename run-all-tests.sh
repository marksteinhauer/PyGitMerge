#!/bin/bash
#
# PyGitMerge - Run All Tests
# Führt alle Tests aus (Unit, Integration, E2E GUI)
#

set -e

# Farben
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'
BOLD='\033[1m'

# Projektverzeichnis
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# Aktiviere virtuelle Umgebung (unterstützt venv und .venv)
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
else
    echo -e "${RED}Fehler: venv nicht gefunden.${NC}"
    echo "Bitte erst ausführen: python -m venv venv && pip install -e .[dev]"
    echo "oder: python -m venv .venv && pip install -e .[dev]"
    exit 1
fi

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║${NC}           ${BOLD}PyGitMerge - Alle Tests${NC}                            ${BLUE}║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Prüfe ob Display verfügbar ist (für E2E GUI Tests)
if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ]; then
    echo -e "${YELLOW}Warnung: Kein Display gefunden. E2E GUI Tests werden übersprungen.${NC}"
    echo ""
    SKIP_E2E_GUI=1
else
    SKIP_E2E_GUI=0
fi

# Startzeit
START_TIME=$(date +%s)

# Tests ausführen
echo -e "${BOLD}Starte alle Tests...${NC}"
echo ""

if [ "$SKIP_E2E_GUI" -eq 1 ]; then
    # Ohne E2E GUI Tests
    echo -e "${YELLOW}Führe Tests ohne E2E GUI aus...${NC}"
    python -m pytest tests/ --ignore=tests/e2e/scenarios -v --tb=short
else
    # Alle Tests inkl. E2E GUI
    echo -e "${GREEN}Führe ALLE Tests inkl. E2E GUI aus...${NC}"
    python -m pytest tests/ -v --tb=short
fi

EXIT_CODE=$?

# Endzeit und Dauer berechnen
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if [ $EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✓ Alle Tests erfolgreich!${NC}"
else
    echo -e "${RED}✗ Tests fehlgeschlagen (Exit Code: $EXIT_CODE)${NC}"
fi

echo -e "  Dauer: ${MINUTES}m ${SECONDS}s"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

exit $EXIT_CODE
