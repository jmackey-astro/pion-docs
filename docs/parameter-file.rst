
.. _parameter-file:
  
******************************************************************
Description of the parameters in PION parameter files
******************************************************************

PION is controlled mainly by a parameter file that sets what kind of initial conditions to set up, what equations to use, the properties of the computational grid, source terms such as stellar wind, and numerical parameters specifying the integration scheme.
The parameter file is ASCII text and each line should contain a key and its value, separated by whitespace.
String values should be input as normal text, floating-point numbers in format ``1.2345`` or ``1.2345e-67`` (PION defaults to run in double precision).
Unless otherwise stated, physical quantities should be input in CGS units, magnetic field in Gauss.
Comment lines that begin with ``#`` are ignored.
Some parameters are required and some are optional; for optional parameters PION will fall back to default values for any parameters that are not given.
The parameters are described in more detail below.

=====================================================
Initial Conditions Generator
=====================================================

There are a number of different problems that can be set up with PION, with source files located in ``source/ics/``.
The parameter ``ics`` determines which problem is set up, with the following options:

=================================  =======================================  ==================================================
Problem (key value)                Location of source file                  Brief description
=================================  =======================================  ==================================================
``Uniform``                        ``basic_tests.cpp``                      Uniform medium, optionally with a radial profile
``ShockTube``                      ``shock_tube.cpp``                       Riemann problem: built-in tests or user-defined
                                                                            left and right states
``Advection``                      ``basic_tests.cpp``                      Advection of an overdense clump
``AdvectSineWave``                 ``basic_tests.cpp``                      Advection of an overdense clump in a sinusoidal
                                                                            velocity field
``DivBPeak``                       ``basic_tests.cpp``                      Divergence-cleaning test with a peak in Bx
``DoubleMachRef``                  ``basic_tests.cpp``                      Double Mach reflection test
``FieldLoop``, ``FieldLoopVz``,    ``basic_tests.cpp``                      Advection of a magnetic field loop
``FieldLoopStatic``
``KelvinHelmholtz``,               ``basic_tests.cpp``                      Kelvin-Helmholtz instability tests
``KelvinHelmholtzStone``,
``KelvinHelmholtzMcNally``
``SmoothWave``, ``SimpleWave``,    ``basic_tests.cpp``                      Smooth flows with known solutions, for measuring
``IsentropicVortex``                                                        the order of accuracy
``LiskaWendroffImplosion``         ``basic_tests.cpp``                      Liska & Wendroff implosion test
``OrszagTang``                     ``basic_tests.cpp``                      2D Orszag-Tang vortex
``TestCIE``, ``TestMC``            ``basic_tests.cpp``                      1D static tests of the cooling and microphysics
``BlastWave``, ``BlastWave_File``  ``blast_wave.cpp``                       Blast wave (e.g. supernova) in a uniform medium,
                                                                            or from a 1D profile in a file
``ShockCloud``                     ``shock_cloud.cpp``                      Shock-cloud interaction
``RadiativeShock``,                ``radiative_shock.cpp``                  1D or 2D radiative shock tests
``RadiativeShockOutflow``
``Clump_Spherical``,               ``spherical_clump.cpp``                  Clump at the origin, in 1D spherical or 2D
``Clump_Axisymmetric``                                                      cylindrical coordinates
``PhotoEvaporatingClump`` (and     ``photoevaporating_clump.cpp``           Photoevaporation of a dense clump
variants, see below)
``PhotEvap_RandomClumps``,         ``photoevaporating_random_clumps.cpp``   Photoevaporation of randomly placed clumps
``PERC``, ``PERC2``,
``PhotEvap_RandomClumps2``
``PE_MC``                          ``photoevaporating_multiclumps.cpp``     Photoevaporation of many random and/or placed
                                                                            clumps
``1Dto2D``                         ``read_1Dto2D.cpp``                      Read a 1D profile and map it onto a 2D or 3D
                                                                            grid
``Supernova``                      ``overwrite-snapshot.cpp``               Add supernova ejecta to an existing snapshot
``LaserAblationAxi``               ``laser_ablation.cpp``                   HEDP laser-ablation test
``Jet``                            ``jet.cpp``                              2D axisymmetric or 3D jet (untested)
=================================  =======================================  ==================================================

Each of these types of initial-condition generator has some distinct parameters that should be set in the parameter file (discussed in more detail below).
Parameters of the state vector that are not given (e.g. a tracer value) are set to -1.0e99, so make sure that all of them are in the parameter file.
Magnetic field values are given in Gauss, unless stated otherwise.

Two parameters are common to most of the generators:

+ ``noise``: if greater than zero, random noise with this fractional amplitude is added to the density and pressure (adiabatic noise, or isothermal for the ``PhotoEvaporatingClump`` types; pressure only for ``ShockTube``).  Not used by ``PE_MC``, ``1Dto2D`` and ``Supernova``.
+ ``InitIons``: with ``InitIons YES`` (and ``EP_chemistry 1``), ``icgen`` integrates the ion fractions to equilibrium after setting up the grid.  The default, ``InitIons LEAVE``, keeps the tracer values set by the generator.

Some other generators are only compiled with extra compile-time flags (``StarBench_*`` tests, ``ReadBBTurbulence``, ``HD_2D_ShockCloud``).


=====================================================
General Parameters
=====================================================

Integration Scheme
-----------------------------------------------

These parameters set the coordinate system, the equations to be solved, and the numerical scheme.
Parameters marked *required* must be in the parameter file; for the others the default is used if they are missing.

=======================  ==================  ==================================================================
Parameter                Default             Description
=======================  ==================  ==================================================================
``ndim``                 required            Number of spatial dimensions: 1, 2 or 3.
``coordinates``          ``cartesian``       Coordinate system: ``cartesian`` (or ``cart``), ``cylindrical``
                                             (``cyl``) or ``spherical`` (``sph``).
``eqn``                  required            Equations to solve: ``euler`` (or ``hd``), ``glm-mhd`` or
                                             ``i-mhd``; see below.
``GAMMA``                required            Adiabatic index of the gas (usually 5/3 = 1.66666666666667).
``solver``               ``4``               Flux solver, by number or name; see below.
``TimeIntegrator``       required            Time integrator: ``euler``, ``midpoint``, ``ssprk2`` or ``ssprk3``
                                             (see `Time Integration and Reconstruction`_).
``Reconstruction``       required            Reconstruction of the face states: ``constant``, ``linear``,
                                             ``weno3``, ``wenoz3``, ``weno5`` or ``wenoz5``.
``SlopeLimiter``         ``0``               Slope limiter for ``linear`` reconstruction: 0 = minmod, 1 = van
                                             Albada, 2 = van Leer, 3 = monotonised central (MC).
``ReconVariables``       ``primitive``       Variables for WENO reconstruction: ``primitive``, ``char_prim`` or
                                             ``char_cons`` (characteristic variables; Euler equations only).
``PositivityLimiter``    ``0``               1 = positivity-preserving flux limiter (Euler equations only).
``OrderOfAccSpace``      --                  Older parameter files, read only if ``Reconstruction`` is missing:
                                             1 = ``constant``, 2 = ``linear``.
``OrderOfAccTime``       --                  Older parameter files, read only if ``TimeIntegrator`` is missing:
                                             1 = ``euler``, 2 = ``ssprk2`` (``midpoint`` before 3.0.0-dev.8).
``CFL``                  required            Courant-Friedrichs-Lewy number (<1 in 1D, <0.5 in 2D, <0.33 in 3D).
``ArtificialViscosity``  required            0 = none; 1 = Falle, Komissarov & Joarder (1998) viscosity;
                                             3 = H-correction of Sanders et al. (1998), for solvers 4, 7, 8, 9
                                             and 10 (see the notes below); 4 = both 1 and 3 (not well tested).
``EtaViscosity``         required for 1, 4   Viscosity parameter for ``ArtificialViscosity`` 1 and 4, in the
                                             range [0,1]; 0.15 is a typical value.
``glm_chyp_multiplier``  ``1.0``             GLM-MHD only: multiplier for the speed of the divergence-cleaning
                                             wave.
``glm_par_limiter``      ``0.3``             GLM-MHD only: parameter for the damping of the divergence-cleaning
                                             wave.
``HLLD_HLL_fallback``    ``1``               HLLD solver (7) only: 1 = use the HLL solver at strong shocks and
                                             density jumps; 0 = HLLD everywhere (see the notes below).
``EntropySwitch``        ``0``               Entropy switch (dual energy), Euler and MHD equations: 0 = off, 1 = on,
                                             2 = entropy everywhere (only for tests).  Needs a tracer named
                                             ``Entropy`` (see the notes below).
``EntropySwitch_eps``    ``0.05``            Entropy switch: pressure jump that marks a shock (relative to the
                                             smallest pressure of the neighbours).
``EntropySwitch_eta``    ``1.0e-3``          Entropy switch: a cell can take its pressure from the entropy only
                                             if its thermal energy is less than this fraction of the total.
``EntropySwitch_eta2``   ``0.1``             Entropy switch: the entropy is reset from the pressure where the
                                             thermal energy is more than this fraction of the total (at least
                                             ``EntropySwitch_eta``).
=======================  ==================  ==================================================================

There are three types of equations:

+ **Euler equations** (``euler``): the inviscid equations of hydrodynamics.
+ **GLM-MHD equations** (``glm-mhd``): ideal magnetohydrodynamics plus the Dedner et al. (2002) divergence-cleaning method for controlling divergence errors in the magnetic field.  Use this for MHD in 2D and 3D.
+ **Ideal MHD equations** (``i-mhd``): magnetohydrodynamics with no method for controlling divergence errors, so only usable in 1D.

The flux solver can be given by number or by name:

======  ====================  ==========  ==============================================================
Number  Name                  Equations   Description
======  ====================  ==========  ==============================================================
0       ``LF``                HD, MHD     Lax-Friedrichs (very diffusive)
1       ``linear``            HD, MHD     linear Riemann solver (not very robust)
2       ``exact``             HD          exact Riemann solver (slow)
3       ``hybrid``            HD          hybrid of the linear and exact Riemann solvers
4       ``roe``               HD, MHD     Roe solver in conserved variables
5       ``roepv``             HD          Roe solver in primitive variables (not recommended)
6       ``fvs``               HD          flux-vector splitting
7       ``hlld``              MHD         HLLD solver (Miyoshi & Kusano 2005), switching to HLL where
                                          needed for stability (``HLLD_HLL_fallback``)
8       ``hll``               HD, MHD     HLL solver (diffusive but robust)
9       ``rcv-hll``           HD          Roe solver in conserved variables, switching to HLL where
                                          there are large density contrasts
10      ``hllc``              HD          HLLC solver (Toro, Spruce & Speares 1994): as accurate as the
                                          Roe solver, and cheaper
======  ====================  ==========  ==============================================================

Notes:

+ The recommended solver for the Euler equations is 10 (HLLC), and for the MHD equations is 7 (HLLD).
+ The HLLD solver (7) uses the more diffusive HLL solver in two cases.
  With ``HLLD_HLL_fallback 1`` (the default), PION marks cells with strongly converging flow and a large pressure gradient, or with a density jump of more than a factor of 5, and uses HLL at their faces.
  This makes the solver robust at strong shocks and contact discontinuities, but more diffusive there.
  With ``HLLD_HLL_fallback 0``, HLLD is used everywhere.
  In both cases HLL is used at any face where one of the intermediate states of the HLLD solution has a negative density or pressure, which can happen next to strongly magnetised (low-:math:`\beta`) gas.
+ With ``HLLD_HLL_fallback 0``, use the SSP-RK2 time integrator (``TimeIntegrator ssprk2``).
  The midpoint integrator can give negative densities at strong contact discontinuities without the fallback (for example in a 3D MHD bow shock), and PION warns about this combination.

  .. versionadded:: 3.0.0-dev.2
     ``HLLD_HLL_fallback``, the HLL flux for unphysical HLLD intermediate states, and the HLLC solver (10).
+ The solvers that resolve contact and shear waves exactly (Roe, HLLC, HLLD) are unstable at strong shocks aligned with the grid: an odd-even pattern develops along the shock, which can grow into the "carbuncle", a bulge of the shock that travels upstream.
  The H-correction (``ArtificialViscosity 3``; Sanders, Morano & Druguet 1998) suppresses this.
  At each face it calculates :math:`\eta=\frac{1}{2}(|\Delta u|+|\Delta c|)` from the jumps of the normal velocity and the fastest signal speed between the reconstructed states, takes the maximum over the face and its transverse neighbours (four in 2D, eight in 3D), and replaces the speed :math:`|S|` of every wave of the Riemann solution by :math:`\max(|S|,\eta)`.
  Away from strong shocks :math:`\eta` is small and the flux does not change.
  It works with the solvers 4 (Roe), 7 (HLLD), 8 (HLL), 9 (Roe/HLL) and 10 (HLLC), with the Euler and MHD equations, and is ignored by the others.
  In a test with a stationary Mach 6 shock, it removes the carbuncle at 1st order; at 2nd order it removes the odd-even pattern at the shock, but a slow corrugation of the shock on the longest wavelength of the domain can grow instead (``tools/carbuncle/`` in the PION source; see :ref:`benchmark-tools`).
  It can help where strong shocks are aligned with the grid over many cells, e.g. bow shocks and wind termination shocks in Cartesian grids.

  .. versionchanged:: 3.0.0-dev.4
     The H-correction works with the HLL, HLLC and HLLD solvers (before, only with the Roe solvers), and the maximum of :math:`\eta` is taken over the right transverse faces (before, it missed the faces on the negative side of the perpendicular axes).
     Simulations with ``ArtificialViscosity 3`` in 2D and 3D give different results than before.
+ The entropy switch (``EntropySwitch 1``) is for hypersonic flows, such as fast stellar winds, in which the thermal energy is a tiny fraction of the total energy.
  The pressure from the total energy minus the kinetic energy then has a large relative error, and the gas is heated numerically, e.g. where two inflows meet at the staircase boundary of a wind region in 2D and 3D.
  With the switch, the specific entropy :math:`s=p/\rho^\gamma` is advected as the tracer ``Entropy``, which must be in the list of tracers (its value in the initial conditions does not matter: at the start of a simulation it is set from the pressure).
  A cell takes its pressure from the entropy, :math:`p=s\rho^\gamma`, instead of from the total energy, if it is not in or next to a shock (converging flow and a pressure jump between its neighbours of more than ``EntropySwitch_eps``) and its thermal energy is less than ``EntropySwitch_eta`` of the total energy.
  Only in those cells is the total energy not conserved.
  The entropy is reset from the pressure at shocks, where the thermal energy is more than ``EntropySwitch_eta2`` of the total, and in boundary cells (e.g. wind regions).
  It works on uniform and nested grids and with the microphysics.
  With the MHD equations (``i-mhd``, ``glm-mhd``) the thermal energy is compared with the sum of the thermal, kinetic and magnetic energies, so the switch also acts in slow, low-beta gas, where the pressure from the total energy is just as inaccurate.
  The heating by numerical reconnection and by the dissipation of the magnetic field at current sheets away from shocks is then lost in the cells that use the entropy.
  On the command line it can be set with ``entropy=``, ``entropy_eta=`` and ``entropy_eta2=`` (see :ref:`command-line`).

  .. versionadded:: 3.0.0-dev.4
     ``EntropySwitch``, ``EntropySwitch_eps``, ``EntropySwitch_eta`` and ``EntropySwitch_eta2``; also with the MHD equations.
+ GAMMA should be in the range (1,2).
+ The CFL parameter for an unsplit scheme should be <1/ndim.
+ Cartesian coordinates are available in 1D, 2D and 3D, with all equations.
+ Cylindrical coordinates are only available in 2D :math:`(z,R)` with rotational symmetry in the :math:`\theta` direction.  The radial coordinate (``y`` axis) should begin at :math:`R=0` and use an axisymmetric boundary condition.

  .. versionchanged:: 3.0.0-dev.3
     The source terms of the :math:`\theta` components of the velocity and magnetic field were missing from the :math:`R` direction: the centrifugal force, the conservation of angular momentum, the hoop stress of the toroidal field and the induction of :math:`B_\theta`.
     Simulations with rotation (e.g. ``WIND_[i]_vrot`` > 0) or a toroidal magnetic field give different results than before.
+ Spherical coordinates are only available in 1D (radial coordinate), with reflection symmetry at :math:`r=0`, and only for the Euler equations.


.. _time-integration:

Time Integration and Reconstruction
-----------------------------------------------

.. versionadded:: 3.0.0-dev.2
   ``TimeIntegrator``, ``Reconstruction``, ``SlopeLimiter``, ``ReconVariables`` and ``PositivityLimiter``.
   Older parameter files, with ``OrderOfAccTime`` and ``OrderOfAccSpace``, still work.

.. versionchanged:: 3.0.0-dev.8
   ``OrderOfAccTime 2`` gives ``ssprk2`` (it gave ``midpoint`` before), and ``icgen`` warns about it.

PION is a finite-volume code: in each step it reconstructs the state of the gas at both faces of each cell from the cell averages (``Reconstruction``), solves a Riemann problem at each face (``solver``), and advances the cells in time with the fluxes (``TimeIntegrator``).
Snapshots store the schemes, so a restart uses the same schemes unless they are changed on the command line (``timeint=``, ``recon=``, ``limiter=``, ``reconvars=``, ``poslim=``; see :ref:`command-line`).

**Time integrators** (``TimeIntegrator``, by name or number):

======  ============  ==========================================================================
Number  Name          Description
======  ============  ==========================================================================
0       ``midpoint``  Predictor-corrector scheme: a half step with ``constant`` reconstruction,
                      then a full step with ``linear`` reconstruction.  Needs ``linear``.
                      ``OrderOfAccTime 2`` gave this scheme before 3.0.0-dev.8.  Deprecated
                      (see below).
