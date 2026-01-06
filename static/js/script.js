



// =================================================================
//                 AURALAB - UTILITY JAVASCRIPT
// =================================================================

// --- 1. DATA KATALOG LENGKAP ---
const productData = {
    premium: [
        { 
            name: "Extrait De Parfum", 
            description: "Konsentrasi tertinggi (20-40% minyak), daya tahan hingga 12 jam, untuk brand mewah.", 
            icon: "star",
            pros: ["Proyeksi aroma maksimal", "Daya tahan aroma sangat lama (8-12 jam)", "Citra produk high-end dan premium"],
            cons: ["Harga bahan baku paling mahal", "Memerlukan perhatian lebih pada stabilitas formula", "Tidak selalu nyaman di cuaca yang sangat panas"]
        },
        { 
            name: "Eau De Parfum (EDP)", 
            description: "Tahan lama (15-20% minyak), populer di pasar, ideal untuk penggunaan harian.", 
            icon: "sparkles",
            pros: ["Keseimbangan antara harga dan kualitas aroma", "Daya tahan yang memadai (4-7 jam)", "Pilihan konsentrasi paling laris dan diminati pasar"],
            cons: ["Harga lebih tinggi dari EDT/EDC", "Mungkin terlalu berat untuk kantor yang tertutup"],
        },
        { 
            name: "Eau De Toilette (EDT)", 
            description: "Konsentrasi ringan (5-15% minyak), ideal untuk cuaca tropis dan kesan segar.", 
            icon: "droplets",
            pros: ["Harga lebih terjangkau", "Cocok untuk penggunaan sehari-hari dan cuaca panas", "Proyeksi aroma yang ringan dan tidak mengganggu"],
            cons: ["Daya tahan lebih pendek (2-4 jam)", "Membutuhkan re-apply/penyemprotan ulang"],
        }
    ],
    practical: [
        { 
            name: "Parfum Roll On", 
            description: "Format praktis dan hemat, cocok untuk wewangian saku atau travel size.", 
            icon: "pocket",
            pros: ["Hemat (tidak ada aroma yang terbuang saat menyemprot)", "Travel-friendly dan tidak mudah tumpah", "MOQ yang lebih rendah untuk pemula"],
            cons: ["Jangkauan aroma/sillage terbatas", "Aplikasi hanya di titik nadi"],
        },
        { 
            name: "Cologne", 
            description: "Wewangian pria (2-4% minyak), ringan, cocok sebagai penyegar instan.", 
            icon: "user-check",
            pros: ["Sangat ringan dan menyegarkan", "Ideal untuk after-bath atau penyegar cepat", "Biaya produksi yang sangat ekonomis"],
            cons: ["Daya tahan paling singkat (<2 jam)", "Citra produk yang sangat kasual"],
        },
        { 
            name: "Deo Spray", 
            description: "Formulasi deodorant sekaligus wewangian untuk kesegaran tubuh seharian.", 
            icon: "spray-can",
            pros: ["Fungsi ganda (Deodorant & Fragrance)", "Pasar yang besar dan penggunaan harian yang masif"],
            cons: ["Fokus utama pada anti-bau, bukan pada kompleksitas aroma"],
        }
    ]
    ,
    supplementary: [
        { 
            name: "Aromaterapi", 
            description: "Minyak esensial atau diffuser untuk relaksasi dan suasana ruangan.", 
            icon: "flower",
            pros: ["Dapat diklaim dengan fungsi kesehatan/relaksasi", "Pasar B2B seperti spa atau hotel"],
            cons: ["Regulasi BPOM yang berbeda untuk produk essential oil murni"],
        },
        { 
            name: "Perfume Soap", 
            description: "Sabun batang atau cair dengan infused parfum premium untuk pengalaman mandi mewah.", 
            icon: "soap-dish",
            pros: ["Memperpanjang pengalaman aroma", "Unik sebagai produk pelengkap utama"],
            cons: ["Wangi cenderung cepat hilang setelah dibilas"],
        },
        { 
            name: "Fabric Parfum", 
            description: "Penyegar pakaian dan tekstil, menghilangkan bau tidak sedap dan meninggalkan aroma lembut.", 
            icon: "shirt",
            pros: ["Potensi penggunaan harian yang tinggi", "Solusi untuk bau apek pada pakaian"],
            cons: ["Perlu formulasi khusus agar tidak meninggalkan noda"],
        },
        { 
            name: "Hair Mist", 
            description: "Wewangian rambut yang ringan dan diformulasi khusus tanpa merusak helai rambut.", 
            icon: "hair-dryer",
            pros: ["Target pasar yang peduli dengan kesehatan rambut", "Alternatif parfum di area rambut"],
            cons: ["Formulasi sensitif terhadap alkohol yang dapat membuat rambut kering"],
        },
        { 
            name: "After Shave", 
            description: "Perawatan kulit pasca cukur dengan aroma maskulin yang menenangkan.", 
            icon: "razor",
            pros: ["Menargetkan spesifik pasar pria", "Fungsi perawatan kulit (anti-iritasi) selain aroma"],
            cons: ["Pasar lebih tersegmentasi"],
        }
    ]
};

