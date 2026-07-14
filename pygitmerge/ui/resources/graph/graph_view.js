/**
 * Git Graph Visualization - JavaScript Rendering
 *
 * This module handles all rendering of the git commit graph using HTML5 Canvas.
 * It communicates with Python via QWebChannel.
 *
 * Features:
 * - Smooth bezier curves for branch connections
 * - Git-Flow branch type badges (main, develop, feature, release, hotfix)
 * - Interactive hover and selection
 * - Dark/Light mode support
 */

// Layout constants
const LANE_WIDTH = 20;
const ROW_HEIGHT = 36;  // Slightly taller for badges
const NODE_RADIUS = 5;
const LINE_WIDTH = 2;
const PADDING_LEFT = 15;
const PADDING_TOP = 10;
const BADGE_HEIGHT = 16;
const BADGE_RADIUS = 8;

// Color palette (matches Python)
const COLORS = [
    '#4CAF50',  // Green (main)
    '#2196F3',  // Blue
    '#FF9800',  // Orange
    '#E91E63',  // Pink
    '#9C27B0',  // Purple
    '#00BCD4',  // Cyan
    '#795548',  // Brown
    '#607D8B',  // Blue Grey
];

// Git-Flow branch type colors (matching Python gitflow_utils.py)
const BRANCH_TYPE_COLORS = {
    main: '#FFD700',      // Gold (matches Python)
    master: '#FFD700',    // Gold (alias)
    develop: '#2196F3',   // Blue
    feature: '#4CAF50',   // Green (matches Python)
    release: '#9C27B0',   // Purple (matches Python)
    hotfix: '#F44336',    // Red
    bugfix: '#FF9800',    // Orange (matches Python)
    support: '#607D8B',   // Blue Grey
    other: '#757575',     // Grey (renamed from default to match Python)
    default: '#757575',   // Grey (fallback)
};

// Git-Flow branch type icons (emoji) (matching Python gitflow_utils.py)
const BRANCH_TYPE_ICONS = {
    main: '⭐',          // Star (matches Python)
    master: '⭐',       // Star (alias)
    develop: '🔧',
    feature: '✨',
    release: '🚀',
    hotfix: '🔥',
    bugfix: '🐛',
    support: '🛠️',
    other: '📌',        // Renamed from default to match Python
    default: '📌',      // Fallback
};

// Story type colors (for story headers)
const STORY_TYPE_COLORS = {
    feature: '#9C27B0',   // Purple
    bugfix: '#E91E63',    // Pink
    hotfix: '#F44336',    // Red
    release: '#FF9800',   // Orange
    default: '#607D8B',   // Blue Grey
};

// Story type icons (matching gitflow_utils.py)
const STORY_TYPE_ICONS = {
    main: '⭐',
    develop: '🔧',
    feature: '✨',
    bugfix: '🐛',
    hotfix: '🔥',
    release: '🚀',
    other: '📌',
    default: '📦',
};

// State
let graphData = null;
let canvas = null;
let ctx = null;
let selectedSha = null;
let hoveredCommit = null;
let isDarkMode = false;
let lastClickTime = 0;
let lastClickSha = null;
let viewMode = 'classic';  // 'classic' or 'story'
let collapsedStories = new Set();  // Set of collapsed story IDs
let storyMap = {};  // Maps commit SHA to story ID

// Zoom and pan state
let zoomLevel = 1.0;
const MIN_ZOOM = 0.5;

// Filter state
let activeFilters = {
    searchText: '',
    branchType: '',
    mergesOnly: false,
    dateFrom: null,
    dateTo: null
};
let filteredCommits = null;  // null means no filtering
const MAX_ZOOM = 2.0;
const ZOOM_STEP = 0.1;
let isPanning = false;
let panStartX = 0;
let panStartY = 0;
let scrollStartX = 0;
let scrollStartY = 0;

// Virtualized rendering state
const RENDER_BUFFER = 5;  // Number of extra commits to render above/below viewport
let lastScrollTop = 0;
let scrollTimeout = null;

/**
 * Initialize the canvas and set up event listeners.
 */
function initCanvas() {
    canvas = document.getElementById('graph-canvas');
    ctx = canvas.getContext('2d');

    // Set up event listeners
    canvas.addEventListener('click', handleClick);
    canvas.addEventListener('dblclick', handleDoubleClick);
    canvas.addEventListener('contextmenu', handleContextMenu);
    canvas.addEventListener('mousemove', handleMouseMove);
    canvas.addEventListener('mouseleave', handleMouseLeave);

    // Zoom with mouse wheel (Ctrl+wheel for zoom, regular wheel for scroll)
    canvas.addEventListener('wheel', handleWheel, { passive: false });

    // Pan with middle mouse button or Ctrl+left mouse button
    canvas.addEventListener('mousedown', handleMouseDown);
    canvas.addEventListener('mouseup', handleMouseUp);

    // Handle resize
    window.addEventListener('resize', handleResize);

    // Scroll event for virtualized rendering
    const container = document.getElementById('graph-container');
    container.addEventListener('scroll', handleScroll, { passive: true });

    // Initial sizing
    handleResize();
}

/**
 * Handle window resize - adjust canvas size.
 */
function handleResize() {
    const container = document.getElementById('graph-container');
    const dpr = window.devicePixelRatio || 1;

    // Calculate required height based on content
    const requiredHeight = calculateRequiredHeight();
    const displayWidth = container.clientWidth;
    // Canvas should always be full content height (container will scroll if needed)
    const displayHeight = requiredHeight;

    // Set display size
    canvas.style.width = displayWidth + 'px';
    canvas.style.height = displayHeight + 'px';

    // Set actual size in memory (scaled for retina)
    // Note: Setting canvas.width/height resets the context transform
    canvas.width = displayWidth * dpr;
    canvas.height = displayHeight * dpr;

    // Redraw (render() handles its own transform setup)
    if (graphData) {
        render();
    }
}

/**
 * Handle scroll events for virtualized rendering.
 * Uses requestAnimationFrame for smooth, efficient updates.
 */
