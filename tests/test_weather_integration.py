"""
Comprehensive tests for weather integration module
"""

import unittest
import sys
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import tempfile
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.weather_integration import (
    WeatherData,
    WeatherAPIBase,
    WeatherAPIManager,
    convert_units
)
from modules.weather_integration.open_meteo_api import OpenMeteoAPI
from modules.weather_integration.nasa_power_api import NASAPowerAPI
from modules.weather_integration.weather_analyzer import WeatherAnalyzer, WeatherStatistics
from modules.weather_integration.tmy_generator import TMYGenerator


class TestWeatherData(unittest.TestCase):
    """Test WeatherData dataclass"""

    def test_weather_data_creation(self):
        """Test creating WeatherData instance"""
        timestamp = datetime.now()
        data = WeatherData(
            timestamp=timestamp,
            latitude=28.6139,
            longitude=77.2090,
            ghi=800.0,
            ambient_temp=25.0,
            wind_speed=3.5,
            source="Test"
        )

        self.assertEqual(data.timestamp, timestamp)
        self.assertEqual(data.latitude, 28.6139)
        self.assertEqual(data.longitude, 77.2090)
        self.assertEqual(data.ghi, 800.0)
        self.assertEqual(data.ambient_temp, 25.0)
        self.assertEqual(data.source, "Test")

    def test_weather_data_to_dict(self):
        """Test converting WeatherData to dictionary"""
        timestamp = datetime.now()
        data = WeatherData(
            timestamp=timestamp,
            latitude=28.6139,
            longitude=77.2090,
            ghi=800.0,
            source="Test"
        )

        data_dict = data.to_dict()

        self.assertIsInstance(data_dict, dict)
        self.assertEqual(data_dict['latitude'], 28.6139)
        self.assertEqual(data_dict['ghi'], 800.0)
        self.assertEqual(data_dict['source'], "Test")

    def test_weather_data_from_dict(self):
        """Test creating WeatherData from dictionary"""
        timestamp = datetime.now()
        data_dict = {
            'timestamp': timestamp.isoformat(),
            'latitude': 28.6139,
            'longitude': 77.2090,
            'ghi': 800.0,
            'source': "Test"
        }

        data = WeatherData.from_dict(data_dict)

        self.assertIsInstance(data, WeatherData)
        self.assertEqual(data.latitude, 28.6139)
        self.assertEqual(data.ghi, 800.0)


class TestWeatherAPIManager(unittest.TestCase):
    """Test WeatherAPIManager"""

    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.manager = WeatherAPIManager(cache_dir=self.temp_dir)

    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir)

    def test_add_api(self):
        """Test adding API to manager"""
        mock_api = Mock(spec=WeatherAPIBase)
        self.manager.add_api(mock_api)

        self.assertEqual(len(self.manager.apis), 1)
        self.assertEqual(self.manager.apis[0], mock_api)

    def test_get_current_weather_failover(self):
        """Test automatic failover when first API fails"""
        # Create mock APIs
        mock_api1 = Mock(spec=WeatherAPIBase)
        mock_api1.get_current_weather = Mock(side_effect=Exception("API 1 failed"))

        mock_api2 = Mock(spec=WeatherAPIBase)
        test_data = WeatherData(
            timestamp=datetime.now(),
            latitude=28.6139,
            longitude=77.2090,
            ghi=800.0,
            source="API 2"
        )
        mock_api2.get_current_weather = Mock(return_value=test_data)

        # Add APIs
        self.manager.add_api(mock_api1)
        self.manager.add_api(mock_api2)

        # Test failover
        result = self.manager.get_current_weather(28.6139, 77.2090)

        self.assertIsNotNone(result)
        self.assertEqual(result.source, "API 2")
        mock_api1.get_current_weather.assert_called_once()
        mock_api2.get_current_weather.assert_called_once()


class TestUnitConversions(unittest.TestCase):
    """Test unit conversion functions"""

    def test_temperature_conversions(self):
        """Test temperature unit conversions"""
        # Celsius to Fahrenheit
        self.assertAlmostEqual(convert_units(0, 'C', 'F'), 32.0)
        self.assertAlmostEqual(convert_units(100, 'C', 'F'), 212.0)

        # Fahrenheit to Celsius
        self.assertAlmostEqual(convert_units(32, 'F', 'C'), 0.0)
        self.assertAlmostEqual(convert_units(212, 'F', 'C'), 100.0)

        # Kelvin to Celsius
        self.assertAlmostEqual(convert_units(273.15, 'K', 'C'), 0.0)

    def test_speed_conversions(self):
        """Test speed unit conversions"""
        # m/s to km/h
        self.assertAlmostEqual(convert_units(10, 'm/s', 'km/h'), 36.0)

        # km/h to m/s
        self.assertAlmostEqual(convert_units(36, 'km/h', 'm/s'), 10.0)

    def test_same_unit(self):
        """Test conversion with same units"""
        self.assertEqual(convert_units(100, 'C', 'C'), 100)
        self.assertEqual(convert_units(50, 'm/s', 'm/s'), 50)


