# Methane Pyrolysis / Turquoise Hydrogen - Domain Knowledge

**Context**: Technical reference for LLM fine-tuning project on methane pyrolysis patents

---

## 🎯 Process Overview

### What is Methane Pyrolysis?

**Definition**: Thermal decomposition of methane (CH₄) into hydrogen (H₂) and solid carbon without combustion.

**Chemical Reaction**:
```
CH₄ → C(s) + 2H₂

ΔH = +75 kJ/mol (endothermic)
Temperature: 800-1200°C (catalytic) or 1200-1600°C (thermal)
```

**Why "Turquoise" Hydrogen?**
- **Green hydrogen**: Water electrolysis using renewable energy (most expensive)
- **Blue hydrogen**: Natural gas + carbon capture (CO₂ still produced)
- **Turquoise hydrogen**: Methane pyrolysis (solid carbon, easier to handle than CO₂)
- **Grey hydrogen**: Steam methane reforming (high CO₂ emissions)

---

## 🔬 Key Process Technologies

### 1. Thermal (Non-Catalytic) Pyrolysis

**Temperature**: 1400-1600°C  
**Advantages**: Simple, no catalyst deactivation  
**Disadvantages**: High energy input, carbon quality varies  

**Typical reactor types**:
- Plasma reactors
- Molten metal baths
- High-temperature tubular reactors

**Commercial players**: Monolith Materials, BASF (plasma research)

### 2. Catalytic Pyrolysis

**Temperature**: 800-1200°C  
**Catalysts**: Ni, Fe, Co, carbon-based catalysts  
**Advantages**: Lower temperature, better carbon structure  
**Disadvantages**: Catalyst deactivation, carbon deposition on catalyst  

**Catalyst types**:
- Metal catalysts (Ni, Fe): High activity, deactivate quickly
- Carbon catalysts: More stable, lower activity
- Bimetallic: Best compromise

**Key companies**: Hazer Group, BASF, Monolith

### 3. Molten Metal Catalysis

**Temperature**: 1000-1200°C  
**Metals**: Tin (Sn), Lead (Pb), Copper (Cu), Nickel (Ni)  
**Advantages**: Self-cleaning (carbon floats), continuous operation  
**Disadvantages**: High operating costs, corrosion issues  

**Leading research**: CNRS (France), University of California, Santa Barbara

---

## 💰 Economics & Cost Breakdown

### Capital Costs (CAPEX) - 10 kg/day H₂ Pilot Scale

| Component | Cost Range | Notes |
|-----------|-----------|-------|
| Reactor vessel | $200k-$500k | Depends on material (stainless steel, refractory) |
| Heating system | $100k-$300k | Electric, plasma, or induction heating |
| Gas handling | $50k-$150k | Compressors, purification, storage |
| Carbon separation | $50k-$100k | Cyclones, filters, collection system |
| Control systems | $30k-$80k | PLC, sensors, safety systems |
| Installation | $100k-$200k | Site prep, utilities, commissioning |
| **Total CAPEX** | **$530k-$1.33M** | Pilot scale (10 kg/day H₂) |

### Operating Costs (OPEX) - Per kg H₂ Produced

| Component | Cost | Notes |
|-----------|------|-------|
| Methane feedstock | $0.30-$0.60 | Natural gas at $3-6/MMBtu |
| Electricity | $0.50-$1.50 | 15-45 kWh/kg H₂ (thermal vs catalytic) |
| Catalyst replacement | $0.10-$0.50 | For catalytic processes |
| Maintenance | $0.20-$0.40 | 5-10% of equipment value/year |
| Labor | $0.10-$0.30 | Automated operations |
| **Total OPEX** | **$1.20-$3.30/kg H₂** | Depends on scale and technology |

**Carbon byproduct value**: $0.20-$2.00/kg carbon (grade dependent)
- Low-grade carbon black: $0.20-$0.50/kg
- Conductive carbon black: $1.00-$2.00/kg
- Graphene/graphite: $5-$50/kg (specialty markets)

### Comparison to Other H₂ Production Methods

| Method | Cost ($/kg H₂) | CO₂ Emissions | TRL |
|--------|---------------|---------------|-----|
| Steam methane reforming (Grey) | $1.00-$2.00 | 10 kg CO₂/kg H₂ | 9 |
| SMR + CCS (Blue) | $2.00-$3.50 | 1-2 kg CO₂/kg H₂ | 7-8 |
| Electrolysis (Green) | $4.00-$6.00 | 0 kg (renewable) | 8-9 |
| Methane pyrolysis (Turquoise) | $1.50-$3.50 | 0 kg CO₂ | 5-7 |

**TRL = Technology Readiness Level (1-9, where 9 = commercial)**

---

## ⚙️ Technical Challenges & Solutions

### Challenge 1: Carbon Deposition & Catalyst Deactivation

**Problem**: Carbon deposits on catalyst surface, blocking active sites  
**Timeline to failure**: 4-24 hours for Ni catalysts

**Solutions**:
1. **Fluidized bed reactors**: Continuous catalyst regeneration
2. **Molten metal catalysts**: Carbon floats to surface
3. **Carbon-based catalysts**: More resistant to deactivation
4. **Periodic regeneration**: Steam gasification of deposited carbon

