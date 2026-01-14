const token = localStorage.getItem("token");
const ws = new WebSocket(`ws://localhost:8004/ws/?token=${token}`);

ws.onmessage = (e) => {
  const li = document.createElement("li");
  li.innerText = JSON.stringify(e.data);
  document.getElementById("events").appendChild(li);
};
