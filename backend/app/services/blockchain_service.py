import hashlib
import json
from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session

from ..models import models


class BlockchainService:
    @staticmethod
    def _hash_payload(payload: Dict[str, Any], previous_hash: Optional[str]) -> str:
        """Create a SHA256 hash from the payload and the previous hash."""
        payload_json = json.dumps(payload, sort_keys=True, default=str)
        base = (previous_hash or "") + payload_json + str(datetime.utcnow().timestamp())
        return hashlib.sha256(base.encode('utf-8')).hexdigest()

    @staticmethod
    def add_record(db: Session, shipment_id: str, payload: Dict[str, Any]) -> models.BlockchainRecord:
        """Create a new blockchain-style record for a shipment update."""
        # Fetch last record for this shipment
        last_record = (
            db.query(models.BlockchainRecord)
            .filter(models.BlockchainRecord.shipment_id == shipment_id)
            .order_by(models.BlockchainRecord.created_at.desc())
            .first()
        )

        previous_hash = last_record.current_hash if last_record else None
        current_hash = BlockchainService._hash_payload(payload, previous_hash)

        record = models.BlockchainRecord(
            shipment_id=shipment_id,
            previous_hash=previous_hash,
            current_hash=current_hash,
            payload=payload,
        )

        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def verify_chain(db: Session, shipment_id: str) -> Dict[str, Any]:
        """Verify that the blockchain chain for a shipment is intact."""
        records = (
            db.query(models.BlockchainRecord)
            .filter(models.BlockchainRecord.shipment_id == shipment_id)
            .order_by(models.BlockchainRecord.created_at.asc())
            .all()
        )

        valid = True
        issues = []
        prev_hash = None

        for idx, record in enumerate(records):
            computed_hash = BlockchainService._hash_payload(record.payload or {}, record.previous_hash)
            if computed_hash != record.current_hash:
                valid = False
                issues.append({
                    "index": idx,
                    "record_id": str(record.id),
                    "message": "Hash mismatch",
                    "expected": record.current_hash,
                    "computed": computed_hash,
                })

            if record.previous_hash != prev_hash:
                if idx != 0:
                    valid = False
                    issues.append({
                        "index": idx,
                        "record_id": str(record.id),
                        "message": "Previous hash chain broken",
                        "expected_previous_hash": prev_hash,
                        "actual_previous_hash": record.previous_hash,
                    })
            prev_hash = record.current_hash

        return {
            "shipment_id": shipment_id,
            "valid": valid,
            "record_count": len(records),
            "issues": issues,
        }
