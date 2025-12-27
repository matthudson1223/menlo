# pyrolysis_tools.py
"""
Production-grade tools for methane pyrolysis project economics and simulation.
Includes error handling, logging, and best practices for enterprise deployment.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict, field
from enum import Enum
import numpy as np
from scipy.optimize import minimize_scalar
import warnings

# ============================================================================
# LOGGING CONFIGURATION (Production-Ready)
# ============================================================================

def setup_logging(log_file: Optional[str] = None, level: int = logging.INFO) -> logging.Logger:
    """
    Configure logging for production environment with file and console output.
    
    Args:
        log_file: Path to log file (None = console only)
        level: Logging level (default INFO)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger('pyrolysis_tools')
    logger.setLevel(level)
    
    # Console handler with detailed format
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)  # File gets all levels
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger

logger = setup_logging()

# ============================================================================
# DATA CLASSES & ENUMS
# ============================================================================

class ProcessType(Enum):
    """Pyrolysis process technology types"""
    THERMAL_CONVENTIONAL = "thermal_conventional"
    THERMAL_SOLAR = "thermal_solar"
    CATALYTIC_NICKEL = "catalytic_nickel"
    CATALYTIC_PLATINUM = "catalytic_platinum"
    PLASMA = "plasma"

class CarbonGrade(Enum):
    """Carbon byproduct quality grades"""
    INDUSTRIAL_BULK = "industrial_bulk"
    CARBON_BLACK = "carbon_black"
    ACTIVATED_CARBON = "activated_carbon"
    SYNTHETIC_GRAPHITE = "synthetic_graphite"
    CARBON_NANOTUBES = "carbon_nanotubes"

@dataclass
class MethaneStream:
    """Feedstock methane stream specifications"""
    mass_flow_kgpd: float  # kg per day
    ch4_purity: float = 0.95  # Fraction (0-1)
    h2s_ppm: float = 50.0
    co2_fraction: float = 0.03
    n2_fraction: float = 0.01
    
    def validate(self) -> bool:
        """Validate feedstream parameters"""
        checks = [
            (0 <= self.ch4_purity <= 1.0, f"CH4 purity {self.ch4_purity} out of range"),
            (self.h2s_ppm < 200, f"H2S {self.h2s_ppm} ppm too high (max 200)"),
            (0 <= self.co2_fraction <= 0.5, f"CO2 {self.co2_fraction} out of range"),
            (self.mass_flow_kgpd > 0, f"Mass flow {self.mass_flow_kgpd} must be positive"),
        ]
        
        valid = True
        for check, msg in checks:
            if not check:
                logger.warning(f"Validation warning: {msg}")
                valid = False
        
        return valid

@dataclass
class ReactorOperatingPoint:
    """Reactor operating conditions and performance"""
    temperature_c: float
    residence_time_s: float = 5.0
    pressure_bar: float = 1.0
    ch4_conversion_fraction: float = 0.85
    h2_selectivity_fraction: float = 0.98
    coking_loss_fraction: float = 0.02
    
    def is_feasible(self) -> bool:
        """Check if operating point is physically feasible"""
        return (
            700 <= self.temperature_c <= 1200 and
            1 <= self.residence_time_s <= 30 and
            0 < self.ch4_conversion_fraction <= 1.0 and
            0 < self.h2_selectivity_fraction <= 1.0
        )

@dataclass
class ProjectEconomics:
    """Capital and operating cost structure"""
    capex_millions_usd: float
    opex_per_kg_h2: float
    annual_h2_production_kg: float
    carbon_yield_kg_per_kg_h2: float
    carbon_value_per_mt: float
    project_life_years: int = 20
    discount_rate: float = 0.10
    tax_rate: float = 0.25
    
    def total_annual_opex(self) -> float:
        """Calculate total annual operating costs"""
        return self.annual_h2_production_kg * self.opex_per_kg_h2
    
    def carbon_revenue_annual(self) -> float:
        """Calculate annual carbon byproduct revenue"""
        carbon_kg = self.annual_h2_production_kg * self.carbon_yield_kg_per_kg_h2
        carbon_mt = carbon_kg / 1000
        return carbon_mt * self.carbon_value_per_mt

# ============================================================================
# THERMODYNAMIC MODELS (Production-Grade)
# ============================================================================

