from supabase_client import get_supabase
from datetime import date
from collections import defaultdict

supabase = get_supabase()

def get_database_info(user_id = 1):
    try:
        hoy = date.today()
        print("ok0")
        #consulta tarjetas de credito
        cards = supabase.table("tarjetas") \
            .select("id, nombre, dias_anticipacion") \
            .eq("usuario_id",user_id) \
            .execute()
        tarjetas_dict = {t["id"]: t for t in cards.data}

        print("ok1")

        #Consultar compras activas
        compras = supabase.table("compras") \
            .select("id, tarjeta_id, meses_sin_intereses") \
            .eq("usuario_id", user_id) \
            .eq("activa", True) \
            .execute().data

        print("ok2")

        #obtiene los id's de cada compra para validarlo con la tabla pagos_programados
        compras_dict = {c["id"]: c for c in compras}
        ids_compras = list(compras_dict.keys())
        if not ids_compras:
            return []

        print("ok3")

        #Consultar pagos pendientes
        pagos = supabase.table("pagos_programados") \
            .select("id, compra_id, numero_mes, monto, fecha_limite_pago") \
            .in_("compra_id", ids_compras) \
            .eq("pagado", False) \
            .execute().data

        #Agrupar por (tarjeta_id, fecha_limite_pago)
        grupos = defaultdict(lambda: {
            "pago_ids": [],
            "monto_total": 0.0,
            "num_pagos": 0
        })

        for p in pagos:
            compra = compras_dict.get(p["compra_id"])
            if not compra:
                continue

            tarjeta_id = compra["tarjeta_id"]
            fecha_limite = p["fecha_limite_pago"]
            clave = (tarjeta_id, fecha_limite)

            grupos[clave]["pago_ids"].append(p["id"])

        #Convertir a lista y filtrar por días de anticipación
        for (tarjeta_id, fecha_limite_str) , datos in grupos.items():
            tarjeta = tarjetas_dict.get(tarjeta_id)
            if not tarjeta:
                continue

            fecha_limite = date.fromisoformat(fecha_limite_str)
            dias_restantes = (fecha_limite - hoy).days
            dias_anticipacion = tarjeta.get("dias_anticipacion") or 10

            if dias_restantes <= dias_anticipacion:
                # st.session_state["pagos_proximos"] = True
                print("hay pagos pendientes")
            else:
                print("sin pagos pendientes")
            
        return None
    except Exception as e:
        return f"Error en base de datos {e}"


print(get_database_info())