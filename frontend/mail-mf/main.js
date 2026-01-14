async function send() {
  const token = localStorage.getItem("token");

  await fetch("/api/mail", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`
    },
    body: JSON.stringify({
      recipient: recipient.value,
      content: content.value
    })
  });

  alert("Mail sent");
}
