/* Portofolio Farhan - interaksi frontend */
(() => {
  const $ = (s) => document.querySelector(s);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 1. Fade-in saat elemen masuk viewport
  const io = new IntersectionObserver((es) => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(el => io.observe(el));

  // 2. Tutup menu hamburger setelah link diklik (smooth scroll lewat CSS)
  const nav = $('#nav');
  document.querySelectorAll('#nav a').forEach(a => a.addEventListener('click', () => {
    if (nav.classList.contains('show')) bootstrap.Collapse.getInstance(nav)?.hide();
  }));

  // 3. Parallax hero + tombol kembali ke atas
  const layers = document.querySelectorAll('[data-speed]');
  const toTop = $('#to-top');
  let ticking = false;
  const onScroll = () => {
    if (!reduce) layers.forEach(l => l.style.transform = `translateY(${scrollY * l.dataset.speed}px)`);
    toTop.classList.toggle('show', scrollY > 500);
    ticking = false;
  };
  addEventListener('scroll', () => { if (!ticking) { requestAnimationFrame(onScroll); ticking = true; } }, { passive: true });
  toTop.addEventListener('click', () => scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));

  // 4. Lightbox galeri
  $('#lightbox').addEventListener('show.bs.modal', (e) => {
    const d = e.relatedTarget.dataset;
    $('#lb-img').src = d.img; $('#lb-img').alt = d.title;
    $('#lb-title').textContent = d.title; $('#lb-desc').textContent = d.desc;
  });

  // 5. Form kontak: validasi klien + kirim ke backend
  const form = $('#contact-form'), status = $('#form-status');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    form.classList.add('was-validated');
    if (!form.checkValidity()) return;
    status.textContent = 'Mengirim…'; status.className = 'mt-3 mb-0 muted';
    try {
      const r = await fetch('/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: $('#name').value, email: $('#email').value, body: $('#body').value }) });
      if (!r.ok) throw new Error();
      form.reset(); form.classList.remove('was-validated');
      status.textContent = 'Pesan terkirim. Terima kasih!'; status.className = 'mt-3 mb-0 green';
    } catch { status.textContent = 'Gagal mengirim. Coba lagi atau kirim email langsung.'; status.className = 'mt-3 mb-0 text-danger'; }
  });
})();
document.addEventListener("DOMContentLoaded", () => {
  const reveals = document.querySelectorAll(".reveal");

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        // Munculkan elemen saat masuk layar
        entry.target.classList.add("active");
      } else {
        // Reset elemen saat keluar layar agar bisa fade-in lagi
        entry.target.classList.remove("active");
      }
    });
  }, {
    threshold: 0.15 // Animasi mulai jalan saat 15% bagian elemen terlihat
  });

  reveals.forEach((el) => observer.observe(el));
});