let currentCategory = 'premium';
function getProductSlug(name) {
    const n = name.toLowerCase();

    if (n.includes('extrait')) return 'extrait';
    if (n.includes('eau de parfum') || n.includes('(edp)') || n.includes('edp')) return 'edp';
    if (n.includes('eau de toilette') || n.includes('edt')) return 'edt';
    if (n.includes('body mist')) return 'bodymist';
    if (n.includes('parfum roll')) return 'rollon';
    if (n.includes('hair mist')) return 'hairmist';
    if (n.includes('after shave')) return 'aftershave';
    if (n.includes('cologne')) return 'cologne';
    if (n.includes('deo spray')) return 'deospray';
    if (n.includes('aromater')) return 'aromatherapy';
    if (n.includes('perfume soap')) return 'perfumesoap';
    if (n.includes('fabric parfum') || n.includes('fabric perfume')) return 'fabricparfum';

    // default kalau nggak ketemu apa2
    return 'edp';
}


// --- 2. FUNGSI RENDER PRODUK (Kartu Detail) ---
function renderProducts(category) {
    const listContainer = document.getElementById('product-list');
    listContainer.innerHTML = ''; 
    const products = productData[category] || [];

    products.forEach((product, index) => {
        // Logika untuk menentukan BADGE dan WARNA konsentrasi
        let badgeText = '';
        let badgeColor = '';

        if (product.name.includes("Extrait")) {
            badgeText = '20-40% | KONSENTRASI TERTINGGI';
            badgeColor = 'bg-primary-color text-white';
        } else if (product.name.includes("EDP")) {
            badgeText = '15-20% | POPULER & TAHAN LAMA';
            badgeColor = 'bg-primary-color/90 text-white';
        } else if (product.name.includes("EDT")) {
            badgeText = '5-15% | SEGAR & HARIAN';
            badgeColor = 'bg-primary-color/80 text-white';
        } else if (product.name.includes("Cologne") || product.name.includes("Mist") || product.name.includes("Roll On")) {
            badgeText = '2-5% | EKONOMIS & RINGAN';
            badgeColor = 'bg-secondary-gray text-light-bg';
        } else {
            badgeText = 'KATEGORI KHUSUS';
            badgeColor = 'bg-light-bg text-secondary-gray';
        }

        // Template HTML untuk kartu produk detail baru
        const slug = getProductSlug(product.name);
        const productCard = `
            <div class="product-card">
                <div class="flex items-start justify-between mb-4">
                    <div class="flex items-center">
                        <i data-lucide="${product.icon}" class="w-8 h-8 text-primary-color mr-3 flex-shrink-0"></i>
                        <h3 class="text-xl font-bold text-gray-900">${product.name}</h3>
                    </div>
                    <span class="text-xs font-semibold px-3 py-1 rounded-full ${badgeColor}">${badgeText}</span>
                </div>

                <p class="text-gray-600 text-sm mb-4">${product.description}</p>
                
                <div class="grid grid-cols-2 gap-2 text-xs mb-4 p-2 bg-light-bg rounded-md border border-secondary-gray/30">
                    <div class="flex items-center text-primary-color">
                        <i data-lucide="zap" class="w-3 h-3 mr-1"></i> Proyeksi Aroma Tinggi
                    </div>
                    <div class="flex items-center text-primary-color">
                        <i data-lucide="clock" class="w-3 h-3 mr-1"></i> Tahan Lama (Sesuai Kategori)
                    </div>
                    <div class="flex items-center text-gray-700">
                        <i data-lucide="package" class="w-3 h-3 mr-1"></i> Pilihan Kemasan Eksklusif
                    </div>
                    <div class="flex items-center text-gray-700">
                        <i data-lucide="wallet" class="w-3 h-3 mr-1"></i> MOQ Fleksibel
                    </div>
                </div>

                <a href="studio.html?product=${slug}" 
                class="w-full mt-4 text-sm font-semibold px-4 py-3 rounded-xl bg-primary-color text-white flex items-center justify-center shadow-lg shadow-primary-color/30 hover:bg-primary-color/90 transition duration-300 transform hover:scale-[1.01]">
                    <i data-lucide="shopping-bag" class="w-4 h-4 mr-2"></i> Kustomisasi / Simulasi
                </a>

            </div>
        `;
        listContainer.innerHTML += productCard;
    });
    
    lucide.createIcons();
}

// --- 3. FUNGSI TAB SWITCH ---
function handleTabSwitch(event) {
    const newCategory = event.currentTarget.dataset.category;
    
    // Hapus kelas 'active' dari semua tombol tab
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active', 'bg-primary-color', 'text-white');
        btn.classList.add('bg-white', 'text-secondary-gray', 'border', 'border-gray-200');
    });

    // Tambahkan kelas 'active' ke tombol yang dipilih
    event.currentTarget.classList.add('active', 'bg-primary-color', 'text-white');
    event.currentTarget.classList.remove('bg-white', 'text-secondary-gray', 'border', 'border-gray-200');

    currentCategory = newCategory;
    renderProducts(currentCategory);
}


