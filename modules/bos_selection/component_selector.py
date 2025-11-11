"""Component selection for BOS."""

from typing import Dict, Any, List
import pandas as pd


class ComponentSelector:
    """Select optimal components for solar system."""

    def __init__(self):
        """Initialize component selector."""
        self.modules_db = self._init_modules_db()
        self.inverters_db = self._init_inverters_db()

    def _init_modules_db(self) -> pd.DataFrame:
        """Initialize modules database."""
        return pd.DataFrame([
            {
                'manufacturer': 'Trina Solar',
                'model': 'TSM-540-DE19',
                'power_wp': 540,
                'efficiency': 20.9,
                'voc': 49.7,
                'isc': 13.85,
                'cost': 9720
            },
            {
                'manufacturer': 'JinkoSolar',
                'model': 'JKM-545M-7RL4',
                'power_wp': 545,
                'efficiency': 21.1,
                'voc': 49.85,
                'isc': 13.92,
                'cost': 9810
            }
        ])

    def _init_inverters_db(self) -> pd.DataFrame:
        """Initialize inverters database."""
        return pd.DataFrame([
            {
                'manufacturer': 'Sungrow',
                'model': 'SG110CX',
                'power_kw': 110,
                'efficiency': 98.5,
                'mppt': 10,
                'cost': 330000
            },
            {
                'manufacturer': 'Huawei',
                'model': 'SUN2000-100KTL',
                'power_kw': 100,
                'efficiency': 98.65,
                'mppt': 9,
                'cost': 320000
            }
        ])

    def select_module(self, capacity_kw: float) -> Dict[str, Any]:
        """Select optimal module."""
        # Select highest efficiency module
        best_module = self.modules_db.loc[
            self.modules_db['efficiency'].idxmax()
        ]

        num_modules = int((capacity_kw * 1000) / best_module['power_wp'])

        return {
            'module': best_module.to_dict(),
            'quantity': num_modules,
            'total_capacity_kw': (num_modules * best_module['power_wp']) / 1000,
            'total_cost': num_modules * best_module['cost']
        }

    def select_inverter(
        self,
        dc_capacity_kw: float,
        dc_ac_ratio: float = 1.25
    ) -> Dict[str, Any]:
        """Select optimal inverter."""
        ac_capacity_kw = dc_capacity_kw / dc_ac_ratio

        # Find suitable inverter
        suitable = self.inverters_db[
            self.inverters_db['power_kw'] <= ac_capacity_kw * 1.1
        ]

        if len(suitable) > 0:
            best_inverter = suitable.loc[suitable['efficiency'].idxmax()]
        else:
            best_inverter = self.inverters_db.iloc[0]

        num_inverters = int(np.ceil(ac_capacity_kw / best_inverter['power_kw']))

        return {
            'inverter': best_inverter.to_dict(),
            'quantity': num_inverters,
            'total_capacity_kw': num_inverters * best_inverter['power_kw'],
            'total_cost': num_inverters * best_inverter['cost']
        }
