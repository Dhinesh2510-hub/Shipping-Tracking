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
    def predict_delay_v2(db: Session, shipment: models.Shipment) -> dict:
        """AI-based delay prediction with XAI (Explainable AI)"""
        # Feature vector (Mock)
        # 1. Distance between current and destination
        # 2. Historical performance of provider
        # 3. Weather/Congestion factors (Mocked)
        
        risk_score = 0.1
        reasons = []
        
        if "DELHIVERY" in shipment.provider.code.upper():
            risk_score += 0.15
            reasons.append("Historical carrier congestion in this corridor")
        
        if shipment.origin and shipment.destination and shipment.origin[:2] != shipment.destination[:2]:
            risk_score += 0.2
            reasons.append("Inter-state transit requirements")
            
        # Mock weather impact
        import random
        weather_bad = random.choice([True, False, False, False])
        if weather_bad:
            risk_score += 0.3
            reasons.append("Adverse weather conditions (Heavy Rainfall) detected near Hub")

        risk_score = min(0.95, risk_score)
        reason_text = "Tracking normally." if risk_score < 0.4 else f"High risk due to: {', '.join(reasons)}"
        
        # Dynamic ETA Prediction
        # If risk is high, push delivery back by 1-3 days
        predicted_delivery = shipment.estimated_delivery
        if risk_score > 0.4:
            delay_days = int(risk_score * 4) # 0.4 risk -> ~1.6 days, 0.9 risk -> ~3.6 days
            if predicted_delivery:
                predicted_delivery = predicted_delivery + timedelta(days=delay_days)
        
        # Update Shipment Record
        shipment.delay_risk_score = risk_score
        shipment.delay_reason = reason_text
        shipment.predicted_delivery = predicted_delivery
        # We don't have a predicted_delivery column yet, we could add one or just return it
        # For now, let's just return it in the dict
        
        db.add(shipment)
        db.commit()
        
        return {
            "risk_score": round(risk_score, 2),
            "reason": reason_text,
            "is_high_risk": risk_score > 0.6,
            "predicted_delivery": predicted_delivery.isoformat() if predicted_delivery else None
        }

    @staticmethod
    def get_optimized_route(db: Session, shipment: models.Shipment) -> str:
        """Generate a recommended route using a simplified A* / Dijkstra strategy."""
        from .route_optimizer import RouteOptimizer

        origin = (shipment.origin_lat or 13.0827, shipment.origin_lng or 80.2707)
        dest = (shipment.destination_lat or 11.0168, shipment.destination_lng or 76.9558)

        # Use a lightweight path planner to generate intermediate waypoints
        optimized_path = RouteOptimizer.find_path(origin, dest, steps=8)

        # Store as JSON string for the frontend to display on the map
        import json
        shipment.optimized_polyline = json.dumps(optimized_path)
        db.add(shipment)
        db.commit()
        return shipment.optimized_polyline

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
    def get_delivery_success_rate(db: Session):
        """Return percentage of shipments delivered on time (within estimated_delivery)."""
        total = db.query(models.Shipment).filter(models.Shipment.is_deleted == False).count()
        if total == 0:
            return {"success_rate": 0.0}

        delivered_on_time = db.query(models.Shipment).filter(
            models.Shipment.status == models.ShipmentStatusEnum.DELIVERED,
            models.Shipment.estimated_delivery != None,
            models.Shipment.created_at != None,
            models.Shipment.is_deleted == False,
            models.Shipment.updated_at <= models.Shipment.estimated_delivery,
        ).count()

        return {"success_rate": round((delivered_on_time / total) * 100, 2)}

    @staticmethod
    def get_average_delivery_time(db: Session):
        """Return average transit time (in hours) for delivered shipments."""
        delivered = db.query(models.Shipment).filter(
            models.Shipment.status == models.ShipmentStatusEnum.DELIVERED,
            models.Shipment.ordered_at != None,
            models.Shipment.updated_at != None,
            models.Shipment.is_deleted == False
        ).all()

        if not delivered:
            return {"average_hours": None}

        total_hours = 0.0
        count = 0
        for s in delivered:
            if s.ordered_at and s.updated_at:
                diff = s.updated_at - s.ordered_at
                total_hours += diff.total_seconds() / 3600
                count += 1

        if count == 0:
            return {"average_hours": None}
        return {"average_hours": round(total_hours / count, 2)}

    @staticmethod
    def get_delay_analysis(db: Session):
        """Return delay distribution across shipments."""
        delayed_shipments = db.query(models.Shipment).filter(
            models.Shipment.status == models.ShipmentStatusEnum.DELAYED,
            models.Shipment.is_deleted == False
        ).all()

        analysis = []
        for s in delayed_shipments:
            reason = s.delay_reason or "Unknown"
            analysis.append({
                "shipment_id": str(s.id),
                "tracking_number": s.tracking_number,
                "delay_reason": reason,
                "delay_score": s.delay_risk_score,
                "predicted_delivery": s.predicted_delivery.isoformat() if s.predicted_delivery else None,
            })

        return {"delayed_shipments": analysis, "count": len(analysis)}

    @staticmethod
    def get_shipment_volume_trends(db: Session, days: int = 30):
        """Return shipment volume trends for the last N days."""
        start = datetime.now() - timedelta(days=days)
        results = db.query(
            func.date(models.Shipment.created_at).label("day"),
            func.count(models.Shipment.id).label("count")
        ).filter(models.Shipment.created_at >= start).group_by("day").all()

        return [{"date": str(r.day), "count": r.count} for r in results]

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
