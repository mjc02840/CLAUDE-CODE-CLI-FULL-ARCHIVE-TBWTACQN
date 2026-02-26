/**
 * CLAUDE-ARCHIVE Web UI Main JavaScript
 */

// Utility: Format date
function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString();
}

// Utility: Truncate text
function truncate(text, length) {
    if (!text) return '';
    return text.length > length ? text.substring(0, length) + '...' : text;
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    // Add any initialization code here
});

// Export for use in other scripts
window.formatDate = formatDate;
window.truncate = truncate;
