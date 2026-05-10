// --- Configuración de la API y Elementos del DOM ---
// IMPORTANTE: Asegúrate que esta URL base sea correcta para tu backend Flask
const API_BASE_URL = window.location.origin + '/api';

// Elementos del DOM
const usersListContainer = document.getElementById('usersList');
const addUserBtn = document.getElementById('addUserBtn');
const userModal = document.getElementById('userModal');
const closeModalSpan = document.getElementById('closeModalSpan');
const userForm = document.getElementById('userForm');
const modalTitle = document.getElementById('modalTitle');
const cancelBtn = document.getElementById('cancelBtn');
const saveBtn = document.getElementById('saveBtn');
const noUsersMsg = document.getElementById('noUsersMsg');
const userIdInput = document.getElementById('userId');
const userEmailInput = document.getElementById('userEmail');
const userPasswordInput = document.getElementById('userPassword');
const passwordHelp = document.getElementById('passwordHelp');
const userRoleSelect = document.getElementById('userRole');
const userStatusSelect = document.getElementById('userStatus');

// Añadidos: nuevos elementos para búsqueda y paginación
const userSearchInput = document.getElementById('userSearch');
const usersPerPageSelect = document.getElementById('usersPerPageSelect');
const prevUserPageBtn = document.getElementById('prevUserPageBtn');
const nextUserPageBtn = document.getElementById('nextUserPageBtn');
const userPageInfo = document.getElementById('userPageInfo');

let users = [];
let roles = [];
let statuses = [];
let currentUserPage = 1;
let usersPerPage = parseInt(usersPerPageSelect?.value || 10);
let lastFocusedElement = null;
let loading = false;

// --- Funciones de Autenticación y Token ---

function getAuthHeaders() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        // No token: devolver content-type por compatibilidad, la función checkAuth se encargará de redirigir.
        return { 'Content-Type': 'application/json' };
    }
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
}

// checkAuth: comentar la lógica de verificación para que siempre permita continuar (solo comentario)
async function checkAuth() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        window.location.href = 'login.html';
        return false;
    }
    try {
        const res = await fetch(`${API_BASE_URL}/roles`, {
            method: 'GET',
            headers: getAuthHeaders()
        });
        if (res.status === 401 || res.status === 403) {
            console.error("Token no válido o expirado.");
            localStorage.removeItem('access_token');
            alert("Su sesión ha expirado o no es válida. Por favor, inicie sesión de nuevo.");
            window.location.href = 'login.html';
            return false;
        }
        if (!res.ok) {
            console.error('Error al verificar la autenticación:', res.statusText);
            return false;
        }
        return true;
    } catch (e) {
        console.error("Error de red al verificar autenticación:", e);
        localStorage.removeItem('access_token');
        alert("Error de conexión al verificar la sesión. Por favor, intente de nuevo.");
        window.location.href = 'login.html';
        return false;
    }
}

// --- Funciones para interactuar con la API de Usuarios ---

async function fetchUsers(q = '') {
    console.log("Cargando usuarios de la API...");
    try {
        const headers = getAuthHeaders();
        if (!headers['Authorization']) return;

        // mostrar spinner
        usersListContainer.innerHTML = `<div class="text-center py-4" id="usersSpinner" aria-live="polite"><div class="spinner-border text-light" role="status" aria-hidden="true"></div><div class="mt-2 text-muted">Cargando usuarios...</div></div>`;
        noUsersMsg.hidden = true;
        loading = true;

        const url = q ? `${API_BASE_URL}/usuarios?q=${encodeURIComponent(q)}` : `${API_BASE_URL}/usuarios`;
        const res = await fetch(url, { headers });

        if (res.status === 404) {
            console.warn("No se encontraron usuarios (HTTP 404).");
            users = [];
        } else if (!res.ok) {
            const errorText = await res.text();
            throw new Error(`Error al obtener usuarios: ${res.status} ${errorText}`);
        } else {
            const apiResponse = await res.json();
            // aceptar {data: [...]} o array directo
            users = apiResponse && apiResponse.data ? apiResponse.data : (Array.isArray(apiResponse) ? apiResponse : []);
        }

        currentUserPage = 1;
        renderUsers();
    } catch (e) {
        console.error("Error en fetchUsers:", e);
        users = [];
        usersListContainer.innerHTML = `<div class="text-center text-danger py-3">No se pudieron cargar los usuarios.</div>`;
        noUsersMsg.hidden = false;
        alert(`No se pudieron cargar los usuarios: ${e.message}`);
    } finally {
        loading = false;
    }
}