class TestWeatherAnalyzer(unittest.TestCase):
    """Test WeatherAnalyzer"""

    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = WeatherAnalyzer()
        self.sample_data = self._create_sample_data()

    def _create_sample_data(self):
        """Create sample weather data for testing"""
        data = []
        start_date = datetime(2023, 1, 1)

        for i in range(365):
            timestamp = start_date + timedelta(days=i)
            data.append(WeatherData(
                timestamp=timestamp,
                latitude=28.6139,
                longitude=77.2090,
                ghi=800.0 + i * 0.5,
                dni=600.0,
                dhi=200.0,
                ambient_temp=25.0 + i * 0.01,
                wind_speed=3.5,
                humidity=60.0,
                rainfall=0.5 if i % 10 == 0 else 0,
                source="Test"
            ))

        return data

    def test_analyze_data(self):
        """Test comprehensive data analysis"""
        stats = self.analyzer.analyze_data(self.sample_data)

        self.assertIsInstance(stats, WeatherStatistics)
        self.assertIsNotNone(stats.avg_ghi)
        self.assertIsNotNone(stats.avg_temp)
        self.assertEqual(stats.total_days, 365)
        self.assertGreater(stats.data_completeness, 0.99)

    def test_calculate_sunshine_statistics(self):
        """Test sunshine statistics calculation"""
        sunshine_stats = self.analyzer.calculate_sunshine_statistics(self.sample_data)

        self.assertIn('sunshine_days', sunshine_stats)
        self.assertIn('avg_peak_sun_hours', sunshine_stats)
        self.assertIn('sunshine_hours_per_year', sunshine_stats)

        self.assertGreater(sunshine_stats['sunshine_days'], 0)
        self.assertGreater(sunshine_stats['avg_peak_sun_hours'], 0)

    def test_calculate_temperature_impact(self):
        """Test temperature impact calculation"""
        temp_impact = self.analyzer.calculate_temperature_impact(self.sample_data)

        self.assertIn('avg_efficiency_loss', temp_impact)
        self.assertIn('max_efficiency_loss', temp_impact)
        self.assertIn('min_efficiency_loss', temp_impact)

    def test_estimate_soiling_factor(self):
        """Test soiling factor estimation"""
        soiling = self.analyzer.estimate_soiling_factor(self.sample_data)

        self.assertIn('estimated_soiling_loss', soiling)
        self.assertIn('avg_days_between_rain', soiling)
        self.assertIn('cleaning_frequency', soiling)

        self.assertGreater(soiling['estimated_soiling_loss'], 0)

    def test_analyze_seasonal_variation(self):
        """Test seasonal variation analysis"""
        seasonal = self.analyzer.analyze_seasonal_variation(self.sample_data)

        self.assertIsInstance(seasonal, dict)
        # Should have data for all seasons
        self.assertGreater(len(seasonal), 0)

    def test_empty_data(self):
        """Test analysis with empty data"""
        stats = self.analyzer.analyze_data([])

        self.assertEqual(stats.total_days, 0)
        self.assertIsNone(stats.avg_ghi)


