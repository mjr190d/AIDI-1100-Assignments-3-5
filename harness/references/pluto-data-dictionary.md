# PLUTO 24v2 data dictionary (summary)

Converted from `data/raw/pluto_24v2/pluto_datadictionary.pdf` (NYC DCP, May 2024) so agents don't reread the 53-page PDF. Descriptions are shortened; open the PDF for value codes and full rules.

This is PLUTO's column reference. Project terms live in [`GLOSSARY.md`](../../GLOSSARY.md).

CSV columns: 92. Columns in the CSV are lowercase.

| CSV column | Field | Format | Description |
|---|---|---|---|
| `borough` | Borough | Alphanumeric - 2 characters | The borough in which the tax lot is located. |
| `block` | Tax Block | Numeric - 5 digits (99999) | The tax block in which the tax lot is located. |
| `lot` | Tax Lot | Numeric - 4 digits (9999) | The number of the tax lot. |
| `cd` | Community District | Numeric - 3 digits (999) | The community district (CD) or joint interest area (JIA) for the tax lot. The city is divided into 59 community districts and 12 joint interest areas, which are large parks or airports that are not considered part of any community district. |
| `bct2020` | Census Tract 2020 | Alphanumeric - 7 characters | The 2020 census tract in which the tax lot is located. |
| `bctcb2020` | Census Block 2020 | Alphanumeric - 11 characters | The 2020 census block in which the tax lot is located. |
| `ct2010` | Census Tract 2010 | Alphanumeric - 7 characters | The 2010 census tract in which the tax lot is located. |
| `cb2010` | Census Block 2010 | Alphanumeric - 5 characters | The 2010 census block in which the tax lot is located. |
| `schooldist` | School District | Alphanumeric - 2 characters | The school district in which the tax lot is located. |
| `council` | City Council District | Numeric - 2 digits (99) | The city council district in which the tax lot is located. |
| `zipcode` | Zip Code | Alphanumeric - 5 characters | A ZIP code that is valid for one of the addresses assigned to the tax lot. |
| `firecomp` | Fire Company | Alphanumeric - 4 characters | The fire company that services the tax lot. |
| `policeprct` | Police Precinct | Numeric - 3 digits (999) | The police precinct in which the tax lot is located. |
| `healthcenterdistrict` | Health Center District | Numeric - 2 digits (99) | The health center district in which the tax lot is located. Thirty health center districts were created by the City in 1930 to conduct neighborhood focused health interventions. |
| `healtharea` | Health Area | Numeric - 4 digits (9999) | The health area in which the tax lot is located. |
| `sanitboro` | Sanitation District Boro | Numeric - 1 digit | The borough of the sanitation district that services the tax lot. |
| `sanitdistrict` | Sanitation District Number | Numeric – 2 digits | The sanitation district that services the tax lot. |
| `sanitsub` | Sanitation Subsection | Alphanumeric – 2 characters | The subsection of the sanitation district that services the tax lot. |
| `address` | Address | Alphanumeric - 28 characters | An address for the tax lot. |
| `zonedist1` | Zoning District 1 | Alphanumeric - 9 characters | The zoning district classification of the tax lot. Under the Zoning Resolution, the map of New York City is generally apportioned into three basic zoning district categories: Residence (R), Commercial (C) and Manufacturing (M), which are further divided into a range of individual zoning districts, denoted by… |
| `zonedist2` | Zoning District 2 | Alphanumeric - 9 characters | If the tax lot is divided by zoning boundary lines, ZONING DISTRICT 2 represents the zoning classification occupying the second greatest percentage of the tax lot's area. Only zoning districts that cover at least 10% of a tax lot’s area are included. |
| `zonedist3` | Zoning District 3 | Alphanumeric - 9 characters | If the tax lot is divided by zoning boundary lines, ZONING DISTRICT 3 represents the zoning classification occupying the third greatest percentage of the tax lot's area. Only zoning districts that cover at least 10% of a tax lot’s area are included. |
| `zonedist4` | Zoning District 4 | Alphanumeric - 9 characters | If the tax lot is divided by zoning boundary lines, ZONING DISTRICT 4 represents the zoning classification occupying the fourth greatest percentage of the tax lot's area. Only zoning districts that cover at least 10% of a tax lot’s area are included. |
| `overlay1` | Commercial Overlay 1 | Alphanumeric - 4 characters | The commercial overlay assigned to the tax lot. A commercial overlay is a C1 or C2 zoning district mapped within residential zoning districts to serve local retail needs (grocery stores, dry cleaners, restaurants, for example). |
| `overlay2` | Commercial Overlay 2 | Alphanumeric - 4 characters | A commercial overlay assigned to the tax lot. |
| `spdist1` | Special Purpose District 1 | Alphanumeric - 12 characters | The special purpose district assigned to the tax lot. The regulations for special purpose districts are designed to supplement and modify the underlying zoning in order to respond to distinctive neighborhoods with particular issues and goals. Only special purpose districts that cover at least 10% of a tax lot’s… |
| `spdist2` | Special Purpose District 2 | Alphanumeric - 12 characters | The special purpose district assigned to the tax lot. The regulations for special purpose districts are designed to supplement and modify the underlying zoning in order to respond to distinctive neighborhoods with particular issues and goals. Only special purpose districts that cover at least 10% of a tax lot’s… |
| `spdist3` | Special Purpose District 3 | Alphanumeric - 12 characters | The special purpose district assigned to the tax lot. The regulations for special purpose districts are designed to supplement and modify the underlying zoning in order to respond to distinctive neighborhoods with particular issues and goals. Only special purpose districts that cover at least 10% of a tax lot’s… |
| `ltdheight` | Limited Height District | Alphanumeric - 5 characters | The limited height district assigned to the tax lot. A limited height district is superimposed on an area designated as an historic district by the Landmarks Preservation Commission. |
| `splitzone` | Split Boundary Indicator | Alphanumeric - 1 character | A code indicating whether the tax lot is split between multiple zoning features. The split boundary indicator is equal to “Y” if the tax lot has a value for ZONING DISTRICT 2, COMMERCIAL OVERLAY 2, or SPECIAL DISTRICT BOUNDARY 2. |
| `bldgclass` | Building Class | Alphanumeric - 2 characters | A code describing the major use of structures on the tax lot. |
| `landuse` | Land Use Category | Alphanumeric - 2 characters | A code for the tax lot's land use category. |
| `easements` | Number Of  Easements | Numeric - 2 digits (99) | The number of unique easements on the tax lot. |
| `ownertype` | Type Of Ownership Code | Alphanumeric - 1 character | A code indicating type of ownership for the tax lot. |
| `ownername` | Owner Name | Alphanumeric - 81 characters | The name of the owner of the tax lot. |
| `lotarea` | Lot Area | Numeric - 9 digits (999999999) | Total area of the tax lot, expressed in square feet rounded to the nearest integer. |
| `bldgarea` | Total Building Floor Area | Numeric - 11 digits (99999999999) | The total gross area in square feet, except for condominium measurements which come from the Condo Declaration and are net square footage not gross. |
| `comarea` | Commercial Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for commercial use. |
| `resarea` | Residential Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for residential use. |
| `officearea` | Office Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for office use. |
| `retailarea` | Retail Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for retail use. |
| `garagearea` | Garage Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for garage use. |
| `strgearea` | Storage Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for storage or loft purposes. |
| `factryarea` | Factory Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for factory, warehouse or loft use. |
| `otherarea` | Other Floor Area | Numeric - 11 digits (99999999999) | An estimate of the exterior dimensions of the portion of the structure(s) allocated for other than commercial, residential, office, retail, garage, storage, or factory use. |
| `areasource` | Total Building Floor Area Source Code | Alphanumeric - 1 character | A code indicating the methodology used to determine the tax lot's TOTAL BUILDING FLOOR AREA (BldgArea) |
| `numbldgs` | Number Of Buildings | Numeric - 5 digits (99999) | The number of buildings on the tax lot. |
| `numfloors` | Number Of Floors | Numeric - 6 digits (999.99) | The number of full and partial floors starting from the ground floor, for the tallest building on the tax lot. A partial floor is a floor that does not span the entire building envelope. For example, if a building is 3 stories tall and 2 floors cover the entire footprint of the building and one floor covers half of… |
| `unitsres` | Residential Units | Numeric - 5 digits (99999) | The sum of residential units in all buildings on the tax lot. |
| `unitstotal` | Total Units | Numeric - 5 digits (99999) | The sum of residential and non-residential (offices, retail stores, etc.) units for all buildings on the tax lot. |
| `lotfront` | Lot Frontage | Numeric - 7 digits (9999.99) | The tax lot's frontage measured in feet. |
| `lotdepth` | Lot Depth | Numeric - 7 digits (9999.99) | The tax lot's depth measured in feet. |
| `bldgfront` | Building Frontage | Numeric - 7 digits (9999.99) | The building’s frontage along the street measured in feet. |
| `bldgdepth` | Building Depth | Numeric - 7 digits (9999.99) | The building’s depth, which is the effective perpendicular distance, measured in feet. |
| `ext` | Extension Code | Alphanumeric – 2 Characters | A code identifying whether there is an extension on the lot or a garage other than the primary structure. |
| `proxcode` | Proximity Code | Alphanumeric - 1 character | A code describing the physical relationship of the building to neighboring buildings. If there are multiple buildings on the lot, CAMA data for building number 1 is used. |
| `irrlotcode` | Irregular Lot Code | Alphanumeric - 1 character | A code indicating whether the tax lot is irregularly shaped. |
| `lottype` | Lot Type | Alphanumeric - 1 character | A code indicating the location of the tax lot in relationship to another tax lot and/or the water. |
| `bsmtcode` | Basement Type/Grade | Alphanumeric - 1 character | A code describing the building’s basement. |
| `assessland` | Assessed Land Value | Numeric - 11 digits (99999999999) | The assessed land value for the tax lot. |
| `assesstot` | Assessed Total Value | Numeric - 11 digits (99999999999) | The assessed total value for the tax lot. |
| `exempttot` | Exempt Total Value | Numeric - 11 digits (99999999999) | The exempt total value, which is determined differently for each exemption program, is the dollar amount related to that portion of the tax lot that has received an exemption. |
| `yearbuilt` | Year Built | Numeric - 4 digits (9999) | The year construction of the building was completed. |
| `yearalter1` | Year Altered 1 | Numeric - 4 digits (9999) | If a building has only been altered once, YEAR ALTERED 1 is the date that alteration began. |
| `yearalter2` | Year Altered 2 | Numeric - 4 digits (9999) | If a building has only been altered once, this field is blank. |
| `histdist` | Historic District Name | Alphanumeric - 40 characters | The name of the Historic District that the tax lot is within. Historic Districts are designated by the New York City Landmarks Preservation Commission. |
| `landmark` | Landmark Status | Alphanumeric - 35 characters | This value indicates whether the lot contains an individual landmark building, an interior landmark building, or both. |
| `builtfar` | Built Floor Area Ratio | Numeric - 7 digits (9999.99) | The BUILT FLOOR AREA RATIO is the total building floor area divided by the area of the tax lot. |
| `residfar` | Maximum Allowable Residential Far | Numeric - 5 digits (99.99) | The maximum allowable residential floor area ratio, based on the zoning district classification occupying the greatest percentage of the tax lot’s area as reported in ZoneDist1. If the lot is assigned to more than one zoning district and ZoneDist1 does not allow residential uses, MAXIMUM ALLOWABLE RESIDENTIAL FAR… |
| `commfar` | Maximum Allowable Commercial Far | Numeric - 5 digits (99.99) | The maximum allowable commercial floor area ratio, based on the zoning district classification occupying the greatest percentage of the tax lot’s area as reported in ZoneDist1. If the lot is assigned to more than one zoning district and ZoneDist1 does not allow commercial uses, MAXIMUM ALLOWABLE COMMERCIAL FAR is… |
| `facilfar` | Maximum Allowable Community Facility Far | Numeric - 5 digits (99.99) | The maximum allowable community facility floor area ratio, based on the zoning district classification occupying the greatest percentage of the tax lot’s area as reported in ZoneDist1. If the lot is assigned to more than one zoning district and ZoneDist1 does not allow community facility uses, MAXIMUM ALLOWABLE… |
| `borocode` | Boro Code | Numeric - 1 digit (9) | The borough in which the tax lot is located. |
| `bbl` | Borough, Tax Block & Lot | Numeric - 10 digits | A concatenation of the borough code, tax block and tax lot. |
| `condono` | Condominium Number | Numeric - 5 digits | The condominium number assigned to the complex. |
| `tract2010` | Census Tract 2 | Alphanumeric - 6 characters | The 2010 census tract in which the tax lot is located. |
| `xcoord` | X Coordinate | Numeric - 7 digits (9999999) | The X coordinate of the XY coordinate pair which depicts the approximate location of the lot. |
| `ycoord` | Y Coordinate | Numeric - 7 digits (9999999) | The Y coordinate of the XY coordinate pair which depicts the approximate location of the lot. |
| `zonemap` | Zoning Map # | Alphanumeric - 3 characters | The Department of City Planning Zoning Map Number associated with the tax lot’s X and Y Coordinates. If the tax lot is on the border of two or more zoning maps, ZONING MAP # is the zoning map covering the greatest area. |
| `zmcode` | Zoning Map Code | Alphanumeric – 1 character | A code (Y) identifies a tax lot on the border of two or more zoning maps. |
| `sanborn` | Sanborn Map # | Alphanumeric - 8 characters | The Sanborn Map Company map number associated with the tax block and lot. |
| `taxmap` | Tax Map # | Alphanumeric - 5 characters | The Department of Finance paper tax map volume number associated with the tax block and lot. |
| `edesignum` | E-Designation Number | Alphanumeric - 5 characters | The (E) designation number assigned to the tax lot. An (E) designation provides notice of the presence of an environmental requirement pertaining to potential hazardous materials contamination, high ambient noise levels or air emission concerns on a particular tax lot. |
| `appbbl` | Apportionment Bbl | Numeric – 10 digits | The originating BBL (borough, block and lot) from the apportionment prior to the merge, split or property’s conversion to a condominium. |
| `appdate` | Apportionment Date | Numeric – 10 characters | The date of the apportionment. |
| `plutomapid` | Pluto – Dtm Base Map Indicator | Numeric - 1 digit | A code indicating whether the tax lot is in the PLUTO file, the MapPLUTO file with water areas included, and/or the MapPLUTO file that is clipped to the shoreline. |
| `firm07_flag` | 2007 Flood Insurance Rate Map Indicator | Alphanumeric – 1 character | A value of 1 means that some portion of the tax lot falls within the 1% annual chance floodplain as determined by FEMA’s 2007 Flood Insurance Rate Map. |
| `pfirm15_flag` | 2015 Preliminary Flood Insurance Rate Map Indicator | Alphanumeric – 1 character | A value of 1 means that some portion of the tax lot falls within the 1% annual chance floodplain as determined by FEMA’s 2015 Preliminary Flood Insurance Rate Map. |
| `version` | Version Number | Alphanumeric – 6 characters | The version number for this release of PLUTO. |
| `dcpedited` | Changed By Dcp | Alphanumeric – 3 characters | Flag indicating that City Planning has applied a correction to the record. |
| `latitude` | Latitude | Numeric | The WGS 84 latitude of the latitude/longitude coordinate pair for the approximate location of the tax lot. |
| `longitude` | Longitude | Numeric | The WGS 84 longitude of the latitude/longitude coordinate pair for the approximate location of the tax lot |
| `notes` | Notes | Alphanumeric – 20 characters | A text field containing notes of importance to one or more lots. |

CSV columns without a dictionary entry here: none.
