#!/usr/bin/env python3
"""
Universal Currency and Unit Converter CLI
A production-ready command-line tool for currency and unit conversions.
"""

import sys
import math
import json
import argparse
from typing import Dict, Tuple, Optional
from pathlib import Path
import urllib.request
import urllib.error
from datetime import datetime, timedelta


class CurrencyConverter:
    """Handle currency conversions with caching and API fallback."""

    CACHE_FILE = Path(__file__).parent / ".currency_cache.json"
    CACHE_DURATION = 3600  # 1 hour in seconds

    SUPPORTED_CURRENCIES = {
        'USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD',
        'CNY', 'INR', 'MXN', 'BRL', 'ZAR', 'SEK', 'NOK', 'DKK',
        'SGD', 'HKD', 'KRW', 'MYR', 'THB', 'PHP', 'IDR', 'VND',
        'AED', 'SAR', 'ILS', 'TRY', 'RUB', 'CZK', 'HUF', 'PLN'
    }

    def __init__(self):
        self.rates = None
        self.last_update = None
        self._load_cache()

    def _load_cache(self) -> None:
        """Load cached exchange rates if available and not expired."""
        if not self.CACHE_FILE.exists():
            return

        try:
            with open(self.CACHE_FILE, 'r') as f:
                data = json.load(f)
                timestamp = datetime.fromisoformat(data['timestamp'])
                if timedelta(0) <= datetime.now() - timestamp < timedelta(seconds=self.CACHE_DURATION):
                    self.rates = data['rates']
                    self.last_update = timestamp
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            pass

    def _save_cache(self) -> None:
        """Save current rates to cache."""
        if self.rates:
            cache_data = {
                'timestamp': datetime.now().isoformat(),
                'rates': self.rates
            }
            try:
                with open(self.CACHE_FILE, 'w') as f:
                    json.dump(cache_data, f)
            except IOError:
                pass  # Silently fail if we can't write cache

    def _fetch_rates(self) -> bool:
        """Fetch current exchange rates from API. Returns True on success."""
        try:
            # Using exchangerate-api.com free tier (1500 requests/month, USD base)
            url = "https://api.exchangerate-api.com/v4/latest/USD"
            with urllib.request.urlopen(url, timeout=5) as response:
                data = json.loads(response.read().decode())
                if isinstance(data, dict) and isinstance(data.get('rates'), dict) and data['rates']:
                    self.rates = data['rates']
                    self.last_update = datetime.now()
                    self._save_cache()
                    return True
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, Exception):
            pass
        return False

    def get_rates(self) -> Optional[Dict[str, float]]:
        """Get exchange rates, fetching from API if necessary."""
        if (self.rates is None or self.last_update is None or
                not timedelta(0) <= datetime.now() - self.last_update < timedelta(seconds=self.CACHE_DURATION)):
            if not self._fetch_rates():
                return None
        return self.rates

    def convert(self, amount: float, from_currency: str, to_currency: str) -> Optional[float]:
        """
        Convert between two currencies.
        Returns the converted amount or None if conversion fails.
        """
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        # Validate currencies
        if from_currency not in self.SUPPORTED_CURRENCIES:
            raise ValueError(f"Unsupported currency: {from_currency}")
        if to_currency not in self.SUPPORTED_CURRENCIES:
            raise ValueError(f"Unsupported currency: {to_currency}")

        if from_currency == to_currency:
            return amount

        rates = self.get_rates()
        if not isinstance(rates, dict):
            return None

        # USD is the base and need not be included in the response.
        source = 1 if from_currency == 'USD' else rates.get(from_currency)
        target = 1 if to_currency == 'USD' else rates.get(to_currency)
        try:
            for rate in (source, target):
                if type(rate) not in (int, float) or not math.isfinite(rate) or rate <= 0:
                    return None
            result = amount / source * target
        except OverflowError:
            return None
        return result if math.isfinite(result) else None

    def list_currencies(self) -> list:
        """Return sorted list of supported currencies."""
        return sorted(self.SUPPORTED_CURRENCIES)