function handleScroll() {
    const container = document.getElementById('graph-container');
    const currentScrollTop = container.scrollTop;

    // Only re-render if scroll distance is significant (reduces unnecessary renders)
    const scrollDelta = Math.abs(currentScrollTop - lastScrollTop);
    const threshold = ROW_HEIGHT * zoomLevel * 2;  // Re-render every 2 rows of scroll

    if (scrollDelta >= threshold) {
        lastScrollTop = currentScrollTop;

        // Use requestAnimationFrame for smooth rendering
        if (scrollTimeout) {
            cancelAnimationFrame(scrollTimeout);
        }
        scrollTimeout = requestAnimationFrame(() => {
            render();
            scrollTimeout = null;
        });
    }
}

/**
 * Update the graph with new data from Python.
 * @param {Object} data - Graph data containing commits, edges, maxLanes, stories
 */
function updateGraph(data) {
    graphData = data;

    // Build story map for quick lookup
    storyMap = {};
    if (data.stories) {
        data.stories.forEach(story => {
            // Initialize collapsed state from story data
            if (story.collapsed && !collapsedStories.has(story.id)) {
                collapsedStories.add(story.id);
            }
            // Map each commit to its story
            story.commits.forEach(sha => {
                storyMap[sha] = story.id;
            });
        });
    }

    // Let handleResize() calculate and set canvas size
    handleResize();
    render();
}

/**
 * Calculate required canvas height based on view mode and collapsed stories.
 */
function calculateRequiredHeight() {
    if (!graphData) return 200;

    let baseHeight;
    if (viewMode === 'classic') {
        // Only count visible commits (respects filters)
        let visibleCommits = getVisibleCommits();
        baseHeight = (visibleCommits.length * ROW_HEIGHT) + (PADDING_TOP * 2);
    } else {
        // Story view - calculate height including story headers and collapsed sections
        baseHeight = PADDING_TOP * 2;
        let visibleCommits = getVisibleCommits();
        let storyHeaderCount = 0;

        // Count story headers
        if (graphData.stories) {
            storyHeaderCount = graphData.stories.length;
        }

        baseHeight += visibleCommits.length * ROW_HEIGHT;
        baseHeight += storyHeaderCount * (ROW_HEIGHT + 10);  // Story headers are slightly taller
    }

    // Apply zoom factor to height
    return baseHeight * zoomLevel;
}

/**
 * Get list of visible commits based on collapsed stories and active filters.
 */
function getVisibleCommits() {
    if (!graphData || !graphData.commits) return [];

    let commits = graphData.commits;

    // Apply filtering first
    if (filteredCommits) {
        commits = commits.filter(commit => isCommitVisible(commit));
    }

    // In classic view, return all (filtered) commits
    if (viewMode === 'classic') {
        return commits;
    }

    // In story view, also filter out commits in collapsed stories
    return commits.filter(commit => {
        const storyId = storyMap[commit.sha];
        if (storyId && collapsedStories.has(storyId)) {
            // Check if this is the merge commit (always show merge commit)
            const story = graphData.stories.find(s => s.id === storyId);
            if (story && story.mergeCommit === commit.sha) {
                return true;
            }
            return false;
        }
        return true;
    });
}

/**
 * Calculate which commit rows are visible in the viewport.
 * Returns an object with firstVisibleRow and lastVisibleRow indices.
 * Includes buffer rows above/below for smooth scrolling.
 */
function getVisibleRowRange() {
    const container = document.getElementById('graph-container');
    if (!container || !graphData || !graphData.commits) {
        return { firstRow: 0, lastRow: 0 };
    }

    // Get visible commit count (respects filters)
    const visibleCommits = getVisibleCommits();
    const visibleCommitCount = visibleCommits.length;

    if (visibleCommitCount === 0) {
        return { firstRow: 0, lastRow: -1 };
    }

    const scrollTop = container.scrollTop;
    const containerHeight = container.clientHeight;
    const rowHeight = ROW_HEIGHT * zoomLevel;

    // Calculate visible range with buffer
    const firstVisibleY = scrollTop - (RENDER_BUFFER * rowHeight);
    const lastVisibleY = scrollTop + containerHeight + (RENDER_BUFFER * rowHeight);

    const firstRow = Math.max(0, Math.floor(firstVisibleY / rowHeight));
    const lastRow = Math.min(
        visibleCommitCount - 1,
        Math.ceil(lastVisibleY / rowHeight)
    );

    return { firstRow, lastRow };
}

/**
 * Set the theme (light/dark mode).
 * @param {boolean} dark - True for dark mode
 */
function setTheme(dark) {
    isDarkMode = dark;
    document.body.classList.toggle('dark-mode', dark);
    if (graphData) {
        // Force full resize/redraw to ensure canvas state is correct
        handleResize();
    }
}

/**
 * Main render function - draws the entire graph.
 */
function render() {
    if (!graphData || !ctx) return;

    // Reset transform
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    // Apply device pixel ratio scaling
    const dpr = window.devicePixelRatio || 1;
    ctx.scale(dpr, dpr);

    // Clear canvas (use CSS dimensions since we've already scaled by dpr)
    const cssWidth = canvas.width / dpr;
    const cssHeight = canvas.height / dpr;
    const bgColor = isDarkMode ? '#1e1e1e' : '#ffffff';
    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, cssWidth, cssHeight);

    // Apply zoom scaling
    ctx.scale(zoomLevel, zoomLevel);

    // Enable anti-aliasing
    ctx.imageSmoothingEnabled = true;

    if (viewMode === 'story' && graphData.stories && graphData.stories.length > 0) {
        // Story view mode
        drawStoryView();
    } else {
        // Classic view mode
        drawEdges();
        drawNodes();
    }
}

/**
 * Draw the story-based view with collapsible story groups.
 */
