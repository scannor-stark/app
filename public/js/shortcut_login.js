// Script TEMPORAL para desarrollo:
// Intercepta clicks en el botón de inicio de sesión (id="loginBtn" o class="btn-login")
// y redirige automáticamente a menu.html, almacenando un token de sesión de desarrollo.
// Comenta/elimínalo cuando quieras restaurar el flujo real de autenticación.

(function () {
  // Si ya existe, no volver a registrar
  if (window.__SHORTCUT_LOGIN_LOADED) return;
  window.__SHORTCUT_LOGIN_LOADED = true;

  // Configuración del "token" de desarrollo y página destino
  const DEV_TOKEN_KEY = 'access_token';
  const DEV_TOKEN_VALUE = 'dev-token'; // valor temporal
  const DESTINATION_AFTER_LOGIN = 'menu.html'; // página a la que navegaremos

  // Manejador que realiza la "fake login" y redirige
  function handleDevLogin(event) {
    // Soportar tanto botón con id="loginBtn" como elementos con clase "btn-login"
    const target = event.target.closest ? event.target.closest('#loginBtn, .btn-login') : null;
    if (!target) return;

    // Evitar comportamiento por defecto (si es submit o enlace)
    event.preventDefault();

    // Mensaje en consola (temporal)
    console.info('SHORTCUT_LOGIN: botón detectado, almacenando token temporal y redirigiendo a', DESTINATION_AFTER_LOGIN);

    try {
      // Guardar token temporal en localStorage (para que otras partes del frontend no redirijan al login)
      localStorage.setItem(DEV_TOKEN_KEY, DEV_TOKEN_VALUE);
    } catch (e) {
      console.warn('SHORTCUT_LOGIN: no se pudo guardar token en localStorage:', e);
    }

    // Redirigir a la página destino
    window.location.href = DESTINATION_AFTER_LOGIN;
  }

  // Delegación de evento: escucha clicks en todo el documento
  document.addEventListener('click', handleDevLogin, true);

  // También exponer una función global por si quieres llamarla desde inline onclick (temporal)
  window.__devLoginAndGo = function () {
    try {
      localStorage.setItem(DEV_TOKEN_KEY, DEV_TOKEN_VALUE);
    } catch (e) { /* ignore */ }
    window.location.href = DESTINATION_AFTER_LOGIN;
  };

  // Info para el desarrollador (aparece en la consola al cargarse el script)
  console.info('SHORTCUT_LOGIN: cargado (temporal). Click en #loginBtn o .btn-login hará login y redirigirá a', DESTINATION_AFTER_LOGIN);

  // Instrucción para incluir en login.html si es necesario:
  // <script src="{{ url_for('static', filename='js/shortcut_login.js') }}"></script>
})();
