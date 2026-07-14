const $ = (selector) => document.querySelector(selector);

function setActiveView(viewId) {
  document.querySelectorAll(".view").forEach((el) => el.classList.remove("view-active"));
  document.querySelectorAll(".tab").forEach((el) => el.classList.remove("tab-active"));
  $(`#${viewId}`).classList.add("view-active");
  document.querySelector(`.tab[data-view="${viewId}"]`).classList.add("tab-active");

  if (viewId === "view-pantry") loadPantry();
  if (viewId === "view-balance") loadBalance();
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => setActiveView(tab.dataset.view));
});

function showStatus(message, isError = false) {
  const el = $("#scan-status");
  el.textContent = message;
  el.classList.remove("hidden", "error");
  if (isError) el.classList.add("error");
}

function hideStatus() {
  $("#scan-status").classList.add("hidden");
}

function productLabel(item) {
  if (item.product) return item.product.name;
  return `${item.raw_text} (sin identificar)`;
}

$("#photo-input").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const storeName = $("#store-input").value.trim();
  $("#scan-results").innerHTML = "";
  showStatus("Leyendo ticket con OCR y buscando productos...");

  const formData = new FormData();
  formData.append("file", file);

  const params = storeName ? `?store_name=${encodeURIComponent(storeName)}` : "";

  try {
    const response = await fetch(`/receipts/scan${params}`, { method: "POST", body: formData });
    if (!response.ok) throw new Error(await response.text());

    const receipt = await response.json();
    showStatus(`Ticket procesado: ${receipt.items.length} artículos detectados`);

    $("#scan-results").innerHTML = receipt.items
      .map(
        (item) => `
        <div class="item-card">
          <p class="item-card-title">${productLabel(item)}</p>
          <p class="item-card-sub">Cantidad: ${item.quantity_bought}${item.product ? "" : " · sin match automático"}</p>
        </div>`
      )
      .join("");
  } catch (err) {
    showStatus(`Error al procesar el ticket: ${err.message}`, true);
  } finally {
    event.target.value = "";
  }
});

async function loadPantry() {
  const container = $("#pantry-list");
  container.innerHTML = '<p class="empty-hint">Cargando...</p>';

  const response = await fetch("/receipts/items/pantry");
  const receipts = await response.json();

  const pending = receipts.flatMap((receipt) =>
    receipt.items
      .filter((item) => item.quantity_remaining > 0)
      .map((item) => ({ item, receipt }))
  );

  if (pending.length === 0) {
    container.innerHTML = '<p class="empty-hint">No te queda nada pendiente de consumir.</p>';
    return;
  }

  container.innerHTML = pending
    .map(
      ({ item, receipt }) => `
      <div class="item-card">
        <p class="item-card-title">${productLabel(item)}</p>
        <p class="item-card-sub">${receipt.store_name || "Ticket"} · quedan ${item.quantity_remaining}</p>
        <div class="item-card-actions">
          <input type="number" class="qty-input" id="qty-${item.id}" value="1" min="0" step="0.5">
          <button class="consume-button" data-item-id="${item.id}" ${item.product ? "" : "disabled"}>
            ${item.product ? "Consumir" : "Sin match"}
          </button>
        </div>
      </div>`
    )
    .join("");

  container.querySelectorAll(".consume-button").forEach((button) => {
    button.addEventListener("click", async () => {
      const itemId = button.dataset.itemId;
      const quantity = parseFloat($(`#qty-${itemId}`).value);
      button.disabled = true;
      button.textContent = "...";

      await fetch("/consumption", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ receipt_item_id: parseInt(itemId), quantity_consumed: quantity }),
      });

      loadPantry();
    });
  });
}

$("#pantry-refresh").addEventListener("click", loadPantry);

async function loadBalance() {
  const container = $("#balance-card");
  const response = await fetch("/nutrition/daily-balance");

  if (!response.ok) {
    container.innerHTML = '<p class="empty-hint">Crea primero tu perfil de usuario.</p>';
    return;
  }

  const balance = await response.json();
  const ratio = Math.min(1, balance.calories_consumed / balance.calories_target);

  container.innerHTML = `
    <div class="balance-metrics">
      <div class="balance-metric">
        <div class="balance-metric-value">${Math.round(balance.calories_consumed)}</div>
        <div class="balance-metric-label">CONSUMIDAS</div>
      </div>
      <div class="balance-metric">
        <div class="balance-metric-value">${Math.round(balance.calories_target)}</div>
        <div class="balance-metric-label">OBJETIVO</div>
      </div>
      <div class="balance-metric">
        <div class="balance-metric-value">${Math.round(balance.calories_remaining)}</div>
        <div class="balance-metric-label">RESTANTES</div>
      </div>
    </div>
    <div class="progress-track">
      <div class="progress-fill" style="width: ${ratio * 100}%"></div>
    </div>
    <div class="macros-row">
      <span>Proteína: ${Math.round(balance.protein_g)} g</span>
      <span>Carbs: ${Math.round(balance.carbs_g)} g</span>
      <span>Grasas: ${Math.round(balance.fat_g)} g</span>
    </div>
  `;
}
