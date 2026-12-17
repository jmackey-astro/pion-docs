.. _analysis-tools:

Analysis tools
==============

Most analysis of PION snapshots is done in Python, with PyPion (see :ref:`python_usage`), or with VisIt.
PION also has a few command-line programs for working with snapshots, in the directory ``analysis/`` of the source code.
This page describes four of them:

+ ``silocompare`` compares two snapshots, e.g. to check that a simulation gives the same result with different numbers of MPI processes.
+ ``silo2fits`` converts Silo snapshots to FITS files, e.g. for post-processing with TORUS.
+ ``silo2text`` converts Silo snapshots to text files, e.g. for plotting 1D results with gnuplot.
+ ``map-2d-to-3d`` maps a 2D axisymmetric snapshot onto a 3D grid, to start a 3D simulation from a 2D one.

They are built in ``build/`` with ``-DPION_TOOLS=ON``, and need a parallel build with Silo (``-DPION_PARALLEL=ON -DPION_USE_SILO=ON``); ``silo2fits`` also needs ``-DPION_USE_FITS=ON``, and ``map-2d-to-3d`` needs ``-DPION_NESTED_GRID=ON`` (see :ref:`compile-scripts-options`).
If PION is built with nested grids, the tools are built for nested grids, and read uniform-grid snapshots as well.

All of them are MPI programs: run them with one process, ``mpirun -np 1``.
On some systems they fail to start without ``mpirun``.


.. _silocompare:

silocompare
-----------

``silocompare`` reads two snapshots of the same grid, which may have been written by different numbers of MPI processes, and calculates the differences between them, variable by variable.
PION's tests use it to compare their results with reference snapshots (see :ref:`tests`).

.. code-block:: bash

  $ mpirun -np 1 ./silocompare <dir1> <file1> <dir2> <file2> <level|all> <outfile> <optype> [<tolerances>]

``<dir1>`` and ``<dir2>``
  The directories of the two snapshots (``.`` for the current directory).

``<file1>`` and ``<file2>``
  The names of the snapshots, or the beginning of the names: ``silocompare`` compares every ``.silo`` file in ``<dir1>`` whose name starts with ``<file1>`` with the file in the same position (in alphabetical order) of the list for ``<dir2>``.
  To compare a single pair of snapshots, give their full names.

``<level|all>``
  The grid level to compare (0 for a uniform grid), or ``all`` to compare every level of a nested grid in turn.
  The snapshots can be in either layout: one set of files for all levels (since 3.0.0-dev.2), or one file per level (older snapshots; give the level-0 files with ``all``, or the files of the level).
  With ``all``, the output files get ``_l<LL>`` in their names, and the result of each level is followed by a summary line.

``<outfile>``
  The base name of the output file.

``<optype>``
  What to calculate:

  + **0** or **1**: write a Silo file ``<outfile>.00000.silo`` with the difference of the two snapshots (second minus first) for every variable, except that density and pressure are the relative difference :math:`|p_1-p_0|/(|p_1|+|p_0|)`.  With 0 all differences are absolute values, with 1 they keep their sign.  The largest absolute and relative differences of each variable are printed.
  + **2**: for each variable, the mean absolute difference (L1), the root-mean-square difference (L2), the largest absolute difference, the relative L1 difference :math:`\sum|p_1-p_0|/\sum(|p_1|+|p_0|)`, and the largest relative difference in any cell.  These are printed and appended to the text file ``<outfile>_0.txt``.
  + **3**: the volume integrals of mass, momentum, kinetic, thermal and magnetic energy, and the mass of each tracer, in each snapshot, and their relative differences.  These are printed and appended to ``<outfile>_0.txt``.

``<tolerances>`` (optional)
  For optype 2, the snapshots count as the same if the largest relative L1 difference of all variables is below ``<rel-L1-tol>`` (default :math:`10^{-10}`) and the largest relative difference in any cell is below ``<cell-rel-tol>`` (default :math:`10^{-4}`): give either none or both of these.
  A third number, ``<tracer-abs-tol>``, leaves out tracers whose difference is below this value in every cell.
  For optype 3, the integrals count as the same if their relative differences are below ``<tol>`` (default :math:`10^{-10}`).

