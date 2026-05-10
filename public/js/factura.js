// --- Configuración de la API y Elementos del DOM ---
const API_BASE_URL = window.location.origin + "/api"; // Asegúrate que esta URL coincida con tu backend

const pendingInvoicesContainer = document.getElementById("pending-invoices");
const confirmedInvoicesContainer = document.getElementById("confirmed-invoices");

const addInvoiceBtn = document.getElementById("addInvoiceBtn");
const invoiceModal = document.getElementById("invoiceModal");
const invoiceForm = document.getElementById("invoiceForm");
const closeModalSpan = document.getElementById("closeModalSpan");
const cancelFormBtn = document.getElementById("cancelFormBtn");
const saveInvoiceBtn = document.getElementById("saveInvoiceBtn");
const modalTitle = document.getElementById("modalTitle");
const invoiceIdInput = document.getElementById("invoiceId");

// Selectores del formulario (pueden ser null en la versión simple)
const transactionServiceIdInput = document.getElementById("transactionServiceId");
const costInputSimple = document.getElementById("cost");
const invoiceNumberInputSimple = document.getElementById("invoiceNumber");
const statusSelectSimple = document.getElementById("status");

// Campos avanzados que podrían no existir en esta plantilla
const serviceSelect = document.getElementById("service");
const companySelect = document.getElementById("company");
const vesselSelect = document.getElementById("vessel");
const portSelect = document.getElementById("port");
const terminalSelect = document.getElementById("terminal");
const voyageNumberInput = document.getElementById("voyageNumber");
const serviceDateInput = document.getElementById("serviceDate");
const departureDateInput = document.getElementById("departureDate");
const workersSelect = document.getElementById("workers");
const vehiclesSelect = document.getElementById("vehicles");

// Arrays globales (se usan solo si los selects avanzados existen)
let allFacturas = [];
let servicios = [];
let navieras = [];
let buques = [];
let puertos = [];
let terminales = [];
let todosLosTrabajadores = [];
let todosLosVehiculos = [];

// --- Funciones de Autenticación y Token ---
function getAuthHeaders() {
  const token = localStorage.getItem("access_token");
  if (!token) {
    console.error("No se encontró el token de acceso.");
    // NOTA: validación comentada para permitir uso sin token (dev)
    // window.location.href = "login.html"; // Redirigir al login
    // return {};
    return { "Content-Type": "application/json" };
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
    const res = await fetch(`${API_BASE_URL}/roles`, {
      method: "GET",
      headers: getAuthHeaders(),
    });
    if (res.status === 401 || res.status === 403) {
      console.error("Token no válido o expirado.");
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return false;
    }
    if (!res.ok) {
      console.error("Error al verificar la autenticación:", res.statusText);
      return false;
    }
    return true;
  } catch (e) {
    console.error("Error de red al verificar autenticación:", e);
    localStorage.removeItem("access_token");
    window.location.href = "login.html";
    return false;
  }
}

