// Este script se encarga de la lógica específica de agregar_formulario.html
// para añadir nuevas entidades (Trabajador, Naviera, Servicio, Vehículo).

document.addEventListener("DOMContentLoaded", function() {

    // --- Configuración de la API ---
    // Asegúrate de que esta URL base sea la correcta para tu backend de Flask
    const API_BASE_URL = '/api'; // Generalmente /api o http://localhost:5000/api si Flask corre en un puerto diferente


    // ******************************************************
    // LÓGICA DE AUTENTICACIÓN Y SOLICITUDES A LA API (COPIADO DE servicios.js)
    // ******************************************************

    /**
     * Realiza una solicitud Fetch autenticada al backend.
     * @param {string} url - La URL del endpoint de la API.
     * @param {string} method - El método HTTP (GET, POST, PUT, DELETE).
     * @param {object|FormData} [body=null] - El cuerpo de la solicitud (puede ser un objeto JS o FormData).
     * @param {boolean} [isFileUpload=false] - Indica si la solicitud contiene archivos (para no setear Content-Type).
     * @returns {Promise<Response|null>} La promesa de la respuesta de Fetch o null si la autenticación falla.
     */
    async function realizarSolicitudAutenticada(url, method = "GET", body = null, isFileUpload = false) {
        const accessToken = localStorage.getItem("access_token");

        if (!accessToken) {
            alert("Su sesión ha expirado o no ha iniciado sesión. Por favor, inicie sesión de nuevo.");
            window.location.href = "login.html"; // Redirigir al login si no hay token
            return null;
        }

        const headers = {
            "Authorization": `Bearer ${accessToken}`,
        };

        // Si es una subida de archivo (FormData), NO seteamos Content-Type.
        // El navegador lo hará automáticamente y correctamente como multipart/form-data.
        if (!isFileUpload) {
            headers["Content-Type"] = "application/json";
        }

        const config = {
            method: method,
            headers: headers,
        };

        if (body) {
            // body ya puede ser FormData o el string JSON
            config.body = body;
        }

        try {
            const response = await fetch(url, config);

            // Manejo de token expirado o inválido
            if (response.status === 401) {
                localStorage.removeItem("access_token"); // Limpiar token inválido
                alert("Su sesión ha expirado o no es válida. Por favor, inicie sesión de nuevo.");
                window.location.href = "login.html"; // Redirigir al login
                return null;
            }

            return response;
        } catch (error) {
            console.error("Error de red o del servidor:", error);
            alert("Error de conexión con el servidor. Intente más tarde.");
            return null;
        }
    }


    // ******************************************************
    // ELEMENTOS DEL DOM
    // ******************************************************
    const formFields = document.getElementById('formFields');
    const tipoAgregar = document.getElementById('tipoAgregar');
    const mainForm = document.getElementById('mainForm');
    const successMsg = document.getElementById('successMsg');

    // Plantillas de campos para cada tipo
    const plantillas = {
        trabajador: `
            <label for="identificacion">Identificación (Cédula)</label>
            <input type="text" id="identificacion" name="identificacion" required />

            <label for="primerNom">Primer Nombre</label>
            <input type="text" id="primerNom" name="primer_nombre" required />

            <label for="segundoNom">Segundo Nombre</label>
            <input type="text" id="segundoNom" name="segundo_nombre" />

            <label for="primerApe">Primer Apellido</label>
            <input type="text" id="primerApe" name="primer_apellido" required />

            <label for="segundoApe">Segundo Apellido</label>
            <input type="text" id="segundoApe" name="segundo_apellido" />

            <label for="fechaNacimiento">Fecha de Nacimiento</label>
            <input type="date" id="fechaNacimiento" name="fecha_nacimiento" />

            <label for="direccionResidencia">Dirección de Residencia</label>
            <input type="text" id="direccionResidencia" name="direccion_residencia" />

            <label for="telefono">Teléfono</label>
            <input type="tel" id="telefono" name="Telefono" /> <label for="cargoId">Cargo</label>
            <select id="cargoId" name="cargo_id" required>
                <option value="">Seleccione un cargo</option>
                <option value="1">Supervisor</option>
                <option value="2">Operador</option>
                <option value="3">Inspector</option>
                </select>

            <label for="estatusId">Estatus</label>
            <select id="estatusId" name="estatus_id" required>
                <option value="">Seleccione un estatus</option>
                <option value="1">Activo</option>
                <option value="2">Inactivo</option>
                <option value="3">Vacaciones</option>
                </select>

            <label for="fechaIngreso">Fecha de Ingreso</label>
            <input type="date" id="fechaIngreso" name="fecha_ingreso" />
            `,
        naviera: `
            <label for="nombreJuridico">Nombre Jurídico</label>
            <input type="text" id="nombreJuridico" name="nombre_juridico" required />
            <label for="direccionFiscal">Dirección Fiscal</label>
            <input type="text" id="direccionFiscal" name="direccion_fiscal" required />
            <label for="rif">RIF</label>
            <input type="text" id="rif" name="rif" required />
            `,
        servicio: `
            <label for="nombreServicio">Nombre del Servicio</label>
            <input type="text" id="nombreServicio" name="nombre" required />
            <label for="costoServicio">Costo del Servicio ($USD)</label>
            <input type="number" id="costoServicio" name="costo_estimado" required min="0" step="0.01" />
            <label for="descripcionServicio">Descripción</label>
            <textarea id="descripcionServicio" name="descripcion" rows="3"></textarea>
            `,
        vehiculo: `
            <label for="placa">Placa</label>
            <input type="text" id="placa" name="placa" required />
            <label for="marca">Marca</label>
            <input type="text" id="marca" name="marca" required />
            <label for="modelo">Modelo</label>
            <input type="text" id="modelo" name="modelo" required />
            <label for="color">Color</label>
            <input type="text" id="color" name="color" required />
            <label for="ano">Año</label>
            <input type="number" id="ano" name="ano" required min="1900" max="2100" />
        `
    };

    // Event Listener para el cambio en el selector de tipo de entidad
    tipoAgregar.addEventListener('change', function() {
        const tipo = tipoAgregar.value;
        formFields.innerHTML = plantillas[tipo] || '';
    });

    // Event Listener para el envío del formulario principal
    mainForm.addEventListener('submit', async function(e) {
        e.preventDefault(); // Prevenir el envío por defecto del formulario

        const tipo = tipoAgregar.value;
        if (!tipo) {
            alert('Por favor, selecciona un tipo de entidad para agregar.');
            return;
        }

        let url = `${API_BASE_URL}/`;
        let dataToSend;
        let isFileUpload = false;

        // Construir la URL y los datos según el tipo de entidad
        switch(tipo) {
            case 'trabajador':
                url += 'trabajadores';
                // --- INICIO: Validaciones específicas para Trabajador ---
                const fechaNacimientoInput = document.getElementById('fechaNacimiento');
                const fechaNacimientoStr = fechaNacimientoInput ? fechaNacimientoInput.value : null;

                if (!fechaNacimientoStr) {
                    alert("Por favor, ingrese la fecha de nacimiento del trabajador.");
                    return; // Detener el envío del formulario
                }

                const fechaNacimiento = new Date(fechaNacimientoStr + 'T00:00:00'); // Añadir T00:00:00 para evitar problemas de zona horaria
                const hoy = new Date();
                const edadMinima = 18;

                // Calcular la fecha hace 18 años desde hoy
                const fechaLimite = new Date(hoy.getFullYear() - edadMinima, hoy.getMonth(), hoy.getDate());

                if (fechaNacimiento > fechaLimite) {
                    alert(`El trabajador debe ser mayor de ${edadMinima} años.`);
                    return; // Detener el envío del formulario
                }
                // --- FIN: Validaciones específicas para Trabajador ---

                dataToSend = new FormData(mainForm);
                isFileUpload = true;
                break;
            case 'naviera':
                url += 'agencias_navieras';
                dataToSend = new FormData(mainForm);
                isFileUpload = true;
                break;
            case 'servicio':
                url += 'servicios';
                dataToSend = {
                    nombre: document.getElementById('nombreServicio').value,
                    costo_estimado: parseFloat(document.getElementById('costoServicio').value),
                    descripcion: document.getElementById('descripcionServicio').value || null,
                    activo: true
                };
                isFileUpload = false;
                break;
            case 'vehiculo':
                url += 'vehiculos';
                dataToSend = {
                    placa: document.getElementById('placa').value,
                    marca: document.getElementById('marca').value,
                    modelo: document.getElementById('modelo').value,
                    color: document.getElementById('color').value,
                    ano: parseInt(document.getElementById('ano').value)
                };
                isFileUpload = false;
                break;
            default:
                alert('Tipo de entidad no reconocido.');
                return;
        }

        try {
            const response = await realizarSolicitudAutenticada(url, 'POST', dataToSend, isFileUpload);

            if (response && response.ok) {
                const result = await response.json();
                successMsg.textContent = `¡${tipo.charAt(0).toUpperCase() + tipo.slice(1)} agregado correctamente!`;
                successMsg.classList.remove('hidden');
                setTimeout(() => successMsg.classList.add('hidden'), 3000);

                mainForm.reset();
                formFields.innerHTML = '';
                tipoAgregar.value = '';
            } else {
                const errorResult = response ? await response.json() : { message: 'Error de red o del servidor.' };
                alert(`Error al agregar ${tipo}: ${errorResult.message || JSON.stringify(errorResult)}`);
                console.error("Detalles del error de la API:", errorResult);
            }
        } catch (error) {
            console.error('Error al enviar el formulario:', error);
            alert('Ocurrió un error inesperado. Por favor, inténtelo de nuevo.');
        }
    });

    // ******************************************************
    // INICIALIZACIÓN
    // ******************************************************
    // Asegurarse de que el formulario esté vacío al cargar la página
    formFields.innerHTML = '';
    tipoAgregar.value = '';

});