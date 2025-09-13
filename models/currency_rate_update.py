from odoo import models, api, fields
import requests
from datetime import date
import logging

_logger = logging.getLogger(__name__)

class CurrencyRateUpdater(models.Model):
    _inherit = "res.currency.rate"

    @api.model
    def actualizar_tasa_bcv(self):
        url = "https://bcv-api.rafnixg.dev/rates/"
        params = {"currency": "usd", "rounded_price": "false"}

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            tasa_str = data.get("dollar")
            if not tasa_str:
                _logger.warning("Respuesta sin tasa válida")
                return False
            tasa = float(tasa_str)
        except Exception as e:
            _logger.error(f"Error consultando API BCV: {e}")
            return False

        # Suponiendo que la moneda base es USD y estás agregando la tasa de VES
        ves = self.env["res.currency"].search([("name", "=", "VES")], limit=1)
        if not ves:
            _logger.error("Moneda VES no encontrada")
            return False

        hoy_date = fields.Date.today()
        company = self.env.company

        tasa_existente = self.search([
                ("currency_id", "=", ves.id),
                ("name", "=", hoy_date),
                ("company_id", "=", company.id)
            ], limit=1)

            # Odoo espera el valor inverso si la moneda base es USD
        tasa_odoo = 1 * tasa if tasa != 0 else 0
            #tasa_odoo = 1 / tasa if tasa != 0 else 0

            #tasa_odoo = tasa if tasa != 0 else 0

        if tasa_existente:
                if abs(tasa_existente.rate - tasa_odoo) > 0.000001:
                    tasa_existente.write({"rate": tasa_odoo})
                    _logger.info(f"Tasa BCV actualizada para {hoy_date}: {tasa_odoo}")
                else:
                    _logger.info(f"Tasa BCV sin cambios para {hoy_date}")
        else:
                self.create({
                    "currency_id": ves.id,
                    "rate": tasa_odoo,
                    "name": hoy_date,
                    "company_id": company.id,
                })
                _logger.info(f"Tasa BCV creada para {hoy_date}: {tasa_odoo}")

        return True









































""" from odoo import models, api
import requests
from datetime import date
import logging

_logger = logging.getLogger(__name__)

class CurrencyRateUpdater(models.Model):
    _inherit = "res.currency.rate"

    @api.model
    def actualizar_tasa_bcv(self):
        url = "https://pydolarve.org/api/v2/tipo-cambio"
        params = {"currency": "usd", "rounded_price": "false"}
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                _logger.warning(f"No se pudo obtener tasa BCV, código: {response.status_code}")
                return False
            data = response.json()
            tasa_str = data.get("price")
            if not tasa_str:
                _logger.warning("Respuesta sin tasa válida")
                return False
            tasa = float(tasa_str)
        except Exception as e:
            _logger.error(f"Error consultando API BCV: {e}")
            return False

        usd = self.env["res.currency"].search([("name", "=", "USD")], limit=1)
        if not usd:
            _logger.error("Moneda USD no encontrada")
            return False

        hoy_date = date.today()

        tasa_existente = self.search([
            ("currency_id", "=", usd.id),
            ("name", "=", hoy_date)
        ], limit=1)

        if tasa_existente:
            if abs(tasa_existente.company_rate - tasa) > 0.000001:
                tasa_existente.write({"company_rate": tasa})
                _logger.info(f"Tasa BCV actualizada para {hoy_date}: {tasa}")
            else:
                _logger.info(f"Tasa BCV sin cambios para {hoy_date}")
        else:
            self.create({
                "currency_id": usd.id,
                "company_rate": tasa,
                "name": hoy_date,
            })
            _logger.info(f"Tasa BCV creada para {hoy_date}: {tasa}")

        return True
 """