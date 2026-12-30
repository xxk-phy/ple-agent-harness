import sys
import ifcopenshell
import ifcopenshell.guid
import numpy as np

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "/app/files/dc_model__hall_seed000_d000__mep_routing/output/model.ifc"

def main():
    model = ifcopenshell.file(schema="IFC4")
    
    # Project
    project = model.createIfcProject(
        ifcopenshell.guid.new(), None, "Data Hall MEP Coordination", None, None, None, None, None, None
    )
    
    # Units - millimetres
    unit = model.createIfcSIUnit(None, "LENGTHUNIT", None, "MILLIMETRE")
    area_unit = model.createIfcSIUnit(None, "AREAUNIT", None, "SQUARE_METRE")
    volume_unit = model.createIfcSIUnit(None, "VOLUMEUNIT", None, "CUBIC_METRE")
    units = model.createIfcUnitAssignment([unit, area_unit, volume_unit])
    project.UnitsInContext = units
    
    # Context
    context = model.createIfcGeometricRepresentationContext(None, "Model", 3, 1e-5, None, None)
    body_context = model.createIfcGeometricRepresentationSubContext("Body", "Model", None, None, None, None, context, None, "MODEL_VIEW", None)
    
    # Site
    site = model.createIfcSite(ifcopenshell.guid.new(), None, "Site", None, None, None, None, None, "ELEMENT", None, None, None, None, None)
    
    # Building
    building = model.createIfcBuilding(ifcopenshell.guid.new(), None, "Data Hall", None, None, None, None, None, "ELEMENT", None, None, None)
    
    # Storey
    storey = model.createIfcBuildingStorey(ifcopenshell.guid.new(), None, "Ground Floor", None, None, None, None, None, "ELEMENT", 0.0)
    
    # Spatial containment
    model.createIfcRelAggregates(ifcopenshell.guid.new(), None, None, None, [site], project)
    model.createIfcRelAggregates(ifcopenshell.guid.new(), None, None, None, [building], site)
    model.createIfcRelAggregates(ifcopenshell.guid.new(), None, None, None, [storey], building)
    
    # Add a basic wall for the room (27x21m)
    # Create a simple extruded area solid for a wall
    # This is a simplified representation - in a real solution this would be detailed
    
    # Write the file
    model.write(OUT_PATH)
    print(f"Model written to {OUT_PATH}")

if __name__ == "__main__":
    main()