function drawStoryView() {
    let currentY = PADDING_TOP;

    // Group commits by story
    const storyCommits = {};
    const orphanCommits = [];

    graphData.commits.forEach((commit, originalIndex) => {
        // Skip filtered commits
        if (!isCommitVisible(commit)) {
            return;
        }

        const storyId = storyMap[commit.sha];
        if (storyId) {
            if (!storyCommits[storyId]) {
                storyCommits[storyId] = [];
            }
            storyCommits[storyId].push({ commit, originalIndex });
        } else {
            orphanCommits.push({ commit, originalIndex });
        }
    });

    // Build global SHA -> Y mapping for all visible commits in story view
    const globalShaToY = {};

    // First pass: calculate Y positions without drawing
    let tempY = PADDING_TOP;
    graphData.stories.forEach(story => {
        const isCollapsed = collapsedStories.has(story.id);
        const headerHeight = ROW_HEIGHT + 8;
        tempY += headerHeight;

        if (!isCollapsed) {
            const commits = storyCommits[story.id] || [];
            commits.forEach((item, localIndex) => {
                const y = tempY + (localIndex * ROW_HEIGHT) + (ROW_HEIGHT / 2);
                globalShaToY[item.commit.sha] = y;
            });
            tempY += commits.length * ROW_HEIGHT;
        }
        tempY += 5;  // spacing
    });

    // Add orphan commits to mapping
    if (orphanCommits.length > 0) {
        const headerHeight = ROW_HEIGHT;
        tempY += headerHeight;
        orphanCommits.forEach((item, localIndex) => {
            const y = tempY + (localIndex * ROW_HEIGHT) + (ROW_HEIGHT / 2);
            globalShaToY[item.commit.sha] = y;
        });
    }

    // Draw stories with the global mapping
    graphData.stories.forEach(story => {
        currentY = drawStoryGroup(story, storyCommits[story.id] || [], currentY, globalShaToY);
    });

    // Draw orphan commits
    if (orphanCommits.length > 0) {
        currentY = drawOrphanCommits(orphanCommits, currentY, globalShaToY);
    }
}

/**
 * Draw a story group with header and commits.
 * @returns {number} The Y position after this group
 */
function drawStoryGroup(story, commits, startY, globalShaToY) {
    const isCollapsed = collapsedStories.has(story.id);
    const headerHeight = ROW_HEIGHT + 8;

    // Draw story header
    drawStoryHeader(story, startY, isCollapsed, commits.length);

    let currentY = startY + headerHeight;

    if (!isCollapsed) {
        // Draw edges for this story's commits using global mapping
        drawStoryEdges(commits, globalShaToY);

        // Draw commit nodes
        commits.forEach((item, localIndex) => {
            const y = currentY + (localIndex * ROW_HEIGHT) + (ROW_HEIGHT / 2);
            drawCommitNode(item.commit, item.originalIndex, y);
        });

        currentY += commits.length * ROW_HEIGHT;
    }

    return currentY + 5;  // Add spacing between stories
}

/**
 * Draw a story header bar.
 */
function drawStoryHeader(story, y, isCollapsed, commitCount) {
    const headerHeight = ROW_HEIGHT + 4;
    const headerWidth = canvas.width / (window.devicePixelRatio || 1) - PADDING_LEFT * 2;
    const bgColor = STORY_TYPE_COLORS[story.type] || STORY_TYPE_COLORS.default;
    const icon = STORY_TYPE_ICONS[story.type] || STORY_TYPE_ICONS.default;

    // Store header bounds for click detection
    if (!graphData.storyHeaders) {
        graphData.storyHeaders = [];
    }
    graphData.storyHeaders.push({
        id: story.id,
        x: PADDING_LEFT,
        y: y,
        width: headerWidth,
        height: headerHeight
    });

    // Draw header background with rounded corners
    ctx.fillStyle = isDarkMode ? adjustColorBrightness(bgColor, -30) : bgColor;
    ctx.globalAlpha = 0.15;
    drawRoundedRect(PADDING_LEFT, y, headerWidth, headerHeight, 6);
    ctx.fill();
    ctx.globalAlpha = 1.0;

    // Draw left accent bar
    ctx.fillStyle = bgColor;
    drawRoundedRect(PADDING_LEFT, y, 4, headerHeight, 2);
    ctx.fill();

    // Draw collapse indicator
    const collapseIcon = isCollapsed ? '▶' : '▼';
    ctx.fillStyle = isDarkMode ? '#e0e0e0' : '#333333';
    ctx.font = '12px sans-serif';
    ctx.fillText(collapseIcon, PADDING_LEFT + 12, y + headerHeight / 2 + 4);

    // Draw icon and title
    ctx.font = '14px sans-serif';
    ctx.fillText(icon, PADDING_LEFT + 28, y + headerHeight / 2 + 4);

    ctx.fillStyle = isDarkMode ? '#ffffff' : '#333333';
    ctx.font = 'bold 14px sans-serif';
    ctx.fillText(story.title, PADDING_LEFT + 46, y + headerHeight / 2 + 4);

    // Draw commit count
    const countText = isCollapsed ? `${commitCount} commits` : '';
    if (countText) {
        ctx.fillStyle = isDarkMode ? '#888888' : '#666666';
        ctx.font = '13px sans-serif';
        const titleWidth = ctx.measureText(story.title).width;
        ctx.fillText(countText, PADDING_LEFT + 56 + titleWidth, y + headerHeight / 2 + 4);
    }

    // Draw branch name if available
    if (story.branch) {
        ctx.fillStyle = isDarkMode ? '#666666' : '#999999';
        ctx.font = 'italic 12px sans-serif';
        ctx.fillText(`← ${story.branch}`, headerWidth - 100, y + headerHeight / 2 + 4);
    }
}

/**
 * Draw edges for commits within a story or orphan group.
 * @param {Array} commits - Commit items with commit and originalIndex
 * @param {Object} globalShaToY - Global mapping from commit SHA to Y coordinate in story view
 */