function openModal(product) {
    // Reset nama brand & varian
    const brandInput = document.getElementById('brand-name-input');
    const variantInput = document.getElementById('variant-name-input');
    const mockupLabel = document.getElementById('mockup-brand-name');

    if (brandInput) brandInput.value = '';
    if (variantInput) variantInput.value = '';
    if (mockupLabel) mockupLabel.innerText = 'Nama Brand Anda';

    // Judul atas
    const modalTitle = document.getElementById('modal-title');
    if (modalTitle) {
        modalTitle.innerText = `Kustomisasi Produk: ${product.name}`;
    }

    // Blok spesifikasi produk (deskripsi, kelebihan, kekurangan)
    const descEl = document.getElementById('product-description');
    const prosEl = document.getElementById('product-pros');
    const consEl = document.getElementById('product-cons');

    if (descEl) descEl.textContent = product.description || '';
    if (prosEl) {
        const pros = product.pros || [];
        prosEl.innerHTML = pros.map(p => `<li>${p}</li>`).join('');
    }
    if (consEl) {
        const cons = product.cons || [];
        consEl.innerHTML = cons.map(c => `<li>${c}</li>`).join('');
    }

    // Default ukuran 30 ml
    const defaultRadio = document.getElementById('ukuran-30');
    if (defaultRadio) defaultRadio.checked = true;

    // Reset warna & tutup
    const colorSelect = document.getElementById('color-select');
    if (colorSelect) colorSelect.value = 'Transparan';
    const capSelect = document.getElementById('cap-select');
    if (capSelect) capSelect.value = 'Hitam Doff';

    // Reset MOQ ke 500
    const moqInput = document.getElementById('moq-input');
    if (moqInput) moqInput.value = '500';

    // Reset logo preview ke default
    const logoPreview = document.getElementById('mockup-logo-preview');
    if (logoPreview) {
        logoPreview.src = './assets/images/default-logo.png';
        logoPreview.style.filter = '';
        logoPreview.style.opacity = '0.9';
    }

    // Tampilkan section konfigurasi & scroll ke sana
    const section = document.getElementById('product-config-modal');
    if (section) {
        section.classList.add('active');
        section.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    lucide.createIcons();
    updateMockupPreview();
    updateWhatsappLink();
}

function closeModal() {
    const section = document.getElementById('product-config-modal');
    if (section) section.classList.remove('active');

    const catalog = document.getElementById('catalog');
    if (catalog) {
        catalog.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}
function updateMockupPreview() {
    const colorSelect = document.getElementById('color-select');
    const customColorInput = document.getElementById('custom-color');
    const capSelect = document.getElementById('cap-select');
    const bottle = document.getElementById('mockup-bottle');
    const cap = document.getElementById('mockup-cap');
    const logoPreview = document.getElementById('mockup-logo-preview');
    const previewColorText = document.getElementById('preview-color');
    const previewCapText = document.getElementById('preview-cap');

    if (!colorSelect || !capSelect || !bottle || !cap) return;

    const selectedColor = colorSelect.value;
    const selectedCap = capSelect.value;

    const sizeRadio = document.querySelector('input[name="ukuran-botol"]:checked');
    const size = sizeRadio ? sizeRadio.value : '30';

    // --- 1. Bentuk & ukuran botol sesuai ml ---
    if (size === '30') {
        bottle.style.width = '3.6rem';
        bottle.style.height = '9.2rem';
    } else if (size === '50') {
        bottle.style.width = '4.0rem';
        bottle.style.height = '10.4rem';
    } else {
        // 100 ml
        bottle.style.width = '4.4rem';
        bottle.style.height = '11.4rem';
    }

    // --- 2. Warna botol (termasuk custom) ---
    let topColor = 'rgba(255,255,255,0.7)';
    let bottomColor = 'rgba(226,232,240,0.85)';

    if (selectedColor === 'Transparan') {
        topColor = 'rgba(255,255,255,0.75)';
        bottomColor = 'rgba(226,232,240,0.85)';
        bottle.style.border = '1px solid rgba(148,163,184,0.6)';
    } else if (selectedColor === 'Frost') {
        topColor = 'rgba(248,250,252,0.95)';
        bottomColor = 'rgba(203,213,225,0.95)';
        bottle.style.border = '1px solid rgba(148,163,184,0.7)';
    } else if (selectedColor === 'Amber') {
        topColor = '#fbbf24';
        bottomColor = '#92400e';
        bottle.style.border = 'none';
    } else if (selectedColor === 'Custom' && customColorInput) {
        const c = customColorInput.value || '#ffffff';
        topColor = c;
        bottomColor = c;
        bottle.style.border = 'none';
    }

    bottle.style.background = `linear-gradient(145deg, ${topColor}, ${bottomColor})`;

    // Kontras logo
    if (logoPreview) {
        if (selectedColor === 'Amber' || selectedColor === 'Custom') {
            logoPreview.style.filter = 'invert(1)';
        } else {
            logoPreview.style.filter = 'none';
        }
    }

    // --- 3. Warna tutup sesuai pilihan ---
    if (selectedCap.includes('Hitam')) {
        cap.style.background = 'linear-gradient(145deg,#4b5563,#111827)';
    } else if (selectedCap.includes('Silver')) {
        cap.style.background = 'linear-gradient(145deg,#e5e7eb,#9ca3af)';
    } else if (selectedCap.includes('Kayu')) {
        cap.style.background = 'linear-gradient(145deg,#eabf86,#8b5a2b)';
    } else {
        cap.style.backgroundColor = '#111827';
    }

    // --- 4. Text status di bawah mockup ---
    if (previewColorText) {
        if (selectedColor === 'Custom' && customColorInput) {
            previewColorText.textContent = `Custom (${customColorInput.value})`;
        } else {
            previewColorText.textContent = selectedColor;
        }
    }

    if (previewCapText) {
        previewCapText.textContent = selectedCap;
    }
}



// --- SISTEM MULTI VARIAN (PROJECT-BASED ORDERING) ---
let projectVariants = [];

function collectCurrentVariantConfig() {
    const modalTitle = document.getElementById('modal-title');
    const productName = modalTitle ? modalTitle.innerText.replace('Kustomisasi Produk: ', '') : 'Produk Tertentu';
    const brandName = document.getElementById('brand-name-input')?.value.trim() || '';
    const variantName = document.getElementById('variant-name-input')?.value.trim() || '';
    const mainScent = document.getElementById('main-scent-category')?.value || '';
    const selectedUkuran = document.querySelector('input[name="ukuran-botol"]:checked');
    const ukuran = selectedUkuran ? selectedUkuran.value : '30';
    const capType = document.getElementById('cap-select')?.value || '';
    const color = document.getElementById('color-select')?.value || '';
    const moqRaw = document.getElementById('moq-input')?.value || '0';
    const moq = parseInt(moqRaw, 10);

    const displayName =
        variantName ||
        (brandName ? `${brandName} – Varian ${projectVariants.length + 1}` : `Varian ${projectVariants.length + 1}`);

    return {
        displayName,
        productName,
        brandName,
        variantName,
        mainScent,
        ukuran,
        capType,
        color,
        moq: isNaN(moq) ? 0 : moq
    };
}

function renderProjectVariants() {
    const listEl = document.getElementById('variants-list');
    const totalVariantsEl = document.getElementById('total-variants');
    const totalQtyEl = document.getElementById('total-qty');

    if (!listEl) return;

    listEl.innerHTML = '';
    let totalQty = 0;

    projectVariants.forEach((v, index) => {
        totalQty += v.moq || 0;
        const itemHtml = `
            <li class="flex items-center justify-between mb-2 px-3 py-2 rounded-lg border border-gray-200 bg-white text-xs">
                <div class="flex items-center space-x-2">
                    <div class="w-6 h-10 rounded-md bg-light-bg border border-gray-200 flex items-center justify-center text-[10px] text-secondary-gray">
                        ${index + 1}
                    </div>
                    <div>
                        <div class="font-semibold text-gray-800">${v.displayName}</div>
                        <div class="text-[11px] text-gray-500">
                            ${v.productName} • ${v.mainScent || 'Aroma custom'} • ${v.ukuran} ml • ${v.moq || 0} pcs
                        </div>
                    </div>
                </div>
                <div class="flex flex-col space-y-1 ml-2">
                    <button type="button" class="px-2 py-[2px] rounded-full border border-gray-200 text-[10px]" onclick="handleVariantAction(${index}, 'duplicate')">Duplikasi</button>
                    <button type="button" class="px-2 py-[2px] rounded-full border border-gray-200 text-[10px]" onclick="handleVariantAction(${index}, 'delete')">Hapus</button>
                </div>
            </li>
        `;
        listEl.innerHTML += itemHtml;
    });

    if (totalVariantsEl) totalVariantsEl.textContent = projectVariants.length;
    if (totalQtyEl) totalQtyEl.textContent = totalQty;
}

function saveCurrentVariant() {
    const variant = collectCurrentVariantConfig();
    projectVariants.push(variant);
    renderProjectVariants();
    updateWhatsappLink();
    alert('Varian berhasil disimpan ke proyek.');
}

function duplicateLastVariant() {
    if (!projectVariants.length) {
        alert('Belum ada varian yang bisa diduplikasi.');
        return;
    }
    const last = projectVariants[projectVariants.length - 1];
    const copy = Object.assign({}, last, {
        displayName: `${last.displayName} (Copy)`
    });
    projectVariants.push(copy);
    renderProjectVariants();
    updateWhatsappLink();
}

function handleVariantAction(index, action) {
    if (action === 'delete') {
        projectVariants.splice(index, 1);
    } else if (action === 'duplicate') {
        const base = projectVariants[index];
        const copy = Object.assign({}, base, {
            displayName: `${base.displayName} (Copy)`
        });
        projectVariants.push(copy);
    }
    renderProjectVariants();
    updateWhatsappLink();
}

function updateWhatsappLink() {
    const brandName = document.getElementById('brand-name-input')?.value || 'Nama Merek Belum Diisi';
    const modalTitleEl = document.getElementById('modal-title');
    const productName = modalTitleEl ? modalTitleEl.innerText.replace('Kustomisasi Produk: ', '') : 'Produk Tertentu';

    let whatsappMessage = `Halo AuraLab, saya ingin mengajukan permintaan harga untuk kustomisasi maklon.\n\nNama Merek: *${brandName}*`;

    if (projectVariants && projectVariants.length > 0) {
        // Jika pelanggan sudah menyimpan beberapa varian
        let totalQty = 0;
        const detailLines = projectVariants.map((v, index) => {
            totalQty += v.moq || 0;
            return `Varian ${index + 1}: *${v.displayName}*\nProduk: *${v.productName}*\nAroma Utama: *${v.mainScent || '-'}*\nUkuran Botol: *${v.ukuran} ml*\nWarna Botol: *${v.color}*\nTutup: *${v.capType}*\nMOQ: *${v.moq || 0} pcs*`;
        }).join('\n\n');

        whatsappMessage += `\n\n*DETAIL KUSTOMISASI (MULTI VARIAN):*\n${detailLines}\n\nTotal Varian: *${projectVariants.length}*\nTotal MOQ: *${totalQty} pcs*`;
    } else {
        // Fallback: hanya satu varian (konfigurasi yang sedang terlihat)
        const selectedUkuran = document.querySelector('input[name="ukuran-botol"]:checked');
        const ukuran = selectedUkuran ? selectedUkuran.value : '30';
        const capType = document.getElementById('cap-select')?.value || 'Hitam Doff';
        const color = document.getElementById('color-select')?.value || 'Transparan';
        const moq = document.getElementById('moq-input')?.value || '500';

        whatsappMessage += `\n\n*DETAIL KUSTOMISASI:*\nNama Produk: *${productName}*\nUkuran Botol: *${ukuran} ml*\nJenis Tutup (Cap): *${capType}*\nWarna Botol: *${color}*\nTarget MOQ: *${moq} pcs*`;
    }

    const encodedMessage = encodeURIComponent(whatsappMessage);
    const whatsappLink = `https://wa.me/6281234567890?text=${encodedMessage}`;

    const whatsappLinkElement = document.getElementById('whatsapp-link');
    if (whatsappLinkElement) whatsappLinkElement.href = whatsappLink;
}


// --- 8. FUNGSI SLIDER PUTAR OTOMATIS (INFINITE LOOP) ---
function startProductSlider() {
    const slider = document.getElementById('product-slider');
    const items = document.querySelectorAll('.item-slide');
    
    // Asumsi: Semua item memiliki lebar 100px dan jarak (space-x) 8 (32px)
    // Lebar total item + jarak = 100px + 32px = 132px
    const itemWidth = 132; 
    const totalItems = items.length; // 8 item (4 asli + 4 duplikat)
    const originalCount = totalItems / 2; // Jumlah item asli: 4

    // Hitung lebar total container slider (untuk memastikan semua item terlihat)
    slider.style.width = `${totalItems * itemWidth}px`; 

    let currentPosition = 0;
    const scrollSpeed = 0.5; // Kecepatan scroll (semakin kecil semakin lambat)

    function slide() {
        // Pindah 1 pixel per frame
        currentPosition += scrollSpeed; 
        
        // Cek jika sudah mencapai akhir dari item ASLI
        // Jika sudah melewati lebar 4 item (originalCount)
        if (currentPosition >= originalCount * itemWidth) {
            // Reset posisi ke 0 secara instan untuk menciptakan efek loop
            currentPosition = 0;
            slider.style.transition = 'none'; // Matikan transisi sebentar
            slider.style.transform = `translateX(-${currentPosition}px)`;
            
            // Paksa reflow/redraw browser
            void slider.offsetWidth; 
            
            // Nyalakan kembali transisi untuk animasi pergeseran yang mulus
            slider.style.transition = 'transform 0.05s linear';
        }

        slider.style.transform = `translateX(-${currentPosition}px)`;

        requestAnimationFrame(slide);
    }
    
    // Set transisi awal agar pergeseran pertama mulus
    slider.style.transition = 'transform 0.05s linear';
    
    // Mulai animasi
    requestAnimationFrame(slide);
}

// --- 7. INITIALIZATION & EVENT LISTENERS (DENGAN LOGO UPLOAD) ---
document.addEventListener('DOMContentLoaded', () => {
    // ... (kode event listeners lainnya di sini) ...

    // Panggil fungsi slider putar otomatis saat DOM dimuat
    startProductSlider(); // <--- PANGGIL FUNGSI INI
    
    // ... (kode inisialisasi lainnya di sini) ...
});
// ... (Pastikan fungsi activateMiniCarousel() dipanggil di DOMContentLoaded) ...
// --- 7. INITIALIZATION & EVENT LISTENERS ---
document.addEventListener('DOMContentLoaded', () => {
    // Pasang event listener ke semua tombol tab
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', handleTabSwitch);
    });
    
    // --- AKTIVASI FITUR INTERAKTIF: Update Mockup Real-time ---
    
    // 1. Listener untuk Nama Merek & Konfigurasi Umum
    const brandInput = document.getElementById('brand-name-input');
    const mockupLabel = document.getElementById('mockup-brand-name');
    
    if (brandInput && mockupLabel) {
        brandInput.addEventListener('input', () => {
             mockupLabel.innerText = brandInput.value || 'Nama Brand Anda';
             updateWhatsappLink();
        });
    }

    // 2. Listener untuk elemen konfigurasi lainnya (Selects, Radios)
    document.querySelectorAll('.config-input, input[name="ukuran-botol"]').forEach(inputElement => {
        inputElement.addEventListener('change', () => {
            updateWhatsappLink();
            updateMockupPreview(); // Panggil fungsi preview botol
        });
    });
    
    // 3. Listener untuk Upload Logo
    const logoUpload = document.getElementById('logo-upload');
    const logoPreview = document.getElementById('mockup-logo-preview');
    
    if (logoUpload && logoPreview) {
        logoUpload.addEventListener('change', (event) => {
            const file = event.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    logoPreview.src = e.target.result;
                    logoPreview.style.filter = ''; // Hapus filter agar logo terlihat asli
                    logoPreview.style.opacity = '1';
                }
                reader.readAsDataURL(file);
            } else {
                 // Jika dibatalkan, kembalikan ke logo default
                logoPreview.src = './assets/images/default-logo.png';
                logoPreview.style.filter = 'invert(100%)';
                logoPreview.style.opacity = '0.8';
            }
        });
    }

    // --- AKHIR AKTIVASI INTERAKTIF ---

    // Render produk default (Wewangian Premium) saat halaman dimuat
    renderProducts(currentCategory);
    
    // Set tab default menjadi aktif 
    document.getElementById('tab-premium').classList.add('active', 'bg-primary-color', 'text-white');
    document.getElementById('tab-premium').classList.remove('bg-white', 'text-secondary-gray');
    
    // Panggil Lucide Icons
    lucide.createIcons();

    // Panggil updateWhatsappLink & updateMockupPreview pertama kali saat DOM dimuat
    updateWhatsappLink();
    updateMockupPreview(); 
    
    // Panggil fungsi auto-scroll mini carousel setelah DOM dimuat
    activateMiniCarousel();
});

