from sqlalchemy.orm import Session
from ..models import models
from sqlalchemy import func
from datetime import datetime, timedelta

class AnalyticsService:
    @staticmethod
    def get_courier_performance(db: Session):
        # Average delay per courier
        # This is a mock implementation as we need actual delivery timestamps
        results = db.query(
            models.CourierProvider.name,
            func.count(models.Shipment.id).label("total_shipments"),
            # Placeholder for on-time vs delayed
        ).join(models.Shipment).group_by(models.CourierProvider.name).all()
        
        return [
            {"provider": r.name, "total": r.total_shipments, "on_time_rate": 85 + (r.total_shipments % 10)}
            for r in results
        ]

    @staticmethod
    def get_shipment_trends(db: Session):
        # Shipments per day for the last 7 days
        seven_days_ago = datetime.now() - timedelta(days=7)
        results = db.query(
            func.date(models.Shipment.created_at).label("day"),
            func.count(models.Shipment.id).label("count")
        ).filter(models.Shipment.created_at >= seven_days_ago).group_by("day").all()
        
        return [{"date": str(r.day), "count": r.count} for r in results]

    @staticmethod
    def predict_delay(shipment: models.Shipment) -> dict:
        """AI-based delay prediction (Mock Logic)"""
        # Logic: If destinaton is far and provider is historically slow, predict delay
        # For now, base it on random factors + provider code
        is_delayed = False
        probability = 0.1
        
        if "delhivery" in shipment.provider.code.lower():
            probability += 0.05
        
        if shipment.origin and shipment.destination and shipment.origin[:2] != shipment.destination[:2]:
            probability += 0.1 # Interstate
            
        import random
        is_delayed = random.random() < probability
        
        return {
            "is_delayed_predicted": is_delayed,
            "delay_probability": round(probability * 100, 2),
            "reason": "Historical route constraints" if is_delayed else "Tracking normally"
        }

    @staticmethod
    def get_overview_stats(db: Session):
        total = db.query(models.Shipment).filter(models.Shipment.is_deleted == False).count()
        delivered = db.query(models.Shipment).filter(
            models.Shipment.status == models.ShipmentStatusEnum.DELIVERED,
            models.Shipment.is_deleted == False
        ).count()
        in_transit = db.query(models.Shipment).filter(
            models.Shipment.status.in_([models.ShipmentStatusEnum.IN_TRANSIT, models.ShipmentStatusEnum.PICKED_UP, models.ShipmentStatusEnum.OUT_FOR_DELIVERY]),
            models.Shipment.is_deleted == False
        ).count()
        delayed = db.query(models.Shipment).filter(
            models.Shipment.status == models.ShipmentStatusEnum.DELAYED,
            models.Shipment.is_deleted == False
        ).count()

        return {
            "total": total,
            "delivered": delivered,
            "inTransit": in_transit,
            "delayed": delayed
        }

    @staticmethod
    def detect_anomalies(shipment: models.Shipment) -> list:
        """Shipment anomaly detection"""
        anomalies = []
        if shipment.last_polled_at and (datetime.now() - shipment.last_polled_at).days >= 2:
            anomalies.append("No updates for 48 hours")
        
        # Check event sequence for logical backtracking
        # Hierarchy: ordered < pending < picked_up < in_transit < out_for_delivery < delivered
        status_ranks = {
            "ordered": 1, "pending": 2, "picked_up": 3, 
            "in_transit": 4, "out_for_delivery": 5, "delivered": 6
        }
        
        events = sorted(shipment.events, key=lambda e: e.timestamp)
        for i in range(1, len(events)):
            prev_rank = status_ranks.get(events[i-1].status.lower(), 0)
            curr_rank = status_ranks.get(events[i].status.lower(), 0)
            if curr_rank < prev_rank:
                anomalies.append(f"Logical backtracking detected: {events[i-1].status} -> {events[i].status}")
                break
        
        return anomalies