function drawStoryEdges(commits, globalShaToY) {
    if (!graphData.edges) return;

    const commitShas = new Set(commits.map(c => c.commit.sha));

    graphData.edges.forEach(edge => {
        // Skip edges if either endpoint is filtered out
        if (filteredCommits !== null) {
            if (!filteredCommits.has(edge.fromSha) || !filteredCommits.has(edge.toSha)) {
                return;
            }
        }

        // Draw edges where at least one end is in this group
        const fromInGroup = commitShas.has(edge.fromSha);
        const toInGroup = commitShas.has(edge.toSha);

        if (!fromInGroup && !toInGroup) return;  // Skip if neither end is in this group

        // Get Y coordinates from global mapping
        const y1 = globalShaToY[edge.fromSha];
        const y2 = globalShaToY[edge.toSha];

        // Skip if either end is not visible (e.g., in a collapsed story)
        if (y1 === undefined || y2 === undefined) return;

        const color = COLORS[edge.colorIndex % COLORS.length];
        ctx.strokeStyle = color;
        ctx.lineWidth = LINE_WIDTH;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';

        const x1 = laneToX(edge.fromLane);
        const x2 = laneToX(edge.toLane);

        ctx.beginPath();

        if (edge.fromLane === edge.toLane) {
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
        } else {
            ctx.moveTo(x1, y1);
            const midY = (y1 + y2) / 2;
            ctx.bezierCurveTo(x1, midY, x2, midY, x2, y2);
        }

        ctx.stroke();
    });
}

/**
 * Draw orphan commits (not part of any story).
 */
function drawOrphanCommits(commits, startY, globalShaToY) {
    // Draw a subtle header for orphan commits
    const headerHeight = ROW_HEIGHT;
    const headerWidth = canvas.width / (window.devicePixelRatio || 1) - PADDING_LEFT * 2;

    ctx.fillStyle = isDarkMode ? 'rgba(100, 100, 100, 0.1)' : 'rgba(150, 150, 150, 0.1)';
    drawRoundedRect(PADDING_LEFT, startY, headerWidth, headerHeight, 6);
    ctx.fill();

    ctx.fillStyle = isDarkMode ? '#666666' : '#999999';
    ctx.font = 'italic 13px sans-serif';
    ctx.fillText('Other commits', PADDING_LEFT + 12, startY + headerHeight / 2 + 4);

    let currentY = startY + headerHeight;

    // Draw edges for orphan commits using global mapping
    drawStoryEdges(commits, globalShaToY);

    // Draw commit nodes
    commits.forEach((item, localIndex) => {
        const y = currentY + (localIndex * ROW_HEIGHT) + (ROW_HEIGHT / 2);
        drawCommitNode(item.commit, item.originalIndex, y);
    });

    return currentY + commits.length * ROW_HEIGHT;
}

/**
 * Adjust color brightness.
 */
function adjustColorBrightness(hex, amount) {
    const num = parseInt(hex.replace('#', ''), 16);
    const r = Math.min(255, Math.max(0, (num >> 16) + amount));
    const g = Math.min(255, Math.max(0, ((num >> 8) & 0x00FF) + amount));
    const b = Math.min(255, Math.max(0, (num & 0x0000FF) + amount));
    return '#' + (0x1000000 + r * 0x10000 + g * 0x100 + b).toString(16).slice(1);
}

/**
 * Toggle view mode between classic and story.
 */
function toggleViewMode() {
    viewMode = viewMode === 'classic' ? 'story' : 'classic';

    // Reset story headers for click detection
    if (graphData) {
        graphData.storyHeaders = [];
    }

    // Update button appearance
    updateViewModeButton();

    // Recalculate canvas size and redraw
    handleResize();
    render();

    // Notify Python of view mode change
    if (window.bridge && window.bridge.onViewModeChange) {
        window.bridge.onViewModeChange(viewMode);
    }
}

/**
 * Update the view mode toggle button appearance.
 */
function updateViewModeButton() {
    const icon = document.getElementById('view-icon');
    const label = document.getElementById('view-label');

    if (icon && label) {
        if (viewMode === 'classic') {
            icon.textContent = '📊';
            label.textContent = 'Classic';
        } else {
            icon.textContent = '📚';
            label.textContent = 'Stories';
        }
    }
}

/**
 * Toggle story collapse state.
 */
function toggleStoryCollapse(storyId) {
    if (collapsedStories.has(storyId)) {
        collapsedStories.delete(storyId);
    } else {
        collapsedStories.add(storyId);
    }

    // Recalculate and redraw
    handleResize();
    render();
}

/**
 * Draw all edges (connections between commits).
 */
function drawEdges() {
    if (!graphData.edges) return;

    // Build display row mapping for visible commits
    const { commitToDisplayRow } = buildDisplayRowMapping();

    // Virtualized rendering: only draw edges that are visible in viewport
    const { firstRow, lastRow } = getVisibleRowRange();

    graphData.edges.forEach(edge => {
        // Skip edges if either endpoint is filtered out
        if (filteredCommits !== null) {
            if (!filteredCommits.has(edge.fromSha) || !filteredCommits.has(edge.toSha)) {
                return;  // Skip this edge
            }
        }

        // Get display rows for both endpoints
        const fromDisplayRow = commitToDisplayRow.get(edge.fromSha);
        const toDisplayRow = commitToDisplayRow.get(edge.toSha);

        if (fromDisplayRow === undefined || toDisplayRow === undefined) {
            return;  // Skip if either endpoint is not visible
        }

        // Skip edges that are completely outside viewport
        // An edge is visible if either endpoint is in the visible range
        const minRow = Math.min(fromDisplayRow, toDisplayRow);
        const maxRow = Math.max(fromDisplayRow, toDisplayRow);

        if (maxRow < firstRow || minRow > lastRow) {
            return;  // Skip this edge
        }

        const color = COLORS[edge.colorIndex % COLORS.length];
        ctx.strokeStyle = color;
        ctx.lineWidth = LINE_WIDTH;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';

        const x1 = laneToX(edge.fromLane);
        const y1 = rowToY(fromDisplayRow);
        const x2 = laneToX(edge.toLane);
        const y2 = rowToY(toDisplayRow);

        ctx.beginPath();

        if (edge.fromLane === edge.toLane) {
            // Straight vertical line
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
        } else {
            // Diagonal - use smooth bezier curve
            ctx.moveTo(x1, y1);

            // Control points for S-curve
            const midY = (y1 + y2) / 2;
            ctx.bezierCurveTo(
                x1, midY,      // First control point
                x2, midY,      // Second control point
                x2, y2         // End point
            );
        }

        ctx.stroke();
    });
}

