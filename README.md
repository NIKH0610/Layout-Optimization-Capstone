# Layout Optimisation using Genetic Algorithm

Concordia University — INDU 6990 Industrial Capstone Project  
Fall 2020 – Winter 2021

Joint capstone project with **Manish Sridhar** under the supervision of **Dr. Ali Akgündüz**, Department of Mechanical, Industrial and Aerospace Engineering.

## Problem

This project optimises the arrangement of rectangular functional areas in a manufacturing shopfloor. The objective is to reduce material-flow distance while respecting practical layout constraints such as space limits, aisle clearance, fixed obstacles, and inter-area dependency.

The published test data has been anonymised to avoid disclosing plant-specific information.

## Approach

The project uses a genetic algorithm to generate and improve layout options.

Key elements:

- JSON-encoded layout representation
- Population generation
- Fitness evaluation based on overlap, distance, boundary limits, and fixed obstacles
- Mutation operators including movement, repositioning, and rotation
- Visual layout plotting using matplotlib

## Technical Stack

Python 3.8  
NumPy  
pandas  
matplotlib  
Jupyter Notebook  
openpyxl

## Files

| File | Purpose |
|---|---|
| `FinalProject.ipynb` | Main driver notebook |
| `generator.py` | Initial population generator |
| `puzzleGenerator.py` | Genome/layout construction |
| `fitnessEval.py` | Fitness evaluation logic |
| `shuffle2DPieces.py` | Scatter / shuffle operator |
| `rotate.py` | Rotation operator |
| `split2Dpiece.py` | Split operator |
| `puzzleDraw.py` | Layout visualisation |
| `TestInputOuptput.xlsx` | Anonymised test input data |
| `population.json` | Sample generated population |
| `solution.json` | Reference solution output |

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt