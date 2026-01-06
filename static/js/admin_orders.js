// ======================================================
// ✅ Helpers
// ======================================================
function buildUrl(template, id) {
  return template.replace("{id}", id);
}

// ======================================================
// ✅ UPDATE STATUS ORDER
// ======================================================
document.addEventListener("click", async (e) => {
  if (e.target.classList.contains("btn-save")) {
    const orderId = e.target.dataset.orderId;
    const select = document.querySelector(`.status-select[data-id="${orderId}"]`);

    if (!select) {
      alert("Status select tidak ditemukan");
      return;
    }

    const status = select.value;

    try {
      const url = buildUrl(window.ADMIN_UPDATE_STATUS_URL, orderId);

      const res = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ status })
      });

      // controller kamu redirect -> jadi res.text, bukan json
      if (res.ok) {
        alert("✅ Status berhasil diupdate");
        location.reload();
      } else {
        alert("❌ Gagal update status");
      }
    } catch (err) {
      alert("❌ Error koneksi server");
      console.error(err);
    }
  }
});


// ======================================================
// ✅ UPLOAD BUKTI PEMBAYARAN (ADMIN)
// ======================================================
document.querySelectorAll(".upload-proof-form").forEach((form) => {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const orderId = form.dataset.orderId;
    const fileInput = form.querySelector('input[type="file"]');

    if (!fileInput || fileInput.files.length === 0) {
      alert("Pilih file bukti pembayaran dulu");
      return;
    }

    const formData = new FormData();
    formData.append("payment_proof", fileInput.files[0]); // ✅ sesuai controller

    try {
      const url = buildUrl(window.ADMIN_UPLOAD_PROOF_URL, orderId);

      const res = await fetch(url, {
        method: "POST",
        body: formData
      });

      if (res.ok) {
        alert("✅ Bukti pembayaran berhasil diupload");
        location.reload();
      } else {
        alert("❌ Upload gagal");
      }
    } catch (err) {
      alert("❌ Error upload");
      console.error(err);
    }
  });
});


// ======================================================
// ✅ CANCEL ORDER (ADMIN)
// ======================================================
document.addEventListener("click", async (e) => {
  if (e.target.classList.contains("btn-cancel")) {
    const orderId = e.target.dataset.orderId;

    if (!orderId) {
      alert("Order ID tidak ditemukan");
      return;
    }

    const confirmCancel = confirm(
      "⚠️ Yakin ingin membatalkan order ini?\n" +
      "Tindakan ini tidak bisa dibatalkan."
    );

    if (!confirmCancel) return;

    try {
      const url = buildUrl(window.ADMIN_CANCEL_ORDER_URL, orderId);

      const res = await fetch(url, {
        method: "POST"
      });

      if (res.ok) {
        alert("✅ Order berhasil dibatalkan");
        location.reload();
      } else {
        alert("❌ Gagal membatalkan order");
      }
    } catch (err) {
      alert("❌ Error koneksi server");
      console.error(err);
    }
  }
});
