// --- Configuración de la API y Elementos del DOM ---
// IMPORTANTE: Esta URL base debería ser la misma que usas en usuarios.html o login.html
const API_BASE_URL = window.location.origin + "/api";

const calendarTable = document.getElementById("calendarTable");
const filtroTipo = document.getElementById("filtroTipo");
const filtroValor = document.getElementById("filtroValor");
const volverBtn = document.getElementById("volverBtn");
const monthLabel = document.getElementById("monthLabel");
const monthNames = [
  "Enero",
  "Febrero",
  "Marzo",
  "Abril",
  "Mayo",
  "Junio",
  "Julio",
  "Agosto",
  "Septiembre",
  "Octubre",
  "Noviembre",
  "Diciembre",
];

let eventos = [];
let filtro = { tipo: "", valor: "" };
let currentYear = new Date().getFullYear();
let currentMonth = new Date().getMonth();

// --- Funciones de Autenticación y Token ---
function getAuthHeaders() {
  const token = localStorage.getItem("access_token");
  if (!token) {
    console.error("No se encontró el token de acceso.");
    // Redirigir al login si no hay token
    window.location.href = "login.html";
    return {};
  }
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

async function checkAuth() {
  const token = localStorage.getItem("access_token");
  if (!token) {
    window.location.href = "login.html";
    return false;
  }
  try {
    // Intenta hacer una petición a un endpoint protegido (ej. para obtener eventos)
    // Reemplaza '/servicios-agenda' por un endpoint ligero de tu API si lo tienes,
    // o simplemente usa el de eventos para verificar.
    const res = await fetch(`${API_BASE_URL}/servicios-agenda`, {
      // O '/test-auth' si tienes uno
      method: "GET",
      headers: getAuthHeaders(),
    });

    if (res.status === 401 || res.status === 403) {
      console.error("Token no válido o expirado.");
      localStorage.removeItem("access_token"); // Limpiar token inválido
      window.location.href = "login.html";
      return false;
    }
    if (!res.ok) {
      console.error("Error al verificar la autenticación:", res.statusText);
      return false;
    }
    return true; // Autenticado exitosamente
  } catch (e) {
    console.error("Error de red al verificar autenticación:", e);
    localStorage.removeItem("access_token");
    window.location.href = "login.html";
    return false;
  }
}

// --- Cargar eventos desde la API ---
async function cargarEventos() {
  try {
    const headers = getAuthHeaders();
    if (!headers["Authorization"]) return; // Si no hay token, ya fuimos redirigidos

    // Reemplaza `servicios-agenda` con la ruta correcta a tu endpoint de eventos en Flask
    const res = await fetch(`${API_BASE_URL}/servicios-agenda`, { headers });

    if (res.status === 401 || res.status === 403) {
      console.error("Acceso no autorizado al obtener eventos.");
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      throw new Error(
        `Error al obtener eventos: ${res.status} ${res.statusText}`
      );
    }
    eventos = await res.json();
    console.log("Eventos cargados:", eventos); // Para depuración
    renderizarCalendario();
    cargarValoresFiltro();
  } catch (e) {
    console.error("Error en cargarEventos:", e);
    eventos = []; // Asegura que la lista de eventos esté vacía si hay un error
    renderizarCalendario();
    alert(
      "No se pudieron cargar los eventos de la agenda. Revisa la consola para más detalles."
    );
  }
}

// --- Renderizar calendario mensual ---
function renderizarCalendario() {
  const year = currentYear;
  const month = currentMonth;
  const primerDia = new Date(year, month, 1);
  const ultimoDia = new Date(year, month + 1, 0);
  const diasSemana = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];
  let html = "<thead><tr>";
  diasSemana.forEach((d) => (html += `<th>${d}</th>`));
  html += "</tr></thead><tbody><tr>";
  let diaActual = 1;
  let diaSemana = primerDia.getDay();

  for (let i = 0; i < diaSemana; i++) {
    html += "<td></td>";
  }

  while (diaActual <= ultimoDia.getDate()) {
    if (diaSemana === 7) {
      html += "</tr><tr>";
      diaSemana = 0;
    }

    // Formato de fecha para comparación YYYY-MM-DD
    const fechaStr = `${year}-${String(month + 1).padStart(2, "0")}-${String(
      diaActual
    ).padStart(2, "0")}`;
    html += `<td><div class="calendar-day">${diaActual}</div>`;

    // Filtrar eventos para el día actual y por filtro seleccionado
    let eventosDia = eventos.filter((ev) => {
      // Asegúrate de que `ev.fecha` esté en formato YYYY-MM-DD para la comparación
      const eventDate = new Date(ev.fecha); // Parsear la fecha del evento
      const calendarDate = new Date(year, month, diaActual); // Fecha del día del calendario

      // Compara solo el año, mes y día
      const sameDay =
        eventDate.getDate() === calendarDate.getDate() &&
        eventDate.getMonth() === calendarDate.getMonth() &&
        eventDate.getFullYear() === calendarDate.getFullYear();

      if (!sameDay) return false; // No es el mismo día

      // Aplicar filtros adicionales si están seleccionados
      if (filtro.tipo && filtro.valor) {
        // Asegúrate de que la clave del objeto coincida con los nombres de tus propiedades en el JSON de eventos
        // Por ejemplo, si tienes 'tipo_servicio' en lugar de 'servicio', ajusta esto.
        return String(ev[filtro.tipo]) === filtro.valor;
      }
      return true;
    });

    eventosDia.forEach((ev) => {
      let clase = "event-";
      // Asumiendo que `ev.estado` puede ser 'realizado', 'pendiente', 'programado'
      if (ev.estado === "realizado") clase += "realizado";
      else if (ev.estado === "pendiente") clase += "pendiente";
      else clase += "programado"; // Si no coincide, por defecto a programado

      // Construir el título del tooltip con toda la información disponible
      let tooltipTitle = `${ev.nombre} - ${
        ev.estado.charAt(0).toUpperCase() + ev.estado.slice(1)
      }`;
      if (ev.servicio) tooltipTitle += `\nServicio: ${ev.servicio}`;
      if (ev.naviera) tooltipTitle += `\nNaviera: ${ev.naviera}`;
      if (ev.terminal) tooltipTitle += `\nTerminal: ${ev.terminal}`;
      // Agrega cualquier otra propiedad relevante a mostrar
      if (ev.cliente) tooltipTitle += `\nCliente: ${ev.cliente}`; // Ejemplo
      if (ev.referencia) tooltipTitle += `\nReferencia: ${ev.referencia}`; // Ejemplo

      html += `<span class="event ${clase}" title="${tooltipTitle}">${ev.nombre}</span>`;
    });
    html += "</td>";
    diaActual++;
    diaSemana++;
  }

  while (diaSemana < 7) {
    html += "<td></td>";
    diaSemana++;
  }

  html += "</tr></tbody>";
  calendarTable.innerHTML = html;
  monthLabel.textContent = `${monthNames[month]} ${year}`;
}

// --- Navegación de meses y años ---
document.getElementById("prevMonthBtn").onclick = function () {
  currentMonth--;
  if (currentMonth < 0) {
    currentMonth = 11;
    currentYear--;
  }
  renderizarCalendario();
};

document.getElementById("nextMonthBtn").onclick = function () {
  currentMonth++;
  if (currentMonth > 11) {
    currentMonth = 0;
    currentYear++;
  }
  renderizarCalendario();
};

document.getElementById("prevYearBtn").onclick = function () {
  currentYear--;
  renderizarCalendario();
};

document.getElementById("nextYearBtn").onclick = function () {
  currentYear++;
  renderizarCalendario();
};

// --- Filtros dinámicos ---
async function cargarValoresFiltro() {
  const tipo = filtroTipo.value;
  if (!tipo) {
    filtroValor.classList.add("hidden");
    filtroValor.innerHTML = "";
    return;
  }

  let valores = [];
  const headers = getAuthHeaders();
  if (!headers["Authorization"]) return;

  try {
    let apiUrl = "";
    switch (tipo) {
      case "servicio":
        apiUrl = `${API_BASE_URL}/servicios`; // Endpoint para obtener lista de servicios
        break;
      case "naviera":
        apiUrl = `${API_BASE_URL}/navieras`; // Endpoint para obtener lista de navieras
        break;
      case "terminal":
        apiUrl = `${API_BASE_URL}/terminales`; // Endpoint para obtener lista de terminales
        break;
      case "estado": // Nuevo caso para filtrar por estado
        apiUrl = `${API_BASE_URL}/estados-servicio`; // Endpoint para obtener lista de estados
        break;
      default:
        console.warn(`Tipo de filtro desconocido: ${tipo}`);
        filtroValor.classList.add("hidden");
        filtroValor.innerHTML = "";
        return;
    }

    const res = await fetch(apiUrl, { headers });
    if (!res.ok)
      throw new Error(`Error al obtener ${tipo}s: ${res.statusText}`);
    const data = await res.json();

    // Asumiendo que la API devuelve un array de objetos con `id` y `nombre` (o similar)
    // Ajusta estas claves según cómo tu API devuelve los datos
    if (tipo === "estado") {
      valores = data.map((item) => item.estado); // Si tu estado se llama 'estado'
    } else if (tipo === "servicio") {
      valores = data.map((item) => item.nombre_servicio); // Si tu servicio se llama 'nombre_servicio'
    } else if (tipo === "naviera") {
      valores = data.map((item) => item.nombre_naviera); // Si tu naviera se llama 'nombre_naviera'
    } else if (tipo === "terminal") {
      valores = data.map((item) => item.nombre_terminal); // Si tu terminal se llama 'nombre_terminal'
    }
    // Si tus eventos ya tienen estas propiedades, puedes usar:
    // const valores = [...new Set(eventos.map(ev => ev[tipo]).filter(Boolean))];
  } catch (e) {
    console.error(`Error cargando valores para filtro ${tipo}:`, e);
    alert(`No se pudieron cargar los valores para el filtro de ${tipo}.`);
  }

  filtroValor.innerHTML =
    '<option value="">Todos</option>' +
    valores.map((v) => `<option value="${v}">${v}</option>`).join("");
  filtroValor.classList.remove("hidden");

  // Si ya había un valor seleccionado en el filtro anterior, intenta re-seleccionarlo
  if (filtro.valor && valores.includes(filtro.valor)) {
    filtroValor.value = filtro.valor;
  } else {
    filtro.valor = ""; // Resetea si el valor ya no es válido para el nuevo tipo
  }
}

filtroTipo.addEventListener("change", function () {
  filtro.tipo = filtroTipo.value;
  filtro.valor = ""; // Resetear el valor seleccionado al cambiar el tipo de filtro
  cargarValoresFiltro();
  renderizarCalendario();
});

filtroValor.addEventListener("change", function () {
  filtro.valor = filtroValor.value;
  renderizarCalendario();
});

volverBtn.addEventListener("click", function () {
  // Reemplaza 'menu_modificado.html' con la ruta correcta a tu menú principal
  window.location.href = "menu.html"; // Asumo que se llama menu.html
});

// --- Inicialización al cargar el DOM ---
window.addEventListener("DOMContentLoaded", async () => {
  const authenticated = await checkAuth();
  if (authenticated) {
    // Elimino los datos de ejemplo del JavaScript y me baso completamente en la API
    // Eventos ya se inicializa como un array vacío
    await cargarEventos();
  }
});