// --- Funciones para cargar datos desde la API (para selectores del formulario) ---
async function fetchAndPopulateSelect(
  selectElement,
  endpoint,
  valueProp,
  textProp,
  storeArray // Ahora se pasa directamente el array para almacenar los datos completos
) {
  try {
    const headers = getAuthHeaders();
    if (!headers["Authorization"]) return;

    const res = await fetch(`${API_BASE_URL}${endpoint}`, { headers });
    if (res.status === 401 || res.status === 403) {
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      throw new Error(`Error al obtener ${endpoint}: ${res.statusText}`);
    }
    const apiResponse = await res.json(); // Obtener la respuesta JSON completa

    // Si la API devuelve un objeto con la clave 'data', usamos esa. Si no, asumimos que es el array directamente.
    const items = apiResponse.data || apiResponse;

    if (!Array.isArray(items)) {
      console.error(`La respuesta del endpoint ${endpoint} no es un array o no contiene una propiedad 'data' que sea un array.`, apiResponse);
      if (selectElement) {
          selectElement.innerHTML = `<option value="">Error al cargar datos</option>`;
      }
      return;
    }

    // Vaciar y rellenar el array global si se proporcionó y es un array
    if (storeArray && Array.isArray(storeArray)) {
        storeArray.length = 0; // Limpiar el array existente
        storeArray.push(...items); // Añadir los nuevos items
    }

    // Solo si es un elemento real de select, poblarlo
    if (selectElement) {
        selectElement.innerHTML = `<option value="">Seleccione...</option>`;
        items.forEach((item) => {
          // Verificar que las propiedades existan en el item antes de usarlas
          if (item.hasOwnProperty(valueProp) && item.hasOwnProperty(textProp)) {
            const option = document.createElement("option");
            option.value = item[valueProp];
            option.textContent = item[textProp];
            selectElement.appendChild(option);
          } else {
            console.warn(`Item del endpoint ${endpoint} no tiene las propiedades esperadas (${valueProp}, ${textProp}):`, item);
          }
        });
    }
  } catch (e) {
    console.error(`Error cargando datos de ${endpoint}:`, e);
    if (selectElement) {
        selectElement.innerHTML = `<option value="">Error al cargar</option>`;
    }
    alert(`No se pudieron cargar los datos para ${selectElement?.id || endpoint}.`);
  }
}

// Nueva función genérica para cargar solo arrays de datos sin poblar un SELECT (YA NO TAN NECESARIA SI USAMOS fetchAndPopulateSelect para todo)
// Mantengo por si hay un caso de uso específico, pero para Workers/Vehicles, fetchAndPopulateSelect es más directo.
/*
async function fetchDataToArray(endpoint, storeArray) {
    try {
        const headers = getAuthHeaders();
        if (!headers["Authorization"]) return;

        const res = await fetch(`${API_BASE_URL}${endpoint}`, { headers });
        if (res.status === 401 || res.status === 403) {
            localStorage.removeItem("access_token");
            window.location.href = "login.html";
            return;
        }
        if (!res.ok) {
            throw new Error(`Error al obtener ${endpoint}: ${res.statusText}`);
        }
        const apiResponse = await res.json();
        const items = apiResponse.data || apiResponse;

        if (!Array.isArray(items)) {
            console.error(`La respuesta del endpoint ${endpoint} no es un array o no contiene una propiedad 'data' que sea un array.`, apiResponse);
            return;
        }

        if (storeArray && Array.isArray(storeArray)) {
            storeArray.length = 0;
            storeArray.push(...items);
        }
    } catch (e) {
        console.error(`Error cargando datos de ${endpoint}:`, e);
        alert(`No se pudieron cargar los datos de ${endpoint}. Revisa la consola.`);
    }
}
*/

async function loadFormSelects() {
  // Solo intentar cargar select si el elemento existe en el DOM
  if (serviceSelect) {
    await fetchAndPopulateSelect(serviceSelect, "/servicios", "id", "nombre", servicios);
  }
  if (companySelect) {
    await fetchAndPopulateSelect(companySelect, "/agencias_navieras", "id", "nombre_comercial", navieras);
  }
  if (vesselSelect) {
    await fetchAndPopulateSelect(vesselSelect, "/buques", "id", "nombre", buques);
  }
  if (portSelect) {
    await fetchAndPopulateSelect(portSelect, "/terminales_portuarias", "id", "nombre", puertos);
  }
  if (terminalSelect) {
    await fetchAndPopulateSelect(terminalSelect, "/terminales_operaciones", "id", "Voy", terminales);
  }
  if (workersSelect) {
    await fetchAndPopulateSelect(workersSelect, "/trabajadores", "id", "nombre", todosLosTrabajadores);
    // permitir selección múltiple si no explicitado en HTML
    workersSelect.multiple = true;
  }
  if (vehiclesSelect) {
    await fetchAndPopulateSelect(vehiclesSelect, "/vehiculos", "id", "nombre", todosLosVehiculos);
    vehiclesSelect.multiple = true;
  }
}

