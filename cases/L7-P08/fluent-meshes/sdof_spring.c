/* L7-P08 cylinder on a spring - CFD Learning (MWI).
   Six DOF properties for the zone "cylinder" (2D, per metre of depth): mass = displaced fluid mass, motion along y only,
   linear spring with equilibrium 0.0025 m below the start. Hook: Dynamic Mesh Zones > cylinder > Six DOF > properties UDF.
   Macro names follow the Fluent UDF Manual section on DEFINE_SDOF_PROPERTIES; check them against your 2025 R2 manual. */
#include "udf.h"

#define K_SPRING 0.6614672   /* N/m per metre of depth: period 1 s with the exact added mass */
#define Y_EQ    -0.0025      /* equilibrium position of the centre, m */

DEFINE_SDOF_PROPERTIES(spring_cylinder, prop, dt, time, dtime)
{
    prop[SDOF_MASS] = 7.853982e-3;        /* kg per metre: rho pi R^2, rho = 1, R = 0.05 */
    prop[SDOF_IXX] = 1.0e-6;
    prop[SDOF_IYY] = 1.0e-6;
    prop[SDOF_IZZ] = 1.0e-6;
    prop[SDOF_ZERO_TRANS_X] = TRUE;       /* move along y only */
    prop[SDOF_ZERO_TRANS_Z] = TRUE;
    prop[SDOF_ZERO_ROT_X] = TRUE;
    prop[SDOF_ZERO_ROT_Y] = TRUE;
    prop[SDOF_ZERO_ROT_Z] = TRUE;
    prop[SDOF_LOAD_F_Y] = -K_SPRING * (DT_CG(dt)[1] - Y_EQ);   /* spring force on the body */
}
