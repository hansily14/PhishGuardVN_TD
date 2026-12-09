
"""Regression tests for PhishGuardVN.

Run:
    python -m pytest -v tests/test_audit_core.py
"""

import sqlite3
from unittest.mock import patch

import numpy as np
import pytest


# ==========================================================
# TEST 1: Database constraints and duplicate reports
# ==========================================================

def test_database_constraints_and_duplicates(tmp_path):
    from phishguard.database import initialize, connection

    path = tmp_path / "audit.db"
    initialize(path)

    with connection(path) as db:
        user_id = db.execute(
            """
            INSERT INTO users(username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            ("sample", "hash", "user")
        ).lastrowid

        db.execute(
            """
            INSERT INTO reports(
                user_id, target_type, target, description
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                "url",
                "https://example.com/",
                "Mẫu kiểm thử hợp lệ"
            )
        )

        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                """
                INSERT INTO reports(
                    user_id, target_type, target, description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    "url",
                    "https://example.com/",
                    "Trùng mục tiêu"
                )
            )


# ==========================================================
# TEST 2: Evaluate all six Social Engineering labels
# ==========================================================

def test_six_social_labels_evaluated_without_rule_hits():
    pytest.importorskip("tldextract")

    from phishguard.engine import Engine
    from phishguard.signals import LABELS

    class TextModel:
        classes_ = [0, 1]

        def predict_proba(self, x):
            return np.array([[0.2, 0.8]])

    class SeModel:
        classes_ = [0, 1]

        def predict_proba(self, x):
            return np.array([[0.3, 0.7]])

    engine = Engine.__new__(Engine)

    engine.text = TextModel()

    engine.se = {
        label: SeModel()
        for label in LABELS
    }

    engine.manifest = {
        "text_threshold": 0.5,
        "se_thresholds": {
            label: 0.5
            for label in LABELS
        },
        "se_support": {
            label: {"adequate_counts": True}
            for label in LABELS
        },
        "fusion": {
            "alpha": 1.0,
            "threshold": 0.5
        }
    }

    with patch(
        "phishguard.engine.extract_urls",
        return_value=[]
    ):
        result = engine.analyze(
            "Cuộc họp đã được dời sang chiều mai.",
            []
        )

    assert len(result["signals"]) == len(LABELS)

    assert all(
        signal["probability"] == pytest.approx(0.7)
        for signal in result["signals"]
    )

    assert all(
        signal["predicted"]
        for signal in result["signals"]
    )


# ==========================================================
# TEST 3: Risk Fusion with alpha = 1
# ==========================================================

def test_alpha_one_explained_and_url_still_evaluated():
    pytest.importorskip("tldextract")

    from phishguard.engine import Engine
    from phishguard.signals import LABELS

    class BinaryModel:
        classes_ = [0, 1]

        def predict_proba(self, x):
            return np.array([[0.8, 0.2]])

    class URLModel:
        classes_ = [0, 1]

        def predict_proba(self, x):
            return np.array([[0.01, 0.99]])

    class SeModel:
        classes_ = [0, 1]

        def predict_proba(self, x):
            return np.array([[0.9, 0.1]])

    engine = Engine.__new__(Engine)

    engine.text = BinaryModel()
    engine.url = URLModel()

    engine.se = {
        label: SeModel()
        for label in LABELS
    }

    engine.manifest = {
        "url_threshold": 0.4,
        "text_threshold": 0.5,
        "fusion": {
            "alpha": 1.0,
            "threshold": 0.5
        },
        "se_thresholds": {
            label: 0.5
            for label in LABELS
        },
        "se_support": {}
    }

    engine.explain = lambda frame: {
        "top_features": []
    }

    with patch(
        "phishguard.engine.feature_frame",
        return_value=object()
    ), patch(
        "phishguard.engine.extract_urls",
        return_value=["https://example.com/"]
    ):
        result = engine.analyze(
            "Hôm nay chúng ta họp lúc ba giờ.",
            []
        )

    assert result["mode"] == "fusion_proxy"

    assert result["risk_score"] == pytest.approx(0.2)

    assert result["p_url_phishing"] == pytest.approx(0.99)

    assert result["fusion_info"]["url_contribution"] == pytest.approx(0.0)

    assert result["fusion_info"]["url_contributes_to_score"] is False

    assert result["alert"] is False
