from .facturas import api_facturas_bp
from .usuarios import usuarios_bp
from .user_v2 import user_v2_bp
from .buques import buques_bp
from .navieras import navieras_bp
from .estado_pago import estado_pago_bp
from .pagos import pagos_bp
from .roles import roles_bp
from .servicios import servicios_bp
from .soporte import soporte_bp
from .operaciones import operaciones_bp
from .terminales import terminales_bp
from .tipos_pagos import tipos_pagos_bp
from .trabajadores import trabajadores_bp
from .transacciones_servicios import transacciones_servicio_bp
from .vehiculos import vehiculos_bp
from .vehiculos_asignaciones import vehiculos_asignaciones_bp

def register_post_endpoints(app):
    app.register_blueprint(api_facturas_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(user_v2_bp)
    app.register_blueprint(buques_bp)
    app.register_blueprint(navieras_bp)
    app.register_blueprint(estado_pago_bp)
    app.register_blueprint(pagos_bp)
    app.register_blueprint(roles_bp)
    app.register_blueprint(servicios_bp)
    app.register_blueprint(soporte_bp)
    app.register_blueprint(operaciones_bp)
    app.register_blueprint(terminales_bp)
    app.register_blueprint(tipos_pagos_bp)
    app.register_blueprint(trabajadores_bp)
    app.register_blueprint(transacciones_servicio_bp)
    app.register_blueprint(vehiculos_bp)
    app.register_blueprint(vehiculos_asignaciones_bp)
