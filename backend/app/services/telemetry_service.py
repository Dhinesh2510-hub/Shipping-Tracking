import random
from sqlalchemy.orm import Session

from ..models import models


class TelemetryService:
    @staticmethod
    def generate_sensor_reading(shipment) -> dict:
        """Generate a synthetic IoT sensor reading for a shipment."""
        # The values could be adjusted based on current status to simulate realistic behavior.
        base_temp = 20.0
        base_humidity = 55.0
        base_battery = 90.0

        if shipment.status and "delayed" in shipment.status.lower():
            base_temp += 2.0
            base_humidity += 5.0

        if shipment.status and "in_transit" in shipment.status.lower():
            base_temp += 1.0
            base_humidity += 3.0

        sensor = {
            "temperature_c": round(base_temp + random.uniform(-2.5, 2.5), 1),
            "humidity_percent": round(base_humidity + random.uniform(-8, 8), 1),
            "battery_percent": round(max(5, min(100, base_battery - random.uniform(0, 0.2))), 1),
            "status_code": shipment.status,
        }
        return sensor

    @staticmethod
    def record_telemetry(db: Session, shipment, sensor_data: dict) -> models.ShipmentTelemetry:
        """Persist a telemetry record for a shipment."""
        tele = models.ShipmentTelemetry(
            shipment_id=shipment.id,
            temperature_c=sensor_data.get("temperature_c"),
            humidity_percent=sensor_data.get("humidity_percent"),
            battery_percent=sensor_data.get("battery_percent"),
            status_code=sensor_data.get("status_code"),
        )
        db.add(tele)
        db.commit()
        db.refresh(tele)
        return tele