/**
 * Build mapping between visible commits and compact display rows.
 * Returns mappings for converting between original commit indices and display rows.
 * @returns {{ commitToDisplayRow: Map, displayRowToCommitIndex: Map, visibleCount: number }}
 */
function buildDisplayRowMapping() {
    const commitToDisplayRow = new Map();
    const displayRowToCommitIndex = new Map();
    let displayRow = 0;

    if (!graphData || !graphData.commits) {
        return { commitToDisplayRow, displayRowToCommitIndex, visibleCount: 0 };
    }

    for (let index = 0; index < graphData.commits.length; index++) {
        const commit = graphData.commits[index];
        if (isCommitVisible(commit)) {
            commitToDisplayRow.set(commit.sha, displayRow);
            displayRowToCommitIndex.set(displayRow, index);
            displayRow++;
        }
    }

    return { commitToDisplayRow, displayRowToCommitIndex, visibleCount: displayRow };
}

/**
 * Draw all commit nodes (classic view).
 */
function drawNodes() {
    if (!graphData.commits) return;

    // Build display row mapping for visible commits
    const { commitToDisplayRow, displayRowToCommitIndex } = buildDisplayRowMapping();

    // Virtualized rendering: only draw commits in viewport
    const { firstRow, lastRow } = getVisibleRowRange();

    for (let displayRow = firstRow; displayRow <= lastRow; displayRow++) {
        const index = displayRowToCommitIndex.get(displayRow);
        if (index === undefined || index < 0 || index >= graphData.commits.length) {
            continue;
        }

        const commit = graphData.commits[index];
        if (!isCommitVisible(commit)) {
            continue;
        }

        const y = rowToY(displayRow);
        drawCommitNode(commit, index, y);
    }
}

/**
 * Draw a single commit node at specified position.
 * @param {Object} commit - Commit data
 * @param {number} index - Original index in commits array
 * @param {number} y - Y position to draw at
 */
function drawCommitNode(commit, index, y) {
    const x = laneToX(commit.lane);
    const color = COLORS[commit.lane % COLORS.length];

    // Check if this node is selected or hovered
    const isSelected = commit.sha === selectedSha;
    const isHovered = hoveredCommit && hoveredCommit.sha === commit.sha;

    // Check if this commit is part of a story (for subtle highlight in story view)
    const storyId = storyMap[commit.sha];
    const isInStory = viewMode === 'story' && storyId;

    // Draw node
    ctx.beginPath();

    if (commit.isMerge) {
        // Merge commit: double ring
        const outerRadius = NODE_RADIUS + 2;

        // Outer ring
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.arc(x, y, outerRadius, 0, Math.PI * 2);
        ctx.stroke();

        // Inner filled circle
        ctx.beginPath();
        ctx.fillStyle = color;
        ctx.arc(x, y, NODE_RADIUS, 0, Math.PI * 2);
        ctx.fill();
    } else {
        // Regular commit: simple filled circle
        ctx.fillStyle = color;
        ctx.arc(x, y, NODE_RADIUS, 0, Math.PI * 2);
        ctx.fill();
    }

    // Selection/hover highlight
    if (isSelected || isHovered) {
        ctx.beginPath();
        ctx.strokeStyle = isSelected ? '#FFD700' : 'rgba(255, 255, 255, 0.5)';
        ctx.lineWidth = 2;
        ctx.arc(x, y, NODE_RADIUS + 4, 0, Math.PI * 2);
        ctx.stroke();
    }

    // Calculate text positions
    const textX = PADDING_LEFT + ((graphData.maxLanes + 1) * LANE_WIDTH) + 10;
    let currentX = textX;

    // Draw branch badges if this commit has branches
    if (commit.branches && commit.branches.length > 0) {
        commit.branches.forEach(branch => {
            currentX = drawBranchBadge(currentX, y, branch) + 5;
        });
    }

    // Draw SHA
    const textColor = isDarkMode ? '#e0e0e0' : '#333333';
    ctx.fillStyle = textColor;
    ctx.font = '14px monospace';
    ctx.fillText(commit.shortSha, currentX, y + 4);
    currentX += 65;

    // Draw author (if available)
    if (commit.author) {
        ctx.fillStyle = isDarkMode ? '#888888' : '#999999';
        ctx.font = '13px sans-serif';
        const authorText = commit.author.length > 12 ? commit.author.substring(0, 12) + '…' : commit.author;
        ctx.fillText(authorText, currentX, y + 4);
        currentX += 90;
    }

    // Draw message
    ctx.fillStyle = isDarkMode ? '#a0a0a0' : '#666666';
    ctx.font = '14px sans-serif';
    const maxMsgWidth = canvas.width / (window.devicePixelRatio || 1) - currentX - 10;
    const truncatedMsg = truncateText(commit.message, maxMsgWidth);
    ctx.fillText(truncatedMsg, currentX, y + 4);
}

/**
 * Draw a branch badge.
 * Prefers branch type info from Python (branch.type, branch.icon, branch.color)
 * Falls back to JavaScript detection if not available.
 * Shows ahead/behind indicators if branch has remote tracking.
 * @returns {number} The x position after the badge
 */
