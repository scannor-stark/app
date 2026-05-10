// Este script se encarga de la lógica específica de servicios.html
// para la gestión (CRUD) de servicios.

document.addEventListener("DOMContentLoaded", function() {

    const API_BASE_URL = '/api'; // Base URL para todas las llamadas a la API

    // ******************************************************
    // LÓGICA DE AUTENTICACIÓN Y SOLICITUDES A LA API
    // ******************************************************

    /**
     * Realiza una solicitud Fetch autenticada al backend.
     * @param {string} url - La URL del endpoint de la API.
     * @param {string} method - El método HTTP (GET, POST, PUT, DELETE).
     * @param {object} [body=null] - El cuerpo de la solicitud para métodos POST/PUT.
     * @returns {Promise<Response|null>} La promesa de la respuesta de Fetch o null si la autenticación falla.
     */
    async function realizarSolicitudAutenticada(url, method = "GET", body = null) {
        const accessToken = localStorage.getItem("access_token");

        if (!accessToken) {
            alert("Su sesión ha expirado o no ha iniciado sesión. Por favor, inicie sesión de nuevo.");
            window.location.href = "login.html";
            return null;
        }

        const headers = {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${accessToken}`,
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

            if (response.status === 401) {
                localStorage.removeItem("access_token");
                alert("Su sesión ha expirado o no es válida. Por favor, inicie sesión de nuevo.");
                window.location.href = "login.html";
                return null;
            }

            return response;
        } catch (error) {
            console.error("Error de red o del servidor:", error);
            alert("Error de conexión. Intente más tarde.");
            return null;
        }
    }


    // ******************************************************
    // ELEMENTOS DEL DOM PARA LA GESTIÓN DE SERVICIOS
    // ******************************************************
    const addServiceBtn = document.getElementById('addServiceBtn');
    const serviceFormModal = document.getElementById('serviceFormModal');
    const closeServiceModalBtn = document.getElementById('closeServiceModalBtn');
    const cancelServiceBtn = document.getElementById('cancelServiceBtn');
    const serviceForm = document.getElementById('serviceForm');
    const servicesTableBody = document.getElementById('servicesTableBody');
    const serviceModalTitle = document.getElementById('serviceModalTitle');
    const saveServiceBtn = document.getElementById('saveServiceBtn');
    
    // Elementos de paginación
    const itemsPerPageSelect = document.getElementById('itemsPerPageSelect');
    const prevServicePageBtn = document.getElementById('prevServicePageBtn');
    const nextServicePageBtn = document.getElementById('nextServicePageBtn');
    const servicePageInfoSpan = document.getElementById('servicePageInfo');

    let editingServiceId = null; // Para saber si estamos creando o editando
    let allServices = []; // Almacena todos los servicios obtenidos del backend
    let currentServicePage = 1; // Página actual
    let itemsPerServicePage = parseInt(itemsPerPageSelect.value); // Elementos por página, inicializado con el valor del select


    // ******************************************************
    // LÓGICA PARA LA GESTIÓN DE SERVICIOS (CRUD)
    // ******************************************************

    /**
     * Carga todos los servicios desde la API y los almacena.
     * Luego, renderiza la primera página.
     * Usa el GET a /servicios.
     */
    async function fetchAndStoreAllServices() {
        // CAMBIO: Mantener '/servicios' (plural) para GET all
        const response = await realizarSolicitudAutenticada(`${API_BASE_URL}/servicios`);

        if (response && response.ok) {
            const data = await response.json();
            // Asume que la API devuelve los servicios en un array bajo la clave 'data'
            allServices = data.data || []; 
            currentServicePage = 1; // Reiniciar a la primera página al recargar todos los datos
            renderCurrentPageServices(); // Renderizar la primera página
        } else {
            console.error("No se pudieron cargar los servicios para la tabla.");
            servicesTableBody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--color-logout-button);">
                                            Error al cargar los servicios.</td></tr>`;
        }
    }

    /**
     * Renderiza la página actual de servicios en la tabla de gestión.
     */
    function renderCurrentPageServices() {
        const startIndex = (currentServicePage - 1) * itemsPerServicePage;
        const endIndex = startIndex + itemsPerServicePage;
        const servicesToRender = allServices.slice(startIndex, endIndex);

        renderServicesTable(servicesToRender);
        updatePaginationControls();
    }

    /**
     * Renderiza los servicios en la tabla de gestión.
     * @param {Array<Object>} services - Array de objetos de servicio a renderizar.
     */
    function renderServicesTable(services) {
        servicesTableBody.innerHTML = ""; // Limpiar tabla

        if (!services || services.length === 0) {
            servicesTableBody.innerHTML = `<tr><td colspan="6" class="no-services">No hay servicios registrados.</td></tr>`;
            return;
        }

        services.forEach(service => {
            const row = servicesTableBody.insertRow();
            row.dataset.id = service.id; // Almacena el ID del servicio en el elemento de la fila

            // Determinar la clase CSS según el estado 'activo'
            const statusClass = service.activo ? 'status-active' : 'status-inactive';
            const statusText = service.activo ? 'Activo' : 'Inactivo';

            row.innerHTML = `
                <td>${service.id}</td>
                <td>${service.nombre}</td>
                <td>${service.descripcion || 'N/A'}</td>
                <td>$${parseFloat(service.costo_estimado).toFixed(2)}</td>
                <td class="${statusClass}">${statusText}</td> 
                <td class="actions">
                    <button class="edit-btn"><i class="fas fa-edit"></i> Editar</button>
                    <button class="delete-btn"><i class="fas fa-trash-alt"></i> Eliminar</button>
                </td>
            `;
        });
    }

    /**
     * Actualiza el estado de los controles de paginación.
     */
    function updatePaginationControls() {
        const totalPages = Math.ceil(allServices.length / itemsPerServicePage);
        servicePageInfoSpan.textContent = `Página ${currentServicePage} de ${totalPages || 1}`;
        prevServicePageBtn.disabled = currentServicePage === 1;
        nextServicePageBtn.disabled = currentServicePage === totalPages || totalPages === 0;
    }

    /**
     * Muestra el modal de formulario de servicio.
     * @param {boolean} isEditMode - True si es para editar, false para crear.
     * @param {Object} [serviceData={}] - Datos del servicio si es en modo edición.
     */
    function openServiceModal(isEditMode = false, serviceData = {}) {
        serviceForm.reset(); // Limpiar el formulario
        document.getElementById('serviceId').value = ''; // Limpiar ID oculto

        serviceModalTitle.textContent = isEditMode ? 'Editar Servicio' : 'Agregar Nuevo Servicio';
        saveServiceBtn.textContent = isEditMode ? ' Actualizar Servicio' : ' Guardar Servicio';
        saveServiceBtn.classList.toggle('btn-update-modal', isEditMode);
        saveServiceBtn.classList.toggle('btn-save-modal', !isEditMode);
        // Añadir el icono al botón
        saveServiceBtn.innerHTML = (isEditMode ? '<i class="fas fa-sync-alt"></i>' : '<i class="fas fa-save"></i>') + saveServiceBtn.textContent;


        if (isEditMode && serviceData) {
            editingServiceId = serviceData.id;
            document.getElementById('serviceId').value = serviceData.id;
            document.getElementById('serviceName').value = serviceData.nombre; 
            document.getElementById('serviceDescription').value = serviceData.descripcion || '';
            document.getElementById('servicePrice').value = parseFloat(serviceData.costo_estimado).toFixed(2);
            // Convertir booleano a string 'true' o 'false' para el select
            document.getElementById('serviceStatus').value = String(serviceData.activo); 
        } else {
            editingServiceId = null;
        }
        serviceFormModal.classList.add('active'); // Mostrar modal
    }

    /**
     * Oculta el modal de formulario de servicio.
     */
    function closeServiceModal() {
        serviceFormModal.classList.remove('active');
        // Asegurarse de que el icono del botón de guardar se restablezca a "Guardar"
        saveServiceBtn.innerHTML = '<i class="fas fa-save"></i> Guardar Servicio';
        saveServiceBtn.classList.remove('btn-update-modal');
        saveServiceBtn.classList.add('btn-save-modal');
    }

    // Event Listeners para el botón "Nuevo Servicio" y el modal
    addServiceBtn.addEventListener('click', () => openServiceModal(false));
    closeServiceModalBtn.addEventListener('click', closeServiceModal);
    cancelServiceBtn.addEventListener('click', closeServiceModal);

    // Cerrar modal al hacer clic fuera de él
    window.addEventListener('click', (event) => {
        if (event.target === serviceFormModal) {
            closeServiceModal();
        }
    });

    // Event Listener para el envío del formulario de servicio (Crear/Editar)
    serviceForm.addEventListener('submit', async function(event) {
        event.preventDefault();

        const serviceName = document.getElementById('serviceName').value;
        const serviceDescription = document.getElementById('serviceDescription').value;
        const servicePrice = parseFloat(document.getElementById('servicePrice').value);
        // Convertir 'true'/'false' del select a booleano
        const serviceStatus = document.getElementById('serviceStatus').value === 'true'; 

        const serviceData = {
            nombre: serviceName, 
            descripcion: serviceDescription,
            costo_estimado: servicePrice,
            activo: serviceStatus
        };

        let response;
        let result;

        if (editingServiceId) { // Si estamos editando
            response = await realizarSolicitudAutenticada(
                `${API_BASE_URL}/servicios/${editingServiceId}`, // ¡Cambio importante: plural 'servicios'!
                "PUT", 
                serviceData
            );
        } else { // Si estamos creando un nuevo servicio
            response = await realizarSolicitudAutenticada(
                `${API_BASE_URL}/servicios`, // Mantener plural para POST
                "POST", 
                serviceData
            );
        }

        if (response) {
            result = await response.json();
            if (response.ok) {
                alert(`Servicio ${editingServiceId ? 'actualizado' : 'creado'} exitosamente.`);
                closeServiceModal();
                fetchAndStoreAllServices(); // Recargar todos los datos y renderizar la primera página
            } else {
                alert(`Error al ${editingServiceId ? 'actualizar' : 'crear'} el servicio: ${result.message || 'Error desconocido'}`);
                console.error("Detalles del error de la API:", result);
            }
        }
    });

    // Delegación de eventos para los botones de editar y eliminar en la tabla
    servicesTableBody.addEventListener('click', async function(event) {
        // Botón Editar
        if (event.target.closest('.edit-btn')) {
            const row = event.target.closest('tr');
            const serviceId = row.dataset.id; // Obtener ID del servicio de la fila

            // CAMBIO: Mantener '/servicios' (plural) para GET by ID
            const response = await realizarSolicitudAutenticada(`${API_BASE_URL}/servicios/${serviceId}`);
            if (response && response.ok) {
                const serviceData = await response.json();
                openServiceModal(true, serviceData); // Abrir modal en modo edición con los datos
            } else {
                alert('Error al cargar los datos del servicio para editar.');
                console.error('Error al obtener servicio para editar:', response);
            }
        } 
        // Botón Eliminar (Requiere un endpoint DELETE en tu backend, por ejemplo: DELETE /servicios/<id>)
        else if (event.target.closest('.delete-btn')) {
            const row = event.target.closest('tr');
            const serviceIdToDelete = row.dataset.id;
            if (confirm(`¿Estás seguro de que quieres eliminar el servicio ID ${serviceIdToDelete}?`)) {
                // CAMBIO: Mantener '/servicios' (plural) para DELETE
                const response = await realizarSolicitudAutenticada(
                    `${API_BASE_URL}/servicios/${serviceIdToDelete}`,
                    "DELETE"
                );

                if (response && response.ok) {
                    alert(`Servicio ID ${serviceIdToDelete} eliminado correctamente.`);
                    fetchAndStoreAllServices(); // Recargar todos los datos y renderizar la primera página
                } else {
                    const result = response ? await response.json() : null;
                    alert(`Error al eliminar el servicio: ${result ? result.message : 'Error desconocido'}`);
                    console.error("Detalles del error de la API:", result);
                }
            }
        }
    });

    // ******************************************************
    // LÓGICA DE PAGINACIÓN CLIENTE PARA LA TABLA DE SERVICIOS
    // ******************************************************

    // Event Listener para cambiar la cantidad de elementos por página
    itemsPerPageSelect.addEventListener('change', () => {
        itemsPerServicePage = parseInt(itemsPerPageSelect.value);
        currentServicePage = 1; // Volver a la primera página
        renderCurrentPageServices();
    });

    // Event Listener para el botón "Anterior"
    prevServicePageBtn.addEventListener('click', () => {
        if (currentServicePage > 1) {
            currentServicePage--;
            renderCurrentPageServices();
        }
    });

    // Event Listener para el botón "Siguiente"
    nextServicePageBtn.addEventListener('click', () => {
        const totalPages = Math.ceil(allServices.length / itemsPerServicePage);
        if (currentServicePage < totalPages) {
            currentServicePage++;
            renderCurrentPageServices();
        }
    });

    // ******************************************************
    // MANEJO DE BOTONES GENERALES (Volver/Logout)
    // ******************************************************

    const volverBtn = document.getElementById("back-to-menu-btn"); // ID del botón "Volver al Menú"
    if (volverBtn) {
        volverBtn.addEventListener("click", function () {
            window.location.href = "menu.html";
        });
    }

    const logoutBtn = document.getElementById("logoutBtn"); // Si tienes un botón de logout en esta página
    if (logoutBtn) {
        logoutBtn.addEventListener("click", () => {
            localStorage.removeItem("access_token");
            alert("Sesión cerrada.");
            window.location.href = "login.html";
        });
    }


    // ******************************************************
    // INICIALIZACIÓN
    // ******************************************************
    // Cargar y renderizar los servicios al cargar la página
    fetchAndStoreAllServices();
});