**Patent focus areas**: CPC codes C01B3/02, B01J23/00

### Challenge 2: Heat Management

**Problem**: Process is endothermic, requires significant heat input  
**Energy requirement**: 15-45 kWh per kg H₂

**Solutions**:
1. **Heat integration**: Use H₂ combustion for heat
2. **Electric heating**: Renewable electricity
3. **Plasma technology**: Direct electrical energy input
4. **Molten metal**: Thermal mass for stable heating

**Cost impact**: Electricity = 30-50% of OPEX

### Challenge 3: Carbon Quality & Handling

**Problem**: Carbon quality varies, handling/transport difficult

**Carbon types produced**:
- **Amorphous carbon**: Low value ($0.20-$0.50/kg)
- **Carbon black**: Medium value ($1-2/kg, tire industry)
- **Graphite/graphene**: High value ($5-50/kg, limited markets)

**Solutions**:
1. **Process optimization**: Control temperature/pressure for desired carbon structure
2. **Post-treatment**: Graphitization at 2500-3000°C
3. **Market development**: Find buyers for carbon products

**Patent focus**: CPC codes C01B32/05, C09C1/48

### Challenge 4: Reactor Materials & Corrosion

**Problem**: High temperatures cause material degradation

**Material options**:
| Material | Max Temp | Cost | Lifetime |
|----------|----------|------|----------|
| Stainless steel (316L) | 900°C | Low | 2-5 years |
| Inconel 625 | 1200°C | High | 5-10 years |
| Ceramic/refractory | 1600°C | Medium | 3-7 years |
| Graphite | 3000°C | High | 5-15 years |

**Typical replacement**: Every 3-5 years, cost = 10-20% of initial CAPEX

---

## 📈 Scale-Up Considerations

### Pilot Scale (10-100 kg H₂/day)
- **Purpose**: Technology validation, process optimization
- **CAPEX**: $0.5-2M
- **Timeline**: 6-12 months design + 12-18 months construction
- **Key challenges**: Proof of concept, catalyst testing, carbon handling

### Demonstration Scale (1-10 tonnes H₂/day)
- **Purpose**: Pre-commercial validation, economics demonstration
- **CAPEX**: $10-50M
- **Timeline**: 12-18 months design + 24-36 months construction
- **Key challenges**: Continuous operation, carbon market development, energy integration

### Commercial Scale (50-100+ tonnes H₂/day)
- **CAPEX**: $100-500M
- **Timeline**: 18-24 months design + 36-48 months construction
- **Key challenges**: Financing, offtake agreements, carbon sales, permitting

**Typical scale-up factor**: 10x every 3-5 years

---

## 🌍 Market & Industry Context

### Current Market Status (2024)

**Global hydrogen market**: ~90 million tonnes/year  
**Grey hydrogen dominance**: >95% of production  
**Methane pyrolysis share**: <0.1% (emerging)

**Key drivers**:
1. **Carbon pricing**: $50-150/tonne CO₂ in some markets
2. **Clean H₂ mandates**: EU, California, others
3. **Carbon markets**: Value for high-quality carbon products
4. **Natural gas abundance**: Cheap feedstock in US, Middle East

### Leading Companies & Projects

**Monolith Materials** (USA)
- Technology: Plasma pyrolysis
- Scale: 14,000 tonnes carbon black/year + H₂
- Status: Commercial operation (2020)
- Focus: Carbon black for tire industry

**BASF** (Germany)
- Technology: Thermal/plasma pyrolysis
- Scale: Pilot/demo (details confidential)
- Status: R&D phase
- Focus: Chemical industry hydrogen

**Hazer Group** (Australia)
- Technology: Iron ore catalyst
- Scale: Demo plant (100 tonnes H₂/year)
- Status: Pilot operations
- Focus: Low-cost carbon catalyst

**Ekona Power** (Canada)
- Technology: Catalytic pyrolysis
- Scale: Pilot operations
- Status: Technology development
- Focus: Decentralized H₂ production

### Patent Landscape

**Top patent holders**:
1. Universities: MIT, Stanford, UC Berkeley, CNRS
2. Energy companies: Shell, BP, Total, ExxonMobil
3. Specialty chemical: BASF, Cabot Corporation, Monolith Materials
4. National labs: NREL, Sandia, Pacific Northwest National Lab

**Patent trends**:
- Peak filing: 2010-2015 (hydrogen economy hype)
- Recent surge: 2020-2024 (climate focus)
- Focus areas: Catalysts, reactor designs, carbon applications

---

## 🔧 Practical Implementation Roadmap

### Phase 1: Lab-Scale Testing (6-12 months)
**Objectives**:
- Catalyst screening
- Reaction kinetics
- Carbon characterization

**Equipment needed**:
- Tube furnace: $10-50k
- Gas chromatograph: $30-80k
- Catalyst characterization: $50-150k (XRD, SEM, BET)

**Budget**: $100-300k

### Phase 2: Bench-Scale (1-2 years)
**Objectives**:
- Process optimization
- Continuous operation (100+ hours)
- Heat integration studies