With optypes 2 and 3, the result of each level is a line ``level <L>: RESULTS ARE THE SAME ...`` or ``level <L>: RESULTS DIFFER ...``, and with ``all`` the last line is ``ALL LEVELS: RESULTS ARE THE SAME`` or ``ALL LEVELS: RESULTS DIFFER``; the exit code is 0 in all cases.
The variables are numbered in the order in which they are stored: density, pressure, the three velocity components, the three magnetic-field components (MHD), :math:`\psi` (GLM-MHD), and then the tracers.

For example, to check that a simulation gives the same result with 1 and 4 MPI processes (run in directories ``np1/`` and ``np4/``), on all levels:

.. code-block:: bash

  $ mpirun -np 1 ./silocompare np1 Test_0000.00000100.silo np4 Test_0000.00000100.silo all cmp 2 | grep RESULTS

and to look at where two snapshots differ, write the difference snapshot ``diff.00000.silo`` and open it with VisIt or PyPion:

.. code-block:: bash

  $ mpirun -np 1 ./silocompare np1 Test_0000.00000100.silo np4 Test_0000.00000100.silo 0 diff 1


.. _silo2fits:

silo2fits
---------

``silo2fits`` converts Silo snapshots to FITS files, e.g. for analysis with software that reads FITS images.
It is also the way to post-process PION simulations with the radiative-transfer code `TORUS <https://github.com/TimHarries/torus>`_ (Harries et al. 2019), which has a reader for PION's FITS snapshots on uniform and nested grids.
The TORUS reader does not work for simulations with NEMO.
For each snapshot it writes one FITS file, or one for each level of a nested grid.

.. code-block:: bash

  $ mpirun -np 1 ./silo2fits <input-dir> <input-file> <output-dir> <output-file> [<Nskip>]

``<input-dir>`` and ``<input-file>``
  The directory of the snapshots, and the beginning of their names: all ``.silo`` files in ``<input-dir>`` whose names start with ``<input-file>`` are converted.
  Give the beginning of the names of the first files of the snapshots, e.g. ``MyRun_0000`` (so that the other files of large snapshots, ``_0001`` etc., are not converted on their own); every level of a nested grid is converted.
  For snapshots of nested grids written before version 3.0.0-dev.2, which have one file per level, give the name of the level-0 files, e.g. ``MyRun_level00``.

``<output-dir>`` and ``<output-file>``
  The directory for the FITS files, and the beginning of their names.
  The files are called ``<output-file>_0000.<step>.fits``, or ``<output-file>_level<NN>_0000.<step>.fits`` for a nested grid.

``<Nskip>`` (optional)
  Convert only every (Nskip+1)-th snapshot (default 0: convert all of them).

For example:

.. code-block:: bash

  $ mkdir fits
  $ mpirun -np 1 ./silo2fits . MyRun_0000 fits MyRun

Each FITS file has:

+ A primary header with the simulation parameters of the snapshot, including the simulation time ``T_SIM`` (s), the timestep ``T_STEP``, the level ``GRID_LEVEL``, and its extent ``LEVEL_XMIN0`` ... ``LEVEL_XMAX2`` (cm).
+ One image extension for each variable, named ``GasDens``, ``GasPres``, ``GasVX``, ``GasVY``, ``GasVZ``, then ``Bx``, ``By``, ``Bz`` (MHD) and ``psi`` (GLM-MHD), the tracers ``Tr0``, ``Tr1``, ..., and ``Temp`` (temperature) if the simulation has microphysics.  The images have the dimensions of the grid level.

