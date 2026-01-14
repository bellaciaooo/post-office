async function login() {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  const errorEl = document.getElementById("error");

  errorEl.textContent = "";

  try {
    const res = await fetch("/api/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ username, password })
    });

    if (!res.ok) {
      throw new Error("Invalid credentials");
    }

    const data = await res.json();
    console.log("data:", data)

    // expected: { token: "jwt..." }
    localStorage.setItem("token", data['access_token']);

    // redirect to shell
    window.location.href = "/";
  } catch (err) {
    errorEl.textContent = err.message;
  }
}
