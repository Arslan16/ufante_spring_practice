async function register() {
    const loginInput = document.getElementById("loginInput");
    const passwordInput = document.getElementById("passwordInput");
    var login = loginInput.value ?? "";
    var password = passwordInput.value ?? "";
    console.log(`login=${login} password=${password}`);
    const response = await fetch("/registration", {
        method : "POST",
        headers : {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({"login": login, "password": password})
    })

    if (response.ok) {
        window.location.href = "/";
    } else {
        var data = await response.json();
        if ("login_error" in data) {
            const oldError = loginInput.nextElementSibling;
            if (oldError && oldError.classList.contains("error-text")) oldError.remove();
            loginInput.insertAdjacentHTML("afterend", `<p class='error-text'>${data.login_error}</p>`);
        }
        if ("password_error" in data) {
            const oldError = passwordInput.nextElementSibling;
            if (oldError && oldError.classList.contains("error-text")) oldError.remove();
            passwordInput.insertAdjacentHTML("afterend", `<p class='error-text'>${data.login_error}</p>`);
        }
    }
}