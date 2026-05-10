/*
  login.js
  - Controla el formulario de login en cliente.
  - Validaciones simples, animaciones de mensajes y envío AJAX al endpoint /api/login.
*/

const messageDiv = document.getElementById("message"); // div para mostrar mensajes al usuario
const loginBtn = document.getElementById("loginBtn"); // botón de enviar
const loginForm = document.getElementById("loginForm"); // formulario de login

function fadeIn(el) {
  if (!el) return;
  el.style.opacity = 0;
  el.style.display = "block";
  setTimeout(() => { el.style.transition = "opacity 0.25s"; el.style.opacity = 1; }, 10);
}

function fadeOut(el) {
  if (!el) return;
  el.style.transition = "opacity 0.25s";
  el.style.opacity = 0;
  setTimeout(() => { el.style.display = "none"; }, 250);
}

function showLoadingMessage() {
  if (!messageDiv) return;
  messageDiv.textContent = "Cargando...";
  messageDiv.className = "message loading";
  fadeIn(messageDiv);
}

function shakeForm() {
  if (!loginForm) return;
  loginForm.classList.add("shake");
  setTimeout(() => loginForm.classList.remove("shake"), 500);
}

/*
  Optimización principal:
  - Enviar la petición inmediatamente usando fetch + AbortController (timeout configurable).
  - Manejo explícito de network errors / timeout.
*/
loginForm && loginForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  // Validaciones básicas y existencia de elementos
  if (!messageDiv || !loginBtn || !loginForm) {
    console.error("Elementos del DOM no encontrados: message/loginBtn/loginForm");
    return;
  }

  fadeOut(messageDiv); // ocultar mensaje previo (no bloqueante)

  const correo = (document.getElementById("correo") && document.getElementById("correo").value || "").trim();
  const contrasena = (document.getElementById("contrasena") && document.getElementById("contrasena").value) || "";
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  // --- VALIDACIONES DEL CLIENTE ---
  if (!emailRegex.test(correo)) {
    messageDiv.textContent = "Por favor, introduce un correo electrónico válido.";
    messageDiv.className = "message error";
    fadeIn(messageDiv);
    shakeForm();
    loginBtn.disabled = false;
    return;
  }

  if (contrasena.length < 6 || contrasena.length > 64) {
    messageDiv.textContent = "La contraseña debe tener entre 6 y 64 caracteres.";
    messageDiv.className = "message error";
    fadeIn(messageDiv);
    shakeForm();
    loginBtn.disabled = false;
    return;
  }

  // Preparar UI y enviar inmediatamente
  loginBtn.disabled = true;
  showLoadingMessage();

  // Primero hacemos un "ping" corto para detectar si el servidor está disponible
  async function pingServer() {
    const endpoints = ['/api/health', '/api', '/'];
    for (const ep of endpoints) {
      try {
        const r = await fetch(ep, { method: 'GET', cache: 'no-store' });
        if (r.ok || r.status === 404) return true; // servidor responde aunque la ruta no exista
      } catch (_) { /* intento siguiente */ }
    }
    return false;
  }

  const serverUp = await pingServer();
  if (!serverUp) {
    // Informar disponibilidad sin usar timeouts
    messageDiv.textContent = "Servidor no disponible. Intenta nuevamente en unos segundos.";
    messageDiv.className = "message error";
    fadeIn(messageDiv);
    shakeForm();
    loginBtn.disabled = false;
    return;
  }

  // Enviar login (sin timeout ni AbortController)
  const payload = { correo, contrasena };
  let startedAt = Date.now();

  async function sendLoginAttempt() {
    // envío simple sin signal ni timeout
    return await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store"
    });
  }

  try {
    let resp;
    try {
      resp = await sendLoginAttempt();
    } catch (err) {
      // retry una vez si fallo por red/transitorio (sin timeout)
      await new Promise(r => setTimeout(r, 400));
      resp = await sendLoginAttempt();
    }
    const elapsed = Date.now() - startedAt;
    console.debug(`Login request completed in ${elapsed} ms, status=${resp.status}`);

    // intentar parsear JSON pero manejar caso no-JSON
    let data = {};
    try { data = await resp.json(); } catch (e) { /* respuesta no JSON */ }

    if (resp.ok && data.access_token) {
      // ÉXITO: Guardar tokens y redirigir
      try {
        localStorage.setItem("access_token", data.access_token);
        if (data.user_id) localStorage.setItem("user_id", data.user_id);
        if (data.rol_id) localStorage.setItem("rol_id", data.rol_id);
      } catch (e) { console.warn("No se pudo guardar token en localStorage:", e); }

      messageDiv.textContent = data.message || "¡Inicio de sesión exitoso!";
      messageDiv.className = "message success";
      fadeIn(messageDiv);

      // Redirigir rápidamente (700ms)
      setTimeout(() => {
        fadeOut(messageDiv);
        window.location.href = "menu.html";
      }, 700); 
      return;
    }

    // ERROR DEL SERVIDOR (ej. 401 - Credenciales incorrectas)
    messageDiv.textContent = data.error || data.message || `Error al iniciar sesión (status ${resp.status}).`;
    messageDiv.className = "message error";
    fadeIn(messageDiv);
    shakeForm();

  } catch (err) {
    // Manejo único y claro de errores de red (sin uso de AbortError)
    console.error("Login error:", err);
    const msg = "Error de red al intentar conectar con el servidor. Si el problema persiste, contacte con el administrador.";
    messageDiv.textContent = msg;
    messageDiv.className = "message error";
    fadeIn(messageDiv);
    shakeForm();
  } finally {
    // Bloque de limpieza que siempre se ejecuta al terminar la petición
    loginBtn.disabled = false;
  }
});

/* --- Inyección del CSS para la animación 'shake' --- */
const style = document.createElement('style');
style.innerHTML = `
@keyframes shake {
  0% { transform: translateX(0); }
  20% { transform: translateX(-8px); }
  40% { transform: translateX(8px); }
  60% { transform: translateX(-8px); }
  80% { transform: translateX(8px); }
  100% { transform: translateX(0); }
}
.shake { animation: shake 0.4s; }
`;
document.head.appendChild(style);