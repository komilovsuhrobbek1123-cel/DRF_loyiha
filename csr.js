// API_URL va cardParts() funksiyasi card.js faylida yozilgan
const list = document.getElementById("list");
const statusText = document.getElementById("status");
const prev = document.getElementById("prev");
const next = document.getElementById("next");
document.getElementById("api-url").textContent = API_URL;

function makeCard(item) {
  const [title, text, meta] = cardParts(item);
  const card = document.createElement("article");
  card.className = "card";
  // textContent ishlatamiz: foydalanuvchi matni HTML sifatida bajarilmaydi (XSS himoyasi)
  for (const [tag, value] of [["h2", title], ["p", text], ["small", meta]]) {
    const element = document.createElement(tag);
    element.textContent = value;
    card.append(element);
  }
  return card;
}

async function load(url) {
  statusText.textContent = "Yuklanmoqda...";
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Server javobi: ${response.status}`);
    const data = await response.json();
    list.replaceChildren(...data.results.map(makeCard));
    statusText.textContent = `Topildi: ${data.count} ta`;
    prev.disabled = !data.previous;
    next.disabled = !data.next;
    prev.onclick = () => load(data.previous);
    next.onclick = () => load(data.next);
  } catch (error) {
    statusText.textContent = `Ma'lumotni olib bo'lmadi. ${error.message}`;
  }
}

document.getElementById("search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const query = document.getElementById("search").value.trim();
  load(query ? `${API_URL}?search=${encodeURIComponent(query)}` : API_URL);
});

load(API_URL);
