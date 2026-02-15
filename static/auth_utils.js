// ===============================
// FINZY – Shared Utilities
// ===============================

function togglePasswordVisibility(inputId, btn) {
    const input = document.getElementById(inputId);
    const icon = btn.querySelector("i");

    if (input.type === "password") {
        input.type = "text";
        icon.className = "bi bi-eye-slash";
    } else {
        input.type = "password";
        icon.className = "bi bi-eye";
    }
}

function showAuthError(message) {
    // Remove old client-side error
    const oldError = document.querySelector(".client-error");
    if (oldError) oldError.remove();

    const form = document.querySelector("form");
    const alertDiv = document.createElement("div");
    alertDiv.className = "auth-alert auth-alert-error client-error";
    alertDiv.innerHTML = '<i class="bi bi-exclamation-circle-fill"></i><span>' + message + '</span>';

    form.insertBefore(alertDiv, form.firstChild);
}