``silo2fits`` also writes a text file ``data_<output-file>.txt`` with the extent and number of cells of level 0 of the grid, and a block for each radiation source, one after the other in the order of the parameter file, with its position, strength (``RT_strength_N``) and effective temperature (``RT_Tstar____N``).
TORUS reads the source positions from this file.
For example, for a simulation with two sources:

.. code-block:: none

  Text data for simulation MyRun_0000

  ## GRID PROPERTIES ##
  Xmin 0.000000e+00  cm
  Xmax 8.000000e+18  cm
  ...
  N_Z 1
  #
  ## RADIATION SOURCE ##
  POS_X 3.000000e+18  cm
  POS_Y 0.000000e+00  cm
  POS_Z 0.000000e+00  cm
  Strength 4.000000e+38 erg/s  blackbody source
  T_star   3.750000e+04 K.   Star's effective T.
  #
  ## RADIATION SOURCE ##
  POS_X 7.000000e+18  cm
  ...

The units given for ``Strength`` are always ``erg/s``, but the value is ``RT_strength_N`` in whatever units that source uses (e.g. photons/s for a monochromatic source; see :ref:`parameter-file`).

For example, with Python:

.. code-block:: python

  from astropy.io import fits
  f = fits.open("fits/MyRun_level01_0000.00000830.fits")
  t = f[0].header["T_SIM"]
  rho = f["GasDens"].data    # numpy array [z, y, x] (3D) or [y, x] (2D)


.. _silo2text:

silo2text
---------

``silo2text`` converts Silo snapshots to text files with one line per cell, which can be read by gnuplot, Python (``numpy.loadtxt``), etc.
It is most useful for 1D simulations.

.. code-block:: bash

  $ mpirun -np 1 ./silo2text <input-dir> <input-file> <output-file> <N>

``<input-dir>`` and ``<input-file>``
  The directory of the snapshots, and the beginning of their names: the ``.silo`` files whose names start with ``<input-file>`` are converted.

``<output-file>``
  The beginning of the names of the text files, which are called ``<output-file>.<step>.txt``.

``<N>``
  Convert every N-th snapshot (1: convert all of them).

The first lines of each file give the columns and the simulation time and step:

.. code-block:: none

  # format: x,[y,z,],rho,pg,vx,vy,vz,[Bx,By,Bz],[Tr0,Tr1,Tr2,..],T,[Tau0,Tau1,...]
  # time = 6.312e+12  timestep = 21635

followed by one line per cell with the position of the cell centre, the primitive variables and the tracers, in the order in which they are stored (see :ref:`silocompare`).
Despite the header, there is no temperature column; for MHD there is one extra column at the end, the total pressure :math:`p_g + B^2/2`.
In 2D and 3D an empty line separates the rows of cells, as gnuplot expects for ``splot``.

``silo2text`` only works for uniform grids and for level 0 of nested grids; for the finer levels of a nested grid use PyPion.


.. _map-2d-to-3d:

map-2d-to-3d
------------

``map-2d-to-3d`` reads a 2D snapshot in cylindrical coordinates :math:`(z,R)`, and writes initial conditions for a 3D simulation in Cartesian coordinates, by rotating the 2D solution about its symmetry axis.
For example, a 2D simulation of a wind bubble can be continued in 3D to follow instabilities that axisymmetry suppresses.

.. code-block:: bash

  $ mpirun -np 1 ./map-2d-to-3d <2d-snapshot> <3d-parameter-file> [omp-nthreads=N]

``<2d-snapshot>``
  The 2D snapshot (its ``_0000`` file; for snapshots of nested grids written before version 3.0.0-dev.2, the level-0 file).

``<3d-parameter-file>``
  A parameter file for the 3D simulation, which sets the 3D grid (uniform or nested), the output file name, the microphysics, etc., as for ``icgen`` (see :ref:`parameter-file`).

It writes the snapshot ``<OutputFile>_0000.00000000.silo``, with the name ``OutputFile`` from the 3D parameter file, which can then be run with ``pion-ng`` like the output of ``icgen-ng``.