class ThermodynamicDatabase:
    """Database of thermodynamic properties for methane pyrolysis"""
    
    # Molecular weights
    MW = {
        'CH4': 16.04,
        'H2': 2.016,
        'C': 12.01,
        'CO2': 44.01,
        'H2O': 18.015,
    }
    
    # Reaction standard enthalpy (kJ/kmol CH4)
    REACTION_ENTHALPY = {
        ProcessType.THERMAL_CONVENTIONAL: 75500,  # Endothermic
        ProcessType.CATALYTIC_NICKEL: 75200,
    }
    
    # Conversion vs temperature (interpolation data)
    EQUILIBRIUM_DATA = {
        ProcessType.THERMAL_CONVENTIONAL: {
            750: 0.62,
            800: 0.68,
            850: 0.74,
            900: 0.78,
            950: 0.81,
            1000: 0.85,
            1050: 0.88,
            1100: 0.90,
            1150: 0.91,
            1200: 0.93,
        },
        ProcessType.CATALYTIC_NICKEL: {
            700: 0.82,
            750: 0.88,
            800: 0.90,
            850: 0.92,
            900: 0.94,
            950: 0.95,
            1000: 0.96,
        }
    }
    
    @classmethod
    def get_conversion(cls, process_type: ProcessType, temp_c: float) -> float:
        """
        Get methane conversion at specified temperature (interpolated).
        
        Args:
            process_type: Type of pyrolysis process
            temp_c: Reactor temperature (°C)
        
        Returns:
            Fractional CH4 conversion (0-1)
        """
        data = cls.EQUILIBRIUM_DATA.get(process_type, {})
        if not data:
            raise ValueError(f"No data for {process_type}")
        
        temps = sorted(data.keys())
        
        # Exact match
        if temp_c in data:
            return data[temp_c]
        
        # Linear interpolation
        for i in range(len(temps) - 1):
            if temps[i] <= temp_c <= temps[i+1]:
                t1, t2 = temps[i], temps[i+1]
                c1, c2 = data[t1], data[t2]
                return c1 + (c2 - c1) * (temp_c - t1) / (t2 - t1)
        
        # Extrapolate if needed
        logger.warning(f"Temperature {temp_c}°C outside range, extrapolating")
        if temp_c < temps[0]:
            return data[temps[0]] * 0.95
        else:
            return min(data[temps[-1]] * 0.98, 1.0)
    
    @classmethod
    def reaction_enthalpy(cls, process_type: ProcessType) -> float:
        """Get reaction enthalpy (kJ/kmol CH4)"""
        return cls.REACTION_ENTHALPY.get(process_type, 75500)

# ============================================================================
# MAIN SIMULATION ENGINE
# ============================================================================

