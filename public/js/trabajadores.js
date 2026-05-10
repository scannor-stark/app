// ******************************************************
// LÓGICA DE AUTENTICACIÓN Y SOLICITUDES A LA API
// ******************************************************

/**
 * Realiza una solicitud Fetch autenticada al backend.
 * Verifica la existencia y validez del token de acceso en localStorage.
 * @param {string} url - La URL del endpoint de la API.
 * @param {string} method - El método HTTP (GET, POST, etc.).
 * @param {object} [body=null] - El cuerpo de la solicitud para métodos POST/PUT.
 * @returns {Promise<Response|null>} La promesa de la respuesta de Fetch o null si la autenticación falla.
 */
async function realizarSolicitudAutenticada(url, method = "GET", body = null) {
  const accessToken = localStorage.getItem("access_token");

  if (!accessToken) {
    alert(
      "Su sesión ha expirado o no ha iniciado sesión. Por favor, inicie sesión de nuevo."
    );
    window.location.href = "login.html"; // Redirige al login
    return null;
  }

  const headers = {
    "Content-Type": "application/json",
    Authorization: `Bearer ${accessToken}`,
  };

  const config = {
    method: method,
    headers: headers,
  };

  if (body) {
    config.body = JSON.stringify(body);
  }

  try {
    const response = await fetch(url, config);

    // Si el token es inválido o ha expirado (401), redirigir al login
    if (response.status === 401) {
      localStorage.removeItem("access_token");
      alert(
        "Su sesión ha expirado o no es válida. Por favor, inicie sesión de nuevo."
      );
      window.location.href = "login.html";
      return null;
    }

    return response; // Devuelve la respuesta para que la función llamadora la maneje
  } catch (error) {
    console.error("Error de red o del servidor:", error);
    alert("Error de conexión. Intente más tarde.");
    return null;
  }
}


// ******************************************************
// LÓGICA ESPECÍFICA DE TRABAJADORES
// ******************************************************

const workersListContainer = document.getElementById('workersList');
const noWorkersMsg = document.getElementById('noWorkersMsg');

// Referencias a los elementos del MODAL
const workerModal = document.getElementById('workerModal');
const closeModalSpan = document.getElementById('closeModalSpan');
const workerForm = document.getElementById('workerForm');
const modalTitle = document.getElementById('modalTitle');
const workerIdInput = document.getElementById('workerId');
const saveWorkerBtn = document.getElementById('saveWorkerBtn'); // Botón de Guardar/Actualizar dentro del modal
const cancelFormBtn = document.getElementById('cancelFormBtn'); // Botón de Cancelar dentro del modal

// Mapeo de IDs de Cargo/Estatus a nombres (idealmente esto vendría de APIs)
const cargoMap = {
  1: "Supervisor",
  2: "Operador",
  3: "Inspector"
  // Agrega más según tu base de datos
};
const estatusMap = {
  1: "Activo",
  2: "Inactivo",
  3: "Vacaciones"
  // Agrega más según tu base de datos
};


/**
 * Carga la lista de trabajadores desde la API y la renderiza.
 * Si se pasa 'q' realiza una búsqueda server-side (/api/trabajadores?q=...).
 */
async function loadWorkers(q = '') {
  if (!workersListContainer) return;
  workersListContainer.innerHTML = `<div class="text-center py-3 text-muted">Cargando trabajadores...</div>`;
  noWorkersMsg.hidden = true;

  // Construir URL con parámetro de búsqueda si existe
  const endpoint = q ? `/api/trabajadores?q=${encodeURIComponent(q)}` : '/api/trabajadores';

  const response = await realizarSolicitudAutenticada(endpoint, "GET");
  if (!response) {
    workersListContainer.innerHTML = `<div class="text-center py-3 text-danger">No se pudo cargar la lista de trabajadores.</div>`;
    return;
  }

  try {
    const apiResponse = await response.json();
    // Soportar { data: [...] } o directamente [...]
    const trabajadores = (apiResponse && apiResponse.data) ? apiResponse.data : (Array.isArray(apiResponse) ? apiResponse : []);
    renderWorkers(trabajadores);
  } catch (err) {
    console.error("Error parseando respuesta de trabajadores:", err);
    workersListContainer.innerHTML = `<div class="text-center py-3 text-danger">Respuesta inválida del servidor.</div>`;
  }
}

