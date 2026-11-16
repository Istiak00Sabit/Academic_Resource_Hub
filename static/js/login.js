// static/js/login.js
document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("loginForm");

    if (loginForm) {
        loginForm.addEventListener("submit", async function (e) {
            e.preventDefault();

            const message = document.getElementById("message");
            const role = document.getElementById("role").value;
            const user_id = document.getElementById("user_id").value;
            const password = document.getElementById("password").value;

            try {
                const response = await fetch("/api/login", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ role, user_id, password })
                });

                const result = await response.json();

                if (result.success) {
                    window.location.href = result.redirect;
                } else {
                    message.className = "alert alert-danger";
                    message.innerHTML = result.message || "Invalid login credentials.";
                }
            } catch (err) {
                message.className = "alert alert-danger";
                message.innerHTML = "An error occurred during login.";
            }
        });
    }
});