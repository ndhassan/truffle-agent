# Truffle Suppliers Demo Data

**Created:** March 16, 2026  
**Deadline:** March 19, 2026  
**Purpose:** UNCHAINED Hackathon demo data for multi-agent truffle sourcing platform

## Overview

5 realistic truffle suppliers with comprehensive data for testing the multi-agent system.

## Suppliers

### 1. Tartufi delle Langhe (Italy)
- **Region:** Piedmont, Italy
- **Specialties:** White Alba Truffle (€3,500/kg), Black Summer Truffle (€450/kg)
- **Rating:** 4.8/5
- **Capacity:** 150 kg/year
- **Certifications:** Organic, IGP Protected
- **Contact:** info@tartufidellalanghe.it, +39 0173 44 2891

### 2. Périgord Noir Truffes (France)
- **Region:** Périgord, France
- **Specialties:** Black Périgord Truffle (€1,200/kg), Burgundy Truffle (€380/kg)
- **Rating:** 4.9/5
- **Capacity:** 280 kg/year
- **Certifications:** AOC, Organic
- **Contact:** contact@perigordnoirtruffes.fr, +33 5 53 28 45 67

### 3. Istra Tartufi Croatia (Croatia)
- **Region:** Istria, Croatia
- **Specialties:** White Istrian Truffle (€2,800/kg), Black Winter Truffle (€950/kg)
- **Rating:** 4.7/5
- **Capacity:** 200 kg/year
- **Certifications:** EU Organic, Croatian Quality
- **Contact:** sales@istratartufi.hr, +385 52 664 330

### 4. Oregon Truffle Company (USA)
- **Region:** Oregon, USA
- **Specialties:** Oregon White Truffle ($900/kg), Oregon Black Truffle ($650/kg)
- **Rating:** 4.6/5
- **Capacity:** 120 kg/year
- **Certifications:** USDA Organic, Sustainable Forestry
- **Contact:** orders@oregontrufflecompany.com, +1 541 998 7788

### 5. Australian Truffle Traders (Australia)
- **Region:** Tasmania, Australia
- **Specialties:** Burgundy Truffle (AUD 420/kg), Black Périgord (AUD 1,400/kg)
- **Rating:** 4.5/5
- **Capacity:** 95 kg/year
- **Certifications:** Australian Organic, Export Certified
- **Contact:** info@australiantruffles.com.au, +61 3 6334 8899

## Data Structure

Each supplier includes:
- **Contact details:** email, phone, physical address
- **Specialty truffle varieties:** with seasonal pricing per kg
- **Annual capacity:** total kg/year and minimum order size
- **Certifications:** organic, quality marks, export credentials
- **Sustainability practices:** boolean flag
- **Delivery options:** regional and international shipping methods
- **Rating:** customer satisfaction (0-5 scale)
- **Years in business:** company longevity

## Geographic Diversity

- **Europe:** Italy (Piedmont), France (Périgord), Croatia (Istria)
- **North America:** USA (Oregon)
- **Oceania:** Australia (Tasmania)

## Seasonal Coverage

Counter-seasonal sourcing enabled:
- **Northern Hemisphere:** October-March (peak truffle season)
- **Southern Hemisphere:** May-September (counter-seasonal supply)

## Files

- `truffle-suppliers-demo.json` - Full structured JSON data
- `SUPPLIERS-README.md` - This documentation

## Usage

Import the JSON file into your multi-agent platform for:
- Agent-based supplier matching
- Price comparison algorithms
- Geographic optimization
- Seasonal availability routing
- Quality-based recommendations