// Elimina el filtro cliente antiguo y usa búsqueda server-side con debounce
(function attachSearch() {
  const searchInput = document.getElementById('workerSearch');
  if (!searchInput) return;
  let debounceTimer;
  const DEBOUNCE_MS = 350;
  searchInput.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      const q = searchInput.value.trim();
      loadWorkers(q);
    }, DEBOUNCE_MS);
  });
})();

/**
 * Renderiza la lista de trabajadores en el DOM.
 * @param {Array} trabajadores - Array de objetos trabajador.
 */
function renderWorkers(trabajadores) {
  if (!workersListContainer) return;
  workersListContainer.innerHTML = '';

  if (!Array.isArray(trabajadores) || trabajadores.length === 0) {
    noWorkersMsg.hidden = false;
    return;
  } else {
    noWorkersMsg.hidden = true;
  }

  trabajadores.forEach(worker => {
    const item = document.createElement('div');
    item.className = 'list-group-item d-flex align-items-center justify-content-between flex-wrap py-3';
    item.setAttribute('role', 'listitem');
    item.dataset.workerId = worker.id;

    // LEFT: foto + nombres
    const left = document.createElement('div');
    left.className = 'd-flex align-items-center';

    const photo = document.createElement('img');
    photo.className = 'worker-photo rounded-circle';
    photo.style.width = '64px';
    photo.style.height = '64px';
    photo.style.objectFit = 'cover';
    photo.style.border = '3px solid rgba(52,152,219,0.9)';
    photo.style.boxShadow = '0 0 8px rgba(52,152,219,0.25)';
    photo.alt = `Foto de ${worker.primer_nombre || ''}`;
    photo.src = worker.foto_url || 'https://cdn-icons-png.flaticon.com/512/149/149071.png';
    left.appendChild(photo);

    const text = document.createElement('div');
    text.className = 'ms-3';
    const fullName = `${worker.primer_nombre || ''} ${worker.segundo_nombre ? worker.segundo_nombre + ' ' : ''}${worker.primer_apellido || ''} ${worker.segundo_apellido ? worker.segundo_apellido : ''}`.trim();
    const nameEl = document.createElement('div');
    nameEl.className = 'worker-name fw-bold mb-1';
    nameEl.style.fontSize = '1.05rem';
    nameEl.textContent = fullName || 'N/A';

    const metaEl = document.createElement('div');
    metaEl.className = 'text-muted small';
    const roleLabel = cargoMap[worker.cargo_id] ? cargoMap[worker.cargo_id] : (`Cargo ID: ${worker.cargo_id || 'N/A'}`);
    const phone = worker.Telefono || worker.telefono || '—';
    metaEl.innerHTML = `${roleLabel} · Tel: ${phone}`;

    text.appendChild(nameEl);
    text.appendChild(metaEl);
    left.appendChild(text);

    // MIDDLE: datos adicionales (oculto en small)
    const middle = document.createElement('div');
    middle.className = 'd-none d-md-block ms-3 text-muted';
    middle.style.minWidth = '180px';
    const idLine = document.createElement('div');
    idLine.innerHTML = `<small class="text-muted">Cédula: <strong>${worker.identificacion || 'N/A'}</strong></small>`;
    const ingresoLine = document.createElement('div');
    ingresoLine.innerHTML = `<small class="text-muted">Ingreso: <strong>${worker.fecha_ingreso ? formatDateForInput(worker.fecha_ingreso) : '--'}</strong></small>`;
    middle.appendChild(idLine);
    middle.appendChild(ingresoLine);

    // RIGHT: badges + acciones
    const right = document.createElement('div');
    right.className = 'd-flex align-items-center gap-2';

    // status badge
    const statusBadge = document.createElement('span');
    const estatusText = estatusMap[worker.estatus_id] || (worker.estatus ? worker.estatus : 'N/A');
    statusBadge.className = 'badge';
    statusBadge.style.padding = '0.45rem 0.6rem';
    statusBadge.style.fontWeight = '700';
    statusBadge.style.borderRadius = '0.5rem';
    if (String(worker.estatus_id) === '1' || (worker.estatus && worker.estatus.toLowerCase().includes('activo'))) {
      statusBadge.style.background = 'var(--status-active-bg)';
      statusBadge.style.color = 'var(--status-active-text)';
    } else {
      statusBadge.style.background = 'var(--status-inactive-bg)';
      statusBadge.style.color = 'var(--status-inactive-text)';
    }
    statusBadge.textContent = estatusText;
    right.appendChild(statusBadge);

    // botones
    const actions = document.createElement('div');
    actions.className = 'btn-group btn-group-sm ms-2';
    const editBtn = document.createElement('button');
    editBtn.className = 'btn btn-outline-light';
    editBtn.innerHTML = '<i class="fas fa-edit"></i>';
    editBtn.title = 'Editar';
    editBtn.addEventListener('click', (e) => { e.stopPropagation(); editWorker(worker.id); });

    const delBtn = document.createElement('button');
    delBtn.className = 'btn btn-outline-danger';
    delBtn.innerHTML = '<i class="fas fa-trash-alt"></i>';
    delBtn.title = 'Eliminar';
    delBtn.addEventListener('click', (e) => { e.stopPropagation(); deleteWorker(worker.id, fullName); });

    actions.appendChild(editBtn);
    actions.appendChild(delBtn);
    right.appendChild(actions);

    item.appendChild(left);
    item.appendChild(middle);
    item.appendChild(right);

    // click en toda la fila abre modal edición
    item.addEventListener('click', () => editWorker(worker.id));

    workersListContainer.appendChild(item);
  });
}