document.addEventListener('DOMContentLoaded', () => {
    const brandInput = document.getElementById('brand-name-input');
    const variantInput = document.getElementById('variant-name-input');
    const mockupLabel = document.getElementById('mockup-brand-name');

    if (brandInput && mockupLabel) {
        const syncLabel = () => {
            const brand = brandInput.value.trim();
            const variant = variantInput ? variantInput.value.trim() : '';
            if (!brand && !variant) {
                mockupLabel.innerText = 'Nama Brand Anda';
            } else if (brand && variant) {
                mockupLabel.innerText = `${brand} – ${variant}`;
            } else {
                mockupLabel.innerText = brand || variant;
            }
            updateWhatsappLink();
        };

        brandInput.addEventListener('input', syncLabel);
        if (variantInput) variantInput.addEventListener('input', syncLabel);
    }
});
const customColor = document.getElementById('custom-color');
if (customColor) {
    customColor.addEventListener('input', () => {
        const colorSelect = document.getElementById('color-select');
        if (colorSelect && colorSelect.value === 'Custom') {
            updateMockupPreview();
            updateWhatsappLink();
        }
    });
}




// =================================================================
//                 FUNGSI SLIDER UNTUK HERO SECTION
// =================================================================
document.addEventListener('DOMContentLoaded', function() {
    const images = document.querySelectorAll('.slider-images img');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    let currentIndex = 0;

    // Fungsi untuk menampilkan gambar berdasarkan indeks
    function showImage(index) {
        // Sembunyikan semua gambar
        images.forEach(img => img.classList.remove('active'));
        // Tampilkan gambar yang sesuai dengan indeks
        if (images[index]) { // Pastikan elemen ada
            images[index].classList.add('active');
        }
    }

    // Fungsi untuk maju ke gambar berikutnya
    function nextImage() {
        currentIndex++;
        if (currentIndex >= images.length) {
            currentIndex = 0; // Kembali ke gambar pertama (loop)
        }
        showImage(currentIndex);
    }

    // Event listener untuk tombol 'next'
    if (nextBtn) {
        nextBtn.addEventListener('click', nextImage);
    }

    // Fungsi untuk mundur ke gambar sebelumnya
    function prevImage() {
        currentIndex--;
        if (currentIndex < 0) {
            currentIndex = images.length - 1; // Ke gambar terakhir (loop)
        }
        showImage(currentIndex);
    }

    // Event listener untuk tombol 'prev'
    if (prevBtn) {
        prevBtn.addEventListener('click', prevImage);
    }

    // OPSIONAL: Otomatis ganti gambar setiap 5 detik
    if (images.length > 1) {
        // Hanya aktifkan interval jika ada lebih dari 1 gambar
        setInterval(nextImage, 5000); 
    }
    
    // Pastikan gambar pertama aktif saat dimuat
    if (images.length > 0) {
        showImage(currentIndex);
    }
});