class UnitConverter:
    """Handle unit conversions."""

    # Conversion factors to base units
    LENGTH_CONVERSIONS = {
        'mm': 0.001,
        'cm': 0.01,
        'm': 1,
        'km': 1000,
        'in': 0.0254,
        'ft': 0.3048,
        'yd': 0.9144,
        'mi': 1609.34
    }

    WEIGHT_CONVERSIONS = {
        'mg': 0.001,
        'g': 1,
        'kg': 1000,
        'oz': 28.3495,
        'lb': 453.592
    }

    TEMPERATURE_CONVERSIONS = {
        'c': 'celsius',
        'f': 'fahrenheit',
        'k': 'kelvin'
    }

    VOLUME_CONVERSIONS = {
        'ml': 1,
        'l': 1000,
        'fl_oz': 29.5735,
        'cup': 236.588,
        'pint': 473.176,
        'gal': 3785.41
    }

    @staticmethod
    def convert_length(amount: float, from_unit: str, to_unit: str) -> float:
        """Convert between length units."""
        from_unit = from_unit.lower()
        to_unit = to_unit.lower()

        if from_unit not in UnitConverter.LENGTH_CONVERSIONS:
            raise ValueError(f"Unsupported length unit: {from_unit}")
        if to_unit not in UnitConverter.LENGTH_CONVERSIONS:
            raise ValueError(f"Unsupported length unit: {to_unit}")

        # Convert to meters
        meters = amount * UnitConverter.LENGTH_CONVERSIONS[from_unit]
        # Convert from meters
        return meters / UnitConverter.LENGTH_CONVERSIONS[to_unit]

    @staticmethod
    def convert_weight(amount: float, from_unit: str, to_unit: str) -> float:
        """Convert between weight units."""
        from_unit = from_unit.lower()
        to_unit = to_unit.lower()

        if from_unit not in UnitConverter.WEIGHT_CONVERSIONS:
            raise ValueError(f"Unsupported weight unit: {from_unit}")
        if to_unit not in UnitConverter.WEIGHT_CONVERSIONS:
            raise ValueError(f"Unsupported weight unit: {to_unit}")

        # Convert to grams
        grams = amount * UnitConverter.WEIGHT_CONVERSIONS[from_unit]
        # Convert from grams
        return grams / UnitConverter.WEIGHT_CONVERSIONS[to_unit]

    @staticmethod
    def convert_temperature(amount: float, from_unit: str, to_unit: str) -> float:
        """Convert between temperature units."""
        from_unit = from_unit.lower()
        to_unit = to_unit.lower()

        valid_units = {'c', 'f', 'k'}
        if from_unit not in valid_units:
            raise ValueError(f"Unsupported temperature unit: {from_unit}")
        if to_unit not in valid_units:
            raise ValueError(f"Unsupported temperature unit: {to_unit}")

        # Convert to Celsius first
        if from_unit == 'f':
            celsius = (amount - 32) * 5 / 9
        elif from_unit == 'k':
            celsius = amount - 273.15
        else:
            celsius = amount

        # Convert from Celsius
        if to_unit == 'f':
            return celsius * 9 / 5 + 32
        elif to_unit == 'k':
            return celsius + 273.15
        else:
            return celsius

    @staticmethod
    def convert_volume(amount: float, from_unit: str, to_unit: str) -> float:
        """Convert between volume units."""
        from_unit = from_unit.lower()
        to_unit = to_unit.lower()

        if from_unit not in UnitConverter.VOLUME_CONVERSIONS:
            raise ValueError(f"Unsupported volume unit: {from_unit}")
        if to_unit not in UnitConverter.VOLUME_CONVERSIONS:
            raise ValueError(f"Unsupported volume unit: {to_unit}")

        # Convert to milliliters
        ml = amount * UnitConverter.VOLUME_CONVERSIONS[from_unit]
        # Convert from milliliters
        return ml / UnitConverter.VOLUME_CONVERSIONS[to_unit]