async function fetchRolesAndStatuses() {
    try {
        const headers = getAuthHeaders();
        if (!headers['Authorization']) return;

        // Obtener Roles
        const rolesRes = await fetch(`${API_BASE_URL}/roles`, { headers });
        if (!rolesRes.ok) throw new Error('Error al obtener roles');
        roles = await rolesRes.json();
        console.log("Roles recibidos:", roles);

        userRoleSelect.innerHTML = '<option value="">Seleccionar rol</option>';
        roles.forEach(role => {
            const option = document.createElement('option');
            option.value = role.id;
            option.textContent = role.nombre_rol;
            userRoleSelect.appendChild(option);
        });

        // Obtener Estados de Usuario
        const statusRes = await fetch(`${API_BASE_URL}/usuarios_estatus`, { headers });
        if (!statusRes.ok) throw new Error('Error al obtener estados de usuario');
        statuses = await statusRes.json();
        console.log("Estados recibidos:", statuses);

        userStatusSelect.innerHTML = '<option value="">Seleccionar estado</option>';
        statuses.forEach(status => {
            const option = document.createElement('option');
            option.value = status.id;
            option.textContent = status.estado;
            userStatusSelect.appendChild(option);
        });

    } catch (e) {
        console.error("Error al cargar roles o estados:", e);
        alert(`No se pudieron cargar los roles o estados: ${e.message}. Algunas funcionalidades pueden verse afectadas.`);
    }
}


async function createUser(userData) {
    try {
        const headers = getAuthHeaders();
        if (!headers['Authorization']) return;

        const res = await fetch(`${API_BASE_URL}/usuarios`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(userData)
        });

        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(`Error al crear usuario: ${errorData.error || res.statusText}`);
        }
        alert('Usuario creado exitosamente.');
        userModal.classList.remove('active');
        await fetchUsers(); // Recargar la lista de usuarios
    } catch (e) {
        console.error("Error en createUser:", e);
        alert(`No se pudo crear el usuario: ${e.message}`);
    }
}

async function updateUser(id, userData) {
    try {
        const headers = getAuthHeaders();
        if (!headers['Authorization']) return;

        const res = await fetch(`${API_BASE_URL}/usuarios/${id}`, {
            method: 'PUT',
            headers: headers,
            body: JSON.stringify(userData)
        });

        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(`Error al actualizar usuario: ${errorData.error || res.statusText}`);
        }
        alert('Usuario actualizado exitosamente.');
        userModal.classList.remove('active');
        await fetchUsers(); // Recargar la lista de usuarios
    } catch (e) {
        console.error("Error en updateUser:", e);
        alert(`No se pudo actualizar el usuario: ${e.message}`);
    }
}

async function deleteUser(id, email) {
    if (!confirm(`¿Estás seguro que deseas eliminar al usuario ${email}? Esta acción es irreversible.`)) return;
    try {
        const headers = getAuthHeaders();
        if (!headers['Authorization']) return;

        const res = await fetch(`${API_BASE_URL}/usuarios/${id}`, { method: 'DELETE', headers });

        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(`Error al eliminar usuario: ${errorData.error || res.statusText}`);
        }
        alert(`Usuario ${email} eliminado exitosamente.`);
        await fetchUsers(); // Recargar la lista de usuarios
    } catch (e) {
        console.error("Error en deleteUser:", e);
        alert(`No se pudo eliminar el usuario: ${e.message}`);
    }
}