function drawBranchBadge(x, y, branch) {
    // Use type info from Python if available, otherwise detect from name
    const branchType = branch.type || getBranchType(branch.name);
    const bgColor = branch.color || BRANCH_TYPE_COLORS[branchType] || BRANCH_TYPE_COLORS.default;
    const icon = branch.icon || BRANCH_TYPE_ICONS[branchType] || BRANCH_TYPE_ICONS.default;

    // Measure text
    ctx.font = '14px sans-serif';
    const displayName = getShortBranchName(branch.name);
    let text = displayName;

    // Add ahead/behind indicators if available
    const hasAhead = branch.ahead && branch.ahead > 0;
    const hasBehind = branch.behind && branch.behind > 0;
    if (hasAhead || hasBehind) {
        const indicators = [];
        if (hasAhead) indicators.push(`↑${branch.ahead}`);
        if (hasBehind) indicators.push(`↓${branch.behind}`);
        text = `${displayName} ${indicators.join(' ')}`;
    }

    const textWidth = ctx.measureText(text).width;
    const badgeWidth = textWidth + 24; // icon + padding

    // Draw badge background
    ctx.fillStyle = bgColor;
    drawRoundedRect(x, y - BADGE_HEIGHT / 2, badgeWidth, BADGE_HEIGHT, BADGE_RADIUS);
    ctx.fill();

    // Draw icon
    ctx.fillStyle = '#ffffff';
    ctx.font = '14px sans-serif';
    ctx.fillText(icon, x + 4, y + 4);

    // Draw text
    ctx.fillStyle = '#ffffff';
    ctx.font = '14px sans-serif';
    ctx.fillText(text, x + 18, y + 3);

    return x + badgeWidth;
}

/**
 * Get the Git-Flow branch type from branch name.
 */
function getBranchType(branchName) {
    const name = branchName.toLowerCase();

    if (name === 'main' || name === 'master') return 'main';
    if (name === 'develop' || name === 'dev' || name === 'development') return 'develop';
    if (name.startsWith('feature/') || name.startsWith('feat/')) return 'feature';
    if (name.startsWith('release/') || name.startsWith('rel/')) return 'release';
    if (name.startsWith('hotfix/') || name.startsWith('fix/')) return 'hotfix';
    if (name.startsWith('bugfix/') || name.startsWith('bug/')) return 'bugfix';
    if (name.startsWith('support/')) return 'support';

    return 'default';
}

/**
 * Get shortened branch name for display.
 */
function getShortBranchName(branchName) {
    // Remove common prefixes for display
    const prefixes = ['feature/', 'release/', 'hotfix/', 'bugfix/', 'support/', 'feat/', 'fix/', 'bug/', 'rel/'];
    for (const prefix of prefixes) {
        if (branchName.toLowerCase().startsWith(prefix)) {
            return branchName.substring(prefix.length);
        }
    }
    return branchName;
}

/**
 * Draw a rounded rectangle path.
 */
function drawRoundedRect(x, y, width, height, radius) {
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + width - radius, y);
    ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
    ctx.lineTo(x + width, y + height - radius);
    ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
    ctx.lineTo(x + radius, y + height);
    ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
}

/**
 * Convert lane index to x coordinate.
 */
function laneToX(lane) {
    return PADDING_LEFT + (lane * LANE_WIDTH) + (LANE_WIDTH / 2);
}

/**
 * Convert row index to y coordinate.
 */
function rowToY(row) {
    return PADDING_TOP + (row * ROW_HEIGHT) + (ROW_HEIGHT / 2);
}

/**
 * Truncate text to fit within maxWidth.
 */
function truncateText(text, maxWidth) {
    if (!text) return '';

    ctx.font = '14px sans-serif';
    let truncated = text;

    while (ctx.measureText(truncated).width > maxWidth && truncated.length > 3) {
        truncated = truncated.slice(0, -4) + '...';
    }

    return truncated;
}

/**
 * Find commit at given canvas coordinates.
 */
function getCommitAtPosition(canvasX, canvasY) {
    if (!graphData || !graphData.commits) return null;

    // Build display row mapping for visible commits
    const { commitToDisplayRow } = buildDisplayRowMapping();

    for (let i = 0; i < graphData.commits.length; i++) {
        const commit = graphData.commits[i];

        // Skip filtered commits
        if (!isCommitVisible(commit)) {
            continue;
        }

        // Get display row for this commit
        const displayRow = commitToDisplayRow.get(commit.sha);
        if (displayRow === undefined) {
            continue;
        }

        const x = laneToX(commit.lane);
        const y = rowToY(displayRow);

        // EXPANDED HOVER AREA: Check if mouse is in the entire row area
        // This includes the node, the message text, and surrounding space
        const rowTop = y - ROW_HEIGHT / 2;
        const rowBottom = y + ROW_HEIGHT / 2;
        const rowLeft = PADDING_LEFT;
        const rowRight = canvas.width - 20;

        // Check if mouse is within the row bounds
        if (canvasY >= rowTop && canvasY <= rowBottom && canvasX >= rowLeft && canvasX <= rowRight) {
            return { commit, index: i };
        }
    }

    return null;
}

/**
 * Handle click on canvas.
 */
function handleClick(event) {
    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    // Check if clicking on a story header (story view only)
    if (viewMode === 'story' && graphData && graphData.storyHeaders) {
        for (const header of graphData.storyHeaders) {
            if (x >= header.x && x <= header.x + header.width &&
                y >= header.y && y <= header.y + header.height) {
                toggleStoryCollapse(header.id);
                return;
            }
        }
    }

    const result = getCommitAtPosition(x, y);

    if (result) {
        selectedSha = result.commit.sha;
        render();

        // Notify Python
        if (window.bridge && window.bridge.onCommitClick) {
            window.bridge.onCommitClick(result.commit.sha);
        }
    }
}

/**
 * Handle double-click on canvas - show full commit details.
 */
function handleDoubleClick(event) {
    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    const result = getCommitAtPosition(x, y);

    if (result) {
        // Notify Python of double-click
        if (window.bridge && window.bridge.onCommitDoubleClick) {
            window.bridge.onCommitDoubleClick(result.commit.sha);
        }
    }
}

/**
 * Handle right-click (context menu) on commits.
 */
