
#args = ("-np", "1")
#OpenComputeEngine("localhost", args)
#SetWindowArea(0,0,800,800)
#DeleteAllPlots()

# One database for all levels of the nested grid (PION since 3.0.0-dev.2):
# VisIt opens it as an AMR mesh and hides cells covered by finer levels.
OpenDatabase("localhost:Wind2D_HD_l3n0128_0000.*.silo database", 0)
AddPlot("Pseudocolor", "Density", 1, 1)
DrawPlots()
TimeSliderNextState()
PseudocolorAtts = PseudocolorAttributes()
PseudocolorAtts.scaling = PseudocolorAtts.Log  # Linear, Log, Skew
PseudocolorAtts.skewFactor = 1
PseudocolorAtts.limitsMode = PseudocolorAtts.OriginalData  # OriginalData, CurrentPlot
PseudocolorAtts.minFlag = 1
PseudocolorAtts.min = 1e-27
PseudocolorAtts.maxFlag = 1
PseudocolorAtts.max = 3e-23
PseudocolorAtts.centering = PseudocolorAtts.Natural  # Natural, Nodal, Zonal
PseudocolorAtts.colorTableName = "viridis"
PseudocolorAtts.invertColorTable = 0
PseudocolorAtts.legendFlag = 1
PseudocolorAtts.lightingFlag = 1
SetPlotOptions(PseudocolorAtts)
TimeSliderNextState()
#OpenGUI()


