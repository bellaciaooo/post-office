const token = localStorage.getItem("token");

if (!token) {
  window.location.href = "/login/";
}

const iframe = document.getElementById("mf");

const routes = {
  "/mail": "/mail/",
  "/track": "/track/"
};

document.querySelectorAll("a").forEach(link => {
  link.addEventListener("click", e => {
    e.preventDefault();
    const path = e.target.getAttribute("href");
    iframe.src = routes[path];
  });
});

// default view
iframe.src = "/mail/";
