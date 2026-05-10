from app.core.db import select, write

def get_active_sessions():
    return execute_select_query("SELECT COUNT(*) AS sesiones FROM tokens_activos WHERE expires_at > NOW()", fetch_one=True)

# =====================================================
# CONSULTAS LOGÍSTICA (BUQUES, NAVIERAS, VEHÍCULOS)
# =====================================================