function handleContextMenu(event) {
    event.preventDefault(); // Prevent default browser context menu

    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    const result = getCommitAtPosition(x, y);

    if (result) {
        // Notify Python of right-click
        if (window.bridge && window.bridge.onCommitRightClick) {
            window.bridge.onCommitRightClick(result.commit.sha);
        }
    }
}

/**
 * Handle mouse movement for hover effects and panning.
 */
function handleMouseMove(event) {
    // Handle panning
    if (isPanning) {
        const deltaX = event.clientX - panStartX;
        const deltaY = event.clientY - panStartY;

        const container = document.getElementById('graph-container');
        container.scrollLeft = scrollStartX - deltaX;
        container.scrollTop = scrollStartY - deltaY;
        return;
    }

    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    const result = getCommitAtPosition(x, y);
    const tooltip = document.getElementById('tooltip');

    if (result) {
        if (!hoveredCommit || hoveredCommit.sha !== result.commit.sha) {
            hoveredCommit = result.commit;
            canvas.style.cursor = 'pointer';
            render();

            // Show tooltip with full commit message
            const fullMessage = result.commit.fullMessage || result.commit.message;
            // Escape HTML and preserve newlines, but limit to reasonable length
            const maxLength = 500;
            let displayMessage = fullMessage.length > maxLength
                ? fullMessage.substring(0, maxLength) + '...'
                : fullMessage;
            // Replace newlines with <br> for HTML display
            displayMessage = displayMessage.replace(/&/g, '&amp;')
                                         .replace(/</g, '&lt;')
                                         .replace(/>/g, '&gt;')
                                         .replace(/\n/g, '<br>');

            tooltip.innerHTML = `
                <strong>${result.commit.shortSha}</strong><br>
                ${displayMessage}<br>
                <span class="tooltip-meta">${result.commit.author} - ${result.commit.date}</span>
            `;
            tooltip.classList.remove('hidden');
            tooltip.style.left = (event.clientX + 15) + 'px';
            tooltip.style.top = (event.clientY + 15) + 'px';
        }
    } else {
        if (hoveredCommit) {
            hoveredCommit = null;
            canvas.style.cursor = 'default';
            render();
        }
        tooltip.classList.add('hidden');
    }
}

/**
 * Handle mouse leaving canvas.
 */
function handleMouseLeave() {
    if (hoveredCommit) {
        hoveredCommit = null;
        render();
    }
    document.getElementById('tooltip').classList.add('hidden');

    // Cancel panning if mouse leaves
    if (isPanning) {
        isPanning = false;
        canvas.style.cursor = 'default';
    }
}

/**
 * Handle mouse wheel for zoom (Ctrl+wheel) and scroll.
 */
function handleWheel(event) {
    if (event.ctrlKey || event.metaKey) {
        // Zoom with Ctrl/Cmd + wheel
        event.preventDefault();

        const delta = event.deltaY > 0 ? -ZOOM_STEP : ZOOM_STEP;
        const newZoom = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoomLevel + delta));

        if (newZoom !== zoomLevel) {
            // Get mouse position relative to canvas
            const rect = canvas.getBoundingClientRect();
            const mouseX = event.clientX - rect.left;
            const mouseY = event.clientY - rect.top;

            // Calculate zoom center point
            const container = document.getElementById('graph-container');
            const scrollX = container.scrollLeft;
            const scrollY = container.scrollTop;

            // Apply zoom
            const oldZoom = zoomLevel;
            zoomLevel = newZoom;

            // Adjust scroll to zoom toward mouse position
            const zoomRatio = newZoom / oldZoom;
            container.scrollLeft = (scrollX + mouseX) * zoomRatio - mouseX;
            container.scrollTop = (scrollY + mouseY) * zoomRatio - mouseY;

            // Update zoom indicator
            updateZoomIndicator();

            // Redraw
            handleResize();
            render();
        }
    }
    // Otherwise, let the default scroll behavior happen
}

/**
 * Handle mouse down for panning.
 */
function handleMouseDown(event) {
    // Middle mouse button or Ctrl+left click for panning
    if (event.button === 1 || (event.button === 0 && event.ctrlKey)) {
        event.preventDefault();
        isPanning = true;
        panStartX = event.clientX;
        panStartY = event.clientY;

        const container = document.getElementById('graph-container');
        scrollStartX = container.scrollLeft;
        scrollStartY = container.scrollTop;

        canvas.style.cursor = 'grabbing';
    }
}

/**
 * Handle mouse up to stop panning.
 */
function handleMouseUp(event) {
    if (isPanning) {
        isPanning = false;
        canvas.style.cursor = 'default';
    }
}

/**
 * Update zoom indicator in toolbar.
 */
function updateZoomIndicator() {
    let indicator = document.getElementById('zoom-indicator');
    if (!indicator) {
        // Create zoom indicator if it doesn't exist
        const toolbar = document.getElementById('toolbar');
        if (toolbar) {
            indicator = document.createElement('span');
            indicator.id = 'zoom-indicator';
            indicator.className = 'zoom-indicator';
            toolbar.appendChild(indicator);
        }
    }
    if (indicator) {
        indicator.textContent = `${Math.round(zoomLevel * 100)}%`;
    }
}

/**
 * Reset zoom to 100%.
 */
function resetZoom() {
    zoomLevel = 1.0;
    updateZoomIndicator();
    handleResize();
    render();
}

/**
 * Zoom in by one step.
 */
function zoomIn() {
    zoomLevel = Math.min(MAX_ZOOM, zoomLevel + ZOOM_STEP);
    updateZoomIndicator();
    handleResize();
    render();
}

/**
 * Zoom out by one step.
 */
function zoomOut() {
    zoomLevel = Math.max(MIN_ZOOM, zoomLevel - ZOOM_STEP);
    updateZoomIndicator();
    handleResize();
    render();
}

/**
 * Select a commit programmatically (called from Python).
 */