// Asegurar que edit/delete usan rutas relativas y tratan la respuesta {data:...}
async function editWorker(workerId) {
  if (!workerId) return;
  const response = await realizarSolicitudAutenticada(`/api/trabajadores/${workerId}`, "GET");
  if (response && response.ok) {
    const apiResponse = await response.json();
    const worker = apiResponse.data || apiResponse || {};
    showWorkerModal(worker);
  } else {
    alert("No se pudo cargar los datos del trabajador para editar.");
  }
}

async function deleteWorker(workerId, workerName) {
  if (!workerId) return;
  if (!confirm(`¿Está seguro de que desea eliminar al trabajador ${workerName} (ID: ${workerId})?`)) return;
  const response = await realizarSolicitudAutenticada(`/api/trabajadores/${workerId}`, "DELETE");
  if (response && response.ok) {
    alert(`Trabajador ${workerName} eliminado exitosamente.`);
    await loadWorkers();
  } else {
    const result = response ? await response.json().catch(()=>({msg:'Error'})) : {msg:'Error de conexión'};
    alert(`Error al eliminar trabajador: ${result.msg || result.error || 'Error desconocido.'}`);
  }
}

/**
 * Muestra el modal para agregar o editar un trabajador.
 * @param {object} [workerData=null] - Datos del trabajador si es para edición.
 */
function showWorkerModal(workerData = null) {
  workerForm.reset(); // Limpiar el formulario
  workerModal.classList.add('active'); // Mostrar el modal

  if (workerData) {
    modalTitle.textContent = "Editar Trabajador";
    saveWorkerBtn.textContent = "Actualizar Trabajador";
    saveWorkerBtn.classList.remove('btn-save-modal');
    saveWorkerBtn.classList.add('btn-update-modal'); // Cambia a clase de actualización
    
    workerIdInput.value = workerData.id;
    document.getElementById('identificacion').value = workerData.identificacion || '';
    document.getElementById('primer_nombre').value = workerData.primer_nombre || '';
    document.getElementById('segundo_nombre').value = workerData.segundo_nombre || '';
    document.getElementById('primer_apellido').value = workerData.primer_apellido || '';
    document.getElementById('segundo_apellido').value = workerData.segundo_apellido || '';
    document.getElementById('fecha_nacimiento').value = workerData.fecha_nacimiento ? formatDateForInput(workerData.fecha_nacimiento) : '';
    document.getElementById('direccion_residencia').value = workerData.direccion_residencia || '';
    document.getElementById('telefono').value = workerData.Telefono || ''; // 'Telefono' con 'T' mayúscula
    document.getElementById('cargo_id').value = workerData.cargo_id || '';
    document.getElementById('estatus_id').value = workerData.estatus_id || '';
    document.getElementById('fecha_ingreso').value = workerData.fecha_ingreso ? formatDateForInput(workerData.fecha_ingreso) : '';
  } else {
    modalTitle.textContent = "Agregar Nuevo Trabajador";
    saveWorkerBtn.textContent = "Guardar Trabajador";
    saveWorkerBtn.classList.remove('btn-update-modal');
    saveWorkerBtn.classList.add('btn-save-modal'); // Restablece a clase de guardar
    workerIdInput.value = ''; // Asegurarse de que no hay ID para un nuevo trabajador
  }
}

/**
 * Oculta el modal.
 */
function hideWorkerModal() {
  workerModal.classList.remove('active');
  workerForm.reset(); // Limpiar el formulario al cerrar
  workerIdInput.value = ''; // Resetear el ID
  // Restablecer el texto y clase del botón de guardar por si se cierra sin guardar en modo edición
  saveWorkerBtn.textContent = "Guardar Trabajador";
  saveWorkerBtn.classList.remove('btn-update-modal');
  saveWorkerBtn.classList.add('btn-save-modal');
}

/**
 * Edita un trabajador existente. Obtiene los datos y abre el modal.
 * @param {number} workerId - El ID del trabajador a editar.
 */
async function editWorker(workerId) {
  if (!workerId) return;
  const response = await realizarSolicitudAutenticada(`/api/trabajadores/${workerId}`, "GET");
  if (response && response.ok) {
    const apiResponse = await response.json();
    const worker = apiResponse.data || apiResponse || {};
    showWorkerModal(worker);
  } else {
    alert("No se pudo cargar los datos del trabajador para editar.");
  }
}

/**
 * Elimina un trabajador.
 * @param {number} workerId - El ID del trabajador a eliminar.
 * @param {string} workerName - Nombre del trabajador para la confirmación.
 */
async function deleteWorker(workerId, workerName) {
  if (!workerId) return;
  if (!confirm(`¿Está seguro de que desea eliminar al trabajador ${workerName} (ID: ${workerId})?`)) return;
  const response = await realizarSolicitudAutenticada(`/api/trabajadores/${workerId}`, "DELETE");
  if (response && response.ok) {
    alert(`Trabajador ${workerName} eliminado exitosamente.`);
    await loadWorkers();
  } else {
    const result = response ? await response.json().catch(()=>({msg:'Error'})) : {msg:'Error de conexión'};
    alert(`Error al eliminar trabajador: ${result.msg || result.error || 'Error desconocido.'}`);
  }
}

/**
 * Maneja el envío del formulario para agregar/editar un trabajador.
 */
async function handleSaveWorker(event) {
  event.preventDefault();
  const id = workerIdInput?.value;
  const method = id ? "PUT" : "POST";
  const url = id ? `/api/trabajadores/${id}` : `/api/trabajadores`;

  const workerData = {
    identificacion: document.getElementById('identificacion').value,
    primer_nombre: document.getElementById('primer_nombre').value,
    segundo_nombre: document.getElementById('segundo_nombre').value || null,
    primer_apellido: document.getElementById('primer_apellido').value,
    segundo_apellido: document.getElementById('segundo_apellido').value || null,
    fecha_nacimiento: document.getElementById('fecha_nacimiento').value || null,
    direccion_residencia: document.getElementById('direccion_residencia').value || null,
    Telefono: document.getElementById('telefono').value || null,
    cargo_id: parseInt(document.getElementById('cargo_id').value) || null,
    estatus_id: parseInt(document.getElementById('estatus_id').value) || null,
    fecha_ingreso: document.getElementById('fecha_ingreso').value || null,
  };

  if (!workerData.identificacion || !workerData.primer_nombre || !workerData.primer_apellido || !workerData.cargo_id || !workerData.estatus_id) {
    alert("Complete los campos requeridos: Identificación, Primer Nombre, Primer Apellido, Cargo y Estatus.");
    return;
  }

  const response = await realizarSolicitudAutenticada(url, method, workerData);
  if (response && response.ok) {
    alert("Trabajador guardado exitosamente.");
    hideWorkerModal();
    await loadWorkers();
  } else {
    const result = response ? await response.json().catch(()=>({msg:'Error'})) : {msg:'Error de conexión'};
    alert(`Error al guardar trabajador: ${result.msg || result.error || 'Error desconocido.'}`);
  }
}

// Inicialización: ahora loadWorkers() acepta búsqueda (vacía = todo)
window.addEventListener('DOMContentLoaded', () => {
  // cargar lista (sin filtro inicial)
  loadWorkers();

  // ...existing code...
});