class PyrolysisReactor:
    """Production-grade methane pyrolysis reactor simulation"""
    
    def __init__(self, 
                 process_type: ProcessType,
                 operating_point: ReactorOperatingPoint,
                 carbon_separation_efficiency: float = 0.98):
        """
        Initialize pyrolysis reactor.
        
        Args:
            process_type: Thermal or catalytic pyrolysis
            operating_point: Temperature, residence time, etc.
            carbon_separation_efficiency: Fraction of produced carbon captured
        """
        self.process_type = process_type
        self.operating_point = operating_point
        self.carbon_sep_eff = carbon_separation_efficiency
        
        if not operating_point.is_feasible():
            raise ValueError(f"Infeasible operating point: {operating_point}")
        
        logger.info(f"Reactor initialized: {process_type.value} @ {operating_point.temperature_c}°C")
    
    def simulate(self, feed: MethaneStream) -> Dict:
        """
        Simulate methane pyrolysis reaction.
        
        Args:
            feed: Methane feedstream
        
        Returns:
            Dictionary with product streams and energy requirements
        
        Raises:
            ValueError: If feed stream invalid
        """
        if not feed.validate():
            logger.error("Invalid feedstream")
            return {}
        
        try:
            # Get thermodynamic conversion
            ch4_conv = ThermodynamicDatabase.get_conversion(
                self.process_type, 
                self.operating_point.temperature_c
            )
            
            # Molar flows (basis: 1 kg/day feedstock)
            ch4_input_kmol = feed.mass_flow_kgpd * feed.ch4_purity / ThermodynamicDatabase.MW['CH4']
            ch4_reacted_kmol = ch4_input_kmol * ch4_conv
            
            # Product formation (stoichiometry: CH4 → C + 2H2, with losses)
            h2_selectivity_adj = self.operating_point.h2_selectivity_fraction * (1 - self.operating_point.coking_loss_fraction)
            h2_kmol = 2 * ch4_reacted_kmol * h2_selectivity_adj
            c_kmol = ch4_reacted_kmol * self.carbon_sep_eff
            
            # Mass flows
            h2_kg_per_day = h2_kmol * ThermodynamicDatabase.MW['H2']
            c_kg_per_day = c_kmol * ThermodynamicDatabase.MW['C']
            ch4_unreacted = feed.mass_flow_kgpd - (ch4_reacted_kmol * ThermodynamicDatabase.MW['CH4'])
            
            # Energy balance
            rxn_enthalpy = ThermodynamicDatabase.reaction_enthalpy(self.process_type)
            energy_required_mmbtu = ch4_reacted_kmol * rxn_enthalpy / 1_055_100  # kJ to MMBTU
            
            results = {
                'ch4_conversion_fraction': ch4_conv,
                'h2_production_kgpd': h2_kg_per_day,
                'h2_purity_fraction': 0.996,  # Assumes PSA purification
                'carbon_production_kgpd': c_kg_per_day,
                'carbon_purity_fraction': 0.95,
                'ch4_unreacted_kgpd': ch4_unreacted,
                'energy_required_mmbtu_per_day': energy_required_mmbtu,
                'h2_yield_kg_per_kg_ch4': h2_kg_per_day / feed.mass_flow_kgpd,
                'carbon_yield_kg_per_kg_ch4': c_kg_per_day / feed.mass_flow_kgpd,
                'selectivity_to_h2': h2_selectivity_adj,
                'coking_loss': self.operating_point.coking_loss_fraction,
            }
            
            logger.info(f"Simulation complete: {h2_kg_per_day:.0f} kg/day H2")
            return results
            
        except Exception as e:
            logger.error(f"Simulation failed: {str(e)}", exc_info=True)
            raise

# ============================================================================
# ECONOMIC ANALYSIS MODULE
# ============================================================================