// --- Cargar facturas desde la API ---
async function fetchFacturas() {
  try {
    const headers = getAuthHeaders();
    if (!headers["Authorization"]) return;

    const res = await fetch(`${API_BASE_URL}/facturas`, { headers });
    if (res.status === 401 || res.status === 403) {
      console.error("Acceso no autorizado al obtener facturas.");
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      throw new Error(
        `Error al obtener facturas: ${res.status} ${res.statusText}`
      );
    }
    const apiResponse = await res.json();
    allFacturas = apiResponse.data || apiResponse;
    console.log("Facturas cargadas:", allFacturas);
    renderFacturas();
  } catch (e) {
    console.error("Error en fetchFacturas:", e);
    allFacturas = [];
    renderFacturas();
    alert(
      "No se pudieron cargar las facturas. Revisa la consola para más detalles."
    );
  }
}

// --- Renderizar tarjetas de facturas ---
function renderFacturas() {
  pendingInvoicesContainer.innerHTML = "";
  confirmedInvoicesContainer.innerHTML = "";

  const pending = allFacturas.filter((inv) => inv.estado !== "Pagada");
  const confirmed = allFacturas.filter((inv) => inv.estado === "Pagada");

  if (pending.length === 0) {
    pendingInvoicesContainer.innerHTML =
      '<p class="no-invoices">No hay facturas pendientes.</p>';
  } else {
    pending.forEach((inv) => {
      pendingInvoicesContainer.appendChild(createInvoiceCard(inv));
    });
  }

  if (confirmed.length === 0) {
    confirmedInvoicesContainer.innerHTML =
      '<p class="no-invoices">No hay facturas comprobadas.</p>';
  } else {
    confirmed.forEach((inv) => {
      confirmedInvoicesContainer.appendChild(createInvoiceCard(inv));
    });
  }
}