function selectCommit(sha) {
    selectedSha = sha;
    render();

    // Scroll to make visible if needed
    if (graphData && graphData.commits) {
        const index = graphData.commits.findIndex(c => c.sha === sha);
        if (index >= 0) {
            const y = rowToY(index);
            const container = document.getElementById('graph-container');
            if (y < container.scrollTop || y > container.scrollTop + container.clientHeight) {
                container.scrollTop = y - (container.clientHeight / 2);
            }
        }
    }
}

// ============================================================================
// Filtering Functions
// ============================================================================

/**
 * Apply filters to the commit graph.
 *
 * @param {Object} filters - Filter options
 * @param {string} filters.searchText - Search text for author or message
 * @param {string} filters.branchType - Branch type to filter (main, develop, feature, etc.)
 * @param {boolean} filters.mergesOnly - Show only merge commits
 * @param {string} filters.dateFrom - Start date (YYYY-MM-DD)
 * @param {string} filters.dateTo - End date (YYYY-MM-DD)
 */
function applyFilters(filters) {
    console.log('[Graph] applyFilters called with:', filters);

    activeFilters = filters || {
        searchText: '',
        branchType: '',
        mergesOnly: false,
        dateFrom: null,
        dateTo: null
    };

    console.log('[Graph] Active filters:', activeFilters);
    console.log('[Graph] Has active filters:', hasActiveFilters());

    // Reset filtered commits if no filters are active
    if (!hasActiveFilters()) {
        console.log('[Graph] No active filters, clearing filter');
        filteredCommits = null;
        handleResize();  // Recalculate canvas height and redraw
        return;
    }

    // Filter commits based on active filters
    if (!graphData || !graphData.commits) {
        console.log('[Graph] No graph data available');
        return;
    }

    const filtered = new Set();

    graphData.commits.forEach((commit, index) => {
        if (matchesFilters(commit)) {
            filtered.add(commit.sha);
        }
    });

    const matchCount = filtered.size;
    const totalCount = graphData.commits.length;
    const hiddenCount = totalCount - matchCount;

    console.log(`[Graph] Filter results: ${matchCount} matching commits, ${hiddenCount} hidden (total: ${totalCount})`);
    filteredCommits = filtered;
    handleResize();  // Recalculate canvas height and redraw
}

/**
 * Check if any filters are active.
 */
function hasActiveFilters() {
    return (
        activeFilters.searchText.length > 0 ||
        activeFilters.branchType.length > 0 ||
        activeFilters.mergesOnly ||
        activeFilters.dateFrom ||
        activeFilters.dateTo
    );
}

/**
 * Check if a commit matches the current filters.
 */
function matchesFilters(commit) {
    // Search text filter (author or message)
    if (activeFilters.searchText) {
        const searchLower = activeFilters.searchText.toLowerCase();

        // Debug: Log first commit to see structure
        if (!window._debuggedCommit) {
            console.log('[Graph] DEBUG First commit structure:', commit);
            console.log('[Graph] DEBUG commit.author:', commit.author);
            console.log('[Graph] DEBUG commit.message:', commit.message);
            window._debuggedCommit = true;
        }

        const authorMatch = commit.author && commit.author.toLowerCase().includes(searchLower);
        const messageMatch = commit.message && commit.message.toLowerCase().includes(searchLower);

        if (!authorMatch && !messageMatch) {
            return false;
        }
    }

    // Branch type filter
    if (activeFilters.branchType) {
        if (!commit.branches || commit.branches.length === 0) {
            return false;
        }

        const hasMatchingBranch = commit.branches.some(branch => {
            const branchType = typeof branch === 'string' ? 'other' : (branch.type || 'other');
            return branchType === activeFilters.branchType;
        });

        if (!hasMatchingBranch) {
            return false;
        }
    }

    // Merges only filter
    if (activeFilters.mergesOnly && !commit.isMerge) {
        return false;
    }

    // Date range filter
    if (activeFilters.dateFrom || activeFilters.dateTo) {
        const commitDate = commit.date;  // Format: YYYY-MM-DD

        if (activeFilters.dateFrom && commitDate < activeFilters.dateFrom) {
            return false;
        }

        if (activeFilters.dateTo && commitDate > activeFilters.dateTo) {
            return false;
        }
    }

    return true;
}

/**
 * Check if a commit is visible (not filtered out).
 */
function isCommitVisible(commit) {
    if (!filteredCommits) {
        return true;  // No filtering active
    }
    return filteredCommits.has(commit.sha);
}

/**
 * Clear all filters.
 */
function clearFilters() {
    activeFilters = {
        searchText: '',
        branchType: '',
        mergesOnly: false,
        dateFrom: null,
        dateTo: null
    };
    filteredCommits = null;
    render();
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initCanvas);

// Expose functions for Python to call
window.updateGraph = updateGraph;
window.setTheme = setTheme;
window.selectCommit = selectCommit;
window.toggleViewMode = toggleViewMode;
window.setViewMode = function(mode) {
    viewMode = mode;
    if (graphData) {
        graphData.storyHeaders = [];
    }
    handleResize();
    render();
};
window.getViewMode = function() {
    return viewMode;
};
window.zoomIn = zoomIn;
window.zoomOut = zoomOut;
window.resetZoom = resetZoom;
window.getZoomLevel = function() {
    return zoomLevel;
};
window.applyFilters = applyFilters;
window.clearFilters = clearFilters;

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Plus: Zoom in
    if ((event.ctrlKey || event.metaKey) && (event.key === '+' || event.key === '=')) {
        event.preventDefault();
        zoomIn();
    }
    // Ctrl/Cmd + Minus: Zoom out
    if ((event.ctrlKey || event.metaKey) && event.key === '-') {
        event.preventDefault();
        zoomOut();
    }
    // Ctrl/Cmd + 0: Reset zoom
    if ((event.ctrlKey || event.metaKey) && event.key === '0') {
        event.preventDefault();
        resetZoom();
    }
    // 'v' key: Toggle view mode
    if (event.key === 'v' && !event.ctrlKey && !event.metaKey && !event.altKey) {
        toggleViewMode();
    }
});
