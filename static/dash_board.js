// ===============================
// FINZY – Core JavaScript
// ===============================

document.addEventListener("DOMContentLoaded", function () {

    // ---------- THEME TOGGLE ----------
    const body = document.body;
    const themeToggle = document.getElementById("themeToggle");
    const themeToggleMobile = document.getElementById("themeToggleMobile");
    const themeIcon = document.getElementById("themeIcon");

    function applyTheme(theme) {
        if (theme === "dark") {
            body.classList.add("dark-mode");
            if (themeIcon) themeIcon.className = "bi bi-sun-fill";
            if (themeToggleMobile) {
                themeToggleMobile.querySelector("i").className = "bi bi-sun-fill";
            }
        } else {
            body.classList.remove("dark-mode");
            if (themeIcon) themeIcon.className = "bi bi-moon-fill";
            if (themeToggleMobile) {
                themeToggleMobile.querySelector("i").className = "bi bi-moon-fill";
            }
        }
    }

    function toggleTheme() {
        const isDark = body.classList.contains("dark-mode");
        const newTheme = isDark ? "light" : "dark";
        localStorage.setItem("theme", newTheme);
        applyTheme(newTheme);
    }

    // Load saved theme
    const savedTheme = localStorage.getItem("theme") || "light";
    applyTheme(savedTheme);

    if (themeToggle) themeToggle.addEventListener("click", toggleTheme);
    if (themeToggleMobile) themeToggleMobile.addEventListener("click", toggleTheme);

    // ---------- MOBILE SIDEBAR TOGGLE ----------
    const sidebar = document.getElementById("sidebar");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    function openSidebar() {
        if (sidebar) sidebar.classList.add("open");
        if (sidebarOverlay) sidebarOverlay.classList.add("active");
        body.style.overflow = "hidden";
    }

    function closeSidebar() {
        if (sidebar) sidebar.classList.remove("open");
        if (sidebarOverlay) sidebarOverlay.classList.remove("active");
        body.style.overflow = "";
    }

    if (sidebarToggle) sidebarToggle.addEventListener("click", openSidebar);
    if (sidebarOverlay) sidebarOverlay.addEventListener("click", closeSidebar);

    // Close sidebar when a nav link is clicked (mobile)
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");
    navLinks.forEach(function (link) {
        link.addEventListener("click", function () {
            if (window.innerWidth <= 768) {
                closeSidebar();
            }
        });
    });

    // ---------- AUTO-DISMISS FLASH MESSAGES ----------
    const flashMessages = document.querySelectorAll(".flash-message");
    flashMessages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.opacity = "0";
            msg.style.transform = "translateY(-8px)";
            setTimeout(function () { msg.remove(); }, 300);
        }, 5000);
    });

});