// =================================================================
//                 AURALAB - UTILITY JAVASCRIPT
// =================================================================

// --- 1. DATA KATALOG LENGKAP ---
// ... (Bagian ini adalah kode katalog produk Anda sebelumnya, biarkan tetap ada) ...

// --- 2. Fungsionalitas Hero Slider ---
// ... (Bagian ini adalah kode slider foto hero Anda sebelumnya, biarkan tetap ada) ...


// --- Kode untuk Hamburger Menu (Navbar Responsif) ---
// Dapatkan elemen yang dibutuhkan
const menuToggle = document.querySelector('.menu-toggle');
const navLinks = document.querySelector('.navbar-links');

// Pastikan elemen ditemukan sebelum menambahkan event listener
if (menuToggle && navLinks) {
    // Tambahkan Event Listener ke tombol garis tiga
    menuToggle.addEventListener('click', () => {
        // Toggle class 'active' pada daftar tautan (untuk menampilkan/menyembunyikan)
        navLinks.classList.toggle('active');
    });
}
// --------------------------------------------------

// =====================================================
// SLIDER TRENDS (VICTORIA'S SECRET)
// =====================================================
let trendIndex = 0;

function showTrendSlide(index) {
    const slides = document.querySelectorAll(".trend-slider img");
    const dots = document.querySelectorAll(".slider-dots .dot");

    slides.forEach(s => s.classList.remove("active"));
    dots.forEach(d => d.classList.remove("active"));

    slides[index].classList.add("active");
    dots[index].classList.add("active");
}

