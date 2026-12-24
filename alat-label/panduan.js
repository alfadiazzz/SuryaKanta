"use strict";

// Penampil Markdown sederhana: judul, daftar, tabel, tebal, miring, dan kode.
// Teks selalu dipasang lewat textContent, tidak pernah sebagai HTML.
const wadah = document.getElementById("isi");

function tambah(induk, nama, teks) {
  const e = induk.appendChild(document.createElement(nama));
  if (teks === undefined) return e;
  for (const bagian of teks.split(/(\*\*.+?\*\*|`.+?`|\*[^*\s][^*]*\*)/)) {
    if (/^\*\*.+\*\*$/.test(bagian)) e.appendChild(document.createElement("strong")).textContent = bagian.slice(2, -2);
    else if (/^`.+`$/.test(bagian)) e.appendChild(document.createElement("code")).textContent = bagian.slice(1, -1);
    else if (/^\*.+\*$/.test(bagian)) e.appendChild(document.createElement("em")).textContent = bagian.slice(1, -1);
    else e.append(bagian);
  }
  return e;
}

function tampilkan(markdown) {
  let blok = null;
  let jenis = "";
  const buka = (nama) => {
    if (jenis !== nama) blok = tambah(wadah, nama);
    jenis = nama;
    return blok;
  };
  for (const baris of markdown.split(/\r?\n/)) {
    const isi = baris.trim();
    let m;
    if (!isi) jenis = "";
    else if ((m = isi.match(/^(#{1,4}) (.*)/))) {
      tambah(wadah, `h${m[1].length}`, m[2]);
      jenis = "";
    } else if (/^\|[\s:|-]+\|$/.test(isi)) continue;
    else if (isi.startsWith("|")) {
      const sel = jenis === "table" ? "td" : "th";
      const tr = tambah(buka("table"), "tr");
      for (const kolom of isi.slice(1, -1).split("|")) tambah(tr, sel, kolom.trim());
    } else if ((m = isi.match(/^[-*] (.*)/))) tambah(buka("ul"), "li", m[1]);
    else if ((m = isi.match(/^\d+\. (.*)/))) tambah(buka("ol"), "li", m[1]);
    else {
      tambah(wadah, "p", isi);
      jenis = "";
    }
  }
}

fetch("/api/panduan")
  .then((r) => r.json())
  .then((j) => (j.isi === undefined ? tambah(wadah, "p", j.pesan) : tampilkan(j.isi)))
  .catch(() => tambah(wadah, "p", "Panduan gagal dibuka. Pastikan alat label masih berjalan."));
