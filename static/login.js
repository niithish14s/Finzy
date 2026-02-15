// ===============================
// FINZY – Login Validation
// ===============================

function validateLogin() {
    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();
    const submitBtn = document.getElementById("submitBtn");

    if (username === "" || password === "") {
        showAuthError("Please enter both username and password.");
        return false;
    }

    // Disable button to prevent double submit
    submitBtn.disabled = true;
    submitBtn.querySelector(".btn-text").textContent = "Logging in...";

    return true;
}