function trendNext() {
    const slides = document.querySelectorAll(".trend-slider img");
    trendIndex = (trendIndex + 1) % slides.length;
    showTrendSlide(trendIndex);
}

function trendGoTo(n) {
    trendIndex = n;
    showTrendSlide(trendIndex);
}

// Auto slide setiap 4 detik
document.addEventListener("DOMContentLoaded", () => {
  setInterval(trendNext, 4000);
});


function switchTrendTab(tab) {
    const tabs = document.querySelectorAll(".trend-tabs .tab");
    tabs.forEach(t => t.classList.remove("active"));

    if (tab === 'fine') tabs[0].classList.add("active");
    if (tab === 'mist') tabs[1].classList.add("active");
    if (tab === 'special') tabs[2].classList.add("active");

    // Jika nanti ingin konten berbeda, bisa tambahkan di sini
}


/* =========================================================
   About us
   ========================================================= */

// ================= STAR RATING (FINAL & FIX) =================
document.addEventListener("DOMContentLoaded", function () {

  const ratingContainer = document.getElementById("ratingStars");
  if (!ratingContainer) return;

  // default rating
  ratingContainer.dataset.rating = "5";

  function drawStars(rating) {
    ratingContainer.innerHTML = "";

    for (let i = 1; i <= 5; i++) {
      const star = document.createElement("span");
      star.textContent = i <= rating ? "★" : "☆";
      star.style.cursor = "pointer";
      star.style.fontSize = "26px";
      star.style.marginRight = "6px";
      star.style.userSelect = "none";

      star.addEventListener("click", function () {
        ratingContainer.dataset.rating = String(i); // SIMPAN NILAI
        drawStars(i);
      });

      ratingContainer.appendChild(star);
    }
  }

  // render pertama
  drawStars(5);

  // ================= SUBMIT REVIEW =================
  window.submitReview = function () {
    fetch("/api/reviews", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: document.getElementById("rvName").value,
        role: document.getElementById("rvRole").value,
        message: document.getElementById("rvMessage").value,
        rating: ratingContainer.dataset.rating // ⭐ NILAI FINAL
      })
    })
    .then(res => res.json())
    .then(data => {
      const alertBox = document.getElementById("rvAlert");
      if (alertBox) alertBox.innerText = data.message || "";
      if (data.ok) setTimeout(() => location.reload(), 600);
    })
    .catch(() => {
      const alertBox = document.getElementById("rvAlert");
      if (alertBox) alertBox.innerText = "Terjadi kesalahan koneksi.";
    });
  };

});

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("profileToggle");
  const panel = document.getElementById("profilePanel");
  const overlay = document.getElementById("profileOverlay");
  const closeBtn = document.getElementById("profileClose");

  if (!toggle || !panel || !overlay || !closeBtn) return;

  const open = () => {
    panel.classList.add("active");
    overlay.classList.add("active");
  };

  const close = () => {
    panel.classList.remove("active");
    overlay.classList.remove("active");
  };

  toggle.addEventListener("click", open);
  closeBtn.addEventListener("click", close);
  overlay.addEventListener("click", close);

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close();
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const btn = document.getElementById("hamburgerBtn");
  const menu = document.getElementById("hamburgerMenu");

  if (!btn || !menu) return;

  btn.addEventListener("click", function (e) {
    e.stopPropagation();
    menu.style.display =
      menu.style.display === "block" ? "none" : "block";
  });

  document.addEventListener("click", function () {
    menu.style.display = "none";
  });
});