function createInvoiceCard(inv) {
  const card = document.createElement("div");
  card.className = "invoice-card";
  card.tabIndex = 0;
  card.setAttribute("data-id", inv.id);

  const serviceName = inv.tipo_servicio || "N/A";
  const companyName = inv.cliente_nombre || "N/A";
  const vesselName = inv.buque || "N/A";
  const invoiceNumber = inv.numero || "N/A";
  const terminalName = inv.terminal || "N/A";
  const invoiceStatus = inv.estado || "N/A";

  const totalAmount = inv.monto ? `$${parseFloat(inv.monto).toFixed(2)}` : "N/A";

  const serviceDate = inv.fecha ? new Date(inv.fecha).toLocaleDateString() : "N/A";

  const portName = inv.puerto || "N/A";
  const departureDate = inv.fecha_salida ? new Date(inv.fecha_salida).toLocaleDateString() : "N/A";

  // ***** CAMBIOS AQUÍ: Manejo de 'trabajadores' y 'vehiculos' si vienen como JSON string de IDs *****
  let workersDisplay = 'N/A';
  if (inv.trabajadores) {
      try {
          const workerIds = JSON.parse(inv.trabajadores); // Asume que es un JSON string de IDs
          if (Array.isArray(workerIds)) {
              workersDisplay = workerIds.map(id => {
                  const worker = todosLosTrabajadores.find(t => t.id === id);
                  return worker ? worker.nombre : `ID:${id}`; // Muestra el nombre o el ID si no se encuentra
              }).filter(Boolean).join(', ');
          } else {
              workersDisplay = `ID:${inv.trabajadores}`; // Si es un solo ID no array
          }
      } catch (e) {
          workersDisplay = inv.trabajadores; // Si no es JSON, muestra el string tal cual
          console.warn("No se pudo parsear trabajadores JSON:", inv.trabajadores, e);
      }
  }

  let vehiclesDisplay = 'N/A';
  if (inv.vehiculos) {
      try {
          const vehicleIds = JSON.parse(inv.vehiculos); // Asume que es un JSON string de IDs
          if (Array.isArray(vehicleIds)) {
              vehiclesDisplay = vehicleIds.map(id => {
                  const vehicle = todosLosVehiculos.find(v => v.id === id);
                  return vehicle ? vehicle.nombre : `ID:${id}`; // Muestra el nombre o el ID si no se encuentra
              }).filter(Boolean).join(', ');
          } else {
              vehiclesDisplay = `ID:${inv.vehiculos}`; // Si es un solo ID no array
          }
      } catch (e) {
          vehiclesDisplay = inv.vehiculos; // Si no es JSON, muestra el string tal cual
          console.warn("No se pudo parsear vehiculos JSON:", inv.vehiculos, e);
      }
  }
  // *************************************************************************************************

  card.innerHTML = `
    <div><span>ID Factura:</span> <span>${inv.id || "N/A"}</span></div>
    <div><span>Nro Factura:</span> <span>${invoiceNumber}</span></div>
    <div><span>Servicio:</span> <span>${serviceName}</span></div>
    <div><span>Cliente:</span> <span>${companyName}</span></div>
    <div><span>Buque:</span> <span>${vesselName}</span></div>
    <div><span>Terminal:</span> <span>${terminalName}</span></div>
    <div><span>Fecha Emisión:</span> <span>${serviceDate}</span></div>
    <div><span>Monto Total:</span> <span class="cost-value">${totalAmount}</span></div>
    <div><span>Trabajadores:</span> <span>${workersDisplay}</span></div>
    <div><span>Vehículos:</span> <span>${vehiclesDisplay}</span></div>
    <span class="status-badge ${
      invoiceStatus === "Pendiente"
        ? "pending"
        : invoiceStatus === "Pagada"
        ? "confirmed"
        : "unknown"
    }">${invoiceStatus}</span>
    <div class="card-actions">
        ${
          invoiceStatus === "Pendiente"
            ? `<button class="btn-base btn-comprobante" data-id="${inv.id}">
                <i class="fas fa-receipt"></i> Comprobante
               </button>`
            : ""
        }
        <button class="btn-base btn-print" data-id="${inv.id}">
          <i class="fas fa-print"></i> Imprimir
        </button>
        <button class="btn-base btn-download" data-id="${inv.id}">
          <i class="fas fa-download"></i> Descargar PDF
        </button>
        <button class="btn-base btn-edit" data-id="${inv.id}">
          <i class="fas fa-edit"></i> Editar
        </button>
        <button class="btn-base btn-delete" data-id="${inv.id}">
          <i class="fas fa-trash-alt"></i> Eliminar
        </button>
    </div>
  `;

  if (invoiceStatus === "Pendiente") {
    card.querySelector(".btn-comprobante")?.addEventListener("click", (e) => {
      e.stopPropagation();
      location.href = `comprobante.html?id=${inv.id}`;
    });
  }
  card.querySelector(".btn-print")?.addEventListener("click", (e) => {
    e.stopPropagation();
    printInvoice(inv.id);
  });
  card.querySelector(".btn-download")?.addEventListener("click", (e) => {
    e.stopPropagation();
    downloadInvoice(inv.id);
  });
  card.querySelector(".btn-edit")?.addEventListener("click", (e) => {
    e.stopPropagation();
    openEditInvoiceModal(inv.id);
  });
  card.querySelector(".btn-delete")?.addEventListener("click", (e) => {
    e.stopPropagation();
    deleteInvoice(inv.id);
  });

  return card;
}

