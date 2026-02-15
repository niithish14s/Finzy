// ===============================
// FINZY – Sign Up Validation
// ===============================

function validateSignup() {
    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();
    const confirmPassword = document.getElementById("confirm_password").value.trim();
    const submitBtn = document.getElementById("submitBtn");

    if (username === "" || email === "" || password === "" || confirmPassword === "") {
        showAuthError("Please fill in all fields.");
        return false;
    }

    if (password.length < 6) {
        showAuthError("Password must be at least 6 characters.");
        return false;
    }

    if (password !== confirmPassword) {
        showAuthError("Passwords do not match.");
        return false;
    }

    // Disable button
    submitBtn.disabled = true;
    submitBtn.querySelector(".btn-text").textContent = "Creating account...";

    return true;
}