+ The :math:`z`-axis of the 2D grid becomes the :math:`z`-axis of the 3D grid, and each 3D cell at :math:`(x,y,z)` gets the values of the finest 2D cell at :math:`(z, R=\sqrt{x^2+y^2})`, without interpolation.  The velocity and magnetic field are rotated into Cartesian components.
+ The 3D simulation must use the same equations and the same tracers as the 2D one (``map-2d-to-3d`` stops with an error otherwise).
+ The 3D domain must lie inside the 2D domain in :math:`z`; cells beyond the largest :math:`R` of the 2D grid get the values of the outermost 2D cells.
+ The simulation time of the 3D snapshot is 0.  Stars, wind sources and radiation sources are taken from the 3D parameter file, so set them to match the 2D simulation.


.. _benchmark-tools:

Benchmark tools
---------------

.. versionadded:: 3.0.0-dev.2

The directory ``tools/`` of the source code has scripts that measure the accuracy of the numerical schemes (see :ref:`time-integration`) on standard problems:

+ ``tools/kh_growth/``: growth rate of the Kelvin-Helmholtz instability, which shows how much numerical diffusion a scheme has;
+ ``tools/convergence/``: order of accuracy on smooth flows with exact solutions;
+ ``tools/shock_tubes/``: Toro's shock tubes compared with their exact solutions, which shows how well a scheme handles shocks, rarefactions and contacts;
+ ``tools/carbuncle/``: a stationary strong shock aligned with the grid, which shows whether a solver develops the carbuncle instability, and how well the H-correction suppresses it (since 3.0.0-dev.4).

Use them to choose a scheme for a problem, or to check that a change to PION does not make it less accurate.
The ``ctest`` tests ``kh-mcnally`` and ``toro-shocktubes`` (see :ref:`tests`) only check that the results have not changed; these scripts measure how good the results are.

The scripts need Python 3 with ``numpy`` and the Silo Python module (installed as described in :ref:`python_usage`), and ``matplotlib`` for plots.
The run scripts use the uniform-grid programs ``pion-ug`` and ``icgen-ug`` of a parallel build, and skip runs that have already finished, so a study can be extended or restarted.

Kelvin-Helmholtz growth rate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The problem is ``KelvinHelmholtzMcNally`` (McNally, Lyra & Passy 2012): a dense strip moving against lighter gas, with smoothed interfaces and a single-mode seed, so that the growth rate of the instability converges with resolution.
``kh_growth.py`` measures the amplitude :math:`M` of the seeded mode in every snapshot (eqs. 6-9 of McNally et al.), and reports for each run:

+ the growth rate :math:`\sigma`, the slope of :math:`\ln M` in time between :math:`t=0.6` and 1.2 (``--tfit T0 T1``), after the initial transient and before saturation;
+ the time at which :math:`M` reaches 0.1 (``--mthresh``);
+ the mixedness of the dye tracer at the end of the run.

A diffusive scheme damps the instability, so it underestimates :math:`\sigma` and reaches :math:`M=0.1` later, and the error shrinks as the resolution increases.

``run_kh_study.sh`` runs the problem for a set of resolutions and schemes and measures all the runs:

.. code-block:: bash

  $ tools/kh_growth/run_kh_study.sh build /path/to/kh_study HD

The third argument is ``HD`` (Euler equations) or ``MHD`` (GLM-MHD with a field along the flow, ``KH_Bx``).
Environment variables choose the runs; each takes a list:

================  ================================================================================
Variable          Meaning (default)
================  ================================================================================
``NS``            Resolutions N, for N×N cells (``32 64 128 256``).
``SOLVERS``       Flux solvers (HD: ``3 4 8 9``; MHD: ``4 7 8``).
``LIMITERS``      Slope limiters (``0 1 2 3``).
``AVS``           Artificial viscosity, ``AVtype`` (``0``).
``OOA``           Order of accuracy, ``ooa=`` (``1 2``): 1st order, or ``ssprk2`` with linear
                  reconstruction (midpoint before 3.0.0-dev.8).
