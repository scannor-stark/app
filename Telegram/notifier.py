# app/Telegram/telegram_notifier.py

import requests
import traceback
from time import sleep
from datetime import datetime
import logging # Importar el módulo logging

# Configuración del logger para este módulo (notifier)
# Se recomienda configurar el logger en un punto central de la aplicación
# para que todos los módulos compartan la misma configuración.
# Sin embargo, para este ejemplo, lo configuramos localmente.
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG) # Puedes cambiar a INFO o WARNING en producción

# Si ya tienes un handler de archivo configurado globalmente,
# es posible que no necesites añadir otro handler aquí,
# pero lo mantengo por si este archivo se usa de forma independiente.
# Si estás configurando un handler global en 'app/__init__.py' o similar,
# puedes omitir estas líneas para evitar logs duplicados.
if not logger.handlers: # Evita añadir handlers múltiples veces si ya existen
    file_handler = logging.FileHandler('app_telegram.log') # Un log específico para Telegram
    file_handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


class Telegram:
    """
    Clase para enviar mensajes a Telegram, manejando diferentes canales y reintentos.
    """
    # --- Configuración del Bot y Username (Mejor usar variables de entorno para TOKEN) ---
    TELEGRAM_BOT_TOKEN = '5419809863:AAFce8TyGtPZsYaZWA04OT8BCjIdrT4Gg44' # ¡NO COMPARTAS ESTO PÚBLICAMENTE!
    DGE_USERNAME = '🖥 ?' # Username que se añade al final de los mensajes, sustituye BIYUYO_USERNAME

    # --- IDs de Canales (Definidos aquí, para ser importados por otros módulos) ---
    # ¡DEBES REEMPLAZAR ESTOS IDs CON LOS REALES DE TUS CANALES DE TELEGRAM!
    CHANNEL_DGE_AUTH_ERRORS = "-1002649528634" # Canal para errores críticos de autenticación
    CHANNEL_DGE_LOGIN_LOGS = "-1002649528634"  # Canal para logs de intentos de login (éxito/fallo)
    CHANNEL_BANK_NEW_NEGATIVE_DESCRIPTIONS = ''
    CHANNEL_AUTOMATIC_WITHDRAWAL_PROBLEMS = ''
    CHANNEL_BENEFICIARY_UNKNOWN_MOVEMENTS = ''
    CHANNEL_AUTOMATIC_PIN_BUYING = ''
    CHANNEL_AUTO_DGE_PLATFORM = ''
    CHANNEL_MOVEMENTS_HIGH_VALUE = ''
    CHANNEL_DGE_STATUS_BANCOS = '' # Canal por defecto
    CHANNEL_CANNOT_LOGIN_VENEZUELA = ''
    CHANNEL_MOVEMENTS_NEGATIVES = ''
    CHANNEL_BANTECOM_MOVEMENTS = ''
    CHANNEL_PROBLEMS_SOMEWHERE = ''
    CHANNEL_SCHEDULED_PAYMENT = ''
    CHANNEL_LOGIN_SUCCESS_BANESCO = ''
    CHANNEL_KNOWN_HIGH_VALUE = ''
    CHANNEL_PAYALL_MOVEMENTS = ''
    CHANNEL_LOGIN_SUCCESS_BNC = ''
    CHANNEL_DGE_INFO_BANCOS = ''
    CHANNEL_CANNOT_LOGIN = ''
    CHANNEL_TEST_CANAL = '-1001560015880' # Dejo un ejemplo de ID real para test
    CHANNEL_STATUS_SPIDER = ''

    # Límite de caracteres por mensaje de Telegram
    MAX_MESSAGE_LENGTH = 4096

    # Bandera para deshabilitar Telegram (útil para desarrollo/pruebas)
    is_notelegram: bool = False

    @staticmethod
    def _chunk_message(message: str, max_length: int) -> list[str]:
        """
        Divide un mensaje largo en trozos que no excedan el límite de caracteres de Telegram.
        """
        chunks = []
        for i in range(0, len(message), max_length):
            chunks.append(message[i : i + max_length])
        return chunks

    @classmethod
    def _send_single_telegram_request(cls, chat_id: str, text: str, parse_mode: str = 'HTML', retries: int = 3) -> tuple[bool, dict]:
        """
        Envía una única solicitud al API de Telegram con lógica de reintentos y manejo de 429.
        Retorna (True, respuesta_json) si tiene éxito, (False, respuesta_json) en caso de fallo.
        """
        url = f'https://api.telegram.org/bot{cls.TELEGRAM_BOT_TOKEN}/sendMessage'
        params = {
            'chat_id': chat_id,
            'parse_mode': parse_mode,
            'text': text
        }

        for i in range(retries):
            try:
                response = requests.post(url, params=params, timeout=10) # Añadido timeout
                json_data = response.json()

                if json_data.get('ok'):
                    return True, json_data

                # Manejar error 429 (Too Many Requests)
                if json_data.get('error_code') == 429:
                    retry_after = json_data.get('parameters', {}).get('retry_after', 5) # Default a 5 segundos
                    logger.warning(f"Telegram API 429: Demasiadas solicitudes. Reintentando en {retry_after}s...")
                    sleep(retry_after)
                else:
                    logger.error(f"Error al enviar mensaje a Telegram (Intento {i+1}/{retries}): {json_data}")
                    if i == retries - 1:
                        return False, json_data # Usar json_data, no json_
                    sleep(2)
            except requests.exceptions.RequestException as e:
                logger.error(f"Error de conexión al enviar mensaje a Telegram (Intento {i+1}/{retries}): {e}", exc_info=True)
                if i == retries - 1:
                    return False, {"error": str(e), "ok": False}
                sleep(5)
            except ValueError as e: # Cambiado de json.JSONDecodeError a ValueError para una compatibilidad más amplia si requests no devuelve JSON válido
                logger.error(f"Error al decodificar JSON de la respuesta de Telegram: {e} | Texto: {response.text if 'response' in locals() else 'N/A'}", exc_info=True)
                if i == retries - 1:
                    return False, {"error": "JSON Decode Error", "ok": False}
                sleep(2)

        return False, {"error": "Máximo de reintentos alcanzado sin éxito.", "ok": False}


    @classmethod
    def send_message(cls, message: str, channel_id: str = '') -> tuple[bool, dict | None]:
        """
        Envía un mensaje a un canal de Telegram, dividiéndolo si es demasiado largo.
        Añade el DGE_USERNAME al final del mensaje.
        Retorna (True, última_respuesta_json) si tiene éxito, (False, última_respuesta_json) en caso de fallo.
        """
        if cls.is_notelegram:
            logger.info(f"Telegram deshabilitado. Mensaje no enviado: '{message[:100]}...'")
            return True, None

        if not channel_id:
            logger.error(f"ERROR: ID de canal no especificado para el mensaje: '{message[:100]}...'")
            return False, {"error": "ID de canal no especificado.", "ok": False}

        full_message = f"{message} {cls.DGE_USERNAME}"

        message_chunks = cls._chunk_message(full_message, cls.MAX_MESSAGE_LENGTH)

        last_json_response = None
        all_chunks_sent_ok = True

        for chunk in message_chunks:
            success, json_response = cls._send_single_telegram_request(channel_id, chunk)
            last_json_response = json_response
            if not success:
                all_chunks_sent_ok = False
                logger.error(f"Fallo al enviar un chunk del mensaje a {channel_id}.")
                break

        return all_chunks_sent_ok, last_json_response

    # --- Métodos de Notificación Específicos (usan los IDs definidos en la clase) ---
    # Estos métodos ahora no requieren 'channel_id' como argumento porque lo toman de la clase.

    @classmethod
    def notify_cannot_login(cls, message: str):
        """Notifica sobre problemas generales de inicio de sesión."""
        cls.send_message(message, cls.CHANNEL_CANNOT_LOGIN)

    @classmethod
    def notify_cannot_login_venezuela(cls, message: str):
        """Notifica sobre problemas de inicio de sesión en Venezuela."""
        cls.send_message(message, cls.CHANNEL_CANNOT_LOGIN_VENEZUELA)

    @classmethod
    def notify_scheduled_payment(cls, message: str):
        """Notifica sobre pagos programados."""
        cls.send_message(message, cls.CHANNEL_SCHEDULED_PAYMENT)

    @classmethod
    def notify_automatic_pin_buying(cls, message: str):
        """Notifica sobre compras automáticas de PIN."""
        cls.send_message(message, cls.CHANNEL_AUTOMATIC_PIN_BUYING)

    @classmethod
    def notify_in_test_canal(cls, message: str):
        """Envía un mensaje al canal de pruebas."""
        cls.send_message(message, cls.CHANNEL_TEST_CANAL)

    @classmethod
    def notify_in_new_deposit_hold(cls, message: str):
        """Notifica sobre una nueva retención de depósito."""
        # Asumiendo que no tienes un canal específico para esto, puedes enviar a un general
        cls.send_message(message, cls.CHANNEL_DGE_STATUS_BANCOS) # O a un canal más apropiado

    @classmethod
    def notify_in_login_success_banesco(cls, message: str):
        """Notifica sobre inicio de sesión exitoso en Banesco."""
        cls.send_message(message, cls.CHANNEL_LOGIN_SUCCESS_BANESCO)

    @classmethod
    def notify_in_login_success_bnc(cls, message: str):
        """Notifica sobre inicio de sesión exitoso en BNC."""
        cls.send_message(message, cls.CHANNEL_LOGIN_SUCCESS_BNC)

    @classmethod
    def notify_in_auto_dge_platform(cls, message: str):
        """Notifica sobre actividad en la plataforma Auto DGE."""
        cls.send_message(message, cls.CHANNEL_AUTO_DGE_PLATFORM)

    @classmethod
    def notify_bank_new_negative_descriptions(cls, message: str):
        """Notifica sobre nuevas descripciones negativas de banco."""
        cls.send_message(message, cls.CHANNEL_BANK_NEW_NEGATIVE_DESCRIPTIONS)

    @classmethod
    def notify_automatic_withdrawal_problems(cls, message: str):
        """Notifica sobre problemas con retiros automáticos."""
        cls.send_message(message, cls.CHANNEL_AUTOMATIC_WITHDRAWAL_PROBLEMS)

    @classmethod
    def notify_beneficiary_unknown_movements(cls, message: str):
        """Notifica sobre movimientos desconocidos de beneficiarios."""
        cls.send_message(message, cls.CHANNEL_BENEFICIARY_UNKNOWN_MOVEMENTS)

    @classmethod
    def notify_movements_high_value(cls, message: str):
        """Notifica sobre movimientos de alto valor."""
        cls.send_message(message, cls.CHANNEL_MOVEMENTS_HIGH_VALUE)

    @classmethod
    def notify_movements_negatives(cls, message: str):
        """Notifica sobre movimientos negativos."""
        cls.send_message(message, cls.CHANNEL_MOVEMENTS_NEGATIVES)

    @classmethod
    def notify_bantecom_movements(cls, message: str):
        """Notifica sobre movimientos de Bantecom."""
        cls.send_message(message, cls.CHANNEL_BANTECOM_MOVEMENTS)

    @classmethod
    def notify_problems_somewhere(cls, message: str):
        """Notifica sobre problemas generales."""
        cls.send_message(message, cls.CHANNEL_PROBLEMS_SOMEWHERE)

    @classmethod
    def notify_known_high_value(cls, message: str):
        """Notifica sobre movimientos conocidos de alto valor."""
        cls.send_message(message, cls.CHANNEL_KNOWN_HIGH_VALUE)

    @classmethod
    def notify_payall_movements(cls, message: str):
        """Notifica sobre movimientos de Payall."""
        cls.send_message(message, cls.CHANNEL_PAYALL_MOVEMENTS)

    @classmethod
    def notify_dge_info_bancos(cls, message: str):
        """Notifica información de DGE a canales de bancos."""
        cls.send_message(message, cls.CHANNEL_DGE_INFO_BANCOS)

    # Métodos para notificaciones específicas de autenticación
    @classmethod
    def notify_auth_error(cls, message: str):
        """Notifica un error crítico de autenticación."""
        cls.send_message(message, cls.CHANNEL_DGE_AUTH_ERRORS)

    @classmethod
    def notify_login_log(cls, message: str):
        """Notifica un evento de login (éxito/fallo)."""
        cls.send_message(message, cls.CHANNEL_DGE_LOGIN_LOGS)


# --- Ejemplo de Uso (puedes descomentar y probar) ---
if __name__ == "__main__":
    logger.info("--- Probando la Clase Telegram Modificada (telegram_notifier.py) ---")

    # Para usar los métodos notify_*, ahora NO necesitas pasar el ID del canal si ya está definido en la clase.
    # El ejemplo de send_message directo sigue requiriendo el ID.

    # 1. Prueba de mensaje simple
    logger.info("\n1. Enviando mensaje simple al canal de prueba...")
    success, res = Telegram.send_message("Hola mundo desde mi clase DGE Telegram!", channel_id=Telegram.CHANNEL_TEST_CANAL)
    if success:
        logger.info("Mensaje simple enviado con éxito.")
    else:
        logger.error(f"Fallo al enviar mensaje simple: {res}")

    # 2. Prueba de mensaje largo (que se dividirá)
    logger.info("\n2. Enviando mensaje largo que debería dividirse...")
    long_message = "Este es un mensaje muy largo que excederá el límite de 4096 caracteres de Telegram. " * 20
    long_message += "Debería ser dividido en varios 'chunks' para ser enviado correctamente. "
    long_message += "La clase Telegram se encargará de esto automáticamente, enviando cada parte por separado. " * 5
    success, res = Telegram.send_message(long_message, channel_id=Telegram.CHANNEL_TEST_CANAL)
    if success:
        logger.info("Mensaje largo enviado con éxito (o al menos se intentaron todos los chunks).")
    else:
        logger.error(f"Fallo al enviar mensaje largo: {res}")

    # 3. Prueba de notificación a un canal específico usando notify_in_test_canal
    logger.info("\n3. Enviando notificación a un canal específico usando notify_in_test_canal...")
    success, res = Telegram.notify_in_test_canal("¡Esta es una notificación de prueba para el canal de testing!")
    if success:
        logger.info("Notificación de prueba enviada con éxito.")
    else:
        logger.error(f"Fallo al enviar notificación de prueba: {res}")

    # 4. Prueba con Telegram deshabilitado
    logger.info("\n4. Probando con Telegram deshabilitado (is_notelegram = True)...")
    Telegram.is_notelegram = True
    success, res = Telegram.send_message("Este mensaje no debería enviarse.", channel_id=Telegram.CHANNEL_TEST_CANAL)
    if success:
        logger.info("Mensaje no enviado (confirmado por is_notelegram).")
    else:
        logger.error(f"Error inesperado al intentar enviar mensaje con is_notelegram=True: {res}")
    Telegram.is_notelegram = False # Restablecer para futuras pruebas

    # 5. Prueba de envío sin ID de canal (debería fallar)
    logger.info("\n5. Probando envío sin ID de canal (debería fallar)...")
    success, res = Telegram.send_message("Este mensaje no tiene un ID de canal.")
    if not success:
        logger.info(f"Fallo esperado al enviar mensaje sin ID de canal: {res}")
    else:
        logger.error("ERROR INESPERADO: Mensaje enviado sin ID de canal.")

    # Pruebas de los nuevos métodos específicos para api_auth
    logger.info("\n6. Probando los nuevos métodos de notificación específicos para autenticación...")
    Telegram.notify_auth_error("¡ERROR CRÍTICO! Algo salió muy mal en la autenticación.")
    Telegram.notify_login_log("Intento de login fallido para usuario 'test@example.com'.")
    Telegram.notify_login_log("Login exitoso para usuario 'admin@example.com'.")

    logger.info("\n--- Fin de las pruebas ---")