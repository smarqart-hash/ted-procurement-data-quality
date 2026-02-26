"""Tests fuer TED-Fulltext-Client."""
from unittest.mock import MagicMock, patch

import pytest

from scripts.enrichment.ted_fulltext import (
    check_framework_agreement,
    extract_notice_text,
    fetch_notice_detail,
    fetch_notices_batch,
)


class TestFetchNoticeDetail:
    """Einzelne Notice von TED API abrufen."""

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_json_on_success(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "ND": "2021-OJS-123",
            "description": [{"text": "Bauarbeiten"}],
        }
        mock_get.return_value = mock_resp

        result = fetch_notice_detail("2021-OJS-123")
        assert result["ND"] == "2021-OJS-123"

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_none_on_404(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        result = fetch_notice_detail("nonexistent")
        assert result is None

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_none_on_timeout(self, mock_get):
        import requests as req

        mock_get.side_effect = req.Timeout("timeout")

        result = fetch_notice_detail("2021-OJS-123")
        assert result is None


class TestExtractNoticeText:
    """Text aus Notice-JSON extrahieren."""

    def test_extracts_description_and_title(self):
        notice = {
            "title": [{"text": "Neubau Schule"}],
            "description": [{"text": "Bauarbeiten fuer Schulneubau"}],
            "lots": [
                {"description": [{"text": "Los 1: Rohbau"}]},
                {"description": [{"text": "Los 2: Elektro"}]},
            ],
        }
        text = extract_notice_text(notice)
        assert "Neubau Schule" in text
        assert "Bauarbeiten fuer Schulneubau" in text
        assert "Rohbau" in text

    def test_handles_missing_fields(self):
        notice = {"ND": "test-123"}
        text = extract_notice_text(notice)
        assert isinstance(text, str)


class TestCheckFrameworkAgreement:
    """Rahmenvertrags-Erkennung in Notice-Texten."""

    def test_detects_rahmenvereinbarung(self):
        notice = {
            "description": [{"text": "Rahmenvereinbarung fuer Bauleistungen"}],
        }
        assert check_framework_agreement(notice) is True

    def test_detects_framework_agreement(self):
        notice = {
            "description": [{"text": "Framework agreement for construction"}],
        }
        assert check_framework_agreement(notice) is True

    def test_returns_false_for_normal_notice(self):
        notice = {
            "description": [{"text": "Neubau einer Grundschule"}],
        }
        assert check_framework_agreement(notice) is False

    def test_handles_empty_notice(self):
        assert check_framework_agreement({}) is False


class TestFetchNoticesBatch:
    """Batch-Abruf mehrerer Notices."""

    @patch("scripts.enrichment.ted_fulltext.fetch_notice_detail")
    def test_returns_dict_of_results(self, mock_fetch):
        mock_fetch.side_effect = [
            {"ND": "a", "description": []},
            None,  # 404
            {"ND": "c", "description": []},
        ]
        result = fetch_notices_batch(["a", "b", "c"], delay=0)
        assert len(result) == 2
        assert "a" in result
        assert "b" not in result
        assert "c" in result
