document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("contact-form");
    const toggleButton = document.getElementById("toggleForm");

    // Add functionality for the show/hide form button
    if (toggleButton && form) {
        // Set the initial state to hidden
        form.style.display = "none";
        toggleButton.addEventListener("click", () => {
            if (form.style.display === "none") {
                form.style.display = "flex";
                // You can also change the button text here if you want
            } else {
                form.style.display = "none";
            }
        });
    }

    if (form) {
        form.addEventListener("submit", async function (event) {
            event.preventDefault();

            const name = document.getElementById("name").value;
            const email = document.getElementById("email").value;
            const message = document.getElementById("message").value;

            try {
                const response = await fetch("/submit", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ name, email, message }),
                });

                const result = await response.json();
                const msgBox = document.getElementById("form-message");

                if (response.ok) {
                    msgBox.style.color = "limegreen";
                    msgBox.textContent = result.message;
                    form.reset();
                } else {
                    msgBox.style.color = "red";
                    msgBox.textContent = result.message;
                }
            } catch (error) {
                console.error("❌ Error submitting form:", error);
                const msgBox = document.getElementById("form-message");
                msgBox.style.color = "red";
                msgBox.textContent = "❌ Error submitting form! Check server logs.";
            }
        });
    }
});