``SCHEMES``       Instead of ``OOA``: pairs ``timeint:recon``, e.g. ``ssprk2:linear ssprk3:wenoz5``.
``BX``            MHD: field along the flow (``0.1``).
``NP``, ``NT``    MPI processes and OpenMP threads per run (``4``, ``2``).
``PYTHON``        Python with numpy and Silo (``python3``).
================  ================================================================================

For example, to compare SSP-RK2 with linear reconstruction and van Leer to SSP-RK3 with WENO5-Z, both with the HLLC solver:

.. code-block:: bash

  $ SOLVERS=10 LIMITERS=2 SCHEMES="ssprk2:linear ssprk3:wenoz5" \
      tools/kh_growth/run_kh_study.sh build /path/to/kh_study HD

Each run is in its own directory, ``<out_dir>/<HD|MHD>_n<N>_s<solver>_l<limiter>_av<AV>_...``, and the results are in ``<out_dir>/summary_<HD|MHD>.txt`` and ``.csv``.
``plot_kh_study.py`` reads the CSV files and shows :math:`\sigma` and the time of :math:`M=0.1` against resolution, with their errors relative to a reference run (by default the highest-resolution run; ``--ref`` another CSV file, ``--plot`` a figure).
It only reads runs made with ``OOA``, not with ``SCHEMES``; for those, use the summary files.
``kh_growth.py`` can also be run on any run directories (``--table`` prints :math:`M(t)`, ``--plot`` draws it).

Order of accuracy
^^^^^^^^^^^^^^^^^

The scripts in ``tools/convergence/`` compare the density of the last snapshot of each run with the exact cell averages, and print the L1 error and the order of accuracy between runs whose resolution differs by a factor of 2:

+ ``smooth_wave_l1.py``: ``SmoothWave`` in 1D or 2D (``--amp``, ``--vx``, ``--xmin``, ``--length`` if the problem's parameters differ from the defaults); run the problem until the wave has moved by a whole number of wavelengths.
+ ``simple_wave_l1.py``: ``SimpleWave``, a nonlinear wave in 1D (``--amp``, ``--gamma``; the default :math:`\gamma` is 1.4); stop the runs before the shock forms.
+ ``vortex_l1.py``: ``IsentropicVortex`` in 2D; run until the vortex is back at the centre of the domain (:math:`t=10` on :math:`[-5,5]^2` with the default velocity).

There is no run script: set up the problem (see :ref:`parameter-file`) with periodic boundaries at several resolutions, e.g. 32, 64, 128 and 256 cells, run each to the same time, and give the run directories to the script:

.. code-block:: bash

  $ python3 tools/convergence/smooth_wave_l1.py sw_n032 sw_n064 sw_n128 sw_n256

Each directory must hold the snapshots of one run.
What to expect:

+ ``SmoothWave`` is linear, so it measures the order of the reconstruction: 2 for ``linear``, more for WENO, as long as the time error is smaller than the spatial one (use ``ssprk3``, and a smaller CFL number for WENO5).
+ ``SimpleWave`` is nonlinear: WENO in primitive variables is only 2nd order, because the primitive variables are reconstructed from averages of the conserved ones; ``ReconVariables char_cons`` gives 3rd order.
+ ``IsentropicVortex`` is 2nd order with every scheme, because the fluxes are evaluated only at the face centres; WENO gives a lower error, not a higher order.

Shock tubes
^^^^^^^^^^^

``run_st_study.sh`` runs Toro's shock-tube tests (Toro 2009, table 4.1; built into the ``ShockTube`` initial conditions) for a set of solvers, limiters, artificial-viscosity settings and orders, and ``st_compare.py`` compares each run with the exact solution of the Riemann problem:

.. code-block:: bash

  $ tools/shock_tubes/run_st_study.sh build /path/to/st_study

The environment variables ``TESTS`` (Toro test numbers, ``1 3``), ``NS`` (``100 400``), ``SOLVERS`` (``1 2 3 4 8 9``), ``LIMITERS`` (``0 3``), ``AVS`` (``0 1 3``), ``OOA`` (``1 2``), ``NP`` and ``NT`` (``1``, ``1``) choose the runs.
With ``NDIM=2`` the shock tube is oblique, at an angle ``ANGLE`` (30 degrees) to the grid, which also shows the errors of the multi-dimensional scheme.
The results are in ``<out_dir>/summary_<1D|2D>.txt``:

+ ``L1(rho)``: the mean density error;
+ ``sonic``: the largest density error near the sonic point of a transonic rarefaction (test 1), where solvers without an entropy fix make an unphysical expansion shock;
+ ``s_min``, ``s_max``: the lowest and highest entropy in the rarefaction fan relative to the exact (constant) value; an expansion shock lowers the entropy;
+ ``osc``: spurious oscillations, the total variation of the density in excess of the exact one.

``st_compare.py`` can also be used on its own runs (``--test``, ``--x0`` and ``--angle`` if the directory names do not follow ``run_st_study.sh``), and ``--plot`` draws the density with the exact solution.

Carbuncle
^^^^^^^^^

``tools/carbuncle/`` tests how the Riemann solvers and the H-correction (``ArtificialViscosity 3``) behave at a strong shock aligned with the grid.
The parameter files ``params_StationaryShock_HD.txt`` and ``params_StationaryShock_MHD.txt`` (GLM-MHD with a weak field along the shock normal) set up a stationary Mach 6 shock in a 100 x 50 grid, periodic in y, with random pressure perturbations of 1e-3 (Dumbser, Moschetta & Gressier 2004).
``run_carbuncle_study.sh`` runs a set of solvers with and without the H-correction, at 1st and 2nd order, and ``carbuncle.py`` analyses the runs:

.. code-block:: bash

  $ tools/carbuncle/run_carbuncle_study.sh build /path/to/carbuncle_study

The environment variables ``CASES`` (equations and solver, ``HD:4 HD:10 MHD:4 MHD:7``), ``AVS`` (``0 3``), ``SCHEMES`` (time integrator and reconstruction, ``euler:constant ssprk2:linear``), ``TEND`` (``20``), ``FALLBACK`` (``hlld_fallback=``, ``0``), ``NP`` and ``NT`` (``2``, ``1``) choose the runs.
The results are in ``<out_dir>/summary.txt``, for the last snapshot of each run, and ``<out_dir>/vy_max.png``:

+ ``shock``, ``spread``: the mean position of the shock and its spread over y, in cells;
+ ``vy_max``: the largest transverse velocity, relative to the inflow speed;
+ ``rho_rms``: the largest rms variation of the density along y, relative to its mean;
+ ``A1``: the amplitude of the longest mode of the transverse velocity along the shock (a slow corrugation of the shock);
+ ``Ahi``: the amplitude of the modes shorter than 4 cells along the shock (the odd-even pattern of the carbuncle);
+ ``growth``: the growth rate of ``vy_max`` over the second half of the run.

``carbuncle.py --table`` prints the values for every snapshot.
The ``README.md`` in the directory gives the results for PION 3.0.0-dev.4: without the H-correction, the Roe solver at 1st order forms a carbuncle that destroys the shock, and HLLD displaces it; with the H-correction all perturbations decay at 1st order.
At 2nd order the H-correction removes the odd-even pattern, but the longest mode grows slowly (by a factor of 10 in 2 to 9 time units, depending on the solver).


Other tools
-----------

The directory ``analysis/`` also contains ``projection2D``, which calculates projected images (column densities, emission measure, H\ :math:`\alpha`, X-ray and radio emission) of 2D axisymmetric simulations.
It was written for specific projects, is not maintained, and is not described here: PyPion and `yt <https://yt-project.org/>`_ are better tools for most analysis.
Older tools that no longer work are in ``analysis/zz_deprecated/``.