**Equipment**:
- Small reactor (1-10 L): $50-200k
- Gas handling system: $30-100k
- Carbon collection: $20-50k

**Budget**: $200-500k

### Phase 3: Pilot-Scale (2-3 years)
**Objectives**:
- Technology validation
- Economic analysis
- Carbon market development

**Scale**: 10-100 kg H₂/day

**Budget**: $0.5-2M (see CAPEX table above)

### Phase 4: Demonstration (3-5 years)
**Objectives**:
- Pre-commercial operation
- Offtake agreements
- Financing for commercial scale

**Scale**: 1-10 tonnes H₂/day

**Budget**: $10-50M

**Timeline from lab to commercial**: 8-15 years (typical for process industries)

---

## 📊 Key Performance Indicators (KPIs)

### Technical KPIs

| Metric | Target | Best Achieved | Notes |
|--------|--------|---------------|-------|
| H₂ yield | >95% theoretical | 90-98% | Based on CH₄ conversion |
| CH₄ conversion | >90% | 85-95% | Single-pass conversion |
| Energy efficiency | >60% | 50-70% | Electrical energy to H₂ energy |
| Catalyst lifetime | >1000 hours | 100-500 hours | For catalytic processes |
| Carbon purity | >95% | 80-99% | Depends on process |
| H₂ purity | >99.5% | 95-99.9% | Commercial grade |

### Economic KPIs

| Metric | Target | Current Status |
|--------|--------|----------------|
| H₂ cost | <$2/kg | $2-4/kg (pilot scale) |
| CAPEX | <$1000/kW H₂ | $1500-3000/kW (demo scale) |
| OPEX | <$1.5/kg H₂ | $2-3/kg H₂ |
| Carbon value | >$0.50/kg | $0.20-2/kg (grade dependent) |
| Payback period | <7 years | 10-15 years (current) |

---

## 🔍 Patent Search Strategy

### CPC Codes to Focus On

**Primary codes**:
- `C01B3/02`: Hydrogen from hydrocarbons
- `C01B3/24`: Thermocatalytic hydrogen production
- `C01B32/05`: Carbon preparation from hydrocarbons
- `C10G9/00`: Thermal cracking

**Secondary codes**:
- `B01J19/00`: Reactor design
- `B01J23/00`: Catalysts (metals)
- `C09C1/48`: Carbon black production
- `H01J37/32`: Plasma technology

### Keywords for Patent Search

**Process terms**:
- methane pyrolysis, methane decomposition, methane cracking
- methane thermolysis, methane splitting
- turquoise hydrogen, thermal decomposition

**Technology terms**:
- plasma pyrolysis, molten metal, catalytic decomposition
- fluidized bed, packed bed, tubular reactor
- microwave pyrolysis, induction heating

**Product terms**:
- carbon black, graphite, graphene, carbon nanotubes
- hydrogen production, clean hydrogen
- solid carbon, carbon byproduct

---

## 📚 Key Literature References

### Seminal Papers
1. Muradov et al. (2005) - Thermocatalytic CO₂-free production of hydrogen
2. Abbas & Wan Daud (2010) - Hydrogen production by methane decomposition: Review
3. Geißler et al. (2015) - Experimental investigation of methane pyrolysis
4. Parkinson et al. (2017) - Hydrogen production using methane: Techno-economics
5. Msheik et al. (2021) - Methane cracking for hydrogen production: Review

### Industry Reports
- IEA Hydrogen Report (2023)
- DOE Hydrogen Shot Initiative (H2@Scale)
- IRENA Green Hydrogen Cost Analysis (2023)
- McKinsey Hydrogen Insights (2024)

---

## ✅ Quality Criteria for Patent Selection

### High-Value Patents Include:
1. **Novel reactor designs**: New geometries, heat integration, materials
2. **Catalyst innovations**: New formulations, support materials, preparation methods
3. **Carbon applications**: Value-added carbon products, graphene, nanotubes
4. **Process intensification**: Higher conversion, lower energy, continuous operation
5. **Economic innovations**: Cost reduction, carbon value capture, byproduct utilization

### Low-Value Patents to Filter:
1. Generic steam reforming patents (not pyrolysis)
2. Patents with minimal detail or broad claims
3. Old patents (pre-2004) with superseded technology
4. Patents focused on other hydrocarbons (not methane-specific)

---

## 🎓 For LLM Fine-Tuning Context

### What the Model Should Learn:

**Technical understanding**:
- Chemical reactions and thermodynamics
- Reactor types and operating conditions
- Catalyst mechanisms and deactivation
- Carbon product characteristics

**Economic reasoning**:
- Cost structure (CAPEX vs OPEX)
- Comparison to competing technologies
- Value of carbon byproducts
- Scale-up economics

**Practical constraints**:
- Material limitations
- Heat management challenges
- Carbon handling issues
- Safety considerations

**Innovation patterns**:
- How patents solve technical problems
- Trade-offs in design choices
- Evolution of technology over time
- Successful vs unsuccessful approaches

---

**Document version**: 1.0  
**Last updated**: December 2024  
**For**: Methane pyrolysis patent fine-tuning project