// --- Renderizado de Usuarios ---
function renderUsers() {
    usersListContainer.innerHTML = '';
    if (!users || users.length === 0) {
        noUsersMsg.hidden = false;
        userPageInfo.textContent = 'Página 0 de 0';
        prevUserPageBtn.disabled = true;
        nextUserPageBtn.disabled = true;
        return;
    }
    noUsersMsg.hidden = true;

    // paginación cliente
    usersPerPage = parseInt(usersPerPageSelect?.value || usersPerPage);
    const totalPages = Math.max(1, Math.ceil(users.length / usersPerPage));
    if (currentUserPage > totalPages) currentUserPage = totalPages;
    const start = (currentUserPage - 1) * usersPerPage;
    const pageItems = users.slice(start, start + usersPerPage);

    pageItems.forEach(user => {
        const item = document.createElement('div');
        item.className = 'user-item list-group-item d-flex align-items-center justify-content-between';
        item.tabIndex = 0;
        item.setAttribute('role', 'button');
        item.setAttribute('aria-label', `Usuario ${user.correo}, rol ${user.rol_id}, estado ${user.estatus_id}`);

        const left = document.createElement('div');
        left.className = 'd-flex align-items-center';
        const photo = document.createElement('img');
        photo.className = 'user-photo rounded-circle me-3';
        photo.src = user.foto_url || 'https://cdn-icons-png.flaticon.com/512/149/149071.png';
        photo.alt = `Foto de ${user.correo || 'usuario'}`;
        left.appendChild(photo);

        const info = document.createElement('div');
        info.className = 'user-info';
        const email = document.createElement('div');
        email.className = 'user-email';
        email.textContent = user.correo || 'Sin correo';
        const roleName = roles.find(r => r.id === user.rol_id)?.nombre_rol || 'N/A';
        const statusName = statuses.find(s => s.id === user.estatus_id)?.estado || 'N/A';
        const meta = document.createElement('div');
        meta.className = 'user-role-status text-muted';
        meta.textContent = `${roleName} · ${statusName}`;
        info.appendChild(email);
        info.appendChild(meta);
        left.appendChild(info);

        const actions = document.createElement('div');
        actions.className = 'user-actions';

        const editBtn = document.createElement('button');
        editBtn.className = 'btn btn-sm btn-outline-light me-2';
        editBtn.innerHTML = '<i class="fas fa-edit" aria-hidden="true"></i><span class="visually-hidden"> Editar</span>';
        editBtn.addEventListener('click', (e) => { e.stopPropagation(); openUserEdit(user); });

        const delBtn = document.createElement('button');
        delBtn.className = 'btn btn-sm btn-outline-danger';
        delBtn.innerHTML = '<i class="fas fa-trash-alt" aria-hidden="true"></i><span class="visually-hidden"> Eliminar</span>';
        delBtn.addEventListener('click', (e) => { e.stopPropagation(); deleteUser(user.id, user.correo); });

        actions.appendChild(editBtn);
        actions.appendChild(delBtn);

        item.appendChild(left);
        item.appendChild(actions);

        // accesibilidad: abrir edición con Enter/Space
        item.addEventListener('keydown', (ev) => {
            if (ev.key === 'Enter' || ev.key === ' ') {
                ev.preventDefault();
                openUserEdit(user);
            }
        });

        item.addEventListener('click', () => openUserEdit(user));

        usersListContainer.appendChild(item);
    });

    // actualizar controles de paginación
    userPageInfo.textContent = `Página ${currentUserPage} de ${totalPages}`;
    prevUserPageBtn.disabled = currentUserPage <= 1;
    nextUserPageBtn.disabled = currentUserPage >= totalPages;
}

// función que abre modal para edición y gestiona foco/restauración
function openUserEdit(user) {
    lastFocusedElement = document.activeElement;
    showUserModal(user);
    // focus en primer control del modal
    setTimeout(() => {
        userEmailInput.focus();
    }, 100);
}

// búsqueda con debounce: consulta server-side
(function attachSearch() {
    if (!userSearchInput) return;
    let debounceTimer;
    const DEBOUNCE_MS = 350;
    userSearchInput.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const q = userSearchInput.value.trim();
            currentUserPage = 1;
            fetchUsers(q);
        }, DEBOUNCE_MS);
    });
})();

// paginación listeners
if (usersPerPageSelect) {
    usersPerPageSelect.addEventListener('change', () => {
        usersPerPage = parseInt(usersPerPageSelect.value);
        currentUserPage = 1;
        renderUsers();
    });
}
if (prevUserPageBtn) {
    prevUserPageBtn.addEventListener('click', () => {
        if (currentUserPage > 1) { currentUserPage--; renderUsers(); }
    });
}
if (nextUserPageBtn) {
    nextUserPageBtn.addEventListener('click', () => {
        const totalPages = Math.max(1, Math.ceil(users.length / usersPerPage));
        if (currentUserPage < totalPages) { currentUserPage++; renderUsers(); }
    });
}

// mejorar modal: cerrar con Escape y restaurar foco al elemento previo
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && userModal.classList.contains('active')) {
        hideUserModal();
        if (lastFocusedElement) lastFocusedElement.focus();
    }
});

