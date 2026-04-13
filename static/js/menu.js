const menuBtn = document.getElementById('menu-btn');
const closeBtn = document.getElementById('close-menu');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('sidebar-overlay');

function openSidebar() {
  sidebar.classList.add('active');
  overlay.classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  sidebar.classList.remove('active');
  overlay.classList.remove('active');
  document.body.style.overflow = '';
}

if (menuBtn) menuBtn.addEventListener('click', openSidebar);
if (closeBtn) closeBtn.addEventListener('click', closeSidebar);
// Cerrar al tocar el overlay (fuera del menú)
if (overlay) overlay.addEventListener('click', closeSidebar);
// Cerrar con tecla Escape
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSidebar(); });
