document.addEventListener("DOMContentLoaded", async () => {

    // ✅ RESTORE CUSTOM DRAFT DARI MY_VARIANTS
  const draft = localStorage.getItem("customDraft");
  if (draft) {
    const data = JSON.parse(draft);

    // contoh isi ulang (ganti id sesuai input studio kamu)
    const nama = document.getElementById("namaProduk");
    if (nama) nama.value = data.nama || "";
  }
  
const params = new URLSearchParams(window.location.search);
const product = (params.get("product") || "").toLowerCase(); // extrait / edp / edt

// mapping ke dropdown konsentrasi kamu
const map = {
  extrait: "Extrait",
  edp: "Eau de Parfum",
  edt: "Eau de Toilette",
};
const aromaConcentration = document.getElementById("aromaConcentration");
if (aromaConcentration && map[product]) {
  aromaConcentration.value = map[product];
  // kalau kamu punya logic render/scene: panggil renderUI() / loadSpline() dll
}

  /* ================= SPLINE READY ================= */
  if (window.customElements?.whenDefined) {
    await window.customElements.whenDefined("spline-viewer");
  }

  /* ================= CONFIG ================= */

  const WA_TARGET_NUMBER = "6285161819130"; // NOMOR WA ADMIN

  const PRICE_MAP = {
    30: 450000,
    50: 650000,
    100: 950000,
  };

  const SCENE_MATRIX = {
    "50": {
      "Transparan": "https://prod.spline.design/GnzW0rR-YBAqJiay/scene.splinecode",
      "Frost": "https://prod.spline.design/qKprGcK-IYZTFJLf/scene.splinecode",
      "Amber": "https://prod.spline.design/d0a0AAp7xmkqJsuT/scene.splinecode",
    },
    "30": {},
    "100": {},
  };

  /* ================= DOM ================= */

  const mount = document.getElementById("splineMount");

  const brandInput = document.getElementById("brandName");
  const variantInput = document.getElementById("variantName");
  const sizeSelect = document.getElementById("bottleSize");
  const colorSelect = document.getElementById("bottleColor");

  const previewBrand = document.getElementById("previewBrand");
  const previewVariant = document.getElementById("previewVariant");
  const priceLabel = document.getElementById("priceLabel");

  const btnCheckout = document.getElementById("btnCheckout");
  const btnCloseModal = document.getElementById("btnCloseModal");
  const btnSendWA = document.getElementById("btnSendWA");
  const btnExportPDF = document.getElementById("btnExportPDF");
  const btnSaveVariant = document.getElementById("btnSaveVariant");
  const modal = document.getElementById("checkoutModal");

  /* ================= HELPERS ================= */

  function formatIDR(n) {
    return "Rp " + Math.round(n)
      .toString()
      .replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  function getSceneUrl() {
    const size = sizeSelect?.value || "50";
    const color = colorSelect?.value || "Transparan";
    return SCENE_MATRIX[size]?.[color] || SCENE_MATRIX["50"]["Transparan"];
  }

  function createViewer(url) {
    const viewer = document.createElement("spline-viewer");
    viewer.setAttribute("url", url);
    viewer.className = "spline-fade";
    return viewer;
  }

  function loadSpline(url) {
    if (!mount) return;

    const old = mount.querySelector("spline-viewer");
    if (old) old.remove();

    const viewer = createViewer(url);
    mount.appendChild(viewer);

    requestAnimationFrame(() => {
      viewer.classList.add("spline-show");
    });
  }

  function renderUI() {
    if (previewBrand) previewBrand.textContent = brandInput?.value || "AuraLab";
    if (previewVariant) previewVariant.textContent = variantInput?.value || "Midnight Bloom";

    const size = sizeSelect?.value || 50;
    if (priceLabel) {
      priceLabel.textContent = formatIDR(PRICE_MAP[size] || PRICE_MAP[50]);
    }
  }

  /* ================= EVENTS ================= */

  [brandInput, variantInput].forEach(el => {
    el?.addEventListener("input", renderUI);
  });

  [sizeSelect, colorSelect].forEach(el => {
    el?.addEventListener("change", () => {
      renderUI();
      loadSpline(getSceneUrl());
    });
  });

  btnCheckout?.addEventListener("click", () => {
    modal?.classList.remove("hidden");
  });

  btnCloseModal?.addEventListener("click", () => {
    modal?.classList.add("hidden");
  });

btnSendWA?.addEventListener("click", async () => {
  try {
    const payload = {
      source: "custom",
      customer: {
        name: document.getElementById("custName")?.value || "",
        phone: document.getElementById("custPhone")?.value || "",
        address: document.getElementById("custAddress")?.value || "",
        note: document.getElementById("custNote")?.value || "",
      },
      product: {
        brand: brandInput?.value || "AuraLab",
        variant: variantInput?.value || "Midnight Bloom",
        size_ml: sizeSelect?.value || "50",
        color: colorSelect?.value || "Transparan",
        concentration: document.getElementById("aromaConcentration")?.value || "",
        price: priceLabel?.textContent || "",
      },
      created_at: new Date().toISOString(),
    };

    // 1️⃣ CREATE ORDER (DATABASE)
    const res = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (res.status === 401) {
      alert("⚠️ Silakan login dulu untuk checkout.");
      window.location.href = "/auth";
      return;
    }

    const json = await res.json();
    if (!res.ok || !json.ok) {
      alert("❌ Gagal membuat order.");
      return;
    }

    const orderId = json.order_id;

    // 2️⃣ SUSUN PESAN WHATSAPP (PAKAI ORDER ID)
    const msg =
`Halo AuraLab 👋

Saya sudah melakukan checkout parfum custom.

📦 Order ID: #${orderId}

Detail Produk:
• Brand: ${payload.product.brand}
• Varian: ${payload.product.variant}
• Ukuran: ${payload.product.size_ml} ml
• Warna Botol: ${payload.product.color}
• Konsentrasi: ${payload.product.concentration}
• Harga: ${payload.product.price}

Data Pemesan:
• Nama: ${payload.customer.name}
• No. WA: ${payload.customer.phone}

Saya akan melakukan pembayaran dan mengirimkan bukti transfer.
Terima kasih 🙏`;

    const waUrl = `https://wa.me/${WA_TARGET_NUMBER}?text=${encodeURIComponent(msg)}`;

    // 3️⃣ BUKA WHATSAPP
    window.open(waUrl, "_blank");

    // 4️⃣ TUTUP MODAL
    modal?.classList.add("hidden");

  } catch (err) {
    console.error(err);
    alert("❌ Terjadi kesalahan saat checkout.");
  }
});



  /* ================= EXPORT PDF ================= */

  btnExportPDF?.addEventListener("click", () => {
    const jspdf = window.jspdf;
    if (!jspdf?.jsPDF) {
      alert("❌ jsPDF belum kebaca. Pastikan script jsPDF ada di <head>");
      return;
    }

    const doc = new jspdf.jsPDF();

    doc.setFont("helvetica", "bold");
    doc.setFontSize(18);
    doc.text("AURALAB — CUSTOM PERFUME", 20, 22);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    doc.text(`Brand: ${brandInput?.value || "-"}`, 20, 40);
    doc.text(`Varian: ${variantInput?.value || "-"}`, 20, 48);
    doc.text(`Ukuran: ${sizeSelect?.value || "50"} ml`, 20, 56);
    doc.text(`Warna Botol: ${colorSelect?.value || "-"}`, 20, 64);
    doc.text(`Harga: ${priceLabel?.textContent || "-"}`, 20, 72);

    doc.save("auralab-label.pdf");
  });

  /* ================= SAVE VARIANT ================= */

  btnSaveVariant?.addEventListener("click", async () => {
    try {
      const payload = {
        brand: brandInput?.value || "AuraLab",
        variant: variantInput?.value || "Midnight Bloom",
        size_ml: sizeSelect?.value || "50",
        bottle_color: colorSelect?.value || "Transparan",
        aroma_category: document.getElementById("aromaCategory")?.value || "",
        concentration: document.getElementById("aromaConcentration")?.value || "",
        price: priceLabel?.textContent || "",
        created_at: new Date().toISOString(),
      };

      const res = await fetch("/api/save-variant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (res.status === 401) {
        alert("⚠️ Silakan login dulu untuk menyimpan varian.");
        window.location.href = "/auth";
        return;
      }

      const data = await res.json();
      if (!data.ok) {
        alert("❌ Gagal menyimpan varian.");
        return;
      }

      alert("✅ Varian berhasil disimpan ke akun kamu!");
      console.log("Saved variant:", data);

    } catch (err) {
      console.error(err);
      alert("⚠️ Silakan login dulu untuk menyimpan varian.");
    }
  });

  /* ================= INIT ================= */

  renderUI();
  loadSpline(getSceneUrl());
});

  /* ================= Auto-load ================= */

  async function loadVariantFromURL() {
  const params = new URLSearchParams(window.location.search);
  const variantId = params.get("variant_id");
  if (!variantId) return;

  const res = await fetch(`/api/variant/${variantId}`);
  if (!res.ok) return;

  const json = await res.json();
  const d = json.data;

  document.getElementById("brandName").value = d.brand;
  document.getElementById("variantName").value = d.variant;
  document.getElementById("bottleSize").value = d.size_ml;
  document.getElementById("bottleColor").value = d.bottle_color;
  document.getElementById("aromaCategory").value = d.aroma_category;
  document.getElementById("aromaConcentration").value = d.concentration;

  renderUI();
  loadSpline(getSceneUrl());
}

document.addEventListener("DOMContentLoaded", loadVariantFromURL);

async function createOrder(variantId, payload) {
  const res = await fetch("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      variant_id: variantId,
      ...payload
    })
  });

  const json = await res.json();
  alert("📦 Order dibuat! ID: " + json.order_id);
}