1       ``ssprk2``    Strong-stability-preserving Runge-Kutta, 2nd order (Heun's method): two
                      stages, each with the full reconstruction.  ``OrderOfAccTime 2`` gives
                      this scheme (since 3.0.0-dev.8).
2       ``ssprk3``    Strong-stability-preserving Runge-Kutta, 3rd order (Shu & Osher 1988): three
                      stages.
3       ``euler``     Forward Euler, 1st order.  With ``constant`` reconstruction this is the
                      1st-order scheme (``OrderOfAccTime 1``).
======  ============  ==========================================================================

**Reconstruction** (``Reconstruction``, by name or number):

======  ============  ==========================================================================
Number  Name          Description
======  ============  ==========================================================================
0       ``constant``  Piecewise constant (1st order).
1       ``linear``    Piecewise linear with the slope limiter ``SlopeLimiter`` (2nd order).
2       ``weno3``     WENO, 3-cell stencil, Jiang & Shu weights (3rd order in 1D).
3       ``wenoz3``    WENO-Z, 3-cell stencil, Borges et al. weights.
4       ``weno5``     WENO, 5-cell stencil, Jiang & Shu weights (5th order in 1D).
5       ``wenoz5``    WENO-Z, 5-cell stencil.
======  ============  ==========================================================================

The schemes are 2nd order at best in 2D and 3D, because the fluxes are evaluated at the face centres, but WENO is much less diffusive than ``linear`` at the same resolution.

**Recommendations:**

+ Use ``TimeIntegrator ssprk2`` with ``Reconstruction linear`` for production runs.
  With a less diffusive limiter (1, van Albada, or 2, van Leer) it resolves shear layers and instabilities much better, at about the same cost per step as midpoint.
+ ``TimeIntegrator midpoint`` is deprecated (since 3.0.0-dev.7), and PION warns at start-up when it is used.
  Until 3.0.0-dev.7 it was the default (``OrderOfAccTime 2`` gave it); since 3.0.0-dev.8 ``OrderOfAccTime 2`` gives ``ssprk2``, so old parameter files give slightly different results unless they set ``TimeIntegrator midpoint``.
  Snapshots written before 3.0.0-dev.2 do not store the time integrator: PION stops when it restarts from one of them (with ``OrderOfAccTime 2``) unless ``timeint=`` is given on the command line.
  Use ``timeint=midpoint`` to go on with the scheme the run started with, or ``timeint=ssprk2``.
  It is not strong-stability preserving, and it is only 1st order in time at fixed resolution.
  With van Leer or MC it fails at strong contact discontinuities (for example next to a stellar-wind boundary), and even with minmod it can give cells with negative total energy at strong shocks.
  Their pressure is then set to a floor, which adds energy: in a 3D nested-grid blast wave with MC, total energy was conserved only to 3e-5, against 1e-13 with ``ssprk2``.
+ MC (``SlopeLimiter 3``) is the least diffusive limiter, and can fail at strong contacts even with ``ssprk2``.
+ ``ssprk3`` is 3rd order in time; it needs three stages per step instead of two.
+ ``euler`` with ``linear`` reconstruction is only 1st order in time, needs CFL of at most 0.5, and is not TVD; PION warns about it.

**Pressure floors:** a negative pressure after an update is replaced by a floor: the temperature ``EP_Min_Temperature`` with microphysics, otherwise ``p = 0.01 rho``.
Small floors are routine in cold supersonic flows (where the thermal energy is a small difference of large energies) and at low plasma beta.
When a floor adds more than half of a cell's energy, or the total energy was negative, PION logs a warning once per step with the number of such cells (since 3.0.0-dev.7): total energy is not conserved there.

**Restrictions:**

+ ``midpoint`` needs ``Reconstruction linear``.
+ WENO needs Cartesian coordinates.
  It is not allowed with ``midpoint``; use ``ssprk2`` or ``ssprk3``.
  ``weno5`` and ``wenoz5`` with ``ssprk3`` are not yet possible on nested grids (they would need 9 ghost layers); use ``ssprk2``.
+ Cells whose WENO stencil touches an internal boundary (e.g. a stellar-wind boundary) use ``linear`` reconstruction.
  WENO is not positivity preserving: in very hot, low-density gas (wind bubbles) it can fail where ``linear`` survives.

**WENO in characteristic variables** (``ReconVariables``, Euler equations only):
by default WENO reconstructs the primitive variables (density, pressure, velocity).
``char_prim`` and ``char_cons`` reconstruct the characteristic variables of the Euler equations instead, which removes most of the oscillations of WENO at strong shocks.
``char_cons`` is more accurate for smooth flows, but damps the Kelvin-Helmholtz instability at low resolution; ``char_prim`` is the better choice for shear flows.
``ReconVariables`` has no effect with ``constant`` or ``linear`` reconstruction.

**Positivity-preserving flux limiter** (``PositivityLimiter 1``, Euler equations only):
where a face flux would make the density or pressure of one of the two cells negative in a stage, PION mixes it with the very diffusive Lax-Friedrichs flux, just enough to keep both positive (Hu, Adams & Shu 2013).
Elsewhere the fluxes are unchanged.
This guarantees positive density and pressure with the forward-Euler stages of ``euler``, ``ssprk2`` and ``ssprk3`` for CFL :math:`\leq 1/(2\,\mathrm{ndim})`; PION warns if the CFL number is larger.
With the entropy switch (``EntropySwitch 1``), cells that take their pressure from the entropy are checked for positive density only, because their pressure from the total energy is not used (since 3.0.0-dev.6).
Before, the limiter mixed in the Lax-Friedrichs flux at most faces of cold, hypersonic winds, which in cylindrical coordinates drove a spurious jet along the symmetry axis.


Computational Grid
-----------------------------------------------

The PION computational grid is a uniform rectilinear grid in 1, 2 or 3 spatial dimensions.
Grid cells must be cubes (squares in 2D): the range divided by the number of cells must be the same along each axis.
Static mesh-refinement (nested grids) is implemented for the case where each refinement level has the same shape and number of cells as the coarser level above it, but the spatial resolution is a factor of 2 higher and so the grid covers 1/2 of the domain of the coarser grid in each dimension.
The focus of the nested grid must be at the centre of the domain, the negative boundary or the positive boundary for each dimension.
The number of refinement levels is in principle unlimited, but snapshots can only be written every coarse timestep and this imposes a practical limit: for 10 grid levels there are 512 finest-level timesteps per coarsest-level step, and one may wish to save a snapshot at least this often.
The coarsest level is denoted ``level 0``, and each refined level has a higher level number.
See :ref:`nested-grid` for how the levels are set up and used, and :ref:`parallel` for the restrictions on nested grids in runs with MPI.

The parameters are:

========================  ==================  ================  =================================================================
Parameter                 Type                Default           Description
========================  ==================  ================  =================================================================
``NGridX``                integer             required          Number of grid cells in :math:`\hat{x}`-direction
``NGridY``                integer             required (2D/3D)  Number of grid cells in :math:`\hat{y}`-direction
``NGridZ``                integer             required (3D)     Number of grid cells in :math:`\hat{z}`-direction
``Xmin``                  double              required          Negative boundary in :math:`\hat{x}`-direction (level 0), in cm
``Ymin``                  double              required (2D/3D)  Negative boundary in :math:`\hat{y}`-direction (level 0), in cm
``Zmin``                  double              required (3D)     Negative boundary in :math:`\hat{z}`-direction (level 0), in cm
``Xmax``                  double              required          Positive boundary in :math:`\hat{x}`-direction (level 0), in cm
``Ymax``                  double              required (2D/3D)  Positive boundary in :math:`\hat{y}`-direction (level 0), in cm
``Zmax``                  double              required (3D)     Positive boundary in :math:`\hat{z}`-direction (level 0), in cm
``grid_nlevels``          integer             1                 Number of grid levels for static mesh-refinement (>=1)
``NG_centre_XX``          double              0.0               Focus of nested-grid refinement in X (cm)
``NG_centre_YY``          double              0.0               Focus of nested-grid refinement in Y (cm)
``NG_centre_ZZ``          double              0.0               Focus of nested-grid refinement in Z (cm)
``NG_refine_XX``          integer             1                 Refine in X direction? (1 = yes)
``NG_refine_YY``          integer             1                 Refine in Y direction? (1 = yes)
``NG_refine_ZZ``          integer             1                 Refine in Z direction? (1 = yes)
========================  ==================  ================  =================================================================


.. _parameter-output:

Output and time control
-----------------------------------------------

====================  ==================  ================  =================================================================
Parameter             Type                Default           Description
====================  ==================  ================  =================================================================
``OutputPath``        string              required          Directory (or other prefix) put in front of ``OutputFile`` for the
                                                            snapshots written by ``pion``, e.g. ``./`` or ``/scratch/run1/``.
                                                            Include the trailing ``/``.
``OutputFile``        string              required          Base name of the snapshot files.  ``icgen`` writes the
                                                            initial conditions to this name (without ``OutputPath``).
``OutputFileType``    string              required          ``silo`` (recommended), ``fits`` (uniform grids only), ``text``,
                                                            or ``both`` (FITS and text).
``OutputFrequency``   integer             required          Write a snapshot every N timesteps (of level 0), if
                                                            ``OutputCriterion`` is 0.
``OutputCriterion``   integer             0                 0: write snapshots every ``OutputFrequency`` timesteps; 1: every
                                                            ``OPfreqTime`` seconds of simulation time.
``OPfreqTime``        double              0                 Time between snapshots (s), if ``OutputCriterion`` is 1.
``StartTime``         double              required          Simulation time of the initial conditions (s).
``FinishTime``        double              -1                Simulation time (s) at which to stop.  If negative, the run
                                                            continues until it is stopped by other means.
====================  ==================  ================  =================================================================

Snapshot file names have the form ``<OutputFile>_<filecount>.<step>.silo`` on uniform grids, and ``<OutputFile>_level<NN>_<filecount>.<step>.silo`` (one file per level) on nested grids, where ``<filecount>`` is a 4-digit counter starting at ``0000`` for snapshots where it is more efficient to write multiple files, and ``<step>`` is the timestep number, written with 8 digits ``00000000``.
Parallel runs may write more than one file per level for large grids in 3D.
Every snapshot can be used to restart the simulation (see :ref:`command-line-restart`); there are no separate checkpoint files.
Most of these parameters can be changed when restarting a simulation with the command-line options of ``pion`` (see :ref:`command-line`), e.g. ``opfreq_time=``, ``finishtime=`` or ``outfile=``.


Boundary Conditions
-----------------------------------------------

+---------------------+----------+--------------------------------------------------------------+
| parameter name      |  type    | description                                                  |
+=====================+==========+==============================================================+
| ``BC_XN``           |  string  | boundary condition for negative x-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_XP``           |  string  | boundary condition for positive x-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_YN``           |  string  | boundary condition for negative y-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_YP``           |  string  | boundary condition for positive y-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_ZN``           |  string  | boundary condition for negative z-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_ZP``           |  string  | boundary condition for positive z-direction                  |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_Ninternal``    |  integer | Number of internal boundary regions (stellar wind)           |
+---------------------+----------+--------------------------------------------------------------+
| ``BC_INTERNAL_000`` |  string  | type of 1st internal boundary region (if ``BC_Ninternal`` >0)|
+---------------------+----------+--------------------------------------------------------------+

The possible values for the boundary conditions are listed in :ref:`ref-boundary-conditions`.


.. _parameter-tracers:

Tracers and microphysics
-----------------------------------------------

Passive tracers are extra variables that are advected with the gas.
They are used for the ion fractions and element abundances of the microphysics modules, and to follow e.g. the material from a stellar wind.

=================  ==================  ================  =================================================================
Parameter          Type                Default           Description
=================  ==================  ================  =================================================================
``ntracer``        integer             0                 Number of passive tracers.
``Tracer000``      string              required          Name of each tracer: ``Tracer000``, ``Tracer001``, ... up to
                                       (if ``ntracer``   ``ntracer`` - 1 (three digits).
                                       > 0)
``chem_code``      string              none              Microphysics module, e.g. ``MPv3`` or ``NEMO``; see
                                                         :ref:`ref-microphysics`.  Only used if ``EP_chemistry`` is 1.
``InitIons``       string              ``LEAVE``         ``icgen`` only.  ``LEAVE`` keeps the ion fractions set by the
                                                         initial conditions.  With ``YES`` (and ``EP_chemistry 1``),
                                                         ``icgen`` sets them to their equilibrium values.
=================  ==================  ================  =================================================================

The tracer names that each microphysics module expects are described in :ref:`ref-microphysics` (for NEMO, see :ref:`ref-nemo`).
The initial values of the tracers are set by the initial-conditions parameters, e.g. ``UNIFORM_ambTR[n]``, and the values in stellar winds by ``WIND_[i]_TR[n]``.


.. _parameter-extra-physics:

Extra physics
-----------------------------------------------

Parameters starting with ``EP_`` switch on extra physics.
All are optional.
Some of them can be overridden on the command line when (re)starting ``pion``, but see the warning in :ref:`command-line`.

==========================  ===========  ======================================================================
Parameter                   Default      Description
==========================  ===========  ======================================================================
``EP_dynamics``             1            Hydrodynamics on (1) or off (0, e.g. to evolve only the
                                         microphysics and radiation).
``EP_raytracing``           0            Ray-tracing of the radiation sources (1) or not (0).
``EP_chemistry``            0            Use the microphysics module set by ``chem_code`` (1) or not (0).
``EP_cooling``              0            Radiative cooling: 0 for none; with ``EP_chemistry 0`` this
                                         selects a cooling function of ``mp_only_cooling``, and for the
                                         microphysics modules it switches cooling on.  See
                                         :ref:`ref-microphysics`.
``EP_update_erg``           1            Heating and cooling change the gas energy (1), or not (0).
``EP_MP_timestep_limit``    1            How the microphysics limits the timestep: 0 = no limit;
                                         1 = cooling time; 2 = cooling and recombination times;
                                         3 = cooling, recombination and ionisation times (not
                                         working); 4 = recombination time; 5 = also with implicit
                                         ray-tracing (``RT_update 1``).  MPv3, MPv5, MPv6, MPv7 and
                                         MPv8 ignore this value and always use 1.  With NEMO the
                                         parameter is required (no default) and must be 0, 1 or 5,
                                         with its own meaning for each; 5 is recommended (see
                                         :ref:`ref-nemo`).
``EP_MP_dt_shock``          0            NEMO with ``EP_MP_timestep_limit 5`` only: 1 removes the
                                         limit on the change of internal energy in cooling cells of
                                         shocks (see :ref:`ref-nemo`).
``EP_Min_Temperature``      0            Minimum gas temperature (K).
``EP_Max_Temperature``      1.0e100      Maximum gas temperature (K).
``EP_Hydrogen_MassFrac``    0.7154       Hydrogen mass fraction X, used by some microphysics modules
                                         (default from Asplund et al. 2009) but not NEMO.
``EP_Helium_MassFrac``      0.2703       Helium mass fraction Y, used by some microphysics modules.
``EP_Metal_MassFrac``       0.0142       Metal mass fraction Z, used by some microphysics modules.
``EP_coll_ionisation``      0            NEMO: collisional ionisation.
``EP_phot_ionisation``      0            NEMO: photoionisation (needs ``EP_raytracing 1``).
``EP_rad_recombination``    0            NEMO: radiative recombination.
``EP_charge_exchange``      0            NEMO: charge exchange (needs ``EP_coll_ionisation 1``).
``EP_cr_ionisation``        0            NEMO: cosmic-ray ionisation (needs ``EP_coll_ionisation 1``).
``EP_onthespot_radiation``  0            NEMO: on-the-spot approximation for the diffuse radiation.
``EP_nemo_reltol``          1.0e-6       NEMO: relative tolerance of the CVODE integration.
``EP_nemo_abstol``          1.0e-12      NEMO: absolute tolerance for the mass fractions.
``EP_nemo_minerg``          1.0e-20      NEMO: absolute tolerance for the internal energy.
``EP_sat_thermal_cond``     0            Must be 0: thermal conduction is switched off, and PION stops if
                                         this is 1 (since 3.0.0-dev.8; it has no test and was never
                                         checked against analytic solutions).
``EP_tc_strength``          1.0          Strength of thermal conduction (not used).
``EP_compton_cool``         0            Compton cooling of the gas by the radiation of the stars with
                                         stellar winds (1) or not (0).  With NEMO, the radiation of NEMO's
                                         ionising sources is used instead, so ``EP_compton_cool 1`` needs
                                         ``EP_phot_ionisation 1`` and an ionising source.
``EP_wind_acceleration``    0            Allow accelerating winds (``WIND_[i]_acceleration``) and the line
                                         force of the stars' radiation on other winds (``WIND_[i]_CAK_k``):
                                         1 = yes.  See :ref:`parameter-winds-acceleration`.
``EP_shocked_tracer``       0            Index of a tracer that is set to 1 in gas that has passed through a
                                         shock (0 = not used).  See ``time_integrator.cpp``
``EP_dust_tracer``          0            Index of a tracer that is set to 1 in shocked gas that is cool and
                                         dense enough to form dust (0 = not used).  Needs
                                         ``EP_shocked_tracer``.  See ``time_integrator.cpp``
``EP_two_temperature``      0            Two-temperature model: separate electron and ion temperatures (1)
                                         or not (0).  Needs a tracer named ``Te_T``.  See
                                         :ref:`ref-two-temperature`.
``EP_2T_shock_heating``     3            Two-temperature model: electron heating at shocks, 0 = equal
                                         temperatures, 1 = minimal (adiabatic compression of the electrons),
                                         2 = fixed :math:`T_e/T_i` (``EP_2T_beta0``), 3 = Ghavamian et al.
                                         (2007).
``EP_2T_beta0``             1.0          Two-temperature model: :math:`T_e/T_i` behind a shock for
                                         ``EP_2T_shock_heating 2``, in (0,1].
``EP_2T_vcrit``             4.0e7        Two-temperature model: shock speed (cm/s) above which
                                         :math:`T_e/T_i=(v_\mathrm{crit}/v_\mathrm{sh})^2` behind a shock, for
                                         ``EP_2T_shock_heating 3``.
``EP_2T_Mach_min``          2.0          Two-temperature model: shocks with a lower Mach number heat
                                         electrons and ions equally.
``EP_2T_coulomb``           1            Two-temperature model: Coulomb energy exchange between electrons
                                         and ions (1), or not (0, only for tests).
``EP_shock_output``         0            1 = write the shock speed and Mach number of shocked cells to the
                                         snapshots (``ShockSpeed``, ``ShockMach``), also without the
                                         two-temperature model.
==========================  ===========  ======================================================================

The NEMO parameters are described in more detail in :ref:`ref-nemo`.


Units
-----------------------------------------------

PION uses CGS units, with magnetic field in Gauss.
Internally PION solves the MHD equations in units such that factors of :math:`4\pi` do not appear, but these are rescaled by :math:`\sqrt{4\pi}` on reading from and writing to snapshots, and so the snapshots have magnetic field units of Gauss.


=====================================================
Source terms
=====================================================


Radiation sources
--------------------

The parameter ``RT_Nsources`` is an integer setting the number of radiation sources (default 0).
Each source ``i``, numbered from 0, has parameters of the form ``RT_[name]_[i]`` that describe the radiation field emitted.
Ray-tracing must also be switched on with ``EP_raytracing 1``.

+------------------------+-----------+------------------------------------------------------------------------+
| parameter key          | value type| description                                                            |
+========================+===========+========================================================================+
| ``RT_position_[i]_[n]``| double    | Position of source along axis ``n`` (cm).  Value >1e100 (or <-1e100)   |
|                        |           | implies a source at infinity.  Required.                               |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_star_____[i]``    | integer   | Index of the star (see :ref:`parameter-stars`) that the source is      |
|                        |           | attached to; the source then takes its position from the star.         |
|                        |           | Default -1 (not attached).                                             |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_src_type_[i]``    | integer   | 1 = point source (tested), 2 = diffuse radiation (untested).  Required.|
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_at_infty_[i]``    | integer   | 1: source is at infinity, 0: point source obeying inverse square law.  |
|                        |           | Required.                                                              |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_update___[i]``    | integer   | 1: C2-ray update (Mellema et al. 2006), where the time integration     |
|                        |           | happens during the ray-trace; 2: Mackey (2012) update, where only the  |
|                        |           | column densities are calculated during the ray-trace.  2 is            |
|                        |           | recommended.  Required.                                                |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_effect___[i]``    | integer   | 1: UV heating, 4: monochromatic photoionizing field, 5: multifrequency |
|                        |           | photoionization; for NEMO, 7-12 select the stellar spectrum            |
|                        |           | (see :ref:`ref-nemo`), which the SED column of an evolving star's      |
|                        |           | table can change (see :ref:`evolving-stars`).  Required.               |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_Tau_var__[i]``    | integer   | Set to 0 (only used for a special diagnostic source type).  Required.  |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_Nbins____[i]``    | integer   | Number of energy bins for the radiation field: 1, or 15 for NEMO.      |
|                        |           | Required.                                                              |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_EVO_FILE_[i]``    | string    | Deprecated: attach the source to a star with an evolution table        |
|                        |           | instead (see :ref:`evolving-stars`).  The name of a text file with the |
|                        |           | time evolution of the source, which PION turns into a star's table.    |
|                        |           | Default ``NOFILE``.                                                    |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_strength_[i]``    | double    | Luminosity in erg/s for a multi-frequency source,                      |
|                        |           | or in photons/s for a monochromatic source. For a source at infinity   |
|                        |           | this is the incident flux (erg/cm2/s or photons/cm2/s).                |
|                        |           | Replaced by the table of an evolving star.  Required.                  |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_Rstar____[i]``    | double    | Stellar radius in ``R_sun``.  Replaced by an evolving star's table.    |
+------------------------+-----------+------------------------------------------------------------------------+
| ``RT_Tstar____[i]``    | double    | Stellar effective temperature in K.  Replaced by an evolving star's    |
|                        |           | table.                                                                 |
+------------------------+-----------+------------------------------------------------------------------------+

The microphysics module calculates the opacity of the gas for the radiation; the old parameter ``RT_Tau_src__[i]`` is no longer used.
For more than one ionising source, use MPv3, MPv5, MPv6, MPv7 or NEMO (see :ref:`ref-microphysics`).

Near a star of finite size (``RT_Rstar____[i]`` > 0), photons from the stellar limb cross a spherical shell at an angle, so a shell of radial thickness :math:`\Delta r` at distance :math:`r` absorbs as much as a shell of thickness :math:`W\Delta r` would absorb from a point source, with the dilution factor :math:`W = 2/\left(1+\sqrt{1-(R_*/r)^2}\right)` (2 at the stellar surface).
The ray-tracer multiplies the optical depth of each cell by :math:`W`, and the microphysics (MPv3, MPv5-8 and NEMO) uses :math:`W` in the photoionisation and heating rates of the cell, so that every photon taken out of the rays is absorbed somewhere and the number of photons is conserved.
:math:`W` is set to 1 beyond :math:`100R_*`, where it differs from 1 by less than :math:`2.5\times10^{-5}`.
The radiation energy density of the stars for Compton cooling (``EP_compton_cool``) includes the same factor.

.. versionchanged:: 3.0.0-dev.4
   The ray-tracer, MPv3 and MPv5-8 include the dilution factor (before, only NEMO's rates did, which did not conserve photons near a star).


.. _parameter-stars:

Stars
-------------

Stars are point masses that stellar-wind sources and radiation sources can be attached to (with ``WIND_[i]_star`` and ``RT_star_____[i]``).
Attached sources take their position from the star, so if the star moves, the sources move with it.
Moving stars are moved by an N-body integration of their mutual gravity.

+---------------------------+--------------------------------------------+-------------------------------------+
| Parameter                 |   Description                              |   Units/values                      |
+===========================+============================================+=====================================+
| ``STAR_Nstars``           | Number of stars                            | Default 0                           |
+---------------------------+--------------------------------------------+-------------------------------------+
| ``STAR_[i]_pos[n]``       | Position of star ``i`` along axis ``n``    | cm (required)                       |
+---------------------------+--------------------------------------------+-------------------------------------+
| ``STAR_[i]_velocity[n]``  | Velocity of star ``i`` along axis ``n``    | cm/s (default 0)                    |
+---------------------------+--------------------------------------------+-------------------------------------+
| ``STAR_[i]_mass``         | Mass of the star                           | :math:`\mathrm{M_{\odot}}`          |
+---------------------------+--------------------------------------------+-------------------------------------+
| ``STAR_[i]_moving``       | Does the star move? (1 = yes, 0 = no)      | Default 0                           |
+---------------------------+--------------------------------------------+-------------------------------------+
| ``STAR_[i]_evo_file``,    | Evolution table of the star, and how it is | See :ref:`evolving-stars-params`    |
| ``STAR_[i]_evo_*``        | used                                       | (default ``NOFILE``: no table)      |
+---------------------------+--------------------------------------------+-------------------------------------+

Parameter files without ``STAR_`` parameters, but with a moving wind source (``WIND_[i]_moving_star 1``), still work: PION creates a star for each moving wind source.
A star with an evolution table drives the properties of its winds and radiation sources in time, see :ref:`evolving-stars`.


.. _parameter-winds:

Stellar Winds
-------------

The parameter ``WIND_NSRC`` is an integer setting the number of stellar-wind sources.
These are implemented as a spherical boundary region in which the fluid quantities are set according to the wind parameters for each source.

There are four types of stellar wind (``WIND_[i]_type``):

+ 0: spherically symmetric wind, constant in time;
+ 1: spherically symmetric wind that evolves in time, from the evolution table of the star it is attached to (see :ref:`evolving-stars`);
+ 2: latitude-dependent wind of a rotating star (Langer et al. 1999 model);
+ 3: latitude-dependent wind of a rotating star (modified version of the Langer et al. 1999 model).

Winds of types 2 and 3 evolve in time if their star has an evolution table, and are constant if not (see :ref:`parameter-winds-rotating`).

The parameters, with the units they are given in, are:

+------------------------------+--------------------------------------------+-------------------------------------+
| Parameter                    |   Description                              |   Units/values                      |
+==============================+============================================+=====================================+
| ``WIND_[i]_pos[n]``          | Source position, :math:`n\in[0,1,2]`       | cm (required)                       |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_velocity[n]``     | Source velocity, :math:`n\in[0,1,2]`       | cm/s (default 0)                    |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_radius``          | Radius of wind injection region            | cm (required)                       |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_type``            | Type of wind (see above)                   | 0, 1, 2 or 3 (required)             |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_mdot``            | Mass-loss rate from star                   | :math:`\mathrm{M_{\odot}\,yr}^{-1}` |
|                              | :math:`\dot{M}`                            | (required)                          |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_vinf``            | Terminal velocity of wind                  | :math:`\mathrm{km\,s}^{-1}`         |
|                              |                                            | (required)                          |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_vrot``            | Equatorial rotation velocity               | :math:`\mathrm{km\,s}^{-1}`         |
|                              |                                            | (required)                          |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_temp``            | Effective temperature of the star; also    | K (required)                        |
|                              | the temperature of the injected wind       |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_Rstr``            | Radius of star                             | cm (required)                       |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_Bsrf``            | Strength of surface magnetic field         | Gauss (required)                    |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_TR[n]``           | Value of tracer :math:`n` in wind          | Usually :math:`\in [0,1]`           |
|                              |                                            | (required for each tracer)          |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_evofile``         | Deprecated (use the star's evolution       | Default is NOFILE                   |
|                              | table): text file with data for evolving   |                                     |
|                              | wind, turned into a star's table           |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_t_offset``        | Offset of simulation time from the time in | years                               |
|                              | ``WIND_[i]_evofile`` (deprecated)          |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_t_scalefac``      | Factor to scale simulation time to the     | Default is 1.0                      |
|                              | time in ``WIND_[i]_evofile`` (deprecated)  |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_updatefreq``      | Not used (evolving winds are updated every | years                               |
|                              | timestep)                                  |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_enhance_mdot``    | Integer factor to increase :math:`\dot{M}` | Default is 0 (no change)            |
|                              | of a rapidly rotating star (type 3 only;   |                                     |
|                              | see below)                                 |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_xi``              | Exponent of the latitude dependence of the | Default is -0.43                    |
|                              | wind (types 2 and 3)                       |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_star``            | Index of the star (see                     | Default is -1 (not attached)        |
|                              | :ref:`parameter-stars`) that the source is |                                     |
|                              | attached to                                |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_moving_star``     | Does the source move? 1 = yes, 0 = no.     | Default is 0                        |
|                              | Set from the star if the source is         |                                     |
|                              | attached to one.                           |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_mass``            | Mass of the star, if the source is not     | :math:`\mathrm{M_{\odot}}`          |
|                              | attached to one: for constant winds of     |                                     |
|                              | types 2 and 3 (required), and if PION      |                                     |
|                              | makes a star for a moving wind source      |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_acceleration``    | Is the wind accelerated? yes = 1, no = 0   | Default is 0 (inject at v_inf);     |
|                              |                                            | needs ``EP_wind_acceleration 1``    |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_equilibrium``     | 1: set the wind's ion fractions to their   | Default is 0; NEMO, MPv3 and        |
|                              | equilibrium in the star's radiation;       | MPv5-7 (see :ref:`ref-nemo`,        |
|                              | 2: also its temperature (thermal           | :ref:`ref-mpv3`)                    |
|                              | equilibrium, NEMO only)                    |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_CAK_k``           | CAK force multiplier :math:`k` of the      | Default is 0 (off); needs           |
|                              | wind's material, for the line force of     | ``EP_wind_acceleration 1``          |
|                              | the other stars' radiation on it           |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_CAK_alpha``       | CAK exponent :math:`\alpha` of the wind's  | Default is 0.6; in (0,1)            |
|                              | material                                   |                                     |
+------------------------------+--------------------------------------------+-------------------------------------+
| ``WIND_[i]_CAK_kappa_e``     | Electron-scattering opacity of the wind's  | :math:`\mathrm{cm^2\,g^{-1}}`,      |
|                              | material                                   | default 0.34                        |
+------------------------------+--------------------------------------------+-------------------------------------+

An evolving wind takes its properties from the evolution table of its star (see :ref:`evolving-stars`), in CGS units; the wind parameters above that the table provides are replaced by the table's values.

``WIND_[i]_enhance_mdot`` is an integer :math:`E` (a non-integer value is rounded down).
If :math:`E>0`, the mass-loss rate of a type-3 wind is multiplied by :math:`1+2E(\Omega-0.5)` wherever :math:`\Omega=v_\mathrm{rot}/v_\mathrm{crit}>0.5`, so that :math:`E=1` doubles :math:`\dot{M}` at critical rotation.
This is on top of any change of :math:`\dot{M}` with rotation already in the evolution file.
It is ignored (with a warning) for constant winds.

.. _parameter-winds-rotating:

Constant winds of rotating stars
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A wind of type 2 or 3 whose star has no evolution table (``WIND_[i]_star -1``, or a star without ``STAR_[n]_evo_file``) is constant in time.
Its properties are those of the parameters above, for example for a rapidly rotating B supergiant:

.. code-block:: none

  WIND_0_type   3
  WIND_0_mdot   1.0e-6    # Msun/yr, total over the sphere
  WIND_0_vinf   2000.0    # km/s, at the pole
  WIND_0_vrot   400.0     # km/s
  WIND_0_temp   2.2e4     # K, effective temperature
  WIND_0_Rstr   1.0e12    # cm
  WIND_0_mass   20.0      # Msun (if attached to a star: the star's mass)
  WIND_0_xi     -0.43

The critical velocity is :math:`v_\mathrm{crit}=\sqrt{GM/R_\star}`, here 515 km/s.
The wind's terminal velocity at co-latitude :math:`\theta` is :math:`v_\infty(1-\Omega\sin\theta)^{0.35}`, with :math:`\Omega=v_\mathrm{rot}/v_\mathrm{crit}`.

For type 3 the mass flux is the sum of a spherical part, with the mass-loss rate :math:`\dot{M}_0` of the same star without rotation, and a part concentrated towards the equator that has the rest of :math:`\dot{M}`.
:math:`\dot{M}_0` is calculated with the recipe of Brott et al. (2011) from the star's mass, radius and effective temperature (and the metallicity, if the wind has element tracers ``X_*``), as for evolving winds, and is written to the log.
If :math:`\dot{M}\leq\dot{M}_0`, the mass flux is spherical, and only the velocity depends on latitude.

.. versionchanged:: 3.0.0-dev.10
   Constant winds of types 2 and 3 work; before, ``pion`` crashed without an evolution table.
   It also crashed with a constant wind (type 0) next to an evolving one.

.. _parameter-winds-acceleration:

Wind acceleration and line force
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

With ``EP_wind_acceleration 1``, the radiation of the stars accelerates the wind material on the grid, so that the wind does not have to be injected at its terminal speed.
The acceleration acts on the material of wind :math:`i`, which is measured by tracer :math:`i`: the first tracers must be those of the wind sources, in the order of the sources.
There are two kinds of acceleration:

+ ``WIND_[i]_acceleration 1``: the wind of star :math:`i` follows a :math:`\beta=1` velocity law, :math:`v = v_0 + (v_\infty - v_0)(1 - R_\star/r)`, from :math:`v_0` (four times the sound speed at the star's effective temperature) to :math:`v_\infty`, out to :math:`100R_\star`.
+ ``WIND_[i]_CAK_k`` > 0: the radiation of every other star drives the material of wind :math:`i` with a line force in the Sobolev approximation (Castor, Abbott & Klein 1975), with the CAK parameters :math:`k` and :math:`\alpha` of wind :math:`i`'s material and the velocity gradient along the direction to the other star.
  The force multiplier is that of Gayley (1995) for a line list truncated at :math:`\bar{Q}`, :math:`M = \bar{Q}[(1+q)^{1-\alpha} - 1]/[(1-\alpha) q]`, with :math:`q = \bar{Q}tc/v_\mathrm{th}`, the optical-depth parameter :math:`t = \kappa_e\rho v_\mathrm{th}/|\mathrm{d}v_n/\mathrm{d}n|`, and :math:`\bar{Q}` calculated from :math:`k`, :math:`\alpha` and the proton thermal speed :math:`v_\mathrm{th}` at the effective temperature of star :math:`i` (PION writes :math:`\bar{Q}` of each wind to the log).
  It is the CAK power law :math:`kt^{-\alpha}` in dense gas, and tends to :math:`\bar{Q}` in optically thin gas.
  In colliding-wind binaries this gives radiative inhibition and radiative braking of one wind by the other star's radiation.
  For WR 140, for example, :math:`\alpha=0.6` with :math:`k=0.245` for the WC star's wind and :math:`k=0.184` for the O star's wind.

Both stop in hot gas: they are multiplied by a factor that falls from 1 at :math:`10^6` K to 0 at :math:`2\times10^6` K.
The ctest ``wind-acceleration`` runs both, for colliding winds on 3 levels.

.. versionchanged:: 3.0.0-dev.3
   The energy source of the acceleration is now the work :math:`\rho\mathbf{v}\cdot\mathbf{a}`, from the same state as the momentum source.
   The earlier form (Mullen et al. 2021) heated the hypersonic wind into the temperature range where the acceleration switches off, and the wind's mass flux oscillated by up to 70%.
   In cylindrical coordinates the acceleration is calculated at the centre of volume of each cell.
   The acceleration and the radiation energy density for Compton cooling are calculated after the MPI exchange of boundary data, so that the results no longer depend on the number of MPI processes.

.. versionadded:: 3.0.0-dev.3
   The line force of the other stars' radiation (``WIND_[i]_CAK_k``, ``WIND_[i]_CAK_alpha``, ``WIND_[i]_CAK_kappa_e``).


Jet inflow
----------------

.. warning::

   The jet module has not been used since 2010 and is untested.

There is a module for injecting protostellar jets along the symmetry axis in 2D cylindrical simulations, or along the positive x-axis in 3D Cartesian simulations, set up with ``ics Jet``.
The parameter ``N_JET`` takes an integer argument for the number of jet sources.
The module worked in 2010 when it was used for testing v.1.0 of PION, but has not been used since then.
If you want to know more about this, especially what extra parameters you need to include, take a look at ``source/ics/jet.cpp`` (and probably modify the source code for your needs).


=============================================================
Types of initial conditions that have been programmed
=============================================================


Uniform
-------------------------------------------------------------

This sets up uniform initial conditions throughout the domain in the standard mode, but it can also be used to set up a spherically symmetric medium with a constant-density core and a power-law density profile outside the core.
Parameters:

+-----------------------------+--------+----------------------------------------------------------------+
| parameter key               | type   | description                                                    |
+=============================+========+================================================================+
| ``UNIFORM_ambRO``           | double | gas density (g/cm3)                                            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambPG``           | double | gas pressure (dyne/cm2)                                        |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambVX``           | double | x-velocity (cm/s)                                              |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambVY``           | double | y-velocity (cm/s)                                              |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambVZ``           | double | z-velocity (cm/s)                                              |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambBX``           | double | magnetic field BX (Gauss), MHD only                            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambBY``           | double | magnetic field BY (Gauss), MHD only                            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambBZ``           | double | magnetic field BZ (Gauss), MHD only                            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_ambTR[N]``        | double | initial value of tracer ``N``                                  |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_radial_slope``    | double | If non-zero (and ``UNIFORM_core_radius`` is given), the        |
|                             |        | power-law slope of density and pressure with radius            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_core_radius``     | double | radius of the constant-density core (cm)                       |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_smooth_core``     | integer| 1 (default): density and pressure are divided by               |
|                             |        | :math:`1+(r_c/r)^{s}`, a smooth core (use a negative slope     |
|                             |        | :math:`s`); 0: multiplied by :math:`(r/r_c)^{s}` outside the   |
|                             |        | core                                                           |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_radial_velocity`` | double | expansion/contraction velocity w.r.t. the core centre (cm/s),  |
|                             |        | where the radial profile is applied                            |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_core_centre_XX``  | double | x position of core centre (cm, default 0)                      |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_core_centre_YY``  | double | y position of core centre (cm, default 0)                      |
+-----------------------------+--------+----------------------------------------------------------------+
| ``UNIFORM_core_centre_ZZ``  | double | z position of core centre (cm, default 0)                      |
+-----------------------------+--------+----------------------------------------------------------------+


ShockTube
-------------------------------------------------------------

Sets up a Riemann problem in 1D or 2D (Cartesian or cylindrical coordinates), with a planar discontinuity.

+ ``STnumber``: number of a built-in test, or 0 to use the states given in the parameter file.  The built-in tests are: 1-5, the tests in Toro's book on Riemann solvers; 6, a near-stationary contact discontinuity; 7-13, MHD tests of Falle et al. (1998), including the Brio & Wu test (7) and an Alfvén wave (8); 15-26, the MHD tests 1a to 5b of Ryu & Jones (1995).  The built-in tests switch off ray-tracing, cooling and chemistry.
+ ``STshockpos``: position of the discontinuity along x (cm), for ``STnumber 0``.
+ ``STangleXY``: angle of the discontinuity in the x-y plane (integer, degrees, 2D only).
+ For ``STnumber 0``, the state on the left (negative x) side is given by ``STpostvecRO``, ``STpostvecPG``, ``STpostvecVX``, ``STpostvecVY``, ``STpostvecVZ`` (and ``STpostvecBX``, ``STpostvecBY``, ``STpostvecBZ`` for MHD), and the state on the right side by ``STprevec...``.  Differently from other types of problem setup, magnetic field values are input in code units (magnetic pressure :math:`B^2/2`), not Gauss.
+ Tracers: ``STprevecTR[n]`` and ``STpostvecTR[n]``.
+ ``noise``: if greater than zero, random perturbations, uniformly distributed between :math:`\pm` ``noise``/2 times the mean pressure on the grid, are added to the pressure of every cell except those at the edges of the domain (e.g. to seed the carbuncle instability, see ``tools/carbuncle/``).  The random numbers depend on the number of MPI processes.

  .. versionadded:: 3.0.0-dev.4
     ``noise`` for ``ShockTube``.


ShockCloud
-------------------------------------------------------------

Sets up a planar shock (at 1/8 of the x range) that will hit a spherical cloud, in 2D or 3D Cartesian or 2D cylindrical coordinates.

+ ``SCcloudradius``: radius of the cloud, as a fraction of the y range.
+ ``SCdratio``: density of the cloud relative to the pre-shock medium.
+ ``SCpratio``, ``SCBratio``: pressure and (x-component of) magnetic field of the cloud relative to the pre-shock medium (default 1).
+ ``SCprevecRO``, ``SCprevecPG``, ``SCprevecVX``, ... and ``SCpostvecRO``, ...: pre-shock and post-shock states, as for ``ShockTube``, including ``BX``, ``BY``, ``BZ`` (Gauss) for MHD and ``TR[n]`` for the tracers.
+ ``SCcloudTR00``, ``SCcloudTR01``: values of tracers 0 and 1 in the cloud (default 0).


RadiativeShock
-------------------------------------------------------------

Sets up a radiative shock test.

+ ``RadiativeShock``: the whole grid flows towards negative x at speed ``RADSH_vs`` (cm/s), with density ``RADSH_r0`` (g/cm3) and temperature ``RADSH_T0`` (K), and hits a reflecting boundary.  Tracers are set with ``RADSH_upTR[n]``.
+ ``RadiativeShockOutflow``: the same inflow, plus a dense, static post-shock layer at small x.  Tracers are set with ``RADSH_upTR[n]`` and ``RADSH_dnTR[n]``; for MHD, the density of the layer is divided by ``RADSH_divisor`` (default 3).
+ ``RADSH_B0``: magnetic field (Gauss) for MHD (default 0).


BlastWave
-------------------------------------------------------------

Sets up a blast wave of energy ``BW_energy`` (erg, default :math:`10^{51}`) in a uniform medium, centred at the origin: in 1D spherical, 2D cylindrical, or 2D or 3D Cartesian coordinates.

+ ``BW_nzones``: radius of the region where the energy is injected, in grid cells (default 4).
+ ``BWdensity``, ``BWpressure``: density and pressure of the ambient medium.
+ ``BW_blast_dens``: density in the injection region.
+ ``BWmagfieldX``, ``BWmagfieldY``, ``BWmagfieldZ``: magnetic field (Gauss, default 0).
+ ``BW_amb_TR[n]``: tracer values (1D spherical).
+ 1D spherical only: a second ambient medium outside radius ``BW_interface`` (cm), with ``BW_amb2_RO``, ``BW_amb2_PG``, ``BW_amb2_VX``, ... and ``BW_amb2_TR[n]``.

``BlastWave_File`` (1D spherical only) reads the ambient medium from a text file ``BWfilename`` with one line per grid cell (radius, the fluid variables, and the H\ :sup:`+` tracer, whose index is ``BW_Hplus_tracer``), and then adds the blast wave.


Clump_Spherical and Clump_Axisymmetric
-------------------------------------------------------------

Sets up a clump centred at the origin, in 1D spherical coordinates (``Clump_Spherical``) or 2D cylindrical coordinates (``Clump_Axisymmetric``), in a uniform, static medium.

+ ``AMB_density``, ``AMB_pressure``: density and pressure of the ambient medium.
+ ``SC_radius``: radius of the clump (cm): the radius of a top-hat clump, the core radius, or the Gaussian :math:`\sigma`.
+ ``SC_overdensity``: overdensity of the clump.
+ ``SC_density_profile``: 0 = top-hat; 1 = :math:`\rho\propto1/(1+(r/r_c)^2)`; 2 = Gaussian.
+ ``SC_pressure``: 1 = isothermal (pressure proportional to density); 2 = constant pressure.
+ ``SC_magfieldX``, ``SC_magfieldY``, ``SC_magfieldZ``: magnetic field (Gauss, default 0).


PhotoEvaporatingClump
-------------------------------------------------------------

Sets up a simulation of a dense clump evaporated by an ionizing radiation field.
Parameters for all variants:

+ ``PEC_ambRO``, ``PEC_ambPG``, ``PEC_ambVX``, ``PEC_ambVY``, ``PEC_ambVZ`` (and ``PEC_ambBX``, ``PEC_ambBY``, ``PEC_ambBZ`` for MHD), ``PEC_ambTR[n]``: ambient medium.
+ ``PEC_xpos``, ``PEC_ypos``, ``PEC_zpos``: position of the clump (cm).
+ ``PECcloudradius``: radius of the clump, as a fraction of the y range (x range in 1D).
+ ``PECdratio``, ``PECpratio``, ``PECBratio``: density, pressure and magnetic field of the clump relative to the ambient medium (``PECpratio`` and ``PECBratio`` default to 1).
+ ``PECcloudTR[n]``: tracer values in the clump.

Variants:

+ ``PhotoEvaporatingClump``: a single spherical clump.
+ ``PhotoEvaporatingClump2``: two clumps, as in model 3 of Lim & Mellema (2003).
+ ``PhotoEvap_radial``: no clump, but a medium with density and pressure decreasing as :math:`(r_c/r)^{s}` with distance from the clump position, outside :math:`r_c` = ``PECcloudradius``, with slope ``PEC_radialslope``.
+ ``PhotoEvap_CloudClump``: a clump in a cloud with density profile :math:`1/(1+(r/r_0)^s)` around the origin, with :math:`r_0` = ``PEC_core_radius`` (fraction of the y range) and :math:`s` = ``PEC_radialslope``.
+ ``PhotoEvap_powerlaw`` and ``PhotoEvap_paralleltest``: special setups for particular tests.


PhotEvap_RandomClumps
-------------------------------------------------------------

Sets up a simulation with randomly placed clumps (with Gaussian profiles) in a uniform ISM, in Cartesian coordinates.

+ ``PERC_ambRO``, ``PERC_ambPG``, ... , ``PERC_ambTR[n]``: ambient medium.
+ ``PERCnumclumps``: number of clumps.
+ ``PERCclump_profile``: must be 1 (Gaussian).
+ ``PERCmin_size``, ``PERCmax_size``: size range of the clumps, as fractions of the y range.
+ ``PERCrandomseed``: seed for the random numbers.
+ ``PERCcloudTR[n]``: tracer values in the clumps.
+ ``PhotEvap_RandomClumps`` or ``PERC``: clumps with random overdensities between ``PERCmin_overdensity`` and ``PERCmax_overdensity``.
+ ``PhotEvap_RandomClumps2`` or ``PERC2``: a fixed total clump mass ``PERCclump_mass`` (fraction of the ambient mass), with clump masses between ``PERCmin_mass`` and ``PERCmax_mass``; ``PERCempty_xn``, ``PERCempty_xp``, etc. give regions near the boundaries without clumps.


PE_MC
-------------------------------------------------------------

Sets up a simulation with random clumps and/or clumps at given positions, in an ambient medium that can have a radial or exponential density profile.
Whether there is a fixed number of clumps or a fixed mass in clumps is set by ``PERC_selection_criterion`` (``Fixed_Number`` or ``Fixed_Mass_Range``).

+ ``PERC_ambRO``, ``PERC_ambPG``, ... , ``PERC_ambTR[n]``: ambient medium; optionally a second medium for :math:`x<` ``PERC_ALTdivider`` with ``PERC_ALTambRO``, etc.
+ ``PERCradialslope``, ``PERCcloudradius``: power-law density profile outside a core radius (fraction of the y range), around the origin.
+ ``PERC_amb_xscale true``, with ``PERC_xscale_x0``, ``PERC_xscale_l0`` and ``PERC_xscale_alpha``: density and pressure decreasing as :math:`\exp(-(|x-x_0|/l_0)^\alpha)`.
+ ``PERC_addrandomclumps YES``: add random clumps, with total mass ``PERC_mean_clump_density`` times the volume of the domain, ``PERCrandomseed``, ``PERCclump_profile`` (0 = top-hat, 1 = Gaussian), ``PERCmin_size``, ``PERCmax_size``, ``PERCmin_mass``, ``PERCmax_mass`` or ``PERCnumclumps``, ``PERCempty_xn``, etc., and ``PERCcloudTR[n]``.
+ ``PE_SC_addstrategicclumps YES``: add ``PE_SC_numclumps`` clumps at given positions, with profile ``PE_SC_clump_profile``, and for each clump ``c``: ``PE_SC[c]_overdensity``, ``PE_SC[c]_xpos``, ``PE_SC[c]_ypos``, ``PE_SC[c]_zpos`` (relative to ``Xmin``, as fractions of the y range), ``PE_SC[c]_radius`` (fraction of the y range), ``PE_SC[c]_vx``, ``PE_SC[c]_vy``, ``PE_SC[c]_vz`` and ``PE_SC[c]_cloudTR[n]``.


Advection
-------------------------------------------------------------

Sets up an advection test of an overdense clump (density 10, radius 0.1 of the x range) in a medium with density 1 and pressure 1, in 2D or 3D, with speed 1 in the direction given by the angles ``NDadv_thetaXY`` and ``NDadv_thetaXZ`` (degrees).
``AdvectSineWave`` is a variant with a sinusoidal y-velocity, and no parameters.


DoubleMachRef
-------------------------------------------------------------

Sets up the double Mach reflection test problem (2D, Euler equations).
The shock always has Mach number 10 and an angle of 60 degrees to the x-axis, as the ``DMR`` boundary condition assumes.


OrszagTang
-------------------------------------------------------------

Sets up the Orszag-Tang vortex test problem (2D, MHD).
Parameters: ``OTVbeta`` (plasma beta) and ``OTVmach`` (Mach number).


LiskaWendroffImplosion
-------------------------------------------------------------

Sets up the Liska and Wendroff (2003) implosion test problem (2D).  No parameters.


KelvinHelmholtz
-------------------------------------------------------------

Sets up a Kelvin-Helmholtz instability test problem (2D): ``KelvinHelmholtz`` is the test of Frank et al. (1996), and ``KelvinHelmholtzStone`` the version of J. Stone (Athena test suite).  No parameters.

``KelvinHelmholtzMcNally`` is the test of McNally, Lyra & Passy (2012): a dense strip moving against two lighter ones, with smoothed interfaces, so that the growth of the instability converges with resolution (2D Cartesian, periodic boundaries, hydro or MHD).
It is the benchmark of ``tools/kh_growth/`` in the PION repository.
Optional parameters: ``KH_L``, the smoothing length of the interfaces (0.025, in units of the domain size); ``KH_vy``, the amplitude of the seed perturbation (0.01); ``KH_Bx`` and ``KH_Bz``, a uniform magnetic field along the flow and out of the plane (MHD only, 0); ``KH_cellavg 1`` to set cell averages instead of the values at the cell centres.
The first tracer, if there is one, marks the dense gas.

.. versionadded:: 3.0.0-dev.2
   ``KelvinHelmholtzMcNally``, ``SmoothWave``, ``SimpleWave`` and ``IsentropicVortex``.


Smooth waves and vortex
-------------------------------------------------------------

Smooth problems with exact solutions, used to measure the order of accuracy of the numerical schemes (``tools/convergence/`` in the PION repository).
Use periodic boundaries.

+ ``SmoothWave``: a sinusoidal density wave (amplitude ``SW_amp``, 0.2) advected by a uniform flow (``SW_vx``, ``SW_vy``, ``SW_vz``; 1, 0, 0) at constant pressure, optionally with a uniform field ``SW_Bx`` for MHD; Cartesian, 1D to 3D.
  It returns to its initial state after it has moved by a whole number of wavelengths.
+ ``SimpleWave``: a nonlinear, isentropic sound wave (velocity amplitude ``SiW_amp``, 0.2) that steepens and becomes a shock at :math:`t = L/((\gamma+1)\pi A)`; 1D Cartesian, Euler equations.
+ ``IsentropicVortex``: the isentropic vortex of Shu (1998), strength ``IV_beta`` (5), moving with the background flow (``IV_vx``, ``IV_vy``; 1, 1); 2D Cartesian, Euler equations.
  On the domain :math:`[-5,5]^2` it returns to its initial state at :math:`t=10`.


FieldLoop
-------------------------------------------------------------

Sets up the field-loop advection test (2D, MHD).  ``FieldLoopVz`` adds a velocity in the z direction, and ``FieldLoopStatic`` has no velocity.  No parameters.


DivBPeak
-------------------------------------------------------------

Sets up the divergence-cleaning test of Dedner et al. (2002): a peak in :math:`B_x` near the origin, which gives :math:`\nabla\cdot\mathbf{B}\neq0`, advected with velocity (1,1) through a uniform medium (2D, MHD, code units).
The domain must be :math:`[-0.5,1.5]` in x and y, with periodic boundaries.  No parameters.
An example parameter file is ``source/ics/pfiles/pf_divbpeak.txt``.
Run it with ``eqn glm-mhd`` to see the divergence errors decay, or with ``eqn i-mhd`` (no divergence cleaning) for comparison.


TestCIE and TestMC
-------------------------------------------------------------

1D tests of the microphysics, with the hydrodynamics switched off: ``TestCIE`` sets up a temperature that increases along the grid (:math:`10^{1.5}` to :math:`10^9` K), and ``TestMC`` a gas at :math:`10^8` K that cools.
Parameters: ``UNIFORM_ambRO`` and ``UNIFORM_ambTR[n]``.


1Dto2D
-------------------------------------------------------------

Reads a 1D spherically symmetric profile from the text file ``1D_InputFile`` (one line per radius: the radius, then the primitive variables and tracers), and maps it onto a 2D cylindrical or 3D Cartesian grid, centred at the origin.


Supernova
-------------------------------------------------------------

Reads an existing snapshot (``SN-snapshot-file``) and adds the ejecta of a supernova at the origin, with the two-component density profile of Whalen et al. (2008), on the finest grid level.
The density of each cell of the ejecta is multiplied by a random factor between 0.6 and 1.4, and then the ejecta density is rescaled to give the requested mass.
The kinetic energy is then only approximately ``SN-energy``, especially if the ejecta cover few cells (e.g. in 1D).

+ ``SN-radius-Ncells``: radius of the ejecta, in grid cells of the finest level.
+ ``SN-energy``: kinetic energy of the ejecta (erg).
+ ``SN-ejecta-mass``: mass of the ejecta (g).
+ ``SN-ejecta-H-frac``, ``SN-ejecta-He-frac``: hydrogen and helium mass fractions of the ejecta.

The ejecta tracers are found by name (``X_H``, ``X_He``, ``H1+``, ``WIND``, etc.).


LaserAblationAxi
-------------------------------------------------------------

Sets up a laser-ablation test for high-energy-density physics, in 2D cylindrical coordinates.
Parameters: ``LASERAB_vel0``, ``LASERAB_rho0``, ``LASERAB_Dratio``, ``LASERAB_Pressure0``, ``LASERAB_Pratio``, ``LASERAB_BX0``.
Note this has never been used for production calculations and should be treated as untested code.

Jet
-------------------------------------------------------------

Sets up the ambient medium for a jet simulation (see `Jet inflow`_), with ``JETambRO``, ``JETambPG``, ``JETambVX``, ``JETambVY``, ``JETambVZ``, ``JETambBX``, ``JETambBY``, ``JETambBZ`` and ``JETambTR[n]``.
The jet itself is set by ``JETradius`` (in grid cells), ``JETdensity``, ``JETpressure``, ``JETvelocity``, ``JET_Bax``, ``JET_Btor`` and ``JETjetTR[n]``.
Note the caveat above, that the Jet initial conditions have not been tested since 2010, and were only used in code testing and development.