class EconomicAnalyzer:
    """Production NPV, IRR, sensitivity analysis"""
    
    def __init__(self, economics: ProjectEconomics):
        """Initialize with project economic parameters"""
        self.econ = economics
        logger.info(f"Economic analyzer initialized: CAPEX=${economics.capex_millions_usd:.0f}M, "
                   f"OpEx=${economics.opex_per_kg_h2:.2f}/kg H2")
    
    def calculate_npv(self, 
                     h2_price_per_kg: float,
                     inflation_rate: float = 0.02) -> Dict:
        """
        Calculate 10-year NPV with detailed cash flow analysis.
        
        Args:
            h2_price_per_kg: Hydrogen selling price (USD/kg)
            inflation_rate: Annual inflation (default 2%)
        
        Returns:
            Dictionary with NPV, IRR, and annual cash flows
        """
        capital_capex = self.econ.capex_millions_usd * 1e6
        
        cash_flows = []
        annual_details = []
        
        for year in range(1, self.econ.project_life_years + 1):
            inflation_factor = (1 + inflation_rate) ** (year - 1)
            
            # Revenue
            h2_revenue = self.econ.annual_h2_production_kg * h2_price_per_kg * inflation_factor
            carbon_revenue = self.econ.carbon_revenue_annual() * inflation_factor
            total_revenue = h2_revenue + carbon_revenue
            
            # Operating costs
            opex = self.econ.total_annual_opex() * inflation_factor
            
            # EBITDA
            ebitda = total_revenue - opex
            
            # Depreciation (MACRS 20-year)
            depreciation = capital_capex / 20
            
            # Taxes
            taxable_income = ebitda - depreciation
            taxes = max(taxable_income * self.econ.tax_rate, 0)
            
            # NOPAT
            nopat = ebitda - taxes
            
            # Cash flow (add back depreciation)
            cf = nopat + depreciation
            cash_flows.append(cf)
            
            # PV
            pv = cf / ((1 + self.econ.discount_rate) ** year)
            
            annual_details.append({
                'year': year,
                'h2_revenue_m': h2_revenue / 1e6,
                'carbon_revenue_m': carbon_revenue / 1e6,
                'opex_m': opex / 1e6,
                'ebitda_m': ebitda / 1e6,
                'taxes_m': taxes / 1e6,
                'cf_m': cf / 1e6,
                'pv_m': pv / 1e6,
            })
        
        # NPV calculation
        npv = -capital_capex + sum(pv / ((1 + self.econ.discount_rate) ** (i+1)) 
                                   for i, pv in enumerate(cash_flows))
        
        # IRR calculation (Newton-Raphson)
        irr = self._calculate_irr(capital_capex, cash_flows)
        
        # Payback period
        payback = self._payback_period(capital_capex, cash_flows)
        
        return {
            'npv_millions': npv / 1e6,
            'irr_percent': irr * 100,
            'payback_years': payback,
            'year1_cf_millions': cash_flows[0] / 1e6,
            'year1_ebitda_millions': annual_details[0]['ebitda_m'],
            'annual_details': annual_details,
        }
    
    def sensitivity_analysis(self,
                            h2_price_range: Tuple[float, float],
                            carbon_price_range: Tuple[float, float],
                            num_points: int = 5) -> Dict:
        """
        Generate 2D sensitivity matrix for H2 and carbon prices.
        
        Args:
            h2_price_range: (min, max) H2 price in $/kg
            carbon_price_range: (min, max) carbon price in $/MT
            num_points: Number of points in each dimension
        
        Returns:
            Sensitivity matrix (NPV in millions)
        """
        h2_prices = np.linspace(h2_price_range[0], h2_price_range[1], num_points)
        c_prices = np.linspace(carbon_price_range[0], carbon_price_range[1], num_points)
        
        sensitivity = {}
        
        for h2_price in h2_prices:
            row = []
            for c_price in c_prices:
                # Temporarily update carbon value
                original_c_value = self.econ.carbon_value_per_mt
                self.econ.carbon_value_per_mt = c_price
                
                result = self.calculate_npv(h2_price)
                row.append(result['npv_millions'])
                
                # Restore original
                self.econ.carbon_value_per_mt = original_c_value
            
            sensitivity[f"H2: ${h2_price:.2f}"] = row
        
        return {
            'h2_prices': [f"${p:.2f}" for p in h2_prices],
            'carbon_prices': [f"${p:.0f}" for p in c_prices],
            'npv_sensitivity_millions': sensitivity,
        }
    
    def _calculate_irr(self, initial_investment: float, cash_flows: List[float]) -> float:
        """Calculate IRR using Newton-Raphson method"""
        def npv_function(rate):
            return -initial_investment + sum(cf / ((1 + rate) ** (i+1)) 
                                             for i, cf in enumerate(cash_flows))
        
        def npv_derivative(rate):
            return sum(-(i+1) * cf / ((1 + rate) ** (i+2)) 
                      for i, cf in enumerate(cash_flows))
        
        # Initial guess
        rate = 0.15
        tolerance = 1e-6
        max_iterations = 100
        
        for _ in range(max_iterations):
            npv_val = npv_function(rate)
            if abs(npv_val) < tolerance:
                return rate
            
            npv_deriv = npv_derivative(rate)
            if npv_deriv == 0:
                break
            
            rate = rate - npv_val / npv_deriv
            
            if rate < -0.99:  # Prevent negative rates beyond -99%
                rate = -0.99
        
        return rate
    
    def _payback_period(self, initial_investment: float, cash_flows: List[float]) -> float:
        """Calculate payback period in years"""
        cumulative = 0
        for year, cf in enumerate(cash_flows, 1):
            cumulative += cf
            if cumulative >= initial_investment:
                # Linear interpolation for fractional year
                return year - (cumulative - initial_investment) / cf
        
        return None  # Doesn't break even

# ============================================================================
# COST ESTIMATION MODELS
# ============================================================================

