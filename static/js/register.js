// static/js/register.js
document.addEventListener("DOMContentLoaded", () => {
    const studentForm = document.getElementById("studentRegisterForm");
    if (studentForm) {
        studentForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const password = document.getElementById("password").value;
            const confirm = document.getElementById("confirm_password").value;

            if (password !== confirm) {
                alert("Passwords do not match.");
                return;
            }

            const response = await fetch("/api/student-register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_id: document.getElementById("user_id").value,
                    name: document.getElementById("name").value,
                    email: document.getElementById("email").value,
                    department: document.getElementById("department").value,
                    batch: document.getElementById("batch") ? document.getElementById("batch").value : "",
                    is_cr: document.getElementById("is_cr") ? document.getElementById("is_cr").checked : false,
                    password: password
                })
            });

            const result = await response.json();
            const message = document.getElementById("message");
            if (result.success) {
                message.className = "alert alert-success";
                message.innerHTML = result.message;
                studentForm.reset();
            } else {
                message.className = "alert alert-danger";
                message.innerHTML = result.message;
            }
        });
    }

    const teacherForm = document.getElementById("teacherRegisterForm");
    if (teacherForm) {
        teacherForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const password = document.getElementById("password").value;
            const confirm = document.getElementById("confirm_password").value;

            if (password !== confirm) {
                alert("Passwords do not match.");
                return;
            }

            const response = await fetch("/api/teacher-register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_id: document.getElementById("user_id").value,
                    name: document.getElementById("name").value,
                    email: document.getElementById("email").value,
                    department: document.getElementById("department").value,
                    designation: document.getElementById("designation") ? document.getElementById("designation").value : "Teacher",
                    password: password
                })
            });

            const result = await response.json();
            const message = document.getElementById("message");
            if (result.success) {
                message.className = "alert alert-success";
                message.innerHTML = result.message;
                teacherForm.reset();
            } else {
                message.className = "alert alert-danger";
                message.innerHTML = result.message;
            }
        });
    }
});