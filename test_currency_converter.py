#!/usr/bin/env python3
"""
Comprehensive test suite for the Currency and Unit Converter.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock
import json
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from currency_converter import CurrencyConverter, UnitConverter, CLI


class TestUnitConverter:
    """Test suite for unit conversions."""

    # Length conversion tests
    def test_length_conversion_km_to_mi(self):
        """Test kilometer to mile conversion."""
        result = UnitConverter.convert_length(1, 'km', 'mi')
        assert abs(result - 0.621371) < 0.0001

    def test_length_conversion_m_to_ft(self):
        """Test meter to feet conversion."""
        result = UnitConverter.convert_length(1, 'm', 'ft')
        assert abs(result - 3.28084) < 0.0001

    def test_length_conversion_inch_to_cm(self):
        """Test inch to centimeter conversion."""
        result = UnitConverter.convert_length(1, 'in', 'cm')
        assert abs(result - 2.54) < 0.0001

    def test_length_conversion_yard_to_meter(self):
        """Test yard to meter conversion."""
        result = UnitConverter.convert_length(1, 'yd', 'm')
        assert abs(result - 0.9144) < 0.0001

    def test_length_conversion_invalid_unit(self):
        """Test that invalid unit raises ValueError."""
        with pytest.raises(ValueError):
            UnitConverter.convert_length(1, 'invalid', 'km')

    def test_length_conversion_same_unit(self):
        """Test conversion of same unit returns same value."""
        result = UnitConverter.convert_length(42, 'km', 'km')
        assert result == 42

    # Weight conversion tests
    def test_weight_conversion_kg_to_lb(self):
        """Test kilogram to pound conversion."""
        result = UnitConverter.convert_weight(1, 'kg', 'lb')
        assert abs(result - 2.20462) < 0.0001

    def test_weight_conversion_g_to_oz(self):
        """Test gram to ounce conversion."""
        result = UnitConverter.convert_weight(100, 'g', 'oz')
        assert abs(result - 3.527396) < 0.0001

    def test_weight_conversion_lb_to_g(self):
        """Test pound to gram conversion."""
        result = UnitConverter.convert_weight(1, 'lb', 'g')
        assert abs(result - 453.592) < 0.0001

    def test_weight_conversion_invalid_unit(self):
        """Test that invalid weight unit raises ValueError."""
        with pytest.raises(ValueError):
            UnitConverter.convert_weight(1, 'pounds', 'kg')

    def test_weight_conversion_same_unit(self):
        """Test conversion of same unit returns same value."""
        result = UnitConverter.convert_weight(123, 'mg', 'mg')
        assert result == 123

    # Temperature conversion tests
    def test_temperature_conversion_celsius_to_fahrenheit(self):
        """Test Celsius to Fahrenheit conversion."""
        result = UnitConverter.convert_temperature(0, 'c', 'f')
        assert abs(result - 32) < 0.0001

    def test_temperature_conversion_fahrenheit_to_celsius(self):
        """Test Fahrenheit to Celsius conversion."""
        result = UnitConverter.convert_temperature(32, 'f', 'c')
        assert abs(result - 0) < 0.0001

    def test_temperature_conversion_celsius_to_kelvin(self):
        """Test Celsius to Kelvin conversion."""
        result = UnitConverter.convert_temperature(0, 'c', 'k')
        assert abs(result - 273.15) < 0.0001

    def test_temperature_conversion_kelvin_to_celsius(self):
        """Test Kelvin to Celsius conversion."""
        result = UnitConverter.convert_temperature(273.15, 'k', 'c')
        assert abs(result - 0) < 0.0001

    def test_temperature_conversion_fahrenheit_to_kelvin(self):
        """Test Fahrenheit to Kelvin conversion."""
        result = UnitConverter.convert_temperature(212, 'f', 'k')
        assert abs(result - 373.15) < 0.0001

    def test_temperature_conversion_invalid_unit(self):
        """Test that invalid temperature unit raises ValueError."""
        with pytest.raises(ValueError):
            UnitConverter.convert_temperature(100, 'c', 'invalid')

    def test_temperature_conversion_same_unit(self):
        """Test conversion of same unit returns same value."""
        result = UnitConverter.convert_temperature(98.6, 'f', 'f')
        assert result == 98.6

    # Volume conversion tests
    def test_volume_conversion_l_to_gal(self):
        """Test liter to gallon conversion."""
        result = UnitConverter.convert_volume(1, 'l', 'gal')
        assert abs(result - 0.264172) < 0.0001

    def test_volume_conversion_ml_to_fl_oz(self):
        """Test milliliter to fluid ounce conversion."""
        result = UnitConverter.convert_volume(30, 'ml', 'fl_oz')
        assert abs(result - 1.01442) < 0.0001

    def test_volume_conversion_cup_to_ml(self):
        """Test cup to milliliter conversion."""
        result = UnitConverter.convert_volume(1, 'cup', 'ml')
        assert abs(result - 236.588) < 0.0001

    def test_volume_conversion_pint_to_l(self):
        """Test pint to liter conversion."""
        result = UnitConverter.convert_volume(2, 'pint', 'l')
        assert abs(result - 0.946352) < 0.0001

    def test_volume_conversion_invalid_unit(self):
        """Test that invalid volume unit raises ValueError."""
        with pytest.raises(ValueError):
            UnitConverter.convert_volume(1, 'l', 'invalid')

    def test_volume_conversion_same_unit(self):
        """Test conversion of same unit returns same value."""
        result = UnitConverter.convert_volume(500, 'ml', 'ml')
        assert result == 500


class TestCurrencyConverter:
    """Test suite for currency conversions."""

    def test_supported_currencies(self):
        """Test that currency converter has supported currencies."""
        converter = CurrencyConverter()
        assert 'USD' in converter.SUPPORTED_CURRENCIES
        assert 'EUR' in converter.SUPPORTED_CURRENCIES
        assert 'GBP' in converter.SUPPORTED_CURRENCIES
        assert len(converter.SUPPORTED_CURRENCIES) > 20

    def test_currency_converter_initialization(self):
        """Test currency converter initializes without errors."""
        converter = CurrencyConverter()
        assert converter.rates is None or isinstance(converter.rates, dict)

    @patch('currency_converter.urllib.request.urlopen')
    def test_currency_conversion_with_mock_rates(self, mock_urlopen):
        """Test currency conversion with mocked API response."""
        # Mock API response
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {
                'EUR': 0.92,
                'GBP': 0.79,
                'JPY': 148.5,
                'CAD': 1.36,
                'AUD': 1.53,
                'CHF': 0.88,
                'CNY': 7.24,
                'INR': 83.12,
            }
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        converter = CurrencyConverter()
        result = converter.convert(100, 'USD', 'EUR')

        assert result is not None
        assert abs(result - 92) < 0.01

    @patch('currency_converter.urllib.request.urlopen')
    def test_currency_conversion_inverse(self, mock_urlopen):
        """Test currency conversion in both directions."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {
                'EUR': 0.92,
                'GBP': 0.79,
            }
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        converter = CurrencyConverter()
        usd_to_eur = converter.convert(100, 'USD', 'EUR')
        eur_to_usd = converter.convert(usd_to_eur, 'EUR', 'USD')

        assert abs(eur_to_usd - 100) < 1  # Allow small rounding error

    @patch('currency_converter.urllib.request.urlopen')
    def test_currency_conversion_cross_currency(self, mock_urlopen):
        """Test conversion between non-USD currencies."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {
                'EUR': 0.92,
                'GBP': 0.79,
            }
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        converter = CurrencyConverter()
        result = converter.convert(100, 'EUR', 'GBP')

        assert result is not None
        assert result > 0

    def test_currency_conversion_invalid_currency(self):
        """Test that invalid currency raises ValueError."""
        converter = CurrencyConverter()
        with pytest.raises(ValueError):
            converter.convert(100, 'INVALID', 'USD')

    def test_currency_list(self):
        """Test listing currencies."""
        converter = CurrencyConverter()
        currencies = converter.list_currencies()
        assert isinstance(currencies, list)
        assert len(currencies) > 0
        assert currencies == sorted(currencies)

    @patch('currency_converter.urllib.request.urlopen')
    def test_api_failure_handling(self, mock_urlopen):
        """Test that API failure is handled gracefully."""
        # Clear cache file if it exists
        if CurrencyConverter.CACHE_FILE.exists():
            CurrencyConverter.CACHE_FILE.unlink()

        mock_urlopen.side_effect = Exception("Connection failed")

        converter = CurrencyConverter()
        result = converter.convert(100, 'USD', 'EUR')

        assert result is None


class TestCLI:
    """Test suite for CLI functionality."""

    def test_cli_initialization(self):
        """Test CLI initializes without errors."""
        cli = CLI()
        assert cli.currency_converter is not None
        assert cli.unit_converter is not None

    def test_format_result_integer(self):
        """Test formatting integer results."""
        cli = CLI()
        result = cli.format_result(100.0)
        assert result == "100"

    def test_format_result_decimal(self):
        """Test formatting decimal results."""
        cli = CLI()
        result = cli.format_result(123.456)
        assert result == "123.46"

    def test_format_result_trailing_zeros(self):
        """Test that trailing zeros are removed."""
        cli = CLI()
        result = cli.format_result(100.50)
        assert result == "100.5"

    def test_format_result_custom_precision(self):
        """Test formatting with custom precision."""
        cli = CLI()
        result = cli.format_result(123.456789, precision=4)
        assert result == "123.4568"

    @patch('currency_converter.urllib.request.urlopen')
    def test_currency_conversion_cli(self, mock_urlopen):
        """Test CLI currency conversion."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {'EUR': 0.92}
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        cli = CLI()

        # Create mock args
        args = MagicMock()
        args.amount = "100"
        args.from_currency = "usd"
        args.to_currency = "eur"

        result = cli.run_currency_conversion(args)
        assert result == 0

    @patch('currency_converter.urllib.request.urlopen')
    def test_currency_conversion_negative_amount(self, mock_urlopen):
        """Test that negative amounts are rejected."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {'EUR': 0.92}
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        cli = CLI()

        args = MagicMock()
        args.amount = "-100"
        args.from_currency = "USD"
        args.to_currency = "EUR"

        result = cli.run_currency_conversion(args)
        assert result == 1

    def test_unit_conversion_cli_length(self):
        """Test CLI unit conversion for length."""
        cli = CLI()

        args = MagicMock()
        args.type = "length"
        args.amount = "5"
        args.from_unit = "km"
        args.to_unit = "mi"

        result = cli.run_unit_conversion(args)
        assert result == 0

    def test_unit_conversion_cli_weight(self):
        """Test CLI unit conversion for weight."""
        cli = CLI()

        args = MagicMock()
        args.type = "weight"
        args.amount = "1"
        args.from_unit = "kg"
        args.to_unit = "lb"

        result = cli.run_unit_conversion(args)
        assert result == 0

    def test_unit_conversion_cli_temperature(self):
        """Test CLI unit conversion for temperature."""
        cli = CLI()

        args = MagicMock()
        args.type = "temperature"
        args.amount = "32"
        args.from_unit = "f"
        args.to_unit = "c"

        result = cli.run_unit_conversion(args)
        assert result == 0

    def test_unit_conversion_cli_volume(self):
        """Test CLI unit conversion for volume."""
        cli = CLI()

        args = MagicMock()
        args.type = "volume"
        args.amount = "1"
        args.from_unit = "l"
        args.to_unit = "gal"

        result = cli.run_unit_conversion(args)
        assert result == 0

    def test_unit_conversion_cli_negative_amount(self):
        """Test that negative amounts are rejected in unit conversion."""
        cli = CLI()

        args = MagicMock()
        args.type = "length"
        args.amount = "-10"
        args.from_unit = "km"
        args.to_unit = "mi"

        result = cli.run_unit_conversion(args)
        assert result == 1

    def test_unit_conversion_cli_invalid_type(self):
        """Test that invalid unit type is handled."""
        cli = CLI()

        args = MagicMock()
        args.type = "invalid_type"
        args.amount = "10"
        args.from_unit = "km"
        args.to_unit = "mi"

        result = cli.run_unit_conversion(args)
        assert result == 1

    def test_unit_conversion_cli_invalid_unit(self):
        """Test that invalid unit is handled."""
        cli = CLI()

        args = MagicMock()
        args.type = "length"
        args.amount = "10"
        args.from_unit = "invalid"
        args.to_unit = "km"

        result = cli.run_unit_conversion(args)
        assert result == 1


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_zero_amount_conversion(self):
        """Test converting zero amount."""
        result = UnitConverter.convert_length(0, 'km', 'mi')
        assert result == 0

    def test_very_large_amount(self):
        """Test converting very large amounts."""
        result = UnitConverter.convert_weight(1000000, 'mg', 'kg')
        assert abs(result - 1) < 0.0001

    def test_very_small_amount(self):
        """Test converting very small amounts."""
        result = UnitConverter.convert_length(0.000001, 'km', 'mm')
        assert abs(result - 1) < 0.00001

    def test_case_insensitive_units(self):
        """Test that unit conversions are case insensitive."""
        result1 = UnitConverter.convert_length(1, 'KM', 'MI')
        result2 = UnitConverter.convert_length(1, 'km', 'mi')
        result3 = UnitConverter.convert_length(1, 'Km', 'Mi')
        assert abs(result1 - result2) < 0.0001
        assert abs(result2 - result3) < 0.0001

    @patch('currency_converter.urllib.request.urlopen')
    def test_case_insensitive_currencies(self, mock_urlopen):
        """Test that currency conversions are case insensitive."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'rates': {'EUR': 0.92}
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        converter = CurrencyConverter()
        result1 = converter.convert(100, 'USD', 'EUR')
        result2 = converter.convert(100, 'usd', 'eur')
        result3 = converter.convert(100, 'UsD', 'EuR')

        assert result1 is not None
        assert abs(result1 - result2) < 0.01
        assert abs(result2 - result3) < 0.01


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