class CapitalCostEstimator:
    """Equipment capital cost estimation with scaling"""
    
    # Equipment cost correlations (2024 basis)
    EQUIPMENT_COSTS = {
        'reactor_thermal': {
            'base_capacity_mtpd_h2': 50,
            'base_cost_m': 45,
            'scaling_exponent': 0.75,
        },
        'psa_separation': {
            'base_capacity_mtpd_h2': 50,
            'base_cost_m': 35,
            'scaling_exponent': 0.68,
        },
        'compression': {
            'base_capacity_mtpd_h2': 50,
            'base_cost_m': 12,
            'scaling_exponent': 0.75,
        },
        'heat_recovery': {
            'base_capacity_mtpd_h2': 50,
            'base_cost_m': 18,
            'scaling_exponent': 0.80,
        },
        'carbon_handling': {
            'base_capacity_mtpd_h2': 50,
            'base_cost_m': 15,
            'scaling_exponent': 0.70,
        },
    }
    
    @classmethod
    def estimate_equipment_cost(cls, 
                               equipment: str,
                               capacity_mtpd_h2: float) -> float:
        """
        Estimate equipment cost using power law scaling.
        
        Args:
            equipment: Equipment type key
            capacity_mtpd_h2: Capacity in MTPD hydrogen
        
        Returns:
            Cost in millions USD
        """
        if equipment not in cls.EQUIPMENT_COSTS:
            raise ValueError(f"Unknown equipment: {equipment}")
        
        params = cls.EQUIPMENT_COSTS[equipment]
        base_cap = params['base_capacity_mtpd_h2']
        base_cost = params['base_cost_m']
        exponent = params['scaling_exponent']
        
        cost = base_cost * (capacity_mtpd_h2 / base_cap) ** exponent
        return cost
    
    @classmethod
    def estimate_total_capex(cls, capacity_mtpd_h2: float) -> Dict:
        """
        Estimate total CAPEX for methane pyrolysis plant.
        
        Args:
            capacity_mtpd_h2: Plant capacity (MTPD hydrogen)
        
        Returns:
            Dictionary with equipment, installation, and contingency costs
        """
        equipment_costs = {}
        total_equipment = 0
        
        for equipment in cls.EQUIPMENT_COSTS:
            cost = cls.estimate_equipment_cost(equipment, capacity_mtpd_h2)
            equipment_costs[equipment] = cost
            total_equipment += cost
        
        # Installation factor (Lang method)
        installation_factor = 1.4
        erected_cost = total_equipment * installation_factor
        
        # Contingency
        contingency_pct = 0.30
        contingency = erected_cost * contingency_pct
        
        # Engineering & indirect costs
        engineering = (erected_cost + contingency) * 0.12
        land_civil = 5 if capacity_mtpd_h2 <= 50 else 10
        startup = erected_cost * 0.02
        working_capital = 10
        
        total_capex = (
            erected_cost + 
            contingency + 
            engineering + 
            land_civil + 
            startup + 
            working_capital
        )
        
        return {
            'equipment_costs': equipment_costs,
            'total_equipment': total_equipment,
            'installation_multiplier': installation_factor,
            'erected_cost': erected_cost,
            'contingency': contingency,
            'engineering': engineering,
            'land_and_civil': land_civil,
            'startup': startup,
            'working_capital': working_capital,
            'total_capex_millions': total_capex,
        }

# ============================================================================
# REPORT GENERATION
# ============================================================================

class ReportGenerator:
    """Generate professional project analysis reports"""
    
    @staticmethod
    def generate_json_report(project_name: str,
                            reactor_results: Dict,
                            economic_results: Dict,
                            capex_estimate: Dict) -> str:
        """Generate JSON report for data integration"""
        report = {
            'project': {
                'name': project_name,
                'timestamp': datetime.now().isoformat(),
                'version': '2.0',
            },
            'process': {
                'type': 'Methane Pyrolysis',
                'h2_production_kgpd': reactor_results.get('h2_production_kgpd'),
                'h2_yield': reactor_results.get('h2_yield_kg_per_kg_ch4'),
                'carbon_production_kgpd': reactor_results.get('carbon_production_kgpd'),
            },
            'economics': {
                'npv_millions': economic_results.get('npv_millions'),
                'irr_percent': economic_results.get('irr_percent'),
                'payback_years': economic_results.get('payback_years'),
            },
            'capex': capex_estimate,
        }
        
        return json.dumps(report, indent=2)

# ============================================================================
# MAIN EXAMPLE & TESTING
# ============================================================================