// --- Search filter (client-side) ---
document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("variantSearch");
  const grid = document.getElementById("variantsGrid");
  if (!input || !grid) return;

  input.addEventListener("input", () => {
    const q = input.value.trim().toLowerCase();
    grid.querySelectorAll(".vcard").forEach(card => {
      const hay = card.dataset.search || "";
      card.style.display = hay.includes(q) ? "" : "none";
    });
  });
});

// --- Kebab menu toggle ---
function toggleMenu(e, id){
  e.stopPropagation();
  const menu = document.getElementById(id);
  if (!menu) return;

  // tutup menu lain
  document.querySelectorAll(".menu.open").forEach(m => {
    if (m !== menu) m.classList.remove("open");
  });

  menu.classList.toggle("open");
}

document.addEventListener("click", () => {
  document.querySelectorAll(".menu.open").forEach(m => m.classList.remove("open"));
});

// --- Delete modal ---
let pendingDeleteId = null;

function openDeleteModal(id, name){
  pendingDeleteId = id;
  const ov = document.getElementById("deleteOverlay");
  const md = document.getElementById("deleteModal");
  const desc = document.getElementById("deleteDesc");
  const btn = document.getElementById("deleteConfirmBtn");

  if (desc) desc.textContent = `Varian "${name}" akan dihapus permanen.`;
  if (btn) btn.onclick = () => deleteVariant(pendingDeleteId);

  ov.style.display = "block";
  md.style.display = "block";
}

function closeDeleteModal(){
  pendingDeleteId = null;
  const ov = document.getElementById("deleteOverlay");
  const md = document.getElementById("deleteModal");
  ov.style.display = "none";
  md.style.display = "none";
}

// --- OPTIONAL CSRF (kalau kamu pakai Flask-WTF) ---
function csrfHeader(){
  const token = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content");
  return token ? {"X-CSRFToken": token} : {};
}

// --- Actions ---
async function deleteVariant(id){
  try{
    const res = await fetch(`/variants/${id}/delete`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...csrfHeader() }
    });

    if (!res.ok) throw new Error("Delete gagal");
    closeDeleteModal();
    location.reload();
  }catch(err){
    alert("Gagal menghapus varian. Coba lagi.");
  }
}

async function duplicateVariant(id){
  try{
    const res = await fetch(`/variants/${id}/duplicate`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...csrfHeader() }
    });

    if (!res.ok) throw new Error("Duplicate gagal");
    location.reload();
  }catch(err){
    alert("Gagal menduplikasi varian. Coba lagi.");
  }
}

// =====================================================
// ADD TO MY VARIANTS - FROM TRENDS (FINAL FIX)
// =====================================================

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".add-to-cart-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      // kategori tab yang aktif (fine/mist/special)
      const activeTab = document.querySelector(".trend-tabs .tab.active");
      const categoryText = activeTab
        ? activeTab.textContent.trim()
        : "FINE FRAGRANCE";

      const payload = {
        brand: btn.dataset.brand || "Victoria's Secret",
        product_name: btn.dataset.product,
        variant: btn.dataset.variant,          // 🔥 PENTING
        category: categoryText,
        type: btn.dataset.type || "Eau de Parfum",
        size_ml: Number(btn.dataset.size || 50),
        fragrance_type: btn.dataset.fragranceType || "",
        notes: btn.dataset.notes || ""
      };

      try {
        const res = await fetch("/api/trends/add-to-variant", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });

        if (res.redirected) {
          window.location.href = res.url;
          return;
        }

        const data = await res.json();
        if (!res.ok || !data.ok) {
          alert(data.message || "Gagal menambahkan ke My Variants");
          return;
        }

        window.location.href = "/my-variants";
      } catch (err) {
        alert("Koneksi bermasalah. Coba lagi.");
      }
    });
  });
});

