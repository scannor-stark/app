document.addEventListener("DOMContentLoaded", () => {
  // --- Elementos del DOM ---
  const sidebar = document.getElementById("mySidebar");
  const toggleSidebarBtn = document.getElementById("toggleSidebar");
  const mainWrapper = document.getElementById("mainWrapper");
  const logoutButton = document.getElementById("logoutButton");
  const logoutModal = document.getElementById("logoutModal");
  const closeModalBtn = document.getElementById("closeModalBtn");
  const modalTitle = document.getElementById("modalTitle");
  const modalMessage = document.getElementById("modalMessage");
  const carruselSlides = document.querySelector(".carrusel-slides");
  const carruselItems = carruselSlides?.querySelectorAll(".carrusel-item") || [];

  let currentIndex = 0;
  const slideIntervalTime = 3000;
  let slideInterval;

  // --- Modal ---
  const showModal = (title, message, isError = false, redirectUrl = null) => {
    if (!logoutModal) return;
    modalTitle.textContent = title;
    modalMessage.textContent = message;
    modalTitle.style.color = isError ? "var(--color-logout-button)" : "var(--color-accent-green)";
    logoutModal.classList.add("visible");
    if (redirectUrl) setTimeout(() => { hideModal(); window.location.href = redirectUrl; }, 3000);
  };

  const hideModal = () => logoutModal?.classList.remove("visible");

  // --- Sidebar ---
  const toggleSidebar = () => {
    sidebar?.classList.toggle("collapsed");
    mainWrapper?.classList.toggle("sidebar-collapsed");
    toggleSidebarBtn?.classList.toggle("rotated");
  };

  const handleMediaQueryChange = (e) => {
    const isCollapsed = sidebar?.classList.contains("collapsed");
    if (e.matches !== isCollapsed) toggleSidebar();
  };

  // --- API & Auth ---
  const reportApiError = async (message, context = {}) => {
    const token = localStorage.getItem("access_token");
    try {
      await fetch("/api/notify-error", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ error: message, ...context })
      });
    } catch (err) {
      console.error("Error notificando a Telegram:", err);
    }
  };

  const checkAuthToken = async () => {
    // Validación del token mediante un endpoint liviano existente (/api/roles).
    const token = localStorage.getItem("access_token");
    if (!token) {
      showModal("Acceso Denegado", "Por favor, inicia sesión.", true, "login.html");
      return false;
    }
    try {
      const res = await fetch("/api/roles", { headers: { Authorization: `Bearer ${token}` } });
      if (!res.ok) {
        // Token inválido o expirado
        const data = await res.json().catch(() => ({}));
        const msg = `Token inválido o no autorizado: ${data.message || res.statusText}`;
        console.error(msg);
        localStorage.removeItem("access_token");
        showModal("Sesión Expirada", "Por favor, inicia sesión nuevamente.", true, "login.html");
        reportApiError(msg, { context: "checkAuthToken" });
        return false;
      }
      return true;
    } catch (err) {
      const msg = `Error de red: ${err.message}`;
      console.error(msg);
      // Para seguridad, limpiar token local y redirigir al login
      localStorage.removeItem("access_token");
      showModal("Error de Conexión", "Verifica tu conexión.", true, "login.html");
      reportApiError(msg, { context: "checkAuthToken" });
      return false;
    }
  };

  const loadDashboardStatistics = async () => {
    const token = localStorage.getItem("access_token");
    const endpoints = {
      'dashboard-servicio-mas-realizado': '/api/most-created-service-records',
      'dashboard-terminal-mas-trabajado': '/api/active-terminals-last-month',
      'dashboard-sesiones-24h': '/api/active-sessions-last-24h'
    };
    for (const [id, url] of Object.entries(endpoints)) {
      const el = document.getElementById(id);
      if (!el) continue;
      el.textContent = 'Cargando...';
      try {
        const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        el.textContent = url.includes('most-created-service') ? `${data.Servicio || 'N/A'} (${data.CantidadDeServiciosCreados || 0})` :
                         url.includes('active-terminals') ? data.TotalTerminalesActivas || 0 :
                         data.SesionesActivas || 0;
      } catch (err) {
        el.textContent = 'Error al cargar';
        reportApiError(`Error en ${url}: ${err.message}`, { context: "loadDashboardStatistics" });
      }
    }
  };

  // --- Carrusel ---
  const updateCarrusel = () => {
    const offset = -currentIndex * (100 / carruselItems.length);
    carruselSlides.style.transform = `translateX(${offset}%)`;
  };

  const nextSlide = () => { currentIndex = (currentIndex + 1) % carruselItems.length; updateCarrusel(); };
  const prevSlide = () => { currentIndex = (currentIndex - 1 + carruselItems.length) % carruselItems.length; updateCarrusel(); };
  const startCarrusel = () => { clearInterval(slideInterval); slideInterval = setInterval(nextSlide, slideIntervalTime); };

  // Carrusel: movimiento continuo
  (function () {
    const track = document.getElementById('carruselTrack');
    if (!track) return;

    // duplicar contenido para lograr loop continuo
    track.innerHTML = track.innerHTML + track.innerHTML;

    // calcula duración de la animación basada en ancho total del contenido original
    function updateAnimationDuration() {
      // calcular ancho del contenido original (mitad del track después del duplicado)
      const children = Array.from(track.children);
      const halfCount = Math.floor(children.length / 2);
      let widthSum = 0;
      for (let i = 0; i < halfCount; i++) {
        widthSum += children[i].getBoundingClientRect().width + parseFloat(getComputedStyle(children[i]).marginRight || 0);
      }
      // velocidad en px por segundo (ajustable)
      const PX_PER_SECOND = 120; // mayor valor -> más rápido
      let duration = Math.max(6, widthSum / PX_PER_SECOND); // duración mínima para evitar muy rápido
      track.style.setProperty('--duration', duration + 's');
    }

    // esperar a que todas las imágenes del track hayan cargado
    const imgs = Array.from(track.querySelectorAll('img'));
    const loadPromises = imgs.map((img) => {
      if (img.complete) return Promise.resolve();
      return new Promise((res) => { img.onload = img.onerror = res; });
    });

    Promise.all(loadPromises).then(() => {
      updateAnimationDuration();
      // permite recalcular al redimensionar
      window.addEventListener('resize', () => {
        // fuerza reflow antes de recalcular
        window.requestAnimationFrame(updateAnimationDuration);
      });
    });

    // pausar/reanudar en hover (accesible también con focus)
    const viewport = track.parentElement;
    ['mouseenter', 'focusin'].forEach(evt => {
      viewport.addEventListener(evt, () => { track.style.animationPlayState = 'paused'; });
    });
    ['mouseleave', 'focusout'].forEach(evt => {
      viewport.addEventListener(evt, () => { track.style.animationPlayState = ''; });
    });
  })();

  // --- Eventos ---
  toggleSidebarBtn?.addEventListener("click", toggleSidebar);
  window.matchMedia("(max-width: 768px)").addListener(handleMediaQueryChange);
  handleMediaQueryChange(window.matchMedia("(max-width: 768px)"));
  closeModalBtn?.addEventListener("click", hideModal);
  logoutModal?.addEventListener("click", (e) => e.target === logoutModal && hideModal());

  logoutButton?.addEventListener("click", async (e) => {
    e.preventDefault();
    const token = localStorage.getItem("access_token");
    if (!token) return showModal("Atención", "Inicia sesión.", true, "login.html");
    try {
      await fetch("/api/logout", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }
      });
      localStorage.removeItem("access_token");
      showModal("Sesión Cerrada", "Redirigiendo...", false, "login.html");
    } catch (err) {
      const msg = `Error al cerrar sesión: ${err.message}`;
      localStorage.removeItem("access_token");
      showModal("Error de Red", msg, true, "login.html");
      reportApiError(msg, { context: "logout" });
    }
  });

  // Carrusel activo
  if (carruselItems.length > 0) {
    startCarrusel();
  } else {
    console.warn("Carrusel no encontrado o vacío.");
  }

  // Autenticación + carga
  checkAuthToken().then((isValid) => isValid && loadDashboardStatistics());
});
// --- Fin del script ---
// Este script maneja la lógica de la barra lateral, el carrusel de imágenes, la autenticación y la gestión de errores.
// Asegúrate de que los elementos del DOM existen antes de ejecutar el script para evitar errores.
// También maneja la sesión del usuario y la carga de estadísticas del dashboard al cargar la página.
// Utiliza funciones asíncronas para manejar las llamadas a la API y la gestión de errores de manera eficiente.
// El carrusel se inicia automáticamente y permite navegar entre las imágenes con botones de navegación.
// El modal se utiliza para mostrar mensajes de error o confirmación al usuario, y se cierra al hacer clic fuera de él o en el botón de cerrar.
// Asegúrate de que el servidor esté configurado para manejar las rutas de la API y que los endpoints utilizados existan y respondan correctamente.
// Este script es modular y puede ser adaptado para incluir más funcionalidades según sea necesario.
// Revisa los comentarios en el código para entender cada sección y su propósito.
// Utiliza variables descriptivas y funciones para mantener el código limpio y fácil de entender