class TestTMYGenerator(unittest.TestCase):
    """Test TMY Generator"""

    def setUp(self):
        """Set up test fixtures"""
        self.tmy_gen = TMYGenerator()
        self.multi_year_data = self._create_multi_year_data()

    def _create_multi_year_data(self):
        """Create multi-year sample data"""
        data = []

        for year in [2020, 2021, 2022]:
            for month in range(1, 13):
                for day in range(1, 28):  # Simplified to 27 days per month
                    timestamp = datetime(year, month, day)
                    data.append(WeatherData(
                        timestamp=timestamp,
                        latitude=28.6139,
                        longitude=77.2090,
                        ghi=800.0 + month * 10,
                        ambient_temp=20.0 + month * 2,
                        wind_speed=3.5,
                        humidity=60.0,
                        source="Test"
                    ))

        return data

    def test_generate_tmy_sandia(self):
        """Test TMY generation using Sandia method"""
        tmy_data = self.tmy_gen.generate_tmy(self.multi_year_data, method='sandia')

        self.assertIsInstance(tmy_data, list)
        self.assertGreater(len(tmy_data), 0)

        # TMY should have approximately one year of data
        self.assertLess(len(tmy_data), len(self.multi_year_data))

    def test_generate_tmy_simple(self):
        """Test TMY generation using simple method"""
        tmy_data = self.tmy_gen.generate_tmy(self.multi_year_data, method='simple')

        self.assertIsInstance(tmy_data, list)
        self.assertGreater(len(tmy_data), 0)

    def test_tmy_single_year_warning(self):
        """Test TMY generation with single year (should warn)"""
        single_year_data = [d for d in self.multi_year_data if d.timestamp.year == 2020]

        tmy_data = self.tmy_gen.generate_tmy(single_year_data)

        # Should return original data with warning
        self.assertEqual(len(tmy_data), len(single_year_data))

    def test_analyze_tmy_quality(self):
        """Test TMY quality analysis"""
        tmy_data = self.tmy_gen.generate_tmy(self.multi_year_data)

        if len(tmy_data) > 0:
            quality = self.tmy_gen.analyze_tmy_quality(tmy_data, self.multi_year_data)

            self.assertIsInstance(quality, dict)

            # Check that quality metrics are calculated
            if 'ghi' in quality:
                self.assertIn('tmy_mean', quality['ghi'])
                self.assertIn('historical_mean', quality['ghi'])
                self.assertIn('mean_difference_pct', quality['ghi'])


class TestModuleTemperatureCalculation(unittest.TestCase):
    """Test module temperature calculations"""

    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.api = OpenMeteoAPI(cache_dir=self.temp_dir)

    def tearDown(self):
        """Clean up"""
        shutil.rmtree(self.temp_dir)

    def test_calculate_module_temperature(self):
        """Test module temperature calculation"""
        # Test under standard conditions
        ambient = 25.0
        ghi = 1000.0
        wind = 1.0

        module_temp = self.api.calculate_module_temperature(ambient, ghi, wind)

        # Module temp should be higher than ambient at high irradiance
        self.assertGreater(module_temp, ambient)

    def test_module_temp_with_wind_cooling(self):
        """Test that higher wind speed reduces module temperature"""
        ambient = 25.0
        ghi = 1000.0

        temp_low_wind = self.api.calculate_module_temperature(ambient, ghi, wind_speed=1.0)
        temp_high_wind = self.api.calculate_module_temperature(ambient, ghi, wind_speed=5.0)

        # Higher wind should result in lower module temperature
        self.assertLess(temp_high_wind, temp_low_wind)

    def test_module_temp_with_low_irradiance(self):
        """Test module temperature at low irradiance"""
        ambient = 25.0
        ghi = 200.0
        wind = 1.0

        module_temp = self.api.calculate_module_temperature(ambient, ghi, wind)

        # At low irradiance, module temp should be close to ambient
        self.assertLess(abs(module_temp - ambient), 10)


class TestCaching(unittest.TestCase):
    """Test caching functionality"""

    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.api = OpenMeteoAPI(cache_dir=self.temp_dir)

    def tearDown(self):
        """Clean up"""
        shutil.rmtree(self.temp_dir)

    def test_cache_key_generation(self):
        """Test cache key generation"""
        key1 = self.api._get_cache_key("test", 28.6139, 77.2090)
        key2 = self.api._get_cache_key("test", 28.6139, 77.2090)
        key3 = self.api._get_cache_key("test", 28.6140, 77.2090)

        # Same inputs should generate same key
        self.assertEqual(key1, key2)

        # Different inputs should generate different keys
        self.assertNotEqual(key1, key3)

    def test_cache_write_and_read(self):
        """Test writing to and reading from cache"""
        cache_key = "test_key"
        test_data = {'value': 123, 'text': 'test'}

        # Write to cache
        self.api._write_cache(cache_key, test_data)

        # Read from cache
        cached_data = self.api._read_cache(cache_key, max_age_hours=24)

        self.assertIsNotNone(cached_data)
        self.assertEqual(cached_data['value'], 123)
        self.assertEqual(cached_data['text'], 'test')

    def test_cache_expiration(self):
        """Test cache expiration"""
        cache_key = "test_key"
        test_data = {'value': 123}

        # Write to cache
        self.api._write_cache(cache_key, test_data)

        # Try to read with very short max age (should expire)
        cached_data = self.api._read_cache(cache_key, max_age_hours=0.0000001)

        # Cache should be expired
        self.assertIsNone(cached_data)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherData))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAPIManager))
    suite.addTests(loader.loadTestsFromTestCase(TestUnitConversions))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestTMYGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestModuleTemperatureCalculation))
    suite.addTests(loader.loadTestsFromTestCase(TestCaching))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
