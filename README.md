# NZ Road Safety: an end-to-end analytics build on NZTA crash data

> Status: 🚧 in progress. This README is rewritten at the end of the project. Fill in each section as you finish its module.

## 1. The problem
_Two or three sentences, written for a regional council road safety team. What decisions could this help with?_

## 2. Questions this answers
1. _Where do deaths and serious injuries concentrate, by region, council area, and urban or open road?_
2. _Which conditions go with serious crashes (speed limit, light, weather, road surface)?_
3. _Which vehicle types are involved?_
4. _Which regions are improving once population is taken into account?_

## 3. Architecture
_Insert the diagram from docs/architecture.md (CSV → Azure Storage → Snowflake → dbt → Power BI) and explain each step in one line._

## 4. Data sources
| Source | What | Licence | Downloaded on |
|---|---|---|---|
| NZTA Crash Analysis System (CAS) open data | Crash records | _check page_ | _date_ |
| Stats NZ subnational population estimates | Population by region | _check page_ | _date_ |

## 5. Data model
_Star schema diagram, the grain statement and the bus matrix._

## 6. Key decisions
_Link to docs/decisions.md. Pick the 3 most interesting._

## 7. Data quality
_Link to docs/data-quality-log.md. What did you find, and what did you do about it?_

## 8. Results
_Screenshots of the Power BI report and the 3 to 4 headline findings. Link to the insights memo._

## 9. Cloud setup, cost and clean-up
_Azure resources, Snowflake settings, monthly cost estimate, and how to tear everything down._

## 10. Limitations and next steps
_Be honest. This section earns trust._

## 11. How to run it
_Step-by-step so someone else could reproduce it._