class CLI:
    """Command-line interface for the converter."""

    def __init__(self):
        self.currency_converter = CurrencyConverter()
        self.unit_converter = UnitConverter()

    def format_result(self, amount: float, precision: int = 2) -> str:
        """Format a number for display."""
        if amount == int(amount):
            return str(int(amount))
        return f"{amount:.{precision}f}".rstrip('0').rstrip('.')

    def run_currency_conversion(self, args) -> int:
        """Execute currency conversion."""
        try:
            amount = float(args.amount)
            if amount < 0:
                print("Error: Amount must be positive", file=sys.stderr)
                return 1

            result = self.currency_converter.convert(amount, args.from_currency, args.to_currency)

            if result is None:
                print("Error: Could not fetch exchange rates. Check your internet connection.",
                      file=sys.stderr)
                return 1

            formatted = self.format_result(result)
            update_status = ""
            if self.currency_converter.last_update:
                update_status = f" (rates updated: {self.currency_converter.last_update.strftime('%Y-%m-%d %H:%M:%S')})"

            print(f"{self.format_result(amount)} {args.from_currency.upper()} = {formatted} {args.to_currency.upper()}{update_status}")
            return 0

        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    def run_unit_conversion(self, args) -> int:
        """Execute unit conversion."""
        try:
            amount = float(args.amount)
            if amount < 0:
                print("Error: Amount must be positive", file=sys.stderr)
                return 1

            unit_type = args.type.lower()

            if unit_type == 'length':
                result = self.unit_converter.convert_length(amount, args.from_unit, args.to_unit)
            elif unit_type == 'weight':
                result = self.unit_converter.convert_weight(amount, args.from_unit, args.to_unit)
            elif unit_type == 'temperature':
                result = self.unit_converter.convert_temperature(amount, args.from_unit, args.to_unit)
            elif unit_type == 'volume':
                result = self.unit_converter.convert_volume(amount, args.from_unit, args.to_unit)
            else:
                print(f"Error: Unknown unit type: {unit_type}", file=sys.stderr)
                return 1

            print(f"{self.format_result(amount)} {args.from_unit} = {self.format_result(result)} {args.to_unit}")
            return 0

        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    def run_interactive(self) -> int:
        """Run interactive mode."""
        print("=== Universal Currency & Unit Converter ===")
        print("Enter 'help' for commands, 'exit' to quit\n")

        while True:
            try:
                user_input = input("> ").strip()

                if not user_input:
                    continue

                if user_input.lower() == 'exit':
                    print("Goodbye!")
                    return 0

                if user_input.lower() == 'help':
                    self.print_interactive_help()
                    continue

                # Parse interactive command
                parts = user_input.split()
                if len(parts) < 3:
                    print("Invalid command. Enter 'help' for usage.")
                    continue

                if parts[0].lower() == 'currency':
                    if len(parts) < 4:
                        print("Usage: currency <amount> <from> <to>")
                        continue

                    try:
                        amount = float(parts[1])
                        from_curr = parts[2].upper()
                        to_curr = parts[3].upper()
                        result = self.currency_converter.convert(amount, from_curr, to_curr)

                        if result is None:
                            print("Could not fetch rates. Check your connection.")
                        else:
                            formatted = self.format_result(result)
                            print(f"→ {self.format_result(amount)} {from_curr} = {formatted} {to_curr}")
                    except ValueError:
                        print("Invalid amount. Please enter a number.")

                elif parts[0].lower() == 'unit':
                    if len(parts) < 5:
                        print("Usage: unit <type> <amount> <from> <to>")
                        print("Types: length, weight, temperature, volume")
                        continue

                    try:
                        unit_type = parts[1].lower()
                        amount = float(parts[2])
                        from_unit = parts[3].lower()
                        to_unit = parts[4].lower()

                        if unit_type == 'length':
                            result = self.unit_converter.convert_length(amount, from_unit, to_unit)
                        elif unit_type == 'weight':
                            result = self.unit_converter.convert_weight(amount, from_unit, to_unit)
                        elif unit_type == 'temperature':
                            result = self.unit_converter.convert_temperature(amount, from_unit, to_unit)
                        elif unit_type == 'volume':
                            result = self.unit_converter.convert_volume(amount, from_unit, to_unit)
                        else:
                            print(f"Unknown type: {unit_type}")
                            continue

                        formatted = self.format_result(result)
                        print(f"→ {self.format_result(amount)} {from_unit} = {formatted} {to_unit}")
                    except ValueError as e:
                        print(f"Error: {e}")

                else:
                    print("Unknown command. Enter 'help' for usage.")

            except KeyboardInterrupt:
                print("\nGoodbye!")
                return 0
            except Exception as e:
                print(f"Error: {e}")

    def print_interactive_help(self) -> None:
        """Print help for interactive mode."""
        print("""
Commands:
  currency <amount> <from> <to>    Convert currencies
  unit <type> <amount> <from> <to> Convert units

Examples:
  currency 100 USD EUR
  unit length 5 km mi
  unit temperature 32 f c

Type 'exit' to quit
""")


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Universal Currency & Unit Converter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Currency conversion
  %(prog)s currency 100 USD EUR
  %(prog)s currency 50 GBP JPY

  # Unit conversions
  %(prog)s unit length 5 km mi
  %(prog)s unit weight 10 kg lb
  %(prog)s unit temperature 32 f c
  %(prog)s unit volume 1 l gal

  # List currencies
  %(prog)s list currencies

  # Interactive mode (no arguments)
  %(prog)s
        """)

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Currency command
    currency_parser = subparsers.add_parser('currency', help='Convert between currencies')
    currency_parser.add_argument('amount', type=str, help='Amount to convert')
    currency_parser.add_argument('from_currency', help='Source currency (e.g., USD)')
    currency_parser.add_argument('to_currency', help='Target currency (e.g., EUR)')

    # Unit command
    unit_parser = subparsers.add_parser('unit', help='Convert between units')
    unit_parser.add_argument('type', choices=['length', 'weight', 'temperature', 'volume'],
                            help='Type of conversion')
    unit_parser.add_argument('amount', type=str, help='Amount to convert')
    unit_parser.add_argument('from_unit', help='Source unit')
    unit_parser.add_argument('to_unit', help='Target unit')

    # List command
    list_parser = subparsers.add_parser('list', help='List supported values')
    list_parser.add_argument('item', choices=['currencies', 'units'], help='What to list')

    args = parser.parse_args()
    cli = CLI()

    # Interactive mode if no command specified
    if args.command is None:
        return cli.run_interactive()

    # Execute specific command
    if args.command == 'currency':
        return cli.run_currency_conversion(args)

    elif args.command == 'unit':
        return cli.run_unit_conversion(args)

    elif args.command == 'list':
        if args.item == 'currencies':
            currencies = cli.currency_converter.list_currencies()
            print("Supported currencies:")
            for i, curr in enumerate(currencies, 1):
                if i % 6 == 0:
                    print(curr)
                else:
                    print(curr, end='  ')
            if len(currencies) % 6 != 0:
                print()
            return 0
        elif args.item == 'units':
            print("Supported unit types:")
            print("  length:      mm, cm, m, km, in, ft, yd, mi")
            print("  weight:      mg, g, kg, oz, lb")
            print("  temperature: c, f, k")
            print("  volume:      ml, l, fl_oz, cup, pint, gal")
            return 0

    return 0


if __name__ == '__main__':
    sys.exit(main())