// cuando se cierra el modal por el botón 'cancel' o 'close', restaurar foco
const originalHideUserModal = hideUserModal;
hideUserModal = function() {
    originalHideUserModal();
    if (lastFocusedElement) {
        lastFocusedElement.focus();
        lastFocusedElement = null;
    }
};

// cuando se abre para crear usuario, guardar foco
addUserBtn.addEventListener('click', () => {
    lastFocusedElement = document.activeElement;
    showUserModal(null);
    setTimeout(()=> userEmailInput.focus(), 80);
});

// --- Modal y Formulario ---
function showUserModal(user = null) {
    userForm.reset();
    userModal.classList.add('active'); // Muestra el modal

    if (user) {
        modalTitle.textContent = 'Editar Usuario';
        userIdInput.value = user.id; // Asume que el ID del usuario está en 'user.id'
        userEmailInput.value = user.correo;
        userPasswordInput.value = ''; // La contraseña nunca se precarga por seguridad
        userPasswordInput.required = false; // No requerida para edición si no se cambia
        passwordHelp.hidden = false; // Mostrar ayuda para la contraseña

        // Establecer el rol y el estatus seleccionados
        userRoleSelect.value = user.rol_id || '';
        userStatusSelect.value = user.estatus_id || '';

        // Cambiar el texto y clase del botón "Guardar"
        saveBtn.textContent = 'Actualizar';
        saveBtn.classList.remove('btn-save-modal');
        saveBtn.classList.add('btn-update-modal');
    } else {
        modalTitle.textContent = 'Crear Nuevo Usuario';
        userIdInput.value = ''; // Limpiar el ID para un nuevo usuario
        userPasswordInput.required = true; // La contraseña es obligatoria para nuevos usuarios
        passwordHelp.hidden = true; // Ocultar ayuda para la contraseña
        userRoleSelect.value = ''; // Reiniciar selección de rol
        userStatusSelect.value = ''; // Reiniciar selección de estatus

        // Cambiar el texto y clase del botón "Guardar"
        saveBtn.textContent = 'Guardar';
        saveBtn.classList.remove('btn-update-modal');
        saveBtn.classList.add('btn-save-modal');
    }
}

function hideUserModal() {
    userModal.classList.remove('active');
    userForm.reset(); // Limpiar formulario al cerrar
    userIdInput.value = ''; // Asegurarse de que el ID oculto esté vacío
    // Restablecer el botón de guardar por si se cierra el modal en modo edición
    saveBtn.textContent = 'Guardar';
    saveBtn.classList.remove('btn-update-modal');
    saveBtn.classList.add('btn-save-modal');
}


// --- Event Listeners ---
addUserBtn.addEventListener('click', () => showUserModal());
closeModalSpan.addEventListener('click', hideUserModal);
cancelBtn.addEventListener('click', hideUserModal);

userForm.addEventListener('submit', async function (e) {
    e.preventDefault();

    const id = userIdInput.value;
    const userData = {
        correo: userEmailInput.value,
        rol_id: parseInt(userRoleSelect.value),
        estatus_id: parseInt(userStatusSelect.value)
    };

    // Validar campos requeridos para nuevo usuario o si se cambia la contraseña
    if (!userData.correo || isNaN(userData.rol_id) || isNaN(userData.estatus_id)) {
        alert("Por favor, complete todos los campos requeridos: Correo electrónico, Rol y Estado.");
        return;
    }

    // Usar 'contrasena' en lugar de 'password'
    if (userPasswordInput.value) { // Solo si se ha ingresado una contraseña
        userData.contrasena = userPasswordInput.value; // ¡CAMBIO CLAVE AQUÍ!
    } else if (!id) { // Si es un nuevo usuario y no hay contraseña, es un error
        alert('La contraseña es obligatoria para un nuevo usuario.');
        return;
    }

    if (id) {
        await updateUser(id, userData);
    } else {
        await createUser(userData);
    }
});

// --- Inicialización ---
window.addEventListener('DOMContentLoaded', async () => {
    const authenticated = await checkAuth();
    if (authenticated) {
        await fetchRolesAndStatuses();
        await fetchUsers(); // carga inicial sin filtro
    }

    // navegación
    document.getElementById('volverBtn')?.addEventListener('click', () => { window.location.href = 'menu.html'; });
    document.getElementById('logoutBtn')?.addEventListener('click', () => {
        localStorage.removeItem('access_token');
        alert('Sesión cerrada.');
        window.location.href = 'login.html';
    });
});