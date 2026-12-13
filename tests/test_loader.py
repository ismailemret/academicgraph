"""Unit tests for the data loading, validation, and cleaning pipeline."""

import json
import tempfile
import unittest
from pathlib import Path

from scraper.cleaner import normalize_ascii_text, normalize_field
from src.loader import load_academicians, load_field_hierarchy, load_universities


class TestDataPipeline(unittest.TestCase):
    def test_universities_count_is_41(self) -> None:
        unis = load_universities("data/universities.json")
        self.assertEqual(len(unis), 41)

    def test_processed_dataset_loads_cleanly(self) -> None:
        records, report = load_academicians("data/processed/academicians.json", as_models=False, verbose=False)
        self.assertGreater(len(records), 1000)
        self.assertEqual(report.skipped_count, 0)
        for rec in records[:20]:
            self.assertNotIn("email", rec)
            self.assertNotIn("phone", rec)
            self.assertTrue(len(rec["fields"]) >= 1)

    def test_loader_reports_invalid_rows(self) -> None:
        # Invalid rows in the temporary input must be reflected in the report.
        sample = [
            {"id": "1", "name": "Valid User", "title": "Prof. Dr.", "university": "Bursa Technical University", "department": "CENG", "fields": ["Machine Learning"]},
            {"id": "2", "name": "", "university": "Bursa Technical University", "fields": ["AI"]},
            {"id": "3", "name": "No Fields User", "university": "Bursa Technical University", "fields": []},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(sample, tmp)
            tmp_path = tmp.name

        try:
            records, report = load_academicians(tmp_path, as_models=False, verbose=False)
            self.assertEqual(report.total_rows, 3)
            self.assertEqual(report.valid_count, 1)
            self.assertEqual(report.skipped_count, 2)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_normalization_and_hierarchy(self) -> None:
        self.assertEqual(normalize_ascii_text("Çağıl Öztürk"), "Cagil Ozturk")
        self.assertEqual(normalize_field("ml", {"ml": "Machine Learning"}), "Machine Learning")
        hierarchy = load_field_hierarchy("data/field_hierarchy.json")
        self.assertEqual(hierarchy.get("Deep Learning"), ["Machine Learning", "Artificial Intelligence"])


if __name__ == "__main__":
    unittest.main()