// =====================================================
// DATA TREND (LOVE / BOMBSHELL / VERY SEXY)
// =====================================================

const trendData = {
  love: {
    name: "LOVE",
    mainImage: "/static/images/love_perfume_1.png",
    secondImage: "/static/images/love_perfume_2.png",
    slider: [
      "/static/images/love_perfume_1.png",
      "/static/images/love_perfume_2.png",
      "/static/images/love_perfume_3.png",
    ],
    description1: `
      Eau de Parfum is our most concentrated, pure version of the fragrance.<br>
      Fragrance type: Fresh<br>
      Notes: Fresh Juniper, Apricot Blush, Boyfriend Tee.<br>
      50 ml / 1.7 fl oz — Domestic
    `,
    description2:
      `Love menghadirkan aroma ikonik yang lembut dan menenangkan, terinspirasi dari sentuhan khas “Boyfriend Tee” accord. Wanginya bersih, hangat, dan nyaman, menciptakan kesan romantis yang lembut dan menenangkan sepanjang hari.`,
    description3:
      `Perpaduan segar juniper berries dan manisnya apricot blush yang disempurnakan oleh sentuhan cotton lembut. Aroma ini terasa ringan, menenangkan, dan elegan, menghadirkan kesan feminin yang anggun serta meninggalkan jejak wangi yang lembut dan tahan lama..`,
  },

  bombshell: {
    name: "BOMBSHELL",
    mainImage: "/static/images/bombshell_1.png",
    secondImage: "/static/images/bombshell_2.png",
    slider: [
      "/static/images/bombshell_1.png",
      "/static/images/bombshell_2.png",
      "/static/images/bombshell_3.png",
    ],
    description1: `
      Bright & bold Eau de Parfum.<br>
      Fragrance type: Fruity Floral<br>
      Notes: Purple Passion Fruit, Shangri-La Peony, Vanilla Orchid.<br>
      50 ml / 1.7 fl oz — Domestic
    `,
    description2:
      `Bombshell adalah aroma yang memancarkan kepercayaan diri dan pesona glamor. Wanginya segar, feminin, dan berkelas, menciptakan kesan ikonik yang berani serta memikat sepanjang hari.`,
    description3:
      `Perpaduan sempurna antara buah segar yang manis dan bunga-bunga lembut menghadirkan aroma yang menenangkan sekaligus memikat. Wanginya ringan namun berkelas, mencerminkan keindahan, kepercayaan diri, dan pesona alami yang tahan lama..`,
  },

  verysexy: {
    name: "VERY SEXY",
    mainImage: "/static/images/verysexy_1.png",
    secondImage: "/static/images/verysexy_2.png",
    slider: [
      "/static/images/verysexy_1.png",
      "/static/images/verysexy_2.png",
      "/static/images/verysexy_3.png",
    ],
    description1: `
      Deep sensual Eau de Parfum.<br>
      Fragrance type: Warm<br>
      Notes: Vanilla Orchid, Sun-drenched Woods.<br>
      50 ml / 1.7 fl oz — Domestic
    `,
    description2:
      `Very Sexy menghadirkan aroma yang hangat, berani, dan sensual. Wanginya terasa kaya dan mendalam, menciptakan aura percaya diri yang memikat serta meninggalkan kesan elegan yang tak terlupakan.`,
    description3:
      `Aroma yang kaya dan sensual dengan kehangatan yang membekas. Wanginya terasa mendalam, hangat, dan elegan, menciptakan aura percaya diri yang memikat serta meninggalkan kesan yang tak terlupakan.`,
  },
};

// =====================================================
// SWITCH TREND (SATU-SATUNYA FUNGSI, FINAL)
// =====================================================

let activeTrend = "love";

function switchTrend(key) {
  activeTrend = key;
  const data = trendData[key];

  // === ACTIVE TAB ===
  document.querySelectorAll(".trend-cat").forEach(t =>
    t.classList.remove("active")
  );
  document
    .querySelectorAll(`.trend-cat[onclick*="${key}"]`)
    .forEach(t => t.classList.add("active"));

  // === CARD 1 ===
  document.querySelector(".main-product-img").src = data.mainImage;
  document.querySelector(".product-desc").innerHTML = data.description1;

  // === CARD 2 ===
  document.querySelector(".secondary-product-img-bottle").src =
    data.secondImage;
  document.querySelector(".variant-2 .product-desc-large").innerText =
    data.description2;

  // === CARD 3 (SLIDER) ===
  const slides = document.querySelectorAll(".trend-slider img");
  slides.forEach((img, i) => {
    img.src = data.slider[i];
    img.classList.remove("active");
  });
  slides[0].classList.add("active");

  document.querySelector(".variant-3 .product-desc-large").innerText =
    data.description3;

  // === UPDATE ADD TO CART BUTTON ===
  const btn = document.querySelector(".add-to-cart-btn");
  btn.dataset.variant = data.name;
  btn.dataset.product = `Victoria's Secret ${data.name}`;
}

// INIT DEFAULT
document.addEventListener("DOMContentLoaded", () => {
  switchTrend("love");
});

/* =================================================
  PRODUCTS YANG UDAH JADI 
==================================================== */