// --- Funciones para generar y descargar PDFs ---
async function printInvoice(invoiceId) {
  try {
    const headers = getAuthHeaders();
    if (!headers["Authorization"]) return;

    const res = await fetch(`${API_BASE_URL}/facturas/${invoiceId}/pdf`, {
      headers,
    });
    if (res.status === 401 || res.status === 403) {
      alert(
        "No autorizado para imprimir facturas. Sesión expirada o permisos insuficientes."
      );
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      throw new Error(
        `Error al obtener el PDF para imprimir: ${res.status} ${res.statusText}`
      );
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    const printWindow = window.open(url, "_blank");
    printWindow.onload = () => {
      printWindow.print();
      URL.revokeObjectURL(url);
    };
  } catch (e) {
    console.error("Error al imprimir factura:", e);
    alert(`No se pudo imprimir la factura: ${e.message}`);
  }
}

async function downloadInvoice(invoiceId) {
  try {
    const headers = getAuthHeaders();
    if (!headers["Authorization"]) return;

    const res = await fetch(`${API_BASE_URL}/facturas/${invoiceId}/pdf`, {
      headers,
    });
    if (res.status === 401 || res.status === 403) {
      alert(
        "No autorizado para descargar facturas. Sesión expirada o permisos insuficientes."
      );
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      throw new Error(
        `Error al obtener el PDF para descargar: ${res.status} ${res.statusText}`
      );
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = `factura_${invoiceId}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  } catch (e) {
    console.error("Error al descargar factura:", e);
    alert(`No se pudo descargar la factura: ${e.message}`);
  }
}

// --- Lógica del Modal (Crear/Editar Factura) ---
addInvoiceBtn.onclick = () => {
  invoiceForm.reset();
  invoiceIdInput.value = ""; // Limpiar el ID oculto para "nueva factura"
  modalTitle.textContent = "Crear Nueva Factura";
  saveInvoiceBtn.textContent = "Guardar Factura";
  saveInvoiceBtn.classList.remove("btn-update-modal");
  saveInvoiceBtn.classList.add("btn-save-modal");
  saveInvoiceBtn.innerHTML = '<i class="fas fa-save"></i> Guardar Factura';

  loadFormSelects(); // Cargar opciones para los selectores del formulario
  invoiceModal.classList.add("active");
};

// Evento para el span de cerrar modal
if (closeModalSpan) {
  closeModalSpan.onclick = () => {
    invoiceModal?.classList.remove("active");
  };
  // accesibilidad: permitir cerrar con Enter o Space cuando el span tiene foco
  closeModalSpan.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      invoiceModal?.classList.remove("active");
    }
  });
}

// Evento para el botón de cancelar dentro del formulario
if (cancelFormBtn) {
  cancelFormBtn.onclick = () => {
    invoiceModal?.classList.remove("active");
  };
}

// cerrar modal con la tecla Escape
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (invoiceModal && invoiceModal.classList.contains("active")) {
      invoiceModal.classList.remove("active");
    }
  }
});

// Ajustar envío del formulario para soportar la versión simple y la versión avanzada
if (invoiceForm) {
  invoiceForm.onsubmit = async function (e) {
    e.preventDefault();

    const invoiceId = invoiceIdInput?.value;
    const isEditing = !!invoiceId;

    // Si la versión simple está presente, construir payload simple
    const isSimpleForm = !!transactionServiceIdInput && !!costInputSimple && !!invoiceNumberInputSimple && !!statusSelectSimple;

    let newInvoiceData = {};

    if (isSimpleForm) {
      newInvoiceData = {
        Transacion_servicio_id: transactionServiceIdInput.value ? parseInt(transactionServiceIdInput.value) : null,
        monto: costInputSimple.value ? parseFloat(costInputSimple.value) : null,
        Nro_factura: invoiceNumberInputSimple.value || null,
        estatus: statusSelectSimple.value || null
      };
    } else {
      // Versión avanzada: recabar solo si los elementos existen (compatibilidad hacia atrás)
      const selectedWorkers = workersSelect ? Array.from(workersSelect.selectedOptions).map(o => parseInt(o.value)) : [];
      const selectedVehicles = vehiclesSelect ? Array.from(vehiclesSelect.selectedOptions).map(o => parseInt(o.value)) : [];

      newInvoiceData = {
        id_servicio: serviceSelect ? parseInt(serviceSelect.value) : null,
        id_naviera: companySelect ? parseInt(companySelect.value) : null,
        id_buque: vesselSelect ? parseInt(vesselSelect.value) : null,
        id_puerto: portSelect ? parseInt(portSelect.value) : null,
        id_terminal: terminalSelect ? parseInt(terminalSelect.value) : null,
        numero_viaje: voyageNumberInput ? voyageNumberInput.value : null,
        monto_total: costInputSimple ? parseFloat(costInputSimple.value) : null,
        fecha_servicio: serviceDateInput ? serviceDateInput.value : null,
        fecha_salida: departureDateInput ? departureDateInput.value : null,
        trabajadores: selectedWorkers,
        vehiculos: selectedVehicles,
        Nro_factura: invoiceNumberInputSimple ? invoiceNumberInputSimple.value : null
      };
    }

    try {
      const headers = getAuthHeaders();
      if (!headers["Authorization"]) return;

      let res;
      if (isEditing) {
        res = await fetch(`${API_BASE_URL}/facturas/${invoiceId}`, {
          method: "PUT",
          headers: headers,
          body: JSON.stringify(newInvoiceData),
        });
      } else {
        res = await fetch(`${API_BASE_URL}/facturas`, {
          method: "POST",
          headers: headers,
          body: JSON.stringify(newInvoiceData),
        });
      }

      if (res.status === 401 || res.status === 403) {
        alert("No autorizado. Sesión expirada o permisos insuficientes.");
        localStorage.removeItem("access_token");
        window.location.href = "login.html";
        return;
      }
      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(`Error al ${isEditing ? "actualizar" : "crear"} factura: ${errorData.error || res.statusText}`);
      }
      alert(`Factura ${isEditing ? "actualizada" : "creada"} exitosamente.`);
      invoiceModal.classList.remove("active");
      await fetchFacturas();
    } catch (e) {
      console.error(`Error al ${isEditing ? "actualizar" : "crear"} factura:`, e);
      alert(`No se pudo ${isEditing ? "actualizar" : "crear"} la factura: ${e.message}`);
    }
  };
}

// --- openEditInvoiceModal adaptado ---
async function openEditInvoiceModal(id) {
  // Cargar selects solo si existen
  await loadFormSelects();

  const headers = getAuthHeaders();
  if (!headers["Authorization"]) return;

  try {
    const res = await fetch(`${API_BASE_URL}/facturas/${id}`, { headers });
    if (!res.ok) {
      throw new Error(`Error al obtener detalles de la factura ${id}: ${res.statusText}`);
    }
    const facturaDetails = await res.json();
    invoiceIdInput.value = facturaDetails.id || id;
    modalTitle.textContent = `Editar Factura #${facturaDetails.numero || id}`;
    saveInvoiceBtn.textContent = "Actualizar Factura";
    saveInvoiceBtn.classList.remove("btn-save-modal");
    saveInvoiceBtn.classList.add("btn-update-modal");
    saveInvoiceBtn.innerHTML = '<i class="fas fa-edit"></i> Actualizar Factura';

    // Rellenar los campos simples si existen
    if (transactionServiceIdInput) transactionServiceIdInput.value = facturaDetails.Transacion_servicio_id || facturaDetails.id_transaccion_servicio || '';
    if (costInputSimple) costInputSimple.value = facturaDetails.monto || facturaDetails.monto_total || '';
    if (invoiceNumberInputSimple) invoiceNumberInputSimple.value = facturaDetails.Nro_factura || facturaDetails.numero || '';
    if (statusSelectSimple) statusSelectSimple.value = facturaDetails.estatus || facturaDetails.estado || '';

    // Si están presentes, rellenar selects/otros campos avanzados (con comprobaciones)
    if (serviceSelect && facturaDetails.id_servicio) serviceSelect.value = facturaDetails.id_servicio;
    if (companySelect && facturaDetails.id_naviera) companySelect.value = facturaDetails.id_naviera;
    if (vesselSelect && facturaDetails.id_buque) vesselSelect.value = facturaDetails.id_buque;
    if (portSelect && facturaDetails.id_puerto) portSelect.value = facturaDetails.id_puerto;
    if (terminalSelect && facturaDetails.id_terminal) terminalSelect.value = facturaDetails.id_terminal;
    if (voyageNumberInput && facturaDetails.numero_viaje) voyageNumberInput.value = facturaDetails.numero_viaje;
    if (serviceDateInput && facturaDetails.fecha_servicio) serviceDateInput.value = formatDateForInput(facturaDetails.fecha_servicio);
    if (departureDateInput && facturaDetails.fecha_salida) departureDateInput.value = formatDateForInput(facturaDetails.fecha_salida);

    // Seleccionar trabajadores/vehículos si existen y están disponibles
    if (workersSelect && facturaDetails.trabajadores) {
      Array.from(workersSelect.options).forEach(opt => opt.selected = false);
      let ids = [];
      try { ids = typeof facturaDetails.trabajadores === 'string' ? JSON.parse(facturaDetails.trabajadores) : facturaDetails.trabajadores; } catch (e) { ids = [facturaDetails.trabajadores]; }
      if (!Array.isArray(ids)) ids = [ids];
      ids.forEach(idv => {
        const option = workersSelect.querySelector(`option[value="${idv}"]`);
        if (option) option.selected = true;
      });
    }
    if (vehiclesSelect && facturaDetails.vehiculos) {
      Array.from(vehiclesSelect.options).forEach(opt => opt.selected = false);
      let ids = [];
      try { ids = typeof facturaDetails.vehiculos === 'string' ? JSON.parse(facturaDetails.vehiculos) : facturaDetails.vehiculos; } catch (e) { ids = [facturaDetails.vehiculos]; }
      if (!Array.isArray(ids)) ids = [ids];
      ids.forEach(idv => {
        const option = vehiclesSelect.querySelector(`option[value="${idv}"]`);
        if (option) option.selected = true;
      });
    }

    invoiceModal.classList.add("active");
  } catch (e) {
    console.error("Error al cargar factura para edición:", e);
    alert("No se pudo cargar la factura para edición. Revisa la consola.");
  }
}

function formatDateForInput(dateString) {
  if (!dateString) return '';

  let date;
  if (typeof dateString === 'string') {
    if (dateString.includes('T')) {
      date = new Date(dateString.split('T')[0]);
    } else {
      date = new Date(dateString);
    }
  } else if (typeof dateString === 'number') {
    date = new Date(dateString);
  } else {
    return '';
  }

  if (isNaN(date.getTime())) {
    console.warn("Fecha inválida para formatear:", dateString);
    return '';
  }

  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}


async function deleteInvoice(id) {
  if (!confirm(`¿Estás seguro de que quieres eliminar la factura con ID ${id}? Esta acción no se puede deshacer.`)) {
    return;
  }

  const headers = getAuthHeaders();
  if (!headers["Authorization"]) return;

  try {
    const res = await fetch(`${API_BASE_URL}/facturas/${id}`, {
      method: "DELETE",
      headers: headers,
    });

    if (res.status === 401 || res.status === 403) {
      alert(
        "No autorizado para eliminar facturas. Sesión expirada o permisos insuficientes."
      );
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }
    if (!res.ok) {
      const errorData = await res.json();
      throw new Error(
        `Error al eliminar factura: ${errorData.error || res.statusText}`
      );
    }
    alert("Factura eliminada exitosamente.");
    await fetchFacturas(); // Recargar la lista de facturas
  } catch (e) {
    console.error("Error al eliminar factura:", e);
    alert(`No se pudo eliminar la factura: ${e.message}`);
  }
}

// --- Inicialización al cargar el DOM ---
window.addEventListener("DOMContentLoaded", async () => {
  const authenticated = await checkAuth();
  if (authenticated) {
    await fetchFacturas(); // Cargar las facturas al inicio
  }
});