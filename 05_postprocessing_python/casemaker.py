import math
from pathlib import Path

# --- Flight & Geometry Parameters (edit these) ---
SPEED = 16.0          # m/s cruise airspeed
ALPHA_DEG = 0.0       # angle of attack in degrees
CHORD = 0.25          # m chord length
NU = 1.5e-5           # m^2/s kinematic viscosity of air
NU_TILDA = 3.0 * NU   # ~4.5e-5 m^2/s freestream SA variable

# Domain bounds in meters (10c upstream, 20c downstream, +-10c vertical)
X_MIN, X_MAX = -10 * CHORD, 20 * CHORD
Y_MIN, Y_MAX = -10 * CHORD, 10 * CHORD
Z_MIN, Z_MAX = 0.0, 0.01

# Base grid counts (1 cell in Z for 2D planar setup)
NX, NY, NZ = 90, 80, 1

alpha = math.radians(ALPHA_DEG)
ux = SPEED * math.cos(alpha)
uy = SPEED * math.sin(alpha)

HEADER = """FoamFile
{{
    version     2.0;
    format      ascii;
    class       {cls};
    object      {obj};
}}
"""

Path("0").mkdir(exist_ok=True)
Path("system").mkdir(exist_ok=True)

Path("0/U").write_text(HEADER.format(cls="volVectorField", obj="U") + f"""
dimensions      [0 1 -1 0 0 0 0];
internalField   uniform ({ux:.6f} {uy:.6f} 0);
boundaryField
{{
    inlet {{ type fixedValue; value uniform ({ux:.6f} {uy:.6f} 0); }}
    outlet {{ type pressureInletOutletVelocity; value uniform ({ux:.6f} {uy:.6f} 0); }}
    topBottom {{ type slip; }}
    airfoil {{ type noSlip; }}
    frontAndBack {{ type empty; }}
}}
""")

Path("0/p").write_text(HEADER.format(cls="volScalarField", obj="p") + """
dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;
boundaryField
{
    inlet { type zeroGradient; }
    outlet { type fixedValue; value uniform 0; }
    topBottom { type slip; }
    airfoil { type zeroGradient; }
    frontAndBack { type empty; }
}
""")

Path("0/nuTilda").write_text(HEADER.format(cls="volScalarField", obj="nuTilda") + f"""
dimensions      [0 2 -1 0 0 0 0];
internalField   uniform {NU_TILDA:.6e};
boundaryField
{{
    inlet {{ type fixedValue; value uniform {NU_TILDA:.6e}; }}
    outlet {{ type inletOutlet; inletValue uniform {NU_TILDA:.6e}; value uniform {NU_TILDA:.6e}; }}
    topBottom {{ type slip; }}
    airfoil {{ type fixedValue; value uniform 0; }}
    frontAndBack {{ type empty; }}
}}
""")

Path("0/nut").write_text(HEADER.format(cls="volScalarField", obj="nut") + """
dimensions      [0 2 -1 0 0 0 0];
internalField   uniform 0;
boundaryField
{
    inlet { type calculated; value uniform 0; }
    outlet { type calculated; value uniform 0; }
    topBottom { type calculated; value uniform 0; }
    airfoil { type nutkWallFunction; value uniform 0; }
    frontAndBack { type empty; }
}
""")

Path("system/blockMeshDict").write_text(HEADER.format(cls="dictionary", obj="blockMeshDict") + f"""
scale 1;
vertices
(
    ({X_MIN} {Y_MIN} {Z_MIN})
    ({X_MAX} {Y_MIN} {Z_MIN})
    ({X_MAX} {Y_MAX} {Z_MIN})
    ({X_MIN} {Y_MAX} {Z_MIN})
    ({X_MIN} {Y_MIN} {Z_MAX})
    ({X_MAX} {Y_MIN} {Z_MAX})
    ({X_MAX} {Y_MAX} {Z_MAX})
    ({X_MIN} {Y_MAX} {Z_MAX})
);
blocks
(
    hex (0 1 2 3 4 5 6 7) ({NX} {NY} {NZ}) simpleGrading (1 1 1)
);
edges ();
boundary
(
    inlet {{ type patch; faces ((0 4 7 3)); }}
    outlet {{ type patch; faces ((1 2 6 5)); }}
    topBottom {{ type wall; faces ((0 1 5 4) (3 7 6 2)); }}
    frontAndBack {{ type empty; faces ((0 3 2 1) (4 5 6 7)); }}
);
mergePatchPairs ();
""")

# Keep locationInMesh strictly inside fluid and outside airfoil & wake refinement box
loc_x = -2.0 * CHORD
loc_y = 0.0
loc_z = 0.5 * (Z_MIN + Z_MAX)

Path("system/snappyHexMeshDict").write_text(HEADER.format(cls="dictionary", obj="snappyHexMeshDict") + f"""
castellatedMesh true;
snap            true;
addLayers       false;

geometry
{{
    airfoil.stl
    {{
        type triSurfaceMesh;
        name airfoil;
    }}
    wakeBox
    {{
        type searchableBox;
        min ({-0.2*CHORD} {-0.6*CHORD} {Z_MIN});
        max ({4.0*CHORD}  {0.6*CHORD}  {Z_MAX});
    }}
}}

castellatedMeshControls
{{
    maxLocalCells 200000;
    maxGlobalCells 2000000;
    minRefinementCells 10;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 3;

    features ( );

    refinementSurfaces
    {{
        airfoil {{ level (3 4); }}
    }}

    resolveFeatureAngle 30;

    refinementRegions
    {{
        wakeBox {{ mode inside; levels ((1e15 2)); }}
    }}

    locationInMesh ({loc_x} {loc_y} {loc_z});
    allowFreeStandingZoneFaces true;
}}

snapControls
{{
    nSmoothPatch 3;
    tolerance 2.0;
    nSolveIter 30;
    nRelaxIter 5;
    nFeatureSnapIter 10;
    implicitFeatureSnap true;
    explicitFeatureSnap false;
    multiRegionFeatureSnap false;
}}

addLayersControls
{{
    relativeSizes true;
    layers {{}}
    expansionRatio 1.2;
    finalLayerThickness 0.3;
    minThickness 0.1;
    nGrow 0;
    featureAngle 60;
    nRelaxIter 5;
    nSmoothSurfaceNormals 1;
    nSmoothNormals 3;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.3;
    minMedianAxisAngle 90;
    nBufferCellsNoExtrude 0;
    nLayerIter 50;
}}

meshQualityControls
{{
    maxNonOrtho 65;
    maxBoundarySkewness 20;
    maxInternalSkewness 4;
    maxConcave 80;
    minVol 1e-13;
    minTetQuality -1e30;
    minArea -1;
    minTwist 0.02;
    minDeterminant 0.001;
    minFaceWeight 0.05;
    minVolRatio 0.01;
    minTriangleQuality -1;
    minTriangleTwist -1;
    nSmoothScale 4;
    errorReduction 0.75;
}}

writeFlags (scalarLevels layerSets layerFields);
mergeTolerance 1e-6;
""")

print("Generated 0/ and system/ mesh dicts successfully.")