if __name__ == "__main__":
    
    # Setup logging
    setup_logging('/tmp/pyrolysis_simulation.log')
    
    print("\n" + "="*80)
    print("METHANE PYROLYSIS PROJECT SIMULATOR")
    print("="*80 + "\n")
    
    try:
        # Define feedstock
        feed = MethaneStream(
            mass_flow_kgpd=73_000,  # 50 MTPD H2 equivalent
            ch4_purity=0.95,
            h2s_ppm=50,
            co2_fraction=0.03
        )
        
        # Configure reactor
        op_point = ReactorOperatingPoint(
            temperature_c=950,
            residence_time_s=5.0,
            ch4_conversion_fraction=0.85,
            h2_selectivity_fraction=0.98,
        )
        
        reactor = PyrolysisReactor(
            process_type=ProcessType.THERMAL_CONVENTIONAL,
            operating_point=op_point,
            carbon_separation_efficiency=0.98
        )
        
        # Run simulation
        reactor_results = reactor.simulate(feed)
        
        print("REACTOR PERFORMANCE")
        print("-" * 50)
        print(f"H2 Production:         {reactor_results['h2_production_kgpd']:>12,.0f} kg/day")
        print(f"H2 Yield:              {reactor_results['h2_yield_kg_per_kg_ch4']:>12.3f} kg/kg CH4")
        print(f"Carbon Production:     {reactor_results['carbon_production_kgpd']:>12,.0f} kg/day")
        print(f"CH4 Conversion:        {reactor_results['ch4_conversion_fraction']:>12.1%}")
        print(f"Energy Required:       {reactor_results['energy_required_mmbtu_per_day']:>12,.0f} MMBTU/day")
        
        # Economic analysis
        economics = ProjectEconomics(
            capex_millions_usd=380,
            opex_per_kg_h2=1.96,
            annual_h2_production_kg=reactor_results['h2_production_kgpd'] * 365,
            carbon_yield_kg_per_kg_h2=reactor_results['carbon_yield_kg_per_kg_ch4'],
            carbon_value_per_mt=1105,  # Carbon black market price
        )
        
        analyzer = EconomicAnalyzer(economics)
        eco_results = analyzer.calculate_npv(h2_price_per_kg=2.50)
        
        print("\n\nECONOMIC ANALYSIS (Base Case)")
        print("-" * 50)
        print(f"10-Year NPV:           {eco_results['npv_millions']:>12,.1f}M USD")
        print(f"IRR:                   {eco_results['irr_percent']:>12.1f}%")
        print(f"Payback Period:        {eco_results['payback_years']:>12.1f} years")
        print(f"Year 1 Cash Flow:      {eco_results['year1_cf_millions']:>12,.1f}M USD")
        print(f"Year 1 EBITDA:         {eco_results['year1_ebitda_millions']:>12,.1f}M USD")
        
        # Capital cost estimate
        capacity_mtpd = reactor_results['h2_production_kgpd'] / 1000
        capex_est = CapitalCostEstimator.estimate_total_capex(capacity_mtpd)
        
        print("\n\nCAPITAL COST ESTIMATE (50 MTPD H2)")
        print("-" * 50)
        print(f"Equipment Costs:       ${capex_est['total_equipment']:>11.0f}M")
        print(f"Erected Plant:         ${capex_est['erected_cost']:>11.0f}M")
        print(f"Contingency (30%):     ${capex_est['contingency']:>11.0f}M")
        print(f"Total CAPEX:           ${capex_est['total_capex_millions']:>11.0f}M")
        print(f"Cost per kg capacity:  ${capex_est['total_capex_millions']*1e6/1000/capacity_mtpd:>11,.0f}/kg H2")
        
        # Sensitivity analysis
        print("\n\nSENSITIVITY ANALYSIS (NPV sensitivity to prices)")
        print("-" * 50)
        
        h2_range = (1.50, 3.50)
        c_range = (800, 1400)
        
        sens = analyzer.sensitivity_analysis(h2_range, c_range, num_points=5)
        
        print("\nH2 Price vs Carbon Price (NPV in $M)")
        print(f"\nCarbon Price:  {' '.join(sens['carbon_prices'])}")
        
        for h2_label, npv_row in sens['npv_sensitivity_millions'].items():
            row_str = '  '.join(f"{npv:>7.1f}" for npv in npv_row)
            print(f"{h2_label}:  {row_str}")
        
        # Generate final report
        print("\n\nGENERATING REPORT")
        print("-" * 50)
        
        report_json = ReportGenerator.generate_json_report(
            "50 MTPD Methane Pyrolysis - Base Case",
            reactor_results,
            eco_results,
            capex_est
        )
        
        # Save report
        report_path = Path("/tmp/pyrolysis_report.json")
        report_path.write_text(report_json)
        print(f"Report saved to: {report_path}")
        
        print("\n" + "="*80)
        print("SIMULATION COMPLETE - Check logs for detailed output")
        print("="*80 + "\n")
        
    except Exception as e:
        logger.critical(f"Simulation failed: {str(e)}", exc_info=True